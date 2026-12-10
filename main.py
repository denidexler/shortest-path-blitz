import sys,os
def main(solve):
 tid=sys.argv[1]
 data=open(f"/input/{tid}.in","rb").read()
 out=solve(data)
 os.makedirs("/output",exist_ok=True)
 open(f"/output/{tid}.out","w").write(out)

import heapq
def solve(data):
 nums=list(map(int,data.split())); i=0; t=nums[i]; i+=1; res=[]
 for _ in range(t):
  n,m,s,d=nums[i:i+4]; i+=4; adj=[[] for _ in range(n)]
  for j in range(m):
   u,v,w=nums[i:i+3]; i+=3; adj[u].append((v,w))
  dist=[-1]*n; dist[s]=0; pq=[(0,s)]; ans=-1
  while pq:
   du,u=heapq.heappop(pq)
   if du!=dist[u]: continue
   if u==d: ans=du; break
   for v,w in adj[u]:
    nd=du+w
    if dist[v]<0 or nd<dist[v]: dist[v]=nd; heapq.heappush(pq,(nd,v))
  res.append(str(ans))
 return "\n".join(res)+"\n"
if __name__=="__main__": main(solve)
