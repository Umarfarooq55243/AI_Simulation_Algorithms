"""8-puzzle: uninformed and informed search (0 = blank)."""
import heapq, time, tracemalloc, random
from collections import deque
from itertools import count

GOAL = (1,2,3,4,5,6,7,8,0)

def neighbors(s):
    i = s.index(0); r, c = divmod(i, 3)
    for name, dr, dc in (("Up",-1,0),("Down",1,0),("Left",0,-1),("Right",0,1)):
        nr, nc = r+dr, c+dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            t = list(s); j = nr*3+nc
            t[i], t[j] = t[j], t[i]
            yield name, tuple(t)

def misplaced(s):
    return sum(v != 0 and v != GOAL[i] for i, v in enumerate(s))

def manhattan(s):
    return sum(abs(i//3-(v-1)//3) + abs(i%3-(v-1)%3) for i, v in enumerate(s) if v)

def solvable(s):
    a = [v for v in s if v]
    return sum(x > y for i, x in enumerate(a) for y in a[i+1:]) % 2 == 0

def scramble(moves, seed=1):
    rng, s, prev = random.Random(seed), GOAL, None
    for _ in range(moves):
        nxt = rng.choice([n for _, n in neighbors(s) if n != prev])
        prev, s = s, nxt
    return s

def path_to(parent, s):
    p = [s]
    while parent[s] is not None:
        s = parent[s]; p.append(s)
    return p[::-1]

def bfs(start):
    q, parent, n = deque([start]), {start: None}, 0
    while q:
        s = q.popleft()
        if s == GOAL: return path_to(parent, s), n
        n += 1
        for _, t in neighbors(s):
            if t not in parent:
                parent[t] = s; q.append(t)
    return None, n

def best_first(start, priority):
    """Shared engine: UCS (f=g), Greedy (f=h), A* (f=g+h)."""
    tie = count()
    pq = [(priority(0, start), next(tie), 0, start)]
    parent, cost, done, n = {start: None}, {start: 0}, set(), 0
    while pq:
        _, _, g, s = heapq.heappop(pq)
        if s == GOAL: return path_to(parent, s), n
        if s in done: continue
        done.add(s); n += 1
        for _, t in neighbors(s):
            if t not in done and g+1 < cost.get(t, 10**9):
                cost[t], parent[t] = g+1, s
                heapq.heappush(pq, (priority(g+1, t), next(tie), g+1, t))
    return None, n

def ucs(s):    return best_first(s, lambda g, x: g)
def greedy(s): return best_first(s, lambda g, x: manhattan(x))
def astar(s, h=manhattan): return best_first(s, lambda g, x: g + h(x))
def astar_misplaced(s):    return astar(s, misplaced)

def dls(start, limit=30):
    """Depth-limited DFS; remembers best depth per state."""
    stack, best, n = [(start, (start,))], {start: 0}, 0
    while stack:
        s, path = stack.pop()
        if s == GOAL: return list(path), n
        d = len(path) - 1
        if d >= limit: continue
        n += 1
        for _, t in neighbors(s):
            if d+1 < best.get(t, 10**9):
                best[t] = d+1; stack.append((t, path+(t,)))
    return None, n

def dfs(start):
    """Plain DFS with a visited set (not optimal)."""
    stack, parent, seen, n = [start], {start: None}, set(), 0
    while stack:
        s = stack.pop()
        if s == GOAL: return path_to(parent, s), n
        if s in seen: continue
        seen.add(s); n += 1
        for _, t in neighbors(s):
            if t not in seen:
                parent[t] = s; stack.append(t)
    return None, n

def iddfs(start, max_depth=31):
    total = 0
    for limit in range(max_depth+1):
        path, n = dls(start, limit); total += n
        if path: return path, total
    return None, total

ALGORITHMS = {"BFS": bfs, "UCS": ucs, "DFS": dfs, "DLS (limit 20)": lambda s: dls(s, 20),
              "IDDFS": iddfs, "Greedy": greedy, "A* misplaced": astar_misplaced, "A* manhattan": astar}

def measure(fn, start):
    """Time and memory are measured in separate runs (tracemalloc slows code)."""
    t = time.perf_counter(); path, n = fn(start); ms = (time.perf_counter()-t)*1000
    tracemalloc.start(); fn(start); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    return {"time_ms": round(ms,2), "memory_kb": round(peak/1024,1), "expanded": n,
            "path_len": len(path)-1 if path else None, "path": path}
