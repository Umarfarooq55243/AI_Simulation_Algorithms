"""Interactive simulator (Tkinter)."""
import os, queue, subprocess, sys, threading, random, tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import search, optimize, games, fuzzy, agents

HERE = os.path.dirname(os.path.abspath(__file__))

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("AI Problem-Solving & Decision-Making Simulator"); self.geometry("760x640")
        self.nb = ttk.Notebook(self); self.nb.pack(fill="both", expand=True)
        for name, build in (("8-Puzzle", self.puzzle), ("8-Queens", self.queens), ("Tic-Tac-Toe", self.ttt),
                            ("Fuzzy Fan", self.fan), ("Agents", self.agent),
                            ("Compare & Tests", self.console), ("Graphs", self.graphs)):
            f = ttk.Frame(self.nb, padding=12); self.nb.add(f, text=name); build(f)

    def puzzle(self, f):
        self.state = search.scramble(14, 7); self.job = None
        self.alg = tk.StringVar(value="A* manhattan")
        ttk.Combobox(f, textvariable=self.alg, values=list(search.ALGORITHMS), state="readonly").pack()
        self.cv = tk.Canvas(f, width=300, height=300); self.cv.pack(pady=10)
        ttk.Button(f, text="Scramble", command=self.shuffle).pack()
        ttk.Button(f, text="Solve", command=self.solve).pack(pady=4)
        self.info = ttk.Label(f); self.info.pack(); self.draw(self.state)

    def draw(self, s):
        self.cv.delete("all")
        for i, v in enumerate(s):
            x, y = (i%3)*100, (i//3)*100
            self.cv.create_rectangle(x+4, y+4, x+96, y+96, fill="#3b6ea5" if v else "#ddd")
            if v: self.cv.create_text(x+50, y+50, text=v, fill="white", font=("Arial", 28, "bold"))

    def stop(self):
        if self.job: self.after_cancel(self.job); self.job = None

    def shuffle(self):
        self.stop(); self.state = search.scramble(14, random.randrange(10**6)); self.draw(self.state); self.info["text"] = ""

    def solve(self):
        self.stop(); r = search.measure(search.ALGORITHMS[self.alg.get()], self.state)
        if not r["path"]: self.info["text"] = "No solution within the depth limit"; return
        self.info["text"] = f"Moves {r['path_len']} | Expanded {r['expanded']} | {r['time_ms']} ms | {r['memory_kb']} KB"
        def play(p):
            self.state = p[0]; self.draw(p[0])
            if len(p) > 1 and len(p) < 200: self.job = self.after(250, play, p[1:])
            else: self.state = p[-1]; self.draw(p[-1])
        play(r["path"])

    def queens(self, f):
        cv = tk.Canvas(f, width=400, height=400); info = ttk.Label(f)
        def show(b, text):
            cv.delete("all")
            for r in range(8):
                for c in range(8):
                    cv.create_rectangle(c*50, r*50, c*50+50, r*50+50, fill="#f0d9b5" if (r+c)%2 == 0 else "#b58863")
                    if b[c] == r: cv.create_text(c*50+25, r*50+25, text="♛", font=("Arial", 28))
            info["text"] = text
        def hc():
            b, h, s = optimize.hill_climb(random.Random(), restarts=50); show(b, f"Hill climbing: conflicts {h}, steps {s}")
        def ga():
            b, h, hist = optimize.genetic(random.Random()); show(b, f"Genetic: conflicts {h}, generations {len(hist)}")
        cv.pack(); info.pack(pady=6)
        ttk.Button(f, text="Hill Climbing", command=hc).pack(); ttk.Button(f, text="Genetic Algorithm", command=ga).pack(pady=4)
        ga()

    def ttt(self, f):
        board = [" "]*9; prune = tk.BooleanVar(value=True); btns = []
        info = ttk.Label(f, text="You are X. AI is O.")
        def over(): return games.winner(board) or not games.moves(board)
        def refresh():
            for b, v in zip(btns, board): b["text"] = v
            if over(): info["text"] = f"Winner: {games.winner(board) or 'Draw'}"
        def click(i):
            if board[i] != " " or over(): return
            board[i] = "X"
            if not over():
                m, v, n = games.best_move(board, "O", prune.get()); board[m] = "O"
                info["text"] = f"AI chose {m} (value {v}), nodes evaluated: {n}"
            refresh()
        def reset():
            board[:] = [" "]*9; info["text"] = "You are X. AI is O."; refresh()
        g = ttk.Frame(f); g.pack()
        for i in range(9):
            b = tk.Button(g, width=4, height=2, font=("Arial", 26), command=lambda i=i: click(i))
            b.grid(row=i//3, column=i%3); btns.append(b)
        ttk.Checkbutton(f, text="Use Alpha-Beta pruning", variable=prune).pack(pady=6)
        info.pack(); ttk.Button(f, text="New game", command=reset).pack(pady=6)
        ttk.Button(f, text="Open Pygame version", command=lambda: subprocess.Popen([sys.executable, "pygame_game.py"], cwd=HERE)).pack()

    def fan(self, f):
        t, h = tk.DoubleVar(value=29), tk.DoubleVar(value=68)
        out = tk.Text(f, width=70, height=14, font=("Courier", 11))
        def update(*_):
            s, lab, fired, *_2 = fuzzy.infer(t.get(), h.get())
            out.delete("1.0", "end")
            out.insert("end", f"Temperature {t.get():.0f} C, Humidity {h.get():.0f}%\nFan speed {s:.1f}% -> {lab.upper()}\n\nRules fired:\n")
            for a, b, c, w in fired: out.insert("end", f" IF {a} AND {b} THEN {c}  (strength {w})\n")
        for text, var, hi in (("Temperature", t, 50), ("Humidity", h, 100)):
            tk.Scale(f, from_=0, to=hi, orient="horizontal", length=500, label=text, variable=var, command=update).pack()
        out.pack(pady=10); update()

    def agent(self, f):
        cv = tk.Canvas(f, width=300, height=300); info = ttk.Label(f)
        def show(path, name):
            cv.delete("all")
            for r in range(5):
                for c in range(5):
                    fill = "#333" if agents.GRID[r][c] == "#" else "#7bd88f" if (r,c) in path else "white"
                    cv.create_rectangle(c*60, r*60, c*60+60, r*60+60, fill=fill)
                    if agents.GRID[r][c] in "SG": cv.create_text(c*60+30, r*60+30, text=agents.GRID[r][c], font=("Arial", 20))
            info["text"] = f"{name}: {len(path)-1} steps"
        cv.pack(); info.pack(pady=6)
        ttk.Button(f, text="Goal-based agent", command=lambda: show(agents.goal_agent(), "Goal-based")).pack()
        ttk.Button(f, text="Learning agent (Q-learning)", command=lambda: show(agents.learning_agent()[0], "Learning")).pack(pady=4)
        def reflex():
            log, _ = agents.reflex_vacuum({"A": "Dirty", "B": "Dirty"})
            info["text"] = "Reflex vacuum: " + ", ".join(f"{p}:{a}" for p, _, a in log)
        ttk.Button(f, text="Simple reflex agent", command=reflex).pack()
        show(agents.goal_agent(), "Goal-based")

    def console(self, f):
        bar = ttk.Frame(f); bar.pack()
        out = tk.Text(f, font=("Courier", 9), wrap="none"); q = queue.Queue(); buttons = []
        def work(cmd):
            p = subprocess.Popen([sys.executable, "-u", "main.py", cmd], cwd=HERE, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            for line in p.stdout: q.put(line)
            p.wait(); q.put(None)
        def poll():
            while not q.empty():
                line = q.get()
                if line is None:
                    for b in buttons: b["state"] = "normal"
                    out.insert("end", "\n--- DONE ---\n"); out.see("end"); return
                out.insert("end", line); out.see("end")
            self.after(200, poll)
        def start(cmd):
            out.delete("1.0", "end"); out.insert("end", "Running, please wait...\n")
            for b in buttons: b["state"] = "disabled"
            threading.Thread(target=work, args=(cmd,), daemon=True).start(); poll()
        for text, cmd in (("Run all experiments", "run"), ("Run test cases", "test")):
            b = ttk.Button(bar, text=text, command=lambda c=cmd: start(c)); b.pack(side="left", padx=5); buttons.append(b)
        out.pack(fill="both", expand=True, pady=8)

    def graphs(self, f):
        names = {"Search performance": "search_performance", "Search tree": "search_tree", "8-Queens": "queens",
                 "Game nodes": "game_nodes", "Game tree": "game_tree", "Fuzzy membership": "fuzzy", "Q-learning": "learning",
                 "Fuzzy set operations": "fuzzy_operations"}
        choice = tk.StringVar(value="Search performance")
        box = ttk.Combobox(f, textvariable=choice, values=list(names), state="readonly"); box.pack()
        label = ttk.Label(f); label.pack(pady=8)
        def show(*_):
            path = os.path.join(HERE, "outputs", names[choice.get()] + ".png")
            if not os.path.exists(path):
                label.configure(image="", text="First press 'Run all experiments' in Compare & Tests"); return
            im = Image.open(path); im.thumbnail((720, 500))
            label.image = ImageTk.PhotoImage(im); label.configure(image=label.image, text="")
        box.bind("<<ComboboxSelected>>", show)
        ttk.Button(f, text="Refresh", command=show).pack(); show()
