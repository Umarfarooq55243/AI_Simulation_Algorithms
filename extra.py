"""Agents (robots) and algorithm comparison pages."""
import pygame as pg
import app as ui
import agents

class A: kind="goal"; path=[]; hist=[]; t=0.0; log=[]
def run(kind):
    A.kind=kind; A.t=0.0
    if kind=="goal": A.path=agents.goal_agent()
    elif kind=="learn": A.path,A.hist=agents.learning_agent()
    else: A.log,_=agents.reflex_vacuum({"A":"Dirty","B":"Dirty"})
def robot(x,y):
    pg.draw.circle(ui.screen,ui.BLUE,(int(x),int(y)),24)
    for d in (-8,8): pg.draw.circle(ui.screen,ui.TXT,(int(x)+d,int(y)-6),5)
    pg.draw.line(ui.screen,ui.TXT,(x-9,y+9),(x+9,y+9),3)
def agents_page(dt):
    for i,(k,l) in enumerate((("reflex","Simple reflex"),("goal","Goal-based"),("learn","Learning"))):
        ui.button(l,210+i*180,20,170,lambda k=k:run(k),A.kind==k)
    if not A.path: run("goal")
    A.t+=dt
    if A.kind=="reflex":
        ui.text("Real problem: cleaning robot. It only reacts to what it sees now.",210,80,20,ui.GOLD)
        i=min(int(A.t),len(A.log)-1); pos,seen,act=A.log[i]; cleaned={p for p,_,a in A.log[:i+(A.t%1>.5 or A.t>=4)] if a=="Suck"}
        for k,room in enumerate("AB"):
            r=pg.Rect(260+k*330,200,300,260); pg.draw.rect(ui.screen,ui.PANEL,r,border_radius=20); ui.text("Room "+room,r.x+20,r.y+16)
            if room not in cleaned:
                for n in range(14): pg.draw.circle(ui.screen,(150,110,80),(r.x+40+n*53%230,r.y+80+n*37%150),7)
        robot(410+(330 if pos=="B" else 0),390); ui.text(f"IF {seen} in room {pos} THEN {act}",590,520,30,mid=True)
        return
    ui.text("Real problem: warehouse delivery robot",210,80,20,ui.GOLD)
    for r in range(5):
        for c in range(5):
            cell=pg.Rect(260+c*100,130+r*100,94,94)
            col=(80,60,60) if agents.GRID[r][c]=="#" else (40,100,80) if (r,c)==(4,4) else ui.PANEL
            pg.draw.rect(ui.screen,col,cell,border_radius=12)
    pts=[(307+c*100,177+r*100) for r,c in A.path]
    s=min(A.t*2.5,len(pts)-1); i=int(s); f=s-i
    if i: pg.draw.lines(ui.screen,ui.GOLD,False,pts[:i+1],6)
    (x1,y1),(x2,y2)=pts[i],pts[min(i+1,len(pts)-1)]; robot(x1+(x2-x1)*f,y1+(y2-y1)*f)
    ui.text(f"Steps: {i} / {len(pts)-1}",800,150,30)
    ui.text("Plans the whole path first (BFS)" if A.kind=="goal" else "Learned from rewards (Q-learning)",800,200,16)
    if A.kind=="learn":
        n=min(len(A.hist),int(A.t*60)+2); top=max(A.hist)
        ui.text("Steps per episode",800,260,16,ui.DIM)
        pg.draw.lines(ui.screen,ui.GREEN,False,[(800+k*.55,480-v/top*190) for k,v in enumerate(A.hist[:n])],2)

class C: key=None; t=0.0
ALGS=["BFS","DFS","UCS","Iterative Deep.","Greedy","A*"]
def compare_page(dt):
    S=ui.S
    if C.key!=(S.start,S.goal): C.key=(S.start,S.goal); C.t=0
    ui.button("Replay race",210,20,150,lambda:setattr(C,"t",0))
    ui.text(f"Same input for all: city {S.start} to city {S.goal} (change on the route pages)",380,28,16,ui.DIM)
    C.t+=dt
    res=[(a,*ui.search(a,S.start,S.goal)) for a in ALGS]
    cost=[sum(ui.ADJ[x][y] for x,y in zip(p,p[1:])) for _,_,p in res]; grow=min(1,C.t/2)
    for title,vals,y in (("Nodes expanded (less = faster)",[len(l) for _,l,_ in res],80),("Path cost (less = better)",cost,390)):
        ui.text(title,210,y,20,ui.GOLD)
        for i,(a,v) in enumerate(zip(ALGS,vals)):
            yy=y+38+i*40; ui.text(a,210,yy+3,16); w=int(620*v/max(max(vals),1)*grow)
            pg.draw.rect(ui.screen,ui.GREEN if v==min(vals) else ui.BLUE,(360,yy,max(w,4),28),border_radius=7); ui.text(int(v*grow),370+w,yy+3,16)
