"""8-Queens: Hill Climbing and Genetic Algorithm. board[col] = row."""
import random

def conflicts(b):
    n = len(b)
    return sum(b[i] == b[j] or abs(b[i]-b[j]) == j-i for i in range(n) for j in range(i+1, n))

def hill_climb(rng, n=8, restarts=0):
    steps = 0
    for attempt in range(restarts+1):
        b = [rng.randrange(n) for _ in range(n)]
        while True:
            moves = [(conflicts(b[:c]+[r]+b[c+1:]), c, r) for c in range(n) for r in range(n) if r != b[c]]
            h, c, r = min(moves)
            if h >= conflicts(b): break
            b[c] = r; steps += 1
        if conflicts(b) == 0: break
    return b, conflicts(b), steps

def genetic(rng, n=8, size=100, generations=500, mutation=0.8):
    best_possible = n*(n-1)//2
    fit = lambda b: best_possible - conflicts(b)
    pop = [[rng.randrange(n) for _ in range(n)] for _ in range(size)]
    history = []
    for g in range(generations):
        pop.sort(key=fit, reverse=True)
        history.append(fit(pop[0]))
        if history[-1] == best_possible: break
        nxt = pop[:2]                                   # elitism
        while len(nxt) < size:
            a, b = (max(rng.sample(pop, 5), key=fit) for _ in range(2))  # tournament
            cut = rng.randrange(1, n)
            child = a[:cut] + b[cut:]                   # crossover
            if rng.random() < mutation:
                child[rng.randrange(n)] = rng.randrange(n)
            nxt.append(child)
        pop = nxt
    best = max(pop, key=fit)
    return best, conflicts(best), history
