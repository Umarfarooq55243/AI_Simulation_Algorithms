"""Simple reflex, goal-based and learning agents."""
import random
from collections import deque

def reflex_vacuum(world, pos="A", steps=4):
    """Condition-action rules only; no memory."""
    world, log = dict(world), []
    for _ in range(steps):
        action = "Suck" if world[pos] == "Dirty" else ("Right" if pos == "A" else "Left")
        log.append((pos, world[pos], action))
        if action == "Suck": world[pos] = "Clean"
        else: pos = "B" if action == "Right" else "A"
    return log, world

GRID = ["S..#.", ".#...", ".#.#.", "...#.", "#...G"]
MOVES = [(-1,0),(1,0),(0,-1),(0,1)]

def step(s, a):
    r, c = s[0]+a[0], s[1]+a[1]
    return (r, c) if 0 <= r < 5 and 0 <= c < 5 and GRID[r][c] != "#" else s

def goal_agent(start=(0,0), goal=(4,4)):
    """Plans ahead (BFS) until the goal is reached."""
    q = deque([[start]]); seen = {start}
    while q:
        p = q.popleft()
        if p[-1] == goal: return p
        for a in MOVES:
            t = step(p[-1], a)
            if t not in seen: seen.add(t); q.append(p+[t])

def learning_agent(episodes=500, alpha=0.5, gamma=0.95, eps=0.1, seed=3):
    """Q-learning: improves from rewards."""
    rng, Q, history = random.Random(seed), {}, []
    q = lambda s: Q.setdefault(s, [0.0]*4)
    for _ in range(episodes):
        s, n = (0,0), 0
        while s != (4,4) and n < 200:
            a = rng.randrange(4) if rng.random() < eps else max(range(4), key=q(s).__getitem__)
            t = step(s, MOVES[a])
            r = 10 if t == (4,4) else -1
            q(s)[a] += alpha*(r + gamma*max(q(t)) - q(s)[a])
            s, n = t, n+1
        history.append(n)
    s, path = (0,0), [(0,0)]
    while s != (4,4) and len(path) < 50:
        s = step(s, MOVES[max(range(4), key=q(s).__getitem__)]); path.append(s)
    return path, history
