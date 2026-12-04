# English draughts (8x8, OpenSpiel dialect) self-contained engine.
# Board string: 32 dark squares (sq: rank=sq>>2, file=(sq&3)*2+((sq>>2)&1)),
# then " <side-to-move> <no_capture_plies>"; 40 quiet plies auto-draws.
D='abcdefgh'
INF=10**9


def _sq(r,f):return (r<<2)|((f-(r&1))>>1)
def _r(s):return s>>2
def _f(s):return (s&3)*2+((s>>2)&1)
def _nm(s):return D[_f(s)]+str(_r(s)+1)
def _ps(m):return[_sq(int(m[i+1])-1,ord(m[i])-97)for i in range(0,len(m),2)]
def _pb(s):
 p=s.split();return p[0],p[1] if len(p)>1 else 'b',int(p[2]) if len(p)>2 else 0
def _ok(c,s):return c.lower()==s


def _jf(bd,sq,side):
 # jump landings from sq; men capture forward only (white: rank-1, black: rank+1)
 c=bd[sq];r,f=_r(sq),_f(sq);out=[];opp='b' if side=='w' else 'w'
 dirs=[(-1,-1),(-1,1),(1,-1),(1,1)]
 if c in 'wWbB' and c.islower():dirs=[(-1,-1),(-1,1)] if c=='w' else [(1,-1),(1,1)]
 for a,b in dirs:
  tr,tf=r+2*a,f+2*b
  if 0<=tr<8 and 0<=tf<8:
   try:mid=_sq(r+a,f+b);to=_sq(tr,tf)
   except Exception:continue
   if bd[mid]!='.' and _ok(bd[mid],opp) and bd[to]=='.':out.append((to,mid))
 return out


def _caps(bd,side):
 # env referee jumps() ported exactly: piece lifted from origin first,
 # each jumped enemy removed immediately, landing must be empty at that
 # moment; DFS continues while any jump exists; man stops on crowning.
 out=[]
 opp='b' if side=='w' else 'w'
 def jfrom(b,sq,c):
  r,f=_r(sq),_f(sq);res=[]
  dirs=[(-1,-1),(-1,1),(1,-1),(1,1)]
  if c.islower():dirs=[(-1,-1),(-1,1)] if c=='w' else [(1,-1),(1,1)]
  for a,bb in dirs:
   tr,tf=r+2*a,f+2*bb
   if 0<=tr<8 and 0<=tf<8:
    mid=_sq(r+a,f+bb);to=_sq(tr,tf)
    if b[mid]!='.' and b[mid].lower()==opp and b[to]=='.':res.append((to,mid))
  return res
 def walk(b,path,cap,sq,c):
  any_=False
  for to,mid in jfrom(b,sq,c):
   any_=True
   nb=list(b);nb[mid]='.'
   crown=c.islower() and _r(to)==(0 if c=='w' else 7)
   nc=c.upper() if crown else c
   nb[to]=nc
   if crown:
    out.append((tuple(path+[to]),tuple(cap+[mid])))
   else:
    walk(nb,path+[to],cap+[mid],to,nc)
  if not any_ and cap:out.append((tuple(path),tuple(cap)))
 for sq in range(32):
  c=bd[sq]
  if c!='.' and c.lower()==side:
   b=list(bd);b[sq]='.'
   walk(b,[sq],[],sq,c)
 return out


def _gm(bd,side):
 caps=_caps(bd,side)
 if caps:return[p for p,_ in caps]
 q=[]
 for sq in range(32):
  if bd[sq]=='.' or not _ok(bd[sq],side):continue
  c=bd[sq];r,f=_r(sq),_f(sq)
  dirs=[(-1,-1),(-1,1),(1,-1),(1,1)]
  if c.islower():dirs=[(-1,-1),(-1,1)] if c=='w' else [(1,-1),(1,1)]
  for a,b in dirs:
   tr,tf=r+a,f+b
   if 0<=tr<8 and 0<=tf<8:
    try:to=_sq(tr,tf)
    except Exception:continue
    if bd[to]=='.':q.append((sq,to))
 return q


def _ts(p):return ''.join(_nm(s)for s in p)


def moves_for(board):
 bd,side,_=_pb(board)
 return[_ts(p)for p in _gm(bd,side)]


def _ap(bd,path,side,nq):
 bd=list(bd);c=bd[path[0]];cap=False;crown=False
 for i in range(len(path)-1):
  a,b=path[i],path[i+1]
  if abs(_r(a)-_r(b))==2:
   mid=_sq((_r(a)+_r(b))//2,(_f(a)+_f(b))//2)
   if bd[mid]!='.':bd[mid]='.';cap=True
  if c.islower() and _r(b)==(0 if c=='w' else 7):crown=True
 bd[path[0]]='.';bd[path[-1]]=c.upper() if crown else c
 return bd,(0 if cap else nq+1),'b' if side=='w' else 'w'


def apply_str(board,move):
 bd,side,nq=_pb(board)
 bd,nq2,ns=_ap(bd,_ps(move),side,nq)
 return ''.join(bd)+' '+ns+' '+str(nq2)


PST=[0,0,2,4,7,11,16,0]


def _ew(bd):
 mat=0;s=0.0;n=0
 for sq in range(32):
  c=bd[sq]
  if c=='.':continue
  n+=1;w=c in 'wW';r,f=_r(sq),_f(sq)
  if c.islower():
   mat+=100;v=100+PST[7-r if w else r]
   if 2<=r<=5 and 2<=f<=5:v+=3
   if f in(0,7):v-=1
   h=7-r if w else r
   if h==0:v+=8 if f in(0,7) else 4 if f in(3,4) else 0
  else:
   mat+=130;v=130+3*(min(f,7-f)+min(r,7-r))-6
  s+=v if w else -v
 s+=mat*(24-n)//96
 return s


def evaluate(board):
 bd,side,_=_pb(board)
 s=_ew(bd)
 return s if side=='w' else -s


class Budget(Exception):pass


class Engine:
 def __init__(self,clock_left_ms=60000):
  # adaptive node budget: clock-ms/10, clamped [8000,300000]
  self.n=0;self.mx=max(8000,min(300000,clock_left_ms//10));self.tt={}

 def search(self,board,md=12):
  bd,side,nq=_pb(board);best=None
  for d in range(1,md+1):
   self.n=0
   try:s,m=self._ab(list(bd),side,d,-INF,INF,nq,True);best=m
   except Budget:break
  if best is None:
   ms=moves_for(board);best=_ps(ms[0]) if ms else ()
  return best

 def best_move_str(self,board,clock_left_ms=60000):
  m=Engine(clock_left_ms).search(board)
  return _ts(m) if m else None

 def _ab(self,bd,side,d,al,be,nq,top):
  self.n+=1
  if self.n>self.mx:raise Budget()
  k=(''.join(bd),side)
  e=self.tt.get(k)
  if e and e[0]>=d and not top:
   if e[1]==0:return e[2],None
   if e[1]==1 and e[2]>=be:return e[2],None
   if e[1]==2 and e[2]<=al:return e[2],None
  if nq>=40:return 0,None
  mv=_gm(bd,side)
  mv.sort(key=len,reverse=True)
  if not mv:return -10000-d,None
  if d<=0:return _ew(bd) if side=='w' else -_ew(bd),None
  bv=-INF;bm=None;a0=al
  for p in mv:
   nd=d-1 if len(p)<=4 else d
   nbd,nq2,ns=_ap(bd,p,side,nq)
   v=-self._ab(nbd,ns,nd,-be,-al,nq2,False)[0]
   if v>bv:bv,bm=v,p
   if v>al:al=v
   if al>=be:break
  fl=1 if bv>=be else(2 if bv<=a0 else 0)
  o=self.tt.get(k)
  if o is None or o[0]<=d:self.tt[k]=(d,fl,bv)
  return bv,bm


def main():
 import os,json,urllib.request as u
 base=os.environ.get('MAKEFUN_ENV_URL')
 if not base:raise SystemExit('MAKEFUN_ENV_URL not set')
 def rq(p,pl=None):
  d=json.dumps(pl).encode() if pl is not None else None
  r=u.Request(base.rstrip('/')+p,data=d,headers={'Content-Type':'application/json'})
  return json.loads(u.urlopen(r,timeout=30).read())
 st=rq('/game',{});gid=st.get('game')
 while True:
  s=st.get('status')
  if s=='done':break
  if s=='over':
   ng=st.get('next_game')
   if not ng:break
   st=rq('/game',{'game':ng});continue
  if s!='your_move':break
  gid=st.get('game',gid)
  pos=st.get('position')
  if pos is None:break
  mv=Engine(st.get('clock_left_ms',60000)).best_move_str(pos)
  st=rq('/move',{'game':gid,'move':mv})


if __name__=='__main__':main()
