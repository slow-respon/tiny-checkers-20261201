import json,os,sys,urllib.request
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
def post(p,d):
 q=urllib.request.Request(E+p,data=json.dumps(d).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except Exception as e:sys.exit(f"{p} {e}")
NB=[[]for _ in range(32)]
for i in range(32):
 r,f=i//4,(i%4)*2+i//4%2
 for a in(-1,1):
  for c in(-1,1):
   R,F=r+a,f+c
   if 0<=R<8 and 0<=F<8:NB[i].append((R*4+(F-R%2)//2,a,c))
PM=tuple((i//4)*4 for i in range(32))
PK=tuple(int(3-abs((i%4)*2+i//4%2-3.5)) for i in range(32))
def jp(b,s,i,p,pa,ca,out):
 for j,a,c in NB[i]:
  if abs(p)==1 and a!=s:continue
  if b[j]*s>=0:continue
  for k,a2,c2 in NB[j]:
   if(a2,c2)!=(a,c)or b[k]:continue
   q=b[j];b[j]=0;b[i]=0;b[k]=p
   if abs(p)==1 and(k>27 if s>0 else k<4):out.append((pa+(k,),ca+(j,)))
   else:
    n=len(out);jp(b,s,k,p,pa+(k,),ca+(j,),out)
    if len(out)==n:out.append((pa+(k,),ca+(j,)))
   b[j]=q;b[i]=p;b[k]=0
def gen(b,s):
 out=[]
 for i,p in enumerate(b):
  if p*s>0:jp(b,s,i,p,(i,),(),out)
 if out:return out
 for i,p in enumerate(b):
  if p*s<=0:continue
  for j,a,c in NB[i]:
   if abs(p)==1 and a!=s:continue
   if not b[j]:out.append(((i,j),()))
 return out
def ap(b,m,s):
 c=b[:];p=c[m[0][0]];c[m[0][0]]=0
 for x in m[1]:c[x]=0
 q=m[0][-1];c[q]=2*s if abs(p)==1 and(q>27 if s>0 else q<4)else p
 return c
def ev(b,s):
 t=0;n=0
 for i,p in enumerate(b):
  if p==1:t+=100+PM[i];n+=1
  elif p==2:t+=175+PK[i]*2;n+=1
  elif p==-1:t-=100+PM[31-i];n+=1
  elif p==-2:t-=175+PK[31-i]*2;n+=1
 return t*s*(1+(24-n)//8)
T={};N=[0];BUD=20000;K=[[]for _ in range(16)]
class A(Exception):pass
def qs(b,s,a,be):
 v=ev(b,s)
 if v>=be:return be
 if v>a:a=v
 ms=gen(b,s)
 if not ms:return-10000
 for m in ms:
  if not m[1]:continue
  N[0]+=1
  if N[0]>BUD:raise A
  v=-qs(ap(b,m,s),-s,-be,-a)
  if v>=be:return be
  if v>a:a=v
 return a
def sr(b,s,d,a,be):
 N[0]+=1
 if N[0]>BUD:raise A
 if d<=0:return qs(b,s,a,be)
 k=(tuple(b),s,d);e=T.get(k);tm=None
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
  tm=e[3]
 ms=gen(b,s)
 if not ms:return-10000-d
 ms.sort(key=lambda m:(m!=tm,m not in K[d],-len(m[1]),-sum(175 if abs(b[x])==2 else 100 for x in m[1]),m[0][-1]//4!=(7 if s>0 else 0)))
 bv=-10**9;ao=a;bm=ms[0];f=1
 for m in ms:
  if f:v=-sr(ap(b,m,s),-s,d-1,-be,-a);f=0
  else:
   v=-sr(ap(b,m,s),-s,d-1,-a-1,-a)
   if a<v<be:v=-sr(ap(b,m,s),-s,d-1,-be,-a)
  if v>bv:bv=v;bm=m
  if v>a:a=v
  if a>=be:
   if m not in K[d]:K[d]=[m]+K[d][:1]
   break
 T[k]=(d,bv,0 if ao<bv<be else 1 if bv>=be else 2,bm)
 return bv
def sq(i):return "abcdefgh"[(i%4)*2+i//4%2]+str(i//4+1)
def mt(m):return "".join(sq(i)for i in m[0])
def choose(pos,legal):
 b=[0]*32;mp={"b":1,"B":2,"w":-1,"W":-2}
 for i,ch in enumerate(pos.split()[0]):b[i]=mp.get(ch,0)
 s=1 if pos.split()[1]=="b" else -1
 cand=[]
 for m in gen(b,s):
  t=mt(m)
  if t in legal:cand.append((m,t))
 if not cand:return legal[0]
 if len(cand)==1:return cand[0][1]
 N[0]=0;T.clear()
 for k in K:k.clear()
 best=cand[0][1]
 for d in range(1,13):
  try:
   sc=[]
   for m,t in cand:
    sc.append((-sr(ap(b,m,s),-s,d-1,-10**9,10**9),t))
   sc.sort(reverse=True);best=sc[0][1]
  except A:break
 return best
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
