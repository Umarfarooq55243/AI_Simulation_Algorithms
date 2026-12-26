"""Tic-Tac-Toe with Minimax and Alpha-Beta pruning. X maximises, O minimises."""
LINES = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def winner(b):
    for i, j, k in LINES:
        if b[i] != " " and b[i] == b[j] == b[k]: return b[i]
    return None

def moves(b): return [i for i, v in enumerate(b) if v == " "]

def search(b, player, prune, stats, alpha=-99, beta=99):
    stats[0] += 1
    w = winner(b)
    if w: return (1 + len(moves(b))) * (1 if w == "X" else -1), None
    if not moves(b): return 0, None
    best, move = (-99 if player == "X" else 99), None
    for m in moves(b):
        b[m] = player
        v, _ = search(b, "O" if player == "X" else "X", prune, stats, alpha, beta)
        b[m] = " "
        if (player == "X" and v > best) or (player == "O" and v < best):
            best, move = v, m
        if prune:
            if player == "X": alpha = max(alpha, best)
            else: beta = min(beta, best)
            if beta <= alpha: break
    return best, move

def best_move(board, player, prune=True):
    stats = [0]
    value, move = search(list(board), player, prune, stats)
    return move, value, stats[0]
