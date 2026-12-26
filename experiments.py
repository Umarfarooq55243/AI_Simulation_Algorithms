"""Runs every experiment, prints results, saves CSV files and graphs in outputs/."""
import os, random, time, warnings
warnings.filterwarnings("ignore", message=".*tight_layout.*")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, networkx as nx, numpy as np, pandas as pd
import search, optimize, games, fuzzy, agents, skfuzzy_check

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
def save(name):
    plt.tight_layout(); plt.savefig(f"{OUT}/{name}.png", dpi=130); plt.close()

def run_search():
    print("=== 1. SEARCH ON 8-PUZZLE (same inputs for all) ===")
    rows = []
    for depth in (8, 14, 20):
        start = search.scramble(depth, seed=7)
        print(f"Start state ({depth} scramble moves): {start}")
        optimal = search.measure(search.bfs, start)["path_len"]
        for name, fn in search.ALGORITHMS.items():
            r = search.measure(fn, start); r.pop("path")
            rows.append({"moves": depth, "algorithm": name, **r, "optimal": r["path_len"] == optimal})
    df = pd.DataFrame(rows); df.to_csv(f"{OUT}/search_results.csv", index=False)
    print(df.to_string(index=False))
    last = df[df.moves == 20].set_index("algorithm")
    fig, ax = plt.subplots(1, 3, figsize=(12, 4))
    for a, col in zip(ax, ["time_ms", "memory_kb", "expanded"]):
        last[col].plot.bar(ax=a, title=col, logy=True); a.set_xlabel("")
    save("search_performance")

def run_tree():
    start = search.scramble(4, seed=2)
    G, pos, frontier, seen = nx.DiGraph(), {}, [start], {start}
    for d in range(4):
        nxt = []
        for s in frontier:
            for _, t in search.neighbors(s):
                if t not in seen and d < 3: seen.add(t); G.add_edge(s, t); nxt.append(t)
        for i, s in enumerate(frontier): pos[s] = ((i+0.5)/len(frontier), -d)
        frontier = nxt
    path = search.astar(start)[0]
    colors = ["#7bd88f" if s in path else "#dbe7ff" for s in G]
    plt.figure(figsize=(11, 6))
    nx.draw(G, pos, node_color=colors, node_size=1500, node_shape="s", with_labels=True, font_size=7,
            labels={s: "\n".join(" ".join(str(v or "_") for v in s[i:i+3]) for i in (0,3,6)) for s in G})
    plt.title("State-space tree (3 levels); green = A* solution path"); save("search_tree")

def run_queens():
    print("\n=== 2. 8-QUEENS OPTIMIZATION (30 seeded trials) ===")
    methods = {"Hill Climbing": lambda r: optimize.hill_climb(r),
               "HC random restart": lambda r: optimize.hill_climb(r, restarts=50),
               "Genetic Algorithm": lambda r: optimize.genetic(r)}
    rows = []
    for name, fn in methods.items():
        res, t = [fn(random.Random(i)) for i in range(30)], None
        t = time.perf_counter(); [fn(random.Random(i)) for i in range(30)]
        rows.append({"method": name, "success_%": round(100*sum(x[1] == 0 for x in res)/30, 1),
                     "avg_conflicts": round(sum(x[1] for x in res)/30, 2),
                     "avg_time_ms": round((time.perf_counter()-t)*1000/30, 2)})
    df = pd.DataFrame(rows); df.to_csv(f"{OUT}/queens_results.csv", index=False); print(df.to_string(index=False))
    best, c, hist = optimize.genetic(random.Random(5))
    print("GA sample solution:", best, "conflicts:", c, "generations:", len(hist))
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].bar(df.method, df["success_%"]); ax[0].set_title("Success %"); ax[0].tick_params(axis="x", rotation=15)
    ax[1].plot(hist, marker="."); ax[1].set_title("GA best fitness (max 28)"); save("queens")

def run_games():
    print("\n=== 3. MINIMAX vs ALPHA-BETA ===")
    rows = []
    for label, b, p in [("Empty board", " "*9, "X"), ("After X centre", "    X    ", "O"), ("Mid game", "XO  X    ", "O")]:
        for name, prune in (("Minimax", False), ("Alpha-Beta", True)):
            t = time.perf_counter(); m, v, n = games.best_move(b, p, prune)
            rows.append({"state": label, "algorithm": name, "move": m, "value": v, "nodes": n,
                         "time_ms": round((time.perf_counter()-t)*1000, 2)})
    df = pd.DataFrame(rows); df.to_csv(f"{OUT}/game_results.csv", index=False); print(df.to_string(index=False))
    df.pivot(index="state", columns="algorithm", values="nodes").plot.bar(logy=True, rot=0, title="Nodes evaluated"); save("game_nodes")
    b = list("XOXXOO   "); G, pos, lab = nx.DiGraph(), {}, {}; leaf = [0]
    def build(b, p, d):
        me = len(lab); w = games.winner(b); ms = [] if w else games.moves(b); kids = []
        lab[me] = None; G.add_node(me)
        for m in ms:
            b[m] = p; k = build(b, "O" if p == "X" else "X", d+1); b[m] = " "; G.add_edge(me, k); kids.append(k)
        x = np.mean([pos[k][0] for k in kids]) if kids else leaf.__setitem__(0, leaf[0]+1) or leaf[0]
        pos[me] = (x, -d)
        v = games.best_move(b, p, False)[1]; lab[me] = f"{'MAX' if p=='X' else 'MIN'}\n{v}" if kids else str(v)
        return me
    build(b, "X", 0); plt.figure(figsize=(8, 5))
    nx.draw(G, pos, labels=lab, with_labels=True, node_size=900, node_color="#ffe3a3", font_size=8)
    plt.title("Minimax game tree (end-game position)"); save("game_tree")

def run_fuzzy():
    print("\n=== 4. FUZZY DECISION MAKING ===")
    cases = [(10,40,"low"),(26,55,"medium"),(40,85,"high"),(27,90,"high"),(40,20,"medium"),(12,90,"low"),(38,55,"high"),(24,25,"low")]
    rows = []
    for t, h, exp in cases:
        s, lab, fired, *_ = fuzzy.infer(t, h)
        rows.append({"temp": t, "humidity": h, "speed_%": round(s,1), "decision": lab, "expected": exp, "correct": lab == exp})
    df = pd.DataFrame(rows); df.to_csv(f"{OUT}/fuzzy_results.csv", index=False); print(df.to_string(index=False))
    print(f"Decision accuracy: {df.correct.mean()*100:.1f}%")
    s, lab, fired, x, agg = fuzzy.infer(29, 68)
    print("Rules fired for T=29, H=68:", fired, "->", round(s,2), lab)
    a, b = np.array([0.2,0.7,1.0]), np.array([0.5,0.4,0.0])
    print("A =", a, " B =", b, "\nUnion", fuzzy.union(a,b), " Intersection", fuzzy.intersection(a,b), " Complement A", fuzzy.complement(a).round(2))
    crisp_a, crisp_b = {1,2,3}, {3,4}
    print("Crisp sets: union", crisp_a|crisp_b, "intersection", crisp_a&crisp_b, "complement of A", set(range(1,6))-crisp_a)
    fig, ax = plt.subplots(4, 1, figsize=(8, 10))
    for a_, sets, rng, title in zip(ax, (fuzzy.TEMP, fuzzy.HUM, fuzzy.SPEED), (50,100,100), ("Temperature", "Humidity", "Fan speed")):
        u = np.linspace(0, rng, 500)
        for k, f in sets.items(): a_.plot(u, f(u), label=k)
        a_.set_title(title); a_.legend()
    ax[3].fill_between(x, agg); ax[3].axvline(s, color="red"); ax[3].set_title(f"Aggregated output, centroid = {s:.1f}")
    save("fuzzy")

def run_agents():
    print("\n=== 5. INTELLIGENT AGENTS ===")
    log, final = agents.reflex_vacuum({"A": "Dirty", "B": "Dirty"})
    for p, st, a in log: print(f"Reflex agent: at {p}, sees {st:5} -> {a}")
    print("Final world:", final)
    p = agents.goal_agent(); print(f"Goal-based agent: {len(p)-1} steps, path {p}")
    lp, hist = agents.learning_agent()
    print(f"Learning agent: first 10 episodes avg {np.mean(hist[:10]):.1f} steps, last 10 avg {np.mean(hist[-10:]):.1f}, learned path {len(lp)-1} steps")
    plt.figure(figsize=(8, 4)); plt.plot(hist); plt.title("Q-learning: steps per episode"); plt.xlabel("episode"); save("learning")

def run_all():
    for f in (run_search, run_tree, run_queens, run_games, run_fuzzy, run_agents, skfuzzy_check.run): f()
    print("\nGraphs and CSV files saved in outputs/")
