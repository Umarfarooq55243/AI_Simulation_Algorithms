"""Animated AI simulator (Pygame)."""
import heapq, math, random, sys
from itertools import count
import pygame as pg
import games, fuzzy, optimize

W,H=1100,780
BG,PANEL,TXT,DIM=(15,18,30),(27,32,52),(235,238,250),(130,140,170)
BLUE,GREEN,GOLD,RED=(70,130,255),(60,210,140),(255,196,60),(240,90,100)
pg.init(); screen=pg.display.set_mode((W,H)); pg.display.set_caption("AI Problem-Solving Simulator")
F={s:pg.font.SysFont("segoeui,arial",s) for s in (16,20,30,64)}
def text(t,x,y,s=20,c=TXT,mid=False):
    im=F[s].render(str(t),True,c); screen.blit(im,im.get_rect(center=(x,y)) if mid else (x,y))
buttons=[]
def button(label,x,y,w,fn,on=False):
    r=pg.Rect(x,y,w,36)
    c=BLUE if on else (55,64,100) if r.collidepoint(pg.mouse.get_pos()) else PANEL
    pg.draw.rect(screen,c,r,border_radius=9); text(label,*r.center,16,mid=True); buttons.append((r,fn))

# Weighted road map; edge cost >= straight-line distance, so the heuristic is admissible
NODES={"A":(230,370),"B":(350,210),"C":(360,400),"D":(340,580),"E":(500,150),"F":(520,310),"G":(510,500),
       "H":(660,230),"I":(670,420),"J":(650,600),"K":(820,140),"L":(830,330),"M":(830,520),"N":(990,240),"O":(1010,450)}
EDGES="AB AC AD BC BE BF CF CG DG DJ EF EH EK FH FI GI GJ HK HL IL IM JM KN LN LO MO NO".split()
def dist(a,b): return math.dist(NODES[a],NODES[b])
rng=random.Random(4); ADJ={n:{} for n in NODES}
for a,b in EDGES: ADJ[a][b]=ADJ[b][a]=round(dist(a,b)*rng.uniform(1,1.6))

def search(alg,s,g):
    """Returns (expanded nodes as (node,parent), best path)."""
    h=lambda n: round(dist(n,g))
    def run(limit=99):
        tie=count(); front=[(0,0,s,None,0,[s])]; seen={}; log=[]
        while front:
            if alg=="BFS": item=front.pop(0)
            elif alg in ("DFS","Depth-Limited","Iterative Deep."): item=front.pop()
            else: item=heapq.heappop(front)
            _,_,n,p,cost,path=item; d=len(path)-1
            if n in seen and (limit==99 or seen[n]<=d): continue
            seen[n]=d; log.append((n,p))
            if n==g: return log,path
            if d>=limit: continue
            for m,w in ADJ[n].items():
                if m in path: continue
                c=cost+w
                pr={"UCS":c,"Greedy":h(m),"A*":c+h(m)}.get(alg,0)
                heapq_item=(pr,next(tie),m,n,c,path+[m])
                if alg in ("UCS","Greedy","A*"): heapq.heappush(front,heapq_item)
                else: front.append(heapq_item)
        return log,[]
    if alg=="Depth-Limited": return run(S.limit)
    if alg=="Iterative Deep.":
        total=[]
        for lim in range(15):
            log,path=run(lim); total+=log
            if path: return total,path
    return run()

class S:
    page="Home"; alg="BFS"; start="A"; goal="O"; log=[]; path=[]; t=0.0; speed=4; limit=4
    board=[" "]*9; scores={}; info="You are X. Click a cell."; prune=True; pop=0.0
    queens=[0]*8; frames=[]; qi=0.0; temp=29; hum=68; angle=0.0
def go(alg): S.alg=alg; S.log,S.path=search(alg,S.start,S.goal); S.t=0
def page(p):
    S.page=p; S.log,S.path=[],[]
    if p=="Uninformed": go("BFS")
    if p=="Informed": go("A*")

def draw_search(algs,dt):
    for i,a in enumerate(algs): button(a,210+i*150,20,140,lambda a=a:go(a),S.alg==a)
    button("Replay",210,64,100,lambda:go(S.alg))
    for i,(l,v) in enumerate((("Slow",1.5),("Normal",4),("Fast",12))):
        button(l,320+i*90,64,80,lambda v=v:setattr(S,"speed",v),S.speed==v)
    text("Left click: start node   Right click: goal node",620,72,16,DIM)
    if S.alg=="Depth-Limited":
        def lim(d): S.limit=max(1,min(12,S.limit+d)); go(S.alg)
        button("Limit -",620,100,80,lambda:lim(-1)); button("Limit +",710,100,80,lambda:lim(1)); text(f"Depth limit: {S.limit}",805,108,16)
    S.t+=dt*S.speed
    k=min(int(S.t),len(S.log)); done=k==len(S.log)
    for a in ADJ:
        for b,w in ADJ[a].items():
            if a<b:
                pg.draw.line(screen,(55,62,90),NODES[a],NODES[b],3)
                m=((NODES[a][0]+NODES[b][0])//2,(NODES[a][1]+NODES[b][1])//2)
                text(w,*m,16,DIM,True)
    for n,p in S.log[:k]:
        if p: pg.draw.line(screen,BLUE,NODES[p],NODES[n],5)
    seg=max(0,S.t-len(S.log))*.6
    for i,(a,b) in enumerate(zip(S.path,S.path[1:])):
        f=min(1,max(0,seg-i))
        if f:
            (x1,y1),(x2,y2)=NODES[a],NODES[b]; e=(x1+(x2-x1)*f,y1+(y2-y1)*f)
            pg.draw.line(screen,GOLD,(x1,y1),e,9); pg.draw.circle(screen,TXT,e,8)
    visited={n for n,_ in S.log[:k]}
    for n,pos in NODES.items():
        c=GREEN if n==S.start else RED if n==S.goal else BLUE if n in visited else PANEL
        if k and not done and n==S.log[k-1][0]: pg.draw.circle(screen,GOLD,pos,30+4*math.sin(S.t*9),3)
        pg.draw.circle(screen,c,pos,23); pg.draw.circle(screen,TXT,pos,23,2); text(n,*pos,20,mid=True)
        if S.page=="Informed": text(f"h={round(dist(n,S.goal))}",pos[0],pos[1]+36,16,DIM,True)
    cost=sum(ADJ[a][b] for a,b in zip(S.path,S.path[1:]))
    text(f"Expanded: {k}/{len(S.log)}    Order: "+" ".join(n for n,_ in S.log[:k][-18:]),210,640)
    if done: text(f"Path: {' > '.join(S.path)}   Cost: {cost}" if S.path else f"No path within depth limit {S.limit} (press Limit +)",210,668,20,GOLD)

def over(): return games.winner(S.board) or not games.moves(S.board)
def play(i):
    if S.board[i]!=" " or over(): return
    S.board[i]="X"; S.scores={}; nodes=[0,0]
    if not over():
        for m in games.moves(S.board):
            for j,pr in enumerate((False,True)):
                b=S.board[:]; b[m]="O"; st=[0]; v,_=games.search(b,"X",pr,st); nodes[j]+=st[0]
            S.scores[m]=v
        best=min(S.scores,key=S.scores.get); S.board[best]="O"; S.pop=0
        S.info=f"AI chose cell {best+1}.  Minimax nodes: {nodes[0]:,}   Alpha-Beta nodes: {nodes[1]:,}"
    if over(): S.info=f"Result: {games.winner(S.board) or 'Draw'}"
def reset(): S.board=[" "]*9; S.scores={}; S.info="You are X. Click a cell."
def cell(i): return pg.Rect(430+(i%3)*140,110+(i//3)*140,130,130)
def draw_game(dt):
    S.pop=min(1,S.pop+dt*3); button("New game",210,20,130,reset)
    for i,v in enumerate(S.board):
        r=cell(i); pg.draw.rect(screen,PANEL,r,border_radius=16); x,y=r.center
        if v=="X":
            for d in (-1,1): pg.draw.line(screen,BLUE,(x-38,y-38*d),(x+38,y+38*d),12)
        elif v=="O": pg.draw.circle(screen,GOLD,(x,y),int(44*S.pop)+2,10)
        elif i in S.scores: text(f"{S.scores[i]:+d}",x,y,30,DIM,True)
        buttons.append((r,lambda i=i:play(i)))
    text(S.info,640,560,20,mid=True); text("Grey numbers: Minimax value of each option (lower is better for O)",640,590,16,DIM,True)

def solve_queens(kind):
    r=random.Random(); b=[r.randrange(8) for _ in range(8)]; frames=[(b[:],"Start")]
    if kind=="hc":
        for step in range(400):
            h,c,row=min((optimize.conflicts(b[:c]+[x]+b[c+1:]),c,x) for c in range(8) for x in range(8) if x!=b[c])
            if optimize.conflicts(b)==0: break
            if h>=optimize.conflicts(b): b=[r.randrange(8) for _ in range(8)]; note="Stuck: random restart"
            else: b[c]=row; note=f"Climb step {step+1}"
            frames.append((b[:],note))
    else:
        pop=[[r.randrange(8) for _ in range(8)] for _ in range(100)]
        for g in range(500):
            pop.sort(key=optimize.conflicts); frames.append((pop[0][:],f"Generation {g}"))
            if optimize.conflicts(pop[0])==0: break
            nxt=pop[:2]
            while len(nxt)<100:
                a,c=(min(r.sample(pop,5),key=optimize.conflicts) for _ in range(2)); cut=r.randrange(1,8)
                ch=a[:cut]+c[cut:]
                if r.random()<.8: ch[r.randrange(8)]=r.randrange(8)
                nxt.append(ch)
            pop=nxt
    S.frames=frames; S.qi=0; S.queens=[float(x) for x in b]; S.queens=[float(x) for x in frames[0][0]]
def draw_queens(dt):
    button("Hill Climbing",210,58,170,lambda:solve_queens("hc")); button("Genetic Algorithm",390,58,190,lambda:solve_queens("ga"))
    if not S.frames: solve_queens("hc")
    S.qi=min(S.qi+dt*5,len(S.frames)-1); b,note=S.frames[int(S.qi)]
    for c in range(8):
        S.queens[c]+=(b[c]-S.queens[c])*min(1,dt*14)
        for r in range(8): pg.draw.rect(screen,(225,205,170) if (r+c)%2==0 else (150,110,80),(320+c*65,105+r*65,65,65))
    for c in range(8):
        bad=any(b[c]==b[j] or abs(b[c]-b[j])==abs(c-j) for j in range(8) if j!=c)
        x,y=352+c*65,int(137+S.queens[c]*65)
        pg.draw.circle(screen,RED if bad else GREEN,(x,y),23); text("Q",x,y,30,BG,True)
    text(f"{note}    Conflicts: {optimize.conflicts(b)}",580,645,20,mid=True)

def draw_fuzzy(dt):
    for i,(label,attr,d,hi) in enumerate((("Temperature","temp",2,50),("Humidity","hum",5,100))):
        v=getattr(S,attr); y=30+i*50; text(f"{label}: {v}",210,y+5)
        button("-",420,y,50,lambda a=attr,v=v,d=d:setattr(S,a,max(0,v-d)))
        button("+",480,y,50,lambda a=attr,v=v,d=d,hi=hi:setattr(S,a,min(hi,v+d)))
    speed,label,fired,x,agg=fuzzy.infer(S.temp,S.hum)
    S.angle+=dt*speed*.12
    cx,cy=870,230; pg.draw.circle(screen,PANEL,(cx,cy),170)
    for k in range(4):
        a=S.angle+k*math.pi/2
        pg.draw.polygon(screen,BLUE,[(cx,cy),(cx+150*math.cos(a),cy+150*math.sin(a)),(cx+120*math.cos(a+.6),cy+120*math.sin(a+.6))])
    pg.draw.circle(screen,TXT,(cx,cy),22); text(f"{speed:.1f}%  {label.upper()}",cx,430,30,GOLD,True)
    for i,(a,b,c,w) in enumerate(fired): text(f"IF {a} AND {b} THEN {c}  ({w})",210,160+i*30)
    text("Aggregated output (red = centroid)",210,460,16,DIM)
    pg.draw.lines(screen,GREEN,False,[(210+px*8,650-v*170) for px,v in zip(x[::10],agg[::10])],3)
    pg.draw.line(screen,RED,(210+speed*8,480),(210+speed*8,650),3)

def main():
    clock=pg.time.Clock(); page("Home")
    while True:
        dt=clock.tick(60)/1000
        for e in pg.event.get():
            if e.type==pg.QUIT: pg.quit(); return
            if e.type==pg.MOUSEBUTTONDOWN:
                hit=next((n for n,p in NODES.items() if math.dist(p,e.pos)<25),None)
                if hit and S.page in ("Uninformed","Informed") and e.button in (1,3):
                    setattr(S,"start" if e.button==1 else "goal",hit); go(S.alg)
                elif e.button==1:
                    for r,fn in buttons[:]:
                        if r.collidepoint(e.pos): fn(); break
        frame(dt)
def frame(dt):
    buttons.clear(); screen.fill(BG); pg.draw.rect(screen,PANEL,(0,0,190,H))
    text("AI Simulator",20,20,30)
    for i,p in enumerate(("Home","Uninformed","Informed","8-Puzzle","Games","Optimization","Fuzzy","Agents","Compare","Trees","Fuzzy Sets","Performance","About AI")):
        button(p,15,66+i*47,160,lambda p=p:page(p),S.page==p)
    if S.page=="Home": pass
    elif S.page=="Uninformed": draw_search(["BFS","DFS","UCS","Depth-Limited","Iterative Deep."],dt)
    elif S.page=="Informed": draw_search(["Greedy","A*"],dt)
    elif S.page=="Games": draw_game(dt)
    elif S.page=="Optimization":
        import opt; opt.draw(dt)
    elif S.page=="8-Puzzle":
        import puzzle; puzzle.page(dt)
    elif S.page in ("Trees","Fuzzy Sets","Performance","About AI"):
        import more; more.PAGES[S.page](dt)
    elif S.page=="Agents":
        import extra; extra.agents_page(dt)
    elif S.page=="Compare":
        import extra; extra.compare_page(dt)
    else:
        import steps; steps.fuzzy_page(dt)
    import fx; fx.draw(dt)
    pg.display.flip()
if __name__=="__main__":
    import app; app.main()
