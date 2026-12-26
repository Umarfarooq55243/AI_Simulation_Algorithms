"""Optimization lab: Blocks World (Hill Climbing), GA chromosomes, 8-Queens."""
import math, random
import pygame as pg
import app as ui
import optimize

GOAL={"A":(),"B":("A",),"C":("A","B"),"D":("A","B","C")}   # block -> blocks below it
START=(("B","C","D","A"),(),(),())
COL={"A":ui.RED,"B":ui.BLUE,"C":ui.GREEN,"D":ui.GOLD}

def h_local(s):
    return sum(1 if (st[i-1:i] if i else ())==GOAL[b][-1:] else -1 for st in s for i,b in enumerate(st))
def h_global(s):
    return sum((i+1) if st[:i]==GOAL[b] else -(i+1) for st in s for i,b in enumerate(st))
def neighbours(s):
    out,seen=[],set()
    for i in range(4):
        for j in range(4):
            if i!=j and s[i]:
                t=list(s); t[j]=t[j]+(t[i][-1],); t[i]=t[i][:-1]
                key=tuple(sorted(t))
                if key not in seen: seen.add(key); out.append((tuple(t),s[i][-1],j))
    return out

class B: state=START; h=staticmethod(h_global); auto=False; wait=0; anim=None; pos={}; msg="Press Step or Auto"; steps=0
def restart(h=None):
    B.h=staticmethod(h or B.h); B.state=START; B.auto=False; B.anim=None; B.pos={}; B.steps=0; B.msg="Press Step or Auto"
def step():
    if B.anim is not None: return
    opts=neighbours(B.state); best=max(opts,key=lambda o:B.h(o[0]))
    if B.h(best[0])<=B.h(B.state):
        done=any(st==("A","B","C","D") for st in B.state)
        B.msg="GOAL reached!" if done else "STUCK at local maximum (expected with weak heuristic). Try Smart heuristic."; B.auto=False; return
    B.msg=f"Move {best[1]} to stack {best[2]+1}: h {B.h(B.state)} -> {B.h(best[0])}"
    B.anim=0.0; B.moving=best[1]; B.state=best[0]; B.steps+=1
def place(s): return {b:(285+x*145,520-i*70) for x,st in enumerate(s) for i,b in enumerate(st)}
def blocks(dt):
    ui.button("Weak heuristic",210,70,160,lambda:restart(h_local),B.h is h_local)
    ui.button("Smart heuristic",380,70,160,lambda:restart(h_global),B.h is h_global)
    ui.button("Step",560,70,80,step); ui.button("Pause" if B.auto else "Auto",650,70,90,lambda:setattr(B,"auto",not B.auto))
    ui.button("Reset",750,70,90,restart)
    target=place(B.state)
    if not B.pos: B.pos=dict(target)
    if B.anim is not None:
        B.anim+=dt*1.4; t=min(1,B.anim); m=B.moving
        if not hasattr(B,"src") or B.src is None: B.src=B.pos[m]
        (x1,y1),(x2,y2),top=B.src,target[m],170
        if t<.33: B.pos[m]=(x1,y1+(top-y1)*t*3)
        elif t<.66: B.pos[m]=(x1+(x2-x1)*(t-.33)*3,top)
        else: B.pos[m]=(x2,top+(y2-top)*min(1,(t-.66)/.34))
        if t>=1: B.pos=dict(target); B.anim=None; B.src=None
    elif B.auto:
        B.wait+=dt
        if B.wait>.6: B.wait=0; step()
    pg.draw.line(ui.screen,ui.DIM,(220,590),(780,590),6)
    for i in range(4): ui.text(f"Stack {i+1}",285+i*145,610,16,ui.DIM,True)
    for b,(x,y) in B.pos.items():
        r=pg.Rect(x-55,y,110,66); pg.draw.rect(ui.screen,COL[b],r,border_radius=10); ui.text(b,*r.center,30,ui.BG,True)
    ui.text(f"Current h = {B.h(B.state)}   Steps = {B.steps}",210,120,20,ui.GOLD)
    ui.text(B.msg,210,650,20); ui.text("Real problem: rearrange warehouse crates",210,148,16,ui.GOLD)
    ui.text("Goal (bottom to top): A B C D",830,120,16,ui.DIM); ui.text("Neighbour options",830,160,20)
    for k,(s,m,j) in enumerate(sorted(neighbours(B.state),key=lambda o:-B.h(o[0]))[:6]):
        ui.text(f"{m} -> stack {j+1}:  h = {B.h(s)}",830,195+k*30,16,ui.GREEN if B.h(s)>B.h(B.state) else ui.DIM)

def fit(c): return 28-optimize.conflicts(c)
STAGES=["Population (sorted by fitness)","1. Selection: two parents","2. Crossover at the cut point","3. Offspring","4. Mutation","5. Offspring joins next generation"]
class G: pop=[]; gen=0; stage=0; t=0; auto=False; r=random.Random()
def pick(): return max(G.r.sample(range(len(G.pop)),4),key=lambda i:fit(G.pop[i]))
def new_pop():
    G.pop=sorted([[G.r.randrange(8) for _ in range(8)] for _ in range(100)],key=fit,reverse=True)
    G.gen=0; G.stage=0; G.t=0; G.auto=False; G.first=G.pop[0][:]; breed()
def breed():
    G.p1,G.p2=G.pop[pick()],G.pop[pick()]; G.cut=G.r.randrange(1,8)
    G.child=G.p1[:G.cut]+G.p2[G.cut:]; G.mut=G.r.randrange(8) if G.r.random()<.8 else None
    G.final=G.child[:]
    if G.mut is not None: G.final[G.mut]=G.r.randrange(8)
def evolve():
    nxt=G.pop[:2]+[G.final]
    while len(nxt)<90:
        a,b=G.pop[pick()],G.pop[pick()]; c=G.r.randrange(1,8); ch=a[:c]+b[c:]
        if G.r.random()<.8: ch[G.r.randrange(8)]=G.r.randrange(8)
        nxt.append(ch)
    nxt+=[[G.r.randrange(8) for _ in range(8)] for _ in range(10)]     # fresh genes: avoid premature convergence
    G.pop=sorted(nxt,key=fit,reverse=True); G.gen+=1; breed()
def advance():
    if fit(G.pop[0])==28: G.auto=False; return
    G.t=0; G.stage=(G.stage+1)%6
    if G.stage==0: evolve()
def solve():
    while fit(G.pop[0])<28 and G.gen<500: evolve()
    G.stage=0
def chromo(c,x,y,colors,label):
    ui.text(label,210,y+8,16)
    for i,g in enumerate(c):
        r=pg.Rect(x+i*46,y,42,38); pg.draw.rect(ui.screen,colors[i],r,border_radius=7); ui.text(g+1,*r.center,20,ui.BG,True)
    ui.text(f"fit {fit(c)}/28",x+378,y+8,16,ui.GOLD)
def ga(dt):
    if not G.pop: new_pop()
    ui.button("Next step",210,70,120,advance); ui.button("Pause" if G.auto else "Auto",340,70,90,lambda:setattr(G,"auto",not G.auto))
    ui.button("Solve fully",440,70,130,solve); ui.button("New population",580,70,170,new_pop)
    G.t+=dt
    if G.auto and G.t>1.3: advance()
    ui.text(f"Generation {G.gen}    {STAGES[G.stage]}",210,120,20,ui.GOLD)
    for k,c in enumerate(G.pop[:6]):
        chosen=G.stage>=1 and (c==G.p1 or c==G.p2)
        chromo(c,330,160+k*44,[ui.GOLD if chosen else ui.TXT]*8,f"Chromosome {k+1}")
    P1,P2=[ui.BLUE]*8,[ui.GREEN]*8; mix=P1[:G.cut]+P2[G.cut:]
    if G.stage>=1: chromo(G.p1,330,440,P1,"Parent 1"); chromo(G.p2,330,490,P2,"Parent 2")
    if G.stage>=2: pg.draw.line(ui.screen,ui.RED,(328+G.cut*46,430),(328+G.cut*46,538),4)
    if G.stage==2:
        t=min(1,G.t)
        for i in range(8):
            y0=440 if i<G.cut else 490
            r=pg.Rect(330+i*46,y0+(560-y0)*t,42,38); pg.draw.rect(ui.screen,mix[i],r,border_radius=7); ui.text(G.child[i]+1,*r.center,20,ui.BG,True)
    if G.stage>=3:
        col=mix[:]
        if G.stage>=4 and G.mut is not None: col[G.mut]=ui.RED if int(G.t*5)%2 or G.stage>4 else ui.GOLD
        chromo(G.final if G.stage>=4 else G.child,330,560,col,"Offspring")
        if G.stage==4: ui.text(f"Gene {G.mut+1}: {G.child[G.mut]+1} -> {G.final[G.mut]+1}" if G.mut is not None else "No mutation this time",330,610,16,ui.RED)
    best=G.pop[0]; ui.text("Best board",850,140,20)
    for c in range(8):
        for row in range(8):
            pg.draw.rect(ui.screen,(225,205,170) if (row+c)%2==0 else (150,110,80),(800+c*32,170+row*32,32,32))
        pg.draw.circle(ui.screen,ui.BG,(816+c*32,186+best[c]*32),11)
    ui.text(f"Fitness {fit(best)}/28" + ("  SOLVED" if fit(best)==28 else ""),800,445,20,ui.GREEN)
    ui.text("Gene = queen row in that column",800,480,16,ui.DIM)

class T: tab="blocks"
def draw(dt):
    for i,(k,l) in enumerate((("blocks","Block Problem (HC)"),("ga","GA Chromosomes"),("queens","8-Queens"))):
        ui.button(l,210+i*200,18,190,lambda k=k:setattr(T,"tab",k),T.tab==k)
    if T.tab=="blocks": blocks(dt)
    elif T.tab=="ga": ga(dt)
    else:
        import steps; steps.queens(dt)
