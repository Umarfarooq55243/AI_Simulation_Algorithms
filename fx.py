"""App polish: home screen, START -> GOAL bar, page transitions, confetti."""
import math, random
import pygame as pg
import app as ui
import opt, optimize

class E: page=None; fade=1.0; bar=0.0; key=None; was=False; parts=[]; time=0.0

CARDS=[("Uninformed","Delivery route: BFS, DFS, UCS, IDDFS",ui.BLUE),("Informed","GPS navigation: Greedy and A*",ui.GREEN),
       ("Games","Minimax and Alpha-Beta",ui.GOLD),("Optimization","Warehouse crates and tower placement",ui.RED),("Fuzzy","Smart fan under uncertainty",(170,120,255))]
def home():
    ui.text("AI Problem-Solving Simulator",645,80,64,mid=True)
    ui.text("Choose a module",645,135,20,ui.DIM,True)
    for i,(name,desc,col) in enumerate(CARDS):
        x,y=230+(i%2)*430,180+(i//2)*165
        y+=int(max(0,1-E.time*2+i*.15)*300)                       # slide in
        r=pg.Rect(x,y,400,140)
        if r.collidepoint(pg.mouse.get_pos()): r=r.move(0,-6)
        pg.draw.rect(ui.screen,(5,7,14),r.move(5,8),border_radius=18)
        pg.draw.rect(ui.screen,ui.PANEL,r,border_radius=18); pg.draw.rect(ui.screen,col,(r.x,r.y+18,7,104),border_radius=4)
        ui.text(name,r.x+28,r.y+25,30); ui.text(desc,r.x+28,r.y+80,16,ui.DIM)
        pg.draw.circle(ui.screen,col,(r.right-50,r.y+45),int(16+4*math.sin(E.time*3+i)),3)
        ui.buttons.append((r,lambda n=name:ui.page(n)))

def blocks(state,x,y):
    for i,st in enumerate(state):
        for j,b in enumerate(st):
            r=pg.Rect(x+i*24,y+48-j*16,22,15); pg.draw.rect(ui.screen,opt.COL[b],r,border_radius=3); ui.text(b,*r.center,16,ui.BG,True)
def board(q,x,y):
    for c in range(8):
        for r in range(8): pg.draw.rect(ui.screen,(225,205,170) if (r+c)%2==0 else (150,110,80),(x+c*8,y+r*8,8,8))
        pg.draw.circle(ui.screen,ui.BG,(x+4+c*8,y+4+int(q[c])*8),3)

def ui_step():
    import steps; return steps.Z.step

def info():
    """(key, start text, goal text, progress, reached, failed, start picture, goal picture)"""
    S,B,G=ui.S,opt.B,opt.G; p=S.page
    if p in ("Uninformed","Informed"):
        total=len(S.log)+max(0,len(S.path)-1)/.6
        prog=min(1,S.t/total) if total else 0
        return (p+S.alg+S.start+S.goal,f"City {S.start}",f"City {S.goal}",prog,prog>=1 and bool(S.path),prog>=1 and not S.path,None,None)
    if p=="Fuzzy":
        speed,label,*_=ui.fuzzy.infer(S.temp,S.hum)
        return (f"f{S.temp}-{S.hum}",f"{S.temp} C, {S.hum}% humidity",f"Fan {label.upper()} {speed:.0f}%",(ui_step()+1)/4,ui_step()==3,False,None,None)
    if p=="Optimization" and opt.T.tab=="blocks":
        a,b,h=B.h(opt.START),B.h((("A","B","C","D"),)),B.h(B.state)
        goal=any(s==("A","B","C","D") for s in B.state)
        return (f"b{B.h.__name__}",f"h = {a}",f"h = {b}",max(0,min(1,(h-a)/(b-a))),goal and B.anim is None,B.msg.startswith("STUCK"),
                lambda x,y:blocks(opt.START,x,y),lambda x,y:blocks((("A","B","C","D"),()),x,y))
    if p=="Optimization" and opt.T.tab=="ga" and G.pop:
        a,now=opt.fit(G.first),opt.fit(G.pop[0])
        return (f"g{id(G.first)}",f"fit {a}/28","fit 28/28",(now-a)/max(1,28-a),now==28,False,lambda x,y:board(G.first,x,y),None)
    if p=="Optimization" and S.frames:
        first=S.frames[0][0]; a=optimize.conflicts(first); now=optimize.conflicts(S.frames[int(S.qi)][0])
        return (f"q{id(S.frames)}",f"{a} conflicts","0 conflicts",max(0,1-now/max(1,a)),now==0,False,lambda x,y:board(first,x,y),None)
    if p=="Games":
        w=ui.games.winner(S.board); end=ui.over()
        return ("t","Empty board","AI must not lose",sum(v!=" " for v in S.board)/9 if not end else 1,end and w!="X",False,None,None)

def draw(dt):
    S=ui.S
    if S.page!=E.page: E.page=S.page; E.time=0; E.fade=1.0; E.bar=0
    E.time+=dt
    if S.page=="Home": home()
    d=info()
    if d:
        key,a,b,prog,ok,fail,pa,pb=d
        if key!=E.key: E.key=key; E.was=False; E.bar=0; E.time=0 if S.page=="Fuzzy" else E.time
        E.bar+=(prog-E.bar)*min(1,dt*6)
        col=ui.RED if fail else ui.GREEN
        for x,title,val,pic,c in ((205,"START",a,pa,ui.GREEN),(845,"GOAL",b,pb,ui.RED)):
            r=pg.Rect(x,692,240,80); pg.draw.rect(ui.screen,ui.PANEL,r,border_radius=14); pg.draw.rect(ui.screen,c,r,2,border_radius=14)
            ui.text(title,x+14,700,20,c); ui.text(val,x+14,736,16)
            if pic: pic(x+160,700)
        pg.draw.rect(ui.screen,ui.PANEL,(465,728,360,12),border_radius=6)
        w=int(360*max(0,min(1,E.bar)))
        pg.draw.rect(ui.screen,col,(465,728,w,12),border_radius=6); pg.draw.circle(ui.screen,ui.TXT,(465+w,734),11+int(2*math.sin(E.time*8)))
        ui.text("STUCK" if fail else "GOAL REACHED" if ok else f"{int(E.bar*100)}%",645,706,20,ui.GOLD,True)
        if ok and not E.was:
            E.parts=[[645,720,random.uniform(-280,280),random.uniform(-600,-200),random.choice([ui.BLUE,ui.GREEN,ui.GOLD,ui.RED])] for _ in range(140)]
        E.was=ok
    if S.page in ("Uninformed","Informed"):
        for node,label,c in ((S.start,"START",ui.GREEN),(S.goal,"GOAL",ui.RED)):
            x,y=ui.NODES[node]
            for k in range(2):
                t=(E.time*.8+k*.5)%1; pg.draw.circle(ui.screen,c,(x,y),int(26+t*26),max(1,int(4*(1-t))))
            tag=pg.Rect(x-34,y-58+int(3*math.sin(E.time*4)),68,22); pg.draw.rect(ui.screen,c,tag,border_radius=6); ui.text(label,*tag.center,16,ui.BG,True)
    for q in E.parts:
        q[0]+=q[2]*dt; q[1]+=q[3]*dt; q[3]+=700*dt; pg.draw.rect(ui.screen,q[4],(q[0],q[1],7,11))
    E.parts=[q for q in E.parts if q[1]<ui.H]
    if E.fade>0:
        veil=pg.Surface((ui.W-190,ui.H)); veil.fill(ui.BG); veil.set_alpha(int(255*E.fade)); ui.screen.blit(veil,(190,0)); E.fade-=dt*3
