# tiny checkers: 32-square bitboard, PVS + TT + LMR, node-bounded, clock-free.
import json,os,urllib.request as U
V=C=E=0
NODES=0
SQ=[];NM={};XY={};RK=[0]*8
DR=((4,5),(-4,-5))
pc=int.bit_count
LIMIT=35000
TT={};HIST={};KIL={}
for i in range(32):
 p=i+(i+4)//8+10
 r=i//4
 c=i%4*2+r%2
 V|=1<<p
 RK[r]|=1<<p
 SQ.append(p)
 NM[p]='abcdefgh'[c]+str(r+1)
 XY[p]=r,c
 if 1<r<6 and 1<c<6:C|=1<<p
 if c%7<1:E|=1<<p
def N(t):return ''.join(NM[p]for p in t)
def gen(b,w,k,s):
 me,op=(w,b)if s else(b,w)
 own=b|w
 J=[];M=[]
 def jump(p,K,t,c,o):
  z=0
  for d in(4,5,-4,-5)if K else DR[s]:
   m=p+d;e=m+d
   if op>>m&~c>>m&V>>e&~o>>e&1:
    z=1;u=c|1<<m;h=t+(e,)
    if K==0 and(e<14 if s else e>41):J.append((h,u))
    else:jump(e,K,h,u,o)
  if z==0 and c:J.append((t,c))
 x=me
 while x:
  l=x&-x;x^=l;p=l.bit_length()-1;K=k>>p&1
  jump(p,K,(p,),0,own^l)
  if not J:
   for d in(4,5,-4,-5)if K else DR[s]:
    e=p+d
    if V>>e&~own>>e&1:M.append(((p,e),0))
 return J or M
def hc(b,w,k,s):
 e=V&~(b|w);x=b&k;y=w&k
 return(((b<<4&w)<<4|(b<<5&w)<<5|(x>>4&w)>>4|(x>>5&w)>>5)if s==0 else((w>>4&b)>>4|(w>>5&b)>>5|(y<<4&b)<<4|(y<<5&b)<<5))&e
def mk(b,w,k,s,t,c):
 p=t[0];e=t[-1];l=1<<p;me,op=(w,b)if s else(b,w);op&=~c;me=me&~l|1<<e
 k=k&~l&~c|(k>>p&1|15<<(10 if s else 42)>>e&1)<<e
 return(op,me,k)if s else(me,op,k)
def ev(b,w,k,s,n):
 m=b&~k;o=w&~k;a=b&k;q=w&k;P=b|w;u=pc(P);e=V&~P
 v=((100*(pc(m)-pc(o))+(140+(24-u)*3)*(pc(a)-pc(q)))*(48-u))//24
 for r in range(8):v+=(pc(m&RK[r])*r-pc(o&RK[r])*(7-r))*4
 v+=5*(pc(b&C)-pc(w&C))-3*(pc(b&E)-pc(w&E))+8*(pc(m&RK[0])-pc(o&RK[7]))+3*(pc((b<<4|b<<5|a>>4|a>>5)&e)-pc((w>>4|w>>5|q<<4|q<<5)&e))
 if u<11 and abs(v)>60:
  z=v>0;x,y=(a,w)if z else(q,b)
  if x and y:
   g=[XY[i]for i in SQ if x>>i&1];h=[XY[i]for i in SQ if y>>i&1];f=len(g)*len(h)
   d=(8*f-sum(max(abs(r-e),abs(c-j))for r,c in g for e,j in h))*10//f+6*pc(y&E)
   v+=d if z else-d
 v=v*(60-n)//60
 return-v if s else v
def S(b,w,k,s,d,lo,hi,n,pid):
 global NODES
 NODES+=1
 if NODES>LIMIT:raise StopIteration
 if n>39:return 0
 if d<1 and not hc(b,w,k,s):return ev(b,w,k,s,n)
 ms=gen(b,w,k,s)
 if not ms:return-9000-d
 Q=b,w,k,s;tm=0;e=TT.get(Q)
 if e:
  if e[0]>=d and(e[1]==0 or e[1]>0 and e[2]>=hi or e[1]<0 and e[2]<=lo):return e[2]
  tm=e[3]
 z=KIL.get(pid,())
 ms.sort(key=lambda m:-(pc(m[1])*99+HIST.get(m[0],0)+(m[0]in z)*500+(m[0]==tm)*9**9))
 o=lo;bv=-99999;bm=ms[0][0];i=0
 for x,c in ms:
  r=mk(b,w,k,s,x,c);g=0 if c else n+1
  j=d-1;q=i>2 and d>2 and c==0
  v=-S(*r,1-s,j-q,-lo-1 if i else-hi,-lo,g,pid+1)
  if i and v>lo and q:v=-S(*r,1-s,j,-lo-1,-lo,g,pid+1)
  if i and lo<v<hi:v=-S(*r,1-s,j,-hi,-v,g,pid+1)
  i+=1
  if v>bv:
   bv=v;bm=x
   if v>lo:
    lo=v
    if lo>=hi:
     if c==0:
      HIST[x]=HIST.get(x,0)+d*d
      if x not in z:KIL[pid]=(x,)+z[:1]
     break
 TT[Q]=d,(bv>=hi)-(bv<=o),bv,bm
 return bv
def pick(b,w,k,s,n,ms):
 global NODES
 NODES=0;best=ms[0][0]
 if len(ms)<2:return best
 if len(TT)>150000:TT.clear()
 try:
  for D in range(1,64):
   a=-99999;i=0
   for x,c in ms:
    r=mk(b,w,k,s,x,c);g=0 if c else n+1
    v=-S(*r,1-s,D-1,-a-1 if i else-99999,-a,g,1)
    if i and v>a:v=-S(*r,1-s,D-1,-99999,-a,g,1)
    i=1
    if v>a:a=v;best=x
   ms.sort(key=lambda m:m[0]!=best)
   if abs(a)>8000:break
 except StopIteration:pass
 return best
done=0
url=os.environ['MAKEFUN_ENV_URL'].rstrip('/')
def P(a,d):return json.load(U.urlopen(U.Request(url+a,json.dumps(d).encode(),{'Content-Type':'application/json'})))
while 1:
 g=P('/game',{})
 if g['status']=='done':break
 if g['status']=='your_move':
  mv=g['legal_moves']
  if not mv:continue
  r=mv[0]
  if g['game']!=done:done=g['game'];TT.clear();HIST.clear();KIL.clear()
  if len(mv)>1:
   try:
    t,y,n=g['position'].split()[:3];b=w=k=0
    for i,ch in enumerate(t):
     x=1<<SQ[i];b|=x*(ch in'bB');w|=x*(ch in'wW');k|=x*(ch in'BW')
    s=y=='w';ms=[x for x in gen(b,w,k,s)if N(x[0])in mv]
    if ms:r=N(pick(b,w,k,s,int(n),ms)if len(ms)>1 else ms[0][0])
   except Exception:r=mv[0]
  try:P('/move',{'game':g['game'],'move':r})
  except Exception:P('/move',{'game':g['game'],'move':mv[0]})
