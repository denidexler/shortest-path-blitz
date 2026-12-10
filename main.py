"""Shortest path solver for the make.fun harness.

Input /input/<id>.in: N M Q, then M directed edges u v w,
then Q queries s t. Output Q lines, distance or -1.

Fast paths: C-speed int parsing, packed-integer adjacency,
queries grouped by the rarer endpoint (reverse graph when
targets are fewer than sources), Dial buckets with a pending
heap for integer weights up to 4096, packed-integer binary
heap otherwise, and bidirectional search when every query
has its own source and target.
"""
import glob
import heapq
import os
import sys

INF = 1 << 62


def build_adj(n, us, vs, ws, wshift):
    adj = [[] for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        adj[u].append((v << wshift) | w)
    return adj


def dial(adj, n, source, wanted, maxw, wshift, wmask):
    dist = [INF] * n
    dist[source] = 0
    is_target = bytearray(n)
    remaining = 0
    for t in wanted:
        if not is_target[t]:
            is_target[t] = 1
            remaining += 1
    found = {}
    size = maxw + 1
    buckets = [[] for _ in range(size)]
    buckets[0].append(source)
    pending = [0]
    push = heapq.heappush
    pop = heapq.heappop
    while pending and remaining:
        cur = pop(pending)
        cur_idx = cur % size
        bucket = buckets[cur_idx]
        while bucket:
            u = bucket.pop()
            if dist[u] != cur:
                continue
            if is_target[u]:
                found[u] = cur
                is_target[u] = 0
                remaining -= 1
                if not remaining:
                    return found
            for p in adj[u]:
                w = p & wmask
                nd = cur + w
                v = p >> wshift
                if nd < dist[v]:
                    dist[v] = nd
                    idx = cur_idx + w
                    if idx >= size:
                        idx -= size
                    b = buckets[idx]
                    if not b:
                        push(pending, nd)
                    b.append(v)
    return found


def heap_search(adj, n, source, wanted, wshift, wmask):
    dist = [INF] * n
    dist[source] = 0
    is_target = bytearray(n)
    remaining = 0
    for t in wanted:
        if not is_target[t]:
            is_target[t] = 1
            remaining += 1
    found = {}
    shift = max(1, n.bit_length())
    mask = (1 << shift) - 1
    heap = [source]
    push = heapq.heappush
    pop = heapq.heappop
    while heap and remaining:
        key = pop(heap)
        u = key & mask
        du = key >> shift
        if du != dist[u]:
            continue
        if is_target[u]:
            found[u] = du
            is_target[u] = 0
            remaining -= 1
            if not remaining:
                break
        for p in adj[u]:
            nd = du + (p & wmask)
            v = p >> wshift
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << shift) | v)
    return found


def bidirectional(fwd, rev, n, s, t, wshift, wmask):
    if s == t:
        return 0
    df = [INF] * n
    db = [INF] * n
    df[s] = 0
    db[t] = 0
    shift = max(1, n.bit_length())
    mask = (1 << shift) - 1
    hf = [s]
    hb = [t]
    best = INF
    push = heapq.heappush
    pop = heapq.heappop
    while hf and hb:
        topf = hf[0] >> shift
        topb = hb[0] >> shift
        if topf + topb >= best:
            break
        if topf <= topb:
            key = pop(hf)
            u = key & mask
            du = key >> shift
            if du != df[u]:
                continue
            if du + db[u] < best:
                best = du + db[u]
            for p in fwd[u]:
                nd = du + (p & wmask)
                v = p >> wshift
                if nd < df[v]:
                    df[v] = nd
                    push(hf, (nd << shift) | v)
                    if nd + db[v] < best:
                        best = nd + db[v]
        else:
            key = pop(hb)
            u = key & mask
            du = key >> shift
            if du != db[u]:
                continue
            if du + df[u] < best:
                best = du + df[u]
            for p in rev[u]:
                nd = du + (p & wmask)
                v = p >> wshift
                if nd < db[v]:
                    db[v] = nd
                    push(hb, (nd << shift) | v)
                    if nd + df[v] < best:
                        best = nd + df[v]
    return -1 if best >= INF else best


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    qbase = 3 + 3 * m
    sources = nums[qbase::2][:q]
    targets = nums[qbase + 1::2][:q]
    answers = ["-1"] * q
    us = nums[3:qbase:3]
    vs = nums[4:qbase:3]
    ws = nums[5:qbase:3]
    maxw = max(ws) if ws else 0
    wshift = max(1, maxw.bit_length())
    wmask = (1 << wshift) - 1
    distinct_s = len(set(sources))
    distinct_t = len(set(targets))

    # One query per endpoint pair: bidirectional usually explores
    # far less than a one-to-many search per source.
    if q <= 64 and distinct_s == q and distinct_t == q and m > 4000:
        fwd = build_adj(n, us, vs, ws, wshift)
        rev = build_adj(n, vs, us, ws, wshift)
        for idx in range(q):
            ans = bidirectional(fwd, rev, n, sources[idx], targets[idx],
                                  wshift, wmask)
            answers[idx] = str(ans)
        return "\n".join(answers) + "\n"

    reverse = distinct_t < distinct_s
    adj = build_adj(n, vs, us, ws, wshift) if reverse else \
        build_adj(n, us, vs, ws, wshift)
    groups = {}
    if reverse:
        for idx in range(q):
            groups.setdefault(targets[idx], []).append((idx, sources[idx]))
    else:
        for idx in range(q):
            groups.setdefault(sources[idx], []).append((idx, targets[idx]))
    use_dial = maxw <= 4096
    for start, wanted in groups.items():
        wanted_targets = [t for _, t in wanted]
        if use_dial:
            found = dial(adj, n, start, wanted_targets, maxw, wshift, wmask)
        else:
            found = heap_search(adj, n, start, wanted_targets, wshift, wmask)
        for idx, t in wanted:
            if t in found:
                answers[idx] = str(found[t])
    return "\n".join(answers) + "\n"


def main():
    if len(sys.argv) > 1:
        test_id = sys.argv[1]
    else:
        found = glob.glob("/input/*.in")[0]
        test_id = os.path.basename(found)[:-3]
    with open(f"/input/{test_id}.in", "rb") as handle:
        payload = handle.read()
    os.makedirs("/output", exist_ok=True)
    with open(f"/output/{test_id}.out", "w") as handle:
        handle.write(solve(payload))


if __name__ == "__main__":
    main()
