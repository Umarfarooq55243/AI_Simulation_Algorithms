"""Fuzzy sets and Mamdani inference: fan speed from temperature and humidity."""
import numpy as np

def trap(x, a, b, c, d):
    x = np.asarray(x, float)
    up = np.where(x >= b, 1.0, (x-a)/(b-a) if b > a else 0.0)
    down = np.where(x <= c, 1.0, (d-x)/(d-c) if d > c else 0.0)
    return np.clip(np.minimum(up, down), 0, 1)

def tri(x, a, b, c): return trap(x, a, b, b, c)

union = np.maximum
intersection = np.minimum
def complement(a): return 1 - np.asarray(a)

TEMP = {"cold": lambda x: trap(x,0,0,15,22), "warm": lambda x: tri(x,18,26,34), "hot": lambda x: trap(x,30,37,50,50)}
HUM  = {"dry": lambda x: trap(x,0,0,30,50), "normal": lambda x: tri(x,35,55,75), "humid": lambda x: trap(x,60,80,100,100)}
SPEED = {"low": lambda x: trap(x,0,0,20,45), "medium": lambda x: tri(x,30,50,70), "high": lambda x: trap(x,55,80,100,100)}
RULES = [("cold","dry","low"),("cold","normal","low"),("cold","humid","low"),
         ("warm","dry","low"),("warm","normal","medium"),("warm","humid","high"),
         ("hot","dry","medium"),("hot","normal","high"),("hot","humid","high")]

def infer(temp, hum):
    x = np.linspace(0, 100, 1001)
    agg = np.zeros_like(x); fired = []
    for t, h, out in RULES:
        w = float(intersection(TEMP[t](temp), HUM[h](hum)))     # rule strength (AND = min)
        if w > 0:
            fired.append((t, h, out, round(w,2)))
            agg = union(agg, intersection(w, SPEED[out](x)))    # clip, then aggregate (max)
    speed = float((x*agg).sum()/agg.sum()) if agg.sum() else 0.0  # centroid
    label = max(SPEED, key=lambda k: float(SPEED[k](speed)))
    return speed, label, fired, x, agg
