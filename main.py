import json,os,sys,urllib.request
URL=os.environ["MAKEFUN_ENV_URL"]
def post(path,body):
    r=urllib.request.Request(URL+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=60))
SQ="a1c1e1g1b2d2f2h2a3c3e3g3b4d4f4h4a5c5e5g5b6d6f6h6a7c7e7g7b8d8f8h8"
IDX={SQ[2*i:2*i+2]:i for i in range(32)}
FILES="abcdefgh"; RANKS="12345678"
def nm(i): return SQ[2*i:2*i+2]
def rc(i):
    s=nm(i); return FILES.index(s[0]),RANKS.index(s[1])
def sq(f,r):
    return IDX[FILES[f]+RANKS[r]] if 0<=f<8 and 0<=r<8 else -1
DIRS=[(1,1),(-1,1),(1,-1),(-1,-1)]
NBR=[[-1]*4 for _ in range(32)]
CAP=[[None]*4 for _ in range(32)]
for i in range(32):
    f,r=rc(i)
    for d,(df,dr) in enumerate(DIRS):
        j=sq(f+df,r+dr); k=sq(f+2*df,r+2*dr)
        if j>=0: NBR[i][d]=j
        if j>=0 and k>=0: CAP[i][d]=(j,k)
def moves_for(pos,side):
    own=side; enemy='w' if side=='b' else 'b'; e2=enemy.upper()
    caps=[]
    def jumps(i,p,seq,king,seen=()):
        res=[]
        if len(seq)>4*len(seq[2:]): pass
        dd=range(4) if king else ([0,1] if side=='b' else [2,3])
        for d in dd:
            c=CAP[i][d]
            if c:
                j,k=c
                if p[j] in (enemy,e2) and p[k]=='.':
                    q=list(p); q[i]='.'; q[j]='.'; q[k]=p[i]
                    piece=p[i]; crowned=False
                    if piece==own:
                        rr=RANKS.index(nm(k)[1])
                        if (side=='b' and rr==7) or (side=='w' and rr==0):
                            q[k]=piece.upper(); crowned=True
                    if crowned: res.append((seq+nm(k),q))
                    else:
                        deeper=jumps(k,q,seq+nm(k),king,seen+(k,))
                        res.extend(deeper) if deeper else res.append((seq+nm(k),q))
        return res
    for i in range(32):
        pc=pos[i]
        if pc==own or pc==own.upper():
            got=jumps(i,pos,nm(i),pc==own.upper())
            if got: caps.extend(got)
    if caps: return caps
    steps=[]
    for i in range(32):
        pc=pos[i]
        if pc==own or pc==own.upper():
            king=pc==own.upper()
            dd=range(4) if king else ([0,1] if side=='b' else [2,3])
            for d in dd:
                j=NBR[i][d]
                if j>=0 and pos[j]=='.':
                    q=list(pos); q[j]=pc; q[i]='.'
                    if pc==own:
                        rr=RANKS.index(nm(j)[1])
                        if (side=='b' and rr==7) or (side=='w' and rr==0): q[j]=pc.upper()
                    steps.append((nm(i)+nm(j),q))
    return steps
def apply_str(pos_s,mv):
    parts=pos_s.split(' '); p=list(parts[0]); side=parts[1]
    path=[IDX[mv[k*2:k*2+2]] for k in range(len(mv)//2)]
    capture=len(path)>2
    piece=p[path[0]]
    for a,b in zip(path,path[1:]):
        if capture:
            fa,ra=rc(a); fb,rb=rc(b)
            p[sq((fa+fb)//2,(ra+rb)//2)]='.'
        p[a]='.'; p[b]=piece
        if piece=='b' and RANKS.index(nm(b)[1])==7: p[b]='B'; break
        if piece=='w' and RANKS.index(nm(b)[1])==0: p[b]='W'; break
    nc=0 if capture else int(parts[2])+1
    return ''.join(p)+' '+('w' if side=='b' else 'b')+' '+str(nc)
PST_M=[0,4,0,4,0,-4,0,4,4,0,6,0,6,0,6,0,0,6,0,8,0,8,0,6,4,0,8,0,10,0,8,0,0,8,0,10,0,10,0,8,6,0,8,0,8,0,8,0,0,8,0,8,0,8,0,8,8,0,12,0,12,0,8,0]
PST_K=[0,0,0,0,0,0,0,0,0,4,0,4,0,4,0,4,0,4,0,4,0,4,0,4,0,0,4,0,4,0,0,0,0,0,4,0,4,0,0,0,0,4,0,4,0,4,0,4,0,4,0,4,0,4,0,4,0,0,0,0,0,0,0,0]
def evaluate(p,side):
    mat=100*(p.count('b')-p.count('w'))+130*(p.count('B')-p.count('W'))
    pst=0
    for i in range(32):
        c=p[i]
        if c=='b': pst+=PST_M[i]
        elif c=='w': pst-=PST_M[i]
        elif c=='B': pst+=PST_K[i]
        elif c=='W': pst-=PST_K[i]
    # back row guard (keep home corners while enemy men remain)
    if mat>=0:
        pst+= (p[0]=='b')*8 + (p[28]=='b')*8
        # advance men when ahead
    else:
        pst-= (p[0]=='b')*8 + (p[28]=='b')*8
    s=mat+pst
    # endgame conversion: amplify material lead as pieces come off, and add mobility
    np_=len(p)-p.count('.')
    if mat>0: s+=mat*(24-np_)//12
    elif mat<0: s+=mat*(24-np_)//12
    mb=mw=0
    for i in range(32):
        c=p[i]
        if c=='b':
            for j in NBR[i]:
                if j>=0 and p[j]=='.': mb+=1
        elif c=='w':
            for j in NBR[i]:
                if j>=0 and p[j]=='.': mw+=1
    s+=mb-mw
    return s if side=='b' else -s
NODES=[0]; TT={}
HIST={}
class Budget(Exception): pass
BUDGET=[0]
def search(p,side,depth,alpha,beta,ply):
    NODES[0]+=1
    if NODES[0]>BUDGET[0]: raise Budget()
    key=(''.join(p),side,depth)
    e=TT.get(key)
    if e is not None:
        fl,v=e
        if fl==0: return v
        if fl==1 and v<=alpha: return v
        if fl==2 and v>=beta: return v
    a0=alpha
    ms=moves_for(p,side)
    if not ms: return -100000+ply
    if depth<=0 and all(len(m[0])==4 for m in ms):
        v=evaluate(p,side); TT[key]=(0,v); return v
    best=-999999
    nside='w' if side=='b' else 'b'
    ms.sort(key=lambda m:(-len(m[0]),-HIST.get((nside,m[0]),0)))
    for mv,q in ms:
        sc=-search(q,nside,depth-1,-beta,-alpha,ply+1)
        if sc>best: best=sc
        if sc>alpha:
            alpha=sc
            if depth>2: HIST[(nside,mv)]=HIST.get((nside,mv),0)+depth*depth
        if alpha>=beta: break
    if best<=a0: TT[key]=(1,best)
    elif best>=beta: TT[key]=(2,best)
    else: TT[key]=(0,best)
    return best
def choose(pstr,legal,clock):
    parts=pstr.split(' ')
    p=list(parts[0]); side=parts[1]
    budget=int(clock/35)
    budget=max(budget,1500); budget=min(budget,60000)
    BUDGET[0]=NODES[0]+budget
    NODES[0]=0
    bestmv=legal[0]
    order=[]
    for d in range(1,13):
        NODES[0]=0
        best=None;bs=-999999
        try:
            for mv in (order or legal):
                q=apply_str(pstr,mv).split(' ')
                try:
                    sc=-search(list(q[0]),q[1],d,-999999,999999,0)
                except Budget:
                    break
                if sc>bs: bs=sc;best=mv
        except RecursionError:
            break
        if NODES[0]>BUDGET[0]: break
        bestmv=best
        order=[best]+[m for m in (order or legal) if m!=best]
        if NODES[0]>budget: break
    return bestmv
g=None
while True:
    g=post('/game',{})
    if g.get('status')=='done': break
    while g.get('status')=='your_move':
        mv=choose(g['position'],g['legal_moves'],g.get('clock_left_ms',60000))
        g=post('/move',{'game':g['game'],'move':mv})
        if g.get('status')=='done': break
