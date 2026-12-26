"""Trees, fuzzy set operations, performance dashboard and AI basics."""
import heapq, random
from itertools import count
import numpy as np, pygame as pg
import app as ui
import search, games, fuzzy

def layout(parent):
    """x = leaf order, y = depth."""
    kids={}
    for n,p in enumerate(parent):
        if p is not None: kids.setdefault(p,[]).append(n)
    pos={}; leaf=[0]
    def place(n,d):
        xs=[place(c,d+1) for c in kids.get(n,[])]
        if xs: x=sum(xs)/len(xs)
        else: x=leaf[0]; leaf[0]+=1
        pos[n]=(x,d); return x
    place(0,0); w=max(1,leaf[0]-1)
    return {n:(225+x*850/w,d) for n,(x,d) in pos.items()}

class T: nodes=[]; t=0.0; kind=""
def puzzle_tree(kind):
    start=search.scramble(4,2); states=[start]; parent=[None]; depth=[0]; order=[]; seen={start}; tie=count(); front=[(0,0,0)]
    while front and len(order)<40:
        if kind=="BFS": _,_,i=front.pop(0)
        elif kind=="DFS": _,_,i=front.pop()
        else: _,_,i=heapq.heappop(front)
        order.append(i)
        if states[i]==search.GOAL: break
        if depth[i]>=4: continue
        for _,s in search.neighbors(states[i]):
            if s in seen: continue
            seen.add(s); states.append(s); parent.append(i); depth.append(depth[i]+1); j=len(states)-1
            item=(depth[j]+search.manhattan(s),next(tie),j)
            if kind=="A*": heapq.heappush(front,item)
            else: front.append(item)
    path=set(); i=order[-1]
    if states[i]==search.GOAL:
        while i is not None: path.add(i); i=parent[i]
    T.kind=kind; T.t=0; T.data=(states,parent,order,path,layout(parent))
def game_tree():
    parent=[]; value={}; label=[]; events=[]
    def walk(b,player,p,a,beta,cut):
        i=len(parent); parent.append(p); label.append("MAX" if player=="X" else "MIN")
        events.append((i,cut))
        w=games.winner(b); ms=games.moves(b)
        if w or not ms: value[i]=(1 if w=="X" else -1) if w else 0; return value[i]
        best=-9 if player=="X" else 9; stop=cut
        for m in ms:
            b[m]=player; v=walk(b,"O" if player=="X" else "X",i,a,beta,stop); b[m]=" "
            if not stop:
                best=max(best,v) if player=="X" else min(best,v)
                if player=="X": a=max(a,best)
                else: beta=min(beta,best)
                stop=beta<=a
        value[i]=best; return best
    walk(list("XO  OX X "),"O",None,-9,9,False)
    T.kind="game"; T.t=0; T.data=(parent,value,label,events,layout(parent))
def trees(dt):
    for i,k in enumerate(("BFS","DFS","A*")): ui.button(f"{k} tree",210+i*120,20,110,lambda k=k:puzzle_tree(k),T.kind==k)
    ui.button("Game tree (Alpha-Beta)",580,20,220,game_tree,T.kind=="game"); ui.button("Replay",820,20,100,lambda:setattr(T,"t",0))
    if not T.kind: puzzle_tree("BFS")
    T.t+=dt*5
    if T.kind=="game":
        parent,value,label,events,pos=T.data; shown=events[:int(T.t)+1]
        P={i:(x,120+d*120) for i,(x,d) in pos.items()}
        for i,cut in shown:
            if parent[i] is not None: pg.draw.line(ui.screen,(80,60,70) if cut else ui.BLUE,P[parent[i]],P[i],2)
        for i,cut in shown:
            pg.draw.circle(ui.screen,(70,45,55) if cut else ui.PANEL,P[i],17)
            done=i<shown[-1][0]
            ui.text("cut" if cut else value[i] if done else "?",*P[i],16,ui.RED if cut else ui.GOLD,True)
        ui.text("Levels: MIN (O), MAX (X), MIN, MAX.   Red = pruned by Alpha-Beta.   +1 X wins, -1 O wins, 0 draw",210,640,16,ui.DIM)
        return
    states,parent,order,path,pos=T.data; k=min(int(T.t),len(order)); done=k==len(order)
    P={i:(x,120+d*125) for i,(x,d) in pos.items()}; vis=set(order[:k])
    front={i for i,p in enumerate(parent) if p in vis}|{0}
    for i in front:
        if i: pg.draw.line(ui.screen,ui.GOLD if done and i in path else (80,95,140),P[parent[i]],P[i],4 if done and i in path else 2)
    for i in front:
        x,y=P[i]; col=ui.GOLD if done and i in path else ui.BLUE if i in vis else ui.PANEL
        pg.draw.rect(ui.screen,col,(x-18,y-26,36,54),border_radius=6)
        for r in range(3): ui.text("".join(str(v or "-") for v in states[i][r*3:r*3+3]),x,y-14+r*14,16,ui.TXT,True)
    ui.text(f"{T.kind}: expanded {k} of {len(order)} nodes"+("   Goal found" if done and path else ""),210,660,20,ui.GOLD)

class Z: op="Union"; shape=None
def fuzzy_sets(dt):
    for i,k in enumerate(("Union","Intersection","Complement","Aggregation")): ui.button(k,210+i*170,20,160,lambda k=k:setattr(Z,"op",k),Z.op==k)
    x=np.linspace(0,50,120); A=fuzzy.TEMP["warm"](x); B=fuzzy.TEMP["hot"](x)
    target={"Union":np.maximum(A,B),"Intersection":np.minimum(A,B),"Complement":1-A,"Aggregation":np.maximum(np.minimum(A,.4),np.minimum(B,.8))}[Z.op]
    if Z.shape is None: Z.shape=np.zeros_like(x)
    Z.shape=Z.shape+(target-Z.shape)*min(1,dt*4)
    pts=lambda v:[(230+a*16,520-b*350) for a,b in zip(x,v)]
    pg.draw.polygon(ui.screen,(40,110,95),[(230,520)]+pts(Z.shape)+[(1030,520)])
    pg.draw.lines(ui.screen,ui.BLUE,False,pts(A),3); pg.draw.lines(ui.screen,ui.RED,False,pts(B),3)
    ui.text("A = warm (blue)    B = hot (red)    Green = result",210,100)
    rule={"Union":"max(A, B)","Intersection":"min(A, B)","Complement":"1 - A","Aggregation":"max( min(A, 0.4), min(B, 0.8) )"}[Z.op]
    ui.text(f"{Z.op} = {rule}",210,570,30,ui.GOLD)
    ui.text("Crisp set: a value is in (1) or out (0). Fuzzy set: partly in, between 0 and 1.",210,630,16,ui.DIM)

class M: key="time_ms"; rows=None; t=0.0
def measure(depth):
    s=search.scramble(depth,7); M.rows=[(n,search.measure(f,s)) for n,f in search.ALGORITHMS.items()]; M.t=0; M.depth=depth
def performance(dt):
    for i,(l,d) in enumerate((("Easy",8),("Medium",14),("Hard",20))): ui.button(l,210+i*110,20,100,lambda d=d:measure(d),M.rows is not None and M.depth==d)
    for i,(l,k) in enumerate((("Time (ms)","time_ms"),("Memory (KB)","memory_kb"),("Nodes expanded","expanded"),("Solution length","path_len"))):
        ui.button(l,210+i*180,66,170,lambda k=k:(setattr(M,"key",k),setattr(M,"t",0)),M.key==k)
    if M.rows is None: measure(14)
    M.t+=dt; vals=[r[M.key] or 0 for _,r in M.rows]; top=max(max(vals),1); best=min(v for v in vals if v)
    for i,((n,_),v) in enumerate(zip(M.rows,vals)):
        y=130+i*56; w=int(600*(v/top)**.35*min(1,M.t))
        ui.text(n,210,y+6); pg.draw.rect(ui.screen,ui.GREEN if v==best else ui.BLUE,(380,y,max(4,w),36),border_radius=8); ui.text(f"{v:,}",390+w,y+8)
    ok=sum(fuzzy.infer(t,h)[1]==e for t,h,e in ((10,40,"low"),(26,55,"medium"),(40,85,"high"),(27,90,"high"),(40,20,"medium"),(12,90,"low"),(38,55,"high"),(24,25,"low")))
    ui.text(f"Fuzzy decision accuracy: {ok}/8 chosen test cases",210,600,20,ui.GOLD)
    ui.text("Green = lowest. Bar lengths are compressed so small values stay visible.",210,640,16,ui.DIM)

class I: t=0.0
def about(dt):
    I.t=(I.t+dt)%14
    ui.text("What is AI?  Agents that perceive an environment and act to reach goals.",210,30,20,ui.GOLD)
    ui.text("Scope: search, reasoning, learning, perception, language",210,70)
    for i,(year,what) in enumerate((("1950","Turing test"),("1956","Dartmouth workshop: the name AI"),("1980s","Expert systems"),("1997","Deep Blue beats Kasparov"),("2012","Deep learning breakthrough"),("2020s","Large language models"))):
        if I.t<i*.8: break
        y=140+i*75; x=260+int(max(0,1-(I.t-i*.8)*2)*300)
        pg.draw.line(ui.screen,ui.DIM,(232,140),(232,y),3); pg.draw.circle(ui.screen,ui.BLUE,(232,y),12)
        pg.draw.rect(ui.screen,ui.PANEL,(x,y-26,560,52),border_radius=12); ui.text(year,x+16,y-12,20,ui.GREEN); ui.text(what,x+110,y-12)
    ui.text("Applications: navigation, diagnosis, fraud detection, recommendations, robotics, games",210,620,16,ui.DIM)
PAGES={"Trees":trees,"Fuzzy Sets":fuzzy_sets,"Performance":performance,"About AI":about}
