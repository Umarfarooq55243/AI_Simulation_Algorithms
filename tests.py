import random, unittest
import search, optimize, games, fuzzy, agents, skfuzzy_check

class Tests(unittest.TestCase):
    def test_optimal_searches_agree(self):
        s = search.scramble(14, 7)
        self.assertEqual(len({len(f(s)[0]) for f in (search.bfs, search.ucs, search.astar, search.iddfs)}), 1)
    def test_path_is_legal(self):
        for f in search.ALGORITHMS.values():
            p = f(search.scramble(8, 3))[0]
            self.assertEqual(p[-1], search.GOAL)
            for a, b in zip(p, p[1:]): self.assertIn(b, [n for _, n in search.neighbors(a)])
    def test_unsolvable_detected(self):
        self.assertFalse(search.solvable((2,1,3,4,5,6,7,8,0)))
    def test_queens(self):
        self.assertEqual(optimize.conflicts([0,4,7,5,2,6,1,3]), 0)
        self.assertEqual(optimize.hill_climb(random.Random(1), restarts=100)[1], 0)
    def test_pruning_same_value_fewer_nodes(self):
        a, b = games.best_move(" "*9, "X", False), games.best_move(" "*9, "X", True)
        self.assertEqual(a[1], b[1]); self.assertLess(b[2], a[2])
    def test_ai_takes_win(self):
        self.assertEqual(games.best_move("XX OO    ", "X")[0], 2)
    def test_fuzzy(self):
        self.assertEqual(fuzzy.infer(40, 85)[1], "high"); self.assertEqual(fuzzy.infer(10, 40)[1], "low")
    def test_agents(self):
        self.assertEqual(agents.goal_agent()[-1], (4,4)); self.assertEqual(agents.learning_agent()[0][-1], (4,4))
    def test_matches_skfuzzy(self):
        for t, h in ((29, 68), (10, 40), (40, 85)):
            self.assertAlmostEqual(fuzzy.infer(t, h)[0], skfuzzy_check.speed(t, h), delta=0.5)
