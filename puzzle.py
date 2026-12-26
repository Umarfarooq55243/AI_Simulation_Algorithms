"""Animated 8-puzzle page."""
import pygame as pg
import app as ui
import search

class P: state=search.scramble(14,7); path=[]; t=0.0; info="Choose an algorithm"; seed=7; pos={}
def solve(name):
    start=P.path[0] if P.path else P.state
    r=search.measure(search.ALGORITHMS[name],start)
    P.path=r["path"] or []; P.state=start; P.t=0
    P.info=f"{name}: {r['path_len']} moves, {r['expanded']:,} expanded, {r['time_ms']} ms, {r['memory_kb']} KB" if P.path else f"{name}: no solution within limit"
def shuffle():
    P.seed+=1; P.state=search.scramble(14,P.seed); P.path=[]; P.info="Choose an algorithm"
def page(dt):
    names=[n for n in search.ALGORITHMS if n!="DFS"]     # DFS paths are too long to animate
    for i,n in enumerate(names): ui.button(n,210+(i%4)*215,20+(i//4)*44,205,lambda n=n:solve(n))
    ui.button("Shuffle",210,110,120,shuffle)
    if P.path:
        P.t+=dt*4; i=min(int(P.t),len(P.path)-1); P.state=P.path[i]
        ui.text(f"Move {i} / {len(P.path)-1}",350,118,20,ui.GOLD)
    for i,v in enumerate(P.state):
        if not v: continue
        tx,ty=400+(i%3)*140,180+(i//3)*140; x,y=P.pos.get(v,(tx,ty))
        x+=(tx-x)*min(1,dt*18); y+=(ty-y)*min(1,dt*18); P.pos[v]=(x,y)
        r=pg.Rect(int(x),int(y),130,130); pg.draw.rect(ui.screen,ui.GREEN if v==search.GOAL[i] else ui.BLUE,r,border_radius=16); ui.text(v,*r.center,64,mid=True)
    ui.text(P.info,610,630,20,mid=True); ui.text("Goal: 1 2 3 / 4 5 6 / 7 8 blank    (green = tile in place)",610,665,16,ui.DIM,True)
