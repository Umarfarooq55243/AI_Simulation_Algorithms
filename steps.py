"""Step-by-step players: 8-Queens (cell towers) and Fuzzy (smart AC)."""
import math
import pygame as pg
import app as ui
import fuzzy, optimize

class Q: play=False; wait=0; frames=None
class Z: step=0; play=False; wait=0; t=0; angle=0
def controls(y,prev,play,nxt,playing):
    ui.button("< Back",210,y,90,prev); ui.button("Pause" if playing else "Play",308,y,90,play); ui.button("Next >",406,y,90,nxt)

def move(d): ui.S.qi=max(0,min(len(ui.S.frames)-1,int(ui.S.qi)+d))
def queens(dt):
    S=ui.S
    ui.button("Hill Climbing",730,65,160,lambda:ui.solve_queens("hc")); ui.button("Genetic",900,65,130,lambda:ui.solve_queens("ga"))
    if not S.frames: ui.solve_queens("hc")
    if S.frames is not Q.frames: Q.frames=S.frames; Q.play=False
    controls(65,lambda:(setattr(Q,"play",False),move(-1)),lambda:setattr(Q,"play",not Q.play),lambda:(setattr(Q,"play",False),move(1)),Q.play)
    Q.wait+=dt
    if Q.play and Q.wait>.7: Q.wait=0; move(1)
    i=int(S.qi); b,note=S.frames[i]
    if i==len(S.frames)-1: Q.play=False
    for c in range(8):
        S.queens[c]+=(b[c]-S.queens[c])*min(1,dt*9)
        for r in range(8):
            x,y=220+c*60,115+r*60; h=optimize.conflicts(b[:c]+[r]+b[c+1:])
            pg.draw.rect(ui.screen,(225,205,170) if (r+c)%2==0 else (150,110,80),(x,y,60,60)); ui.text(h,x+3,y+1,16,(60,40,30))
    for c in range(8):
        for j in range(c+1,8):
            if b[c]==b[j] or abs(b[c]-b[j])==j-c:
                pg.draw.line(ui.screen,ui.RED,(250+c*60,145+b[c]*60),(250+j*60,145+b[j]*60),3)
    for c in range(8):
        x,y=250+c*60,int(145+S.queens[c]*60)
        pg.draw.circle(ui.screen,ui.BG,(x,y),19); pg.draw.polygon(ui.screen,ui.GOLD,[(x-11,y+8),(x-13,y-9),(x-5,y-1),(x,y-12),(x+5,y-1),(x+13,y-9),(x+11,y+8)])
    ui.text("Real problem: place 8 towers so none interfere",730,130,16,ui.GOLD)
    ui.text(f"Step {i+1} of {len(S.frames)}",730,165,30); ui.text(note,730,210)
    ui.text(f"Conflicting pairs: {optimize.conflicts(b)}",730,245,20,ui.GREEN if optimize.conflicts(b)==0 else ui.RED)
    if i:
        for k,c in enumerate([c for c in range(8) if b[c]!=S.frames[i-1][0][c]][:8]):
            ui.text(f"Column {c+1}: row {S.frames[i-1][0][c]+1} -> {b[c]+1}",730,285+k*26,16)
    ui.text("Red line = two towers interfere",730,520,16,ui.DIM)
    ui.text("Square number = conflicts if tower moves there",730,545,16,ui.DIM)

NAMES=["1. Fuzzification","2. Rule evaluation","3. Aggregation","4. Defuzzification"]
HELP=["Exact readings become degrees of membership (0 to 1).","Each rule takes the MIN of its two degrees. Bright cells fired.",
      "Clipped outputs are combined with MAX.","The centroid of the shape is the fan speed."]
def go(n): Z.step=max(0,min(3,n)); Z.t=0
def fuzzy_page(dt):
    S=ui.S; Z.t+=dt; grow=min(1,Z.t*1.3)
    ui.text("Real problem: smart AC fan control",210,14,20,ui.GOLD)
    for i,(label,attr,d,hi) in enumerate((("Temp","temp",2,50),("Humidity","hum",5,100))):
        v=getattr(S,attr); x=210+i*260; ui.text(f"{label}: {v}",x,52)
        for k,(sign,s) in enumerate((("-",-1),("+",1))):
            ui.button(sign,x+140+k*48,45,42,lambda a=attr,n=v+s*d,hi=hi:(setattr(S,a,max(0,min(hi,n))),go(0)))
    controls(92,lambda:(setattr(Z,"play",False),go(Z.step-1)),lambda:(setattr(Z,"play",not Z.play),go(0 if Z.step==3 else Z.step)),lambda:(setattr(Z,"play",False),go(Z.step+1)),Z.play)
    if Z.play and Z.t>2.5:
        if Z.step<3: go(Z.step+1)
        else: Z.play=False
    speed,label,fired,x,agg=fuzzy.infer(S.temp,S.hum)
    ui.text(NAMES[Z.step],210,145,30,ui.GREEN); ui.text(HELP[Z.step],210,188,16,ui.DIM)
    if Z.step==0:
        for row,(sets,val,hi,title) in enumerate(((fuzzy.TEMP,S.temp,50,"Temperature"),(fuzzy.HUM,S.hum,100,"Humidity"))):
            base=390+row*210; ui.text(title,210,base-165)
            for k,(name,f) in enumerate(sets.items()):
                col=(ui.BLUE,ui.GREEN,ui.RED)[k]; u=[hi*n/120 for n in range(121)]
                pg.draw.lines(ui.screen,col,False,[(210+a*600/hi,base-float(f(a))*110) for a in u],3)
                ui.text(f"{name}: {float(f(val))*grow:.2f}",850,base-110+k*34,20,col)
            pg.draw.line(ui.screen,ui.GOLD,(210+val*600/hi*grow,base),(210+val*600/hi*grow,base-130),3)
    elif Z.step==1:
        for k,(t,h,out) in enumerate(fuzzy.RULES):
            if k>Z.t*7: break
            w=min(float(fuzzy.TEMP[t](S.temp)),float(fuzzy.HUM[h](S.hum)))
            r=pg.Rect(210+(k%3)*285,225+(k//3)*130,270,115)
            pg.draw.rect(ui.screen,(40,90,80) if w>0 else ui.PANEL,r,border_radius=14)
            ui.text(f"IF {t} AND {h}",r.x+14,r.y+14); ui.text(f"THEN fan {out}",r.x+14,r.y+46,20,ui.GOLD); ui.text(f"strength {w:.2f}",r.x+14,r.y+80,16)
    else:
        pts=[(220+v*7,560-a*300*(grow if Z.step==2 else 1)) for v,a in zip(x[::10],agg[::10])]
        pg.draw.polygon(ui.screen,(40,120,100),[(220,560)]+pts+[(920,560)]); pg.draw.line(ui.screen,ui.DIM,(220,560),(920,560),2)
        ui.text("0%",215,570,16); ui.text("100% fan speed",850,570,16)
        if Z.step==3:
            cx=220+speed*7*grow; pg.draw.line(ui.screen,ui.RED,(cx,250),(cx,560),4)
            ui.text(f"Fan speed {speed*grow:.1f}%  ({label.upper()})",210,620,30,ui.GOLD)
            Z.angle+=dt*speed*.15; fx,fy=990,190
            pg.draw.circle(ui.screen,ui.PANEL,(fx,fy),90)
            for k in range(4):
                a=Z.angle+k*math.pi/2
                pg.draw.polygon(ui.screen,ui.BLUE,[(fx,fy),(fx+80*math.cos(a),fy+80*math.sin(a)),(fx+60*math.cos(a+.7),fy+60*math.sin(a+.7))])
