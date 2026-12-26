"""Cross-check of the fuzzy system with scikit-fuzzy."""
import os
import numpy as np, pandas as pd, skfuzzy as fz
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import fuzzy
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
x = np.linspace(0, 100, 1001)
T = {"cold": [0,0,15,22], "warm": [18,26,26,34], "hot": [30,37,50,50]}
H = {"dry": [0,0,30,50], "normal": [35,55,55,75], "humid": [60,80,100,100]}
S = {"low": [0,0,20,45], "medium": [30,50,50,70], "high": [55,80,100,100]}

def mu(value, p): return float(fz.trapmf(np.array([value], float), p)[0])

def speed(t, h):
    agg = np.zeros_like(x)
    for a, b, c in fuzzy.RULES:
        w = min(mu(t, T[a]), mu(h, H[b]))
        agg = np.fmax(agg, np.fmin(w, fz.trapmf(x, S[c])))
    return float(fz.defuzz(x, agg, "centroid"))

def run():
    os.makedirs(OUT, exist_ok=True)
    print("\n=== 6. SCIKIT-FUZZY VALIDATION ===")
    rows = []
    for t, h in [(10,40),(26,55),(40,85),(27,90),(40,20),(12,90),(38,55),(24,25)]:
        own, sk = fuzzy.infer(t, h)[0], speed(t, h)
        rows.append({"temp": t, "humidity": h, "own": round(own,2), "skfuzzy": round(sk,2), "difference": round(abs(own-sk),3)})
    df = pd.DataFrame(rows); df.to_csv(f"{OUT}/skfuzzy_results.csv", index=False); print(df.to_string(index=False))
    a, b = fz.trimf(x, [20,40,60]), fz.trimf(x, [40,60,80])
    sets = {"A": a, "B": b, "Union": fz.fuzzy_or(x,a,x,b)[1], "Intersection": fz.fuzzy_and(x,a,x,b)[1],
            "Complement of A": fz.fuzzy_not(a), "Aggregation (mean)": (a+b)/2}
    fig, ax = plt.subplots(3, 2, figsize=(9, 8))
    for p, (name, y) in zip(ax.flat, sets.items()): p.plot(x, y); p.set_title(name); p.set_ylim(-.05, 1.05)
    plt.tight_layout(); plt.savefig(f"{OUT}/fuzzy_operations.png", dpi=130); plt.close()
