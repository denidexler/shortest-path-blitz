"""Shortest path solver for the make.fun harness.

Input /input/<id>.in: one case, first line N M Q, then M edges
u v w, then Q queries s t. Output Q lines, distance or -1.
Grouped Dijkstra: queries sharing a source run one search,
stopping once every target of that source is settled.
Zero weights handled by a deque search when present.
"""
import glob
import heapq
import os
import sys
from collections import deque


def build_graph(node_count, edges):
    graph = [[] for _ in range(node_count)]
    has_zero = False
    for start, end, weight in edges:
        if start == end:
            continue
        graph[start].append((end, weight))
        if weight == 0:
            has_zero = True
    return graph, has_zero


def dijkstra(graph, source, targets):
    dist = {source: 0}
    heap = [(0, source)]
    remaining = set(targets)
    settled = {}
    while heap and remaining:
        cost, node = heapq.heappop(heap)
        if cost != dist.get(node):
            continue
        if node in remaining:
            settled[node] = cost
            remaining.discard(node)
            if not remaining:
                break
        for nxt, weight in graph[node]:
            cand = cost + weight
            if cand < dist.get(nxt, 1 << 62):
                dist[nxt] = cand
                heapq.heappush(heap, (cand, nxt))
    return settled


def zero_one_bfs(graph, source, targets):
    dist = {source: 0}
    queue = deque([source])
    in_queue = {source}
    while queue:
        node = queue.popleft()
        in_queue.discard(node)
        base = dist[node]
        for nxt, weight in graph[node]:
            cand = base + weight
            if cand < dist.get(nxt, 1 << 62):
                dist[nxt] = cand
                if nxt not in in_queue:
                    if weight == 0:
                        queue.appendleft(nxt)
                    else:
                        queue.append(nxt)
                    in_queue.add(nxt)
    return {t: dist[t] for t in targets if t in dist}


def solve(data):
    numbers = iter(data.split())
    node_count = int(next(numbers))
    edge_count = int(next(numbers))
    query_count = int(next(numbers))
    edges = [(int(next(numbers)), int(next(numbers)),
              int(next(numbers))) for _ in range(edge_count)]
    queries = [(int(next(numbers)), int(next(numbers)))
               for _ in range(query_count)]
    # Queries from a node to itself are always zero.
    graph, has_zero = build_graph(node_count, edges)
    by_source = {}
    for index, (source, target) in enumerate(queries):
        by_source.setdefault(source, []).append((index, target))
    answers = ["-1"] * query_count
    search = zero_one_bfs if has_zero else dijkstra
    for source, wanted in by_source.items():
        found = search(graph, source, [t for _, t in wanted])
        for index, target in wanted:
            if target in found:
                answers[index] = str(found[target])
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
