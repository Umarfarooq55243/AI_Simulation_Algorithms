"""Interactive Tic-Tac-Toe in Pygame. You = X, AI = O. R = restart, A = toggle pruning."""
import pygame, games

def main(screenshot=None):
    pygame.init(); screen = pygame.display.set_mode((450, 540)); pygame.display.set_caption("Tic-Tac-Toe AI (Pygame)")
    big, small = pygame.font.Font(None, 140), pygame.font.Font(None, 28)
    board, prune, info = [" "]*9, True, "Click a square to play X"
    def over(): return games.winner(board) or not games.moves(board)
    def play(i):
        nonlocal info
        if board[i] != " " or over(): return
        board[i] = "X"
        if not over():
            m, v, n = games.best_move(board, "O", prune); board[m] = "O"
            info = f"AI: move {m}, value {v}, nodes {n}"
        if over(): info = f"Result: {games.winner(board) or 'Draw'}  (press R)"
    def draw():
        screen.fill((245,245,250))
        for k in (150, 300):
            pygame.draw.line(screen, (40,40,60), (k,0), (k,450), 5); pygame.draw.line(screen, (40,40,60), (0,k), (450,k), 5)
        for i, v in enumerate(board):
            t = big.render(v, True, (40,90,170) if v == "X" else (200,70,60))
            screen.blit(t, t.get_rect(center=(i%3*150+75, i//3*150+75)))
        screen.blit(small.render(info, True, (0,0,0)), (10, 465))
        screen.blit(small.render(f"Alpha-Beta: {'ON' if prune else 'OFF'} (A)   Restart (R)", True, (0,0,0)), (10, 500))
        pygame.display.flip()
    if screenshot:
        play(4); draw(); pygame.image.save(screen, screenshot); pygame.quit(); return
    clock = pygame.time.Clock()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); return
            if e.type == pygame.MOUSEBUTTONDOWN and e.pos[1] < 450: play(e.pos[1]//150*3 + e.pos[0]//150)
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r: board[:] = [" "]*9; info = "New game"
            if e.type == pygame.KEYDOWN and e.key == pygame.K_a: prune = not prune
        draw(); clock.tick(30)

if __name__ == "__main__":
    main()
