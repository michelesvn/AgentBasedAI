import unittest

from adversarial_search.algorithms import alpha_beta, minimax, play
from adversarial_search.game import TreeGame, example_game
from csp.ac3 import ac3
from csp.backtracking import solve
from csp.examples import crossword, map_coloring
from csp.problem import CSP
from local_search.algorithms import genetic_search, hill_climbing, simulated_annealing
from local_search.problems import NQueens, word_example
from search.graph_search import graph_search
from search.problems import EightPuzzle, WaterPouringProblem


class WeightedExample:
    initial_state = "S"
    edges = {"S": [("A", 4), ("B", 1)], "A": [("G", 4)],
             "B": [("A", 1), ("G", 10)]}

    def successors(self, state):
        return [(n, n, c) for n, c in self.edges.get(state, [])]

    def goal_test(self, state):
        return state == "G"

    def heuristic(self, state):
        # Admissible but inconsistent: A can be reopened through B.
        return {"S": 0, "A": 0, "B": 5, "G": 0}[state]


class SearchTests(unittest.TestCase):
    def test_strategies(self):
        for strategy in ("bfs", "dfs", "random", "ucs", "greedy", "astar"):
            with self.subTest(strategy=strategy):
                p = WeightedExample()
                r = graph_search(p, strategy)
                self.assertTrue(r.solved)
                path = r.node.path()
                self.assertEqual(path[0][1], "S")
                self.assertEqual(path[-1][1], "G")
                if strategy in ("ucs", "astar"):
                    self.assertEqual(r.node.cost, 6)

    def test_eight_puzzle(self):
        p = EightPuzzle((1, 2, 3, 5, 0, 6, 4, 7, 8))
        self.assertTrue(p.is_solvable())
        self.assertEqual(p.heuristic(p.goal), 0)
        bfs, astar = graph_search(p, "bfs"), graph_search(p, "astar")
        self.assertEqual(bfs.node.cost, astar.node.cost)
        self.assertEqual(astar.node.state, p.goal)
        self.assertFalse(EightPuzzle((2, 1, 3, 4, 5, 6, 7, 8, 0)).is_solvable())

    def test_water_operations(self):
        p = WaterPouringProblem((5, 3), 4)
        options = dict((action, state) for action, state, _ in p.successors((2, 3)))
        self.assertEqual(options["dump2"], (2, 0))
        self.assertEqual(options["pour2to1"], (5, 0))
        r = graph_search(p, "bfs")
        self.assertTrue(r.solved)
        self.assertEqual(r.node.cost, 6)
        self.assertFalse(graph_search(WaterPouringProblem((4, 2), 3), "ucs").solved)

    def test_water_metric(self):
        p = WaterPouringProblem((5, 3), 4, metric="water")
        r = graph_search(p, "astar")
        self.assertTrue(r.solved)
        path = r.node.path()
        water = 0
        for (_, state), (move, next_state) in zip(path, path[1:]):
            water += next(c for a, s, c in p.successors(state)
                          if a == move and s == next_state)
        self.assertEqual(r.node.cost, water)
        self.assertEqual(r.node.cost, graph_search(p, "ucs").node.cost)

    def test_initial_goal(self):
        r = graph_search(EightPuzzle(EightPuzzle.goal))
        self.assertEqual(r.node.cost, 0)
        self.assertEqual(r.expanded, 0)


class LocalTests(unittest.TestCase):
    def test_queens(self):
        p = NQueens()
        self.assertEqual(p.conflicts((0, 4, 7, 5, 2, 6, 1, 3)), 0)
        for method in (hill_climbing, simulated_annealing, genetic_search):
            with self.subTest(method=method):
                result = method(p)
                self.assertEqual(result.conflicts, p.conflicts(result.state))
                self.assertTrue(result.solved)
                self.assertEqual(result, method(p))

    def test_words(self):
        p = word_example()
        for method in (hill_climbing, simulated_annealing, genetic_search):
            result = method(p)
            self.assertTrue(result.solved)
            self.assertTrue(all(w in d for w, d in zip(result.state, p.domains)))

    def test_impossible_queens(self):
        result = hill_climbing(NQueens(2), restarts=3)
        self.assertFalse(result.solved)
        self.assertEqual(result.conflicts, 1)


class CSPTests(unittest.TestCase):
    def test_coloring_and_crossword(self):
        for problem in (map_coloring(), crossword()):
            original = dict(problem.domains)
            for pruning in (True, False):
                solution = solve(problem, use_ac3=pruning)
                self.assertIsNotNone(solution)
                self.assertTrue(problem.solved(solution))
            self.assertEqual(problem.domains, original)

    def test_ac3_and_partial_assignment(self):
        p = CSP({"a": (1, 2, 3), "b": (1, 2)})
        p.add_constraint("a", "b", lambda x, y: x < y)
        self.assertEqual(ac3(p), {"a": [1], "b": [2]})
        self.assertEqual(solve(p, {"a": 1}), {"a": 1, "b": 2})
        self.assertIsNone(solve(p, {"a": 3}))

    def test_unsatisfiable(self):
        p = CSP({"a": (1,), "b": (1,)})
        p.add_constraint("a", "b", lambda x, y: x != y)
        self.assertIsNone(ac3(p))
        self.assertIsNone(solve(p))
        self.assertIsNone(solve(p, use_ac3=False))

    def test_multiple_constraints(self):
        p = CSP({"a": (1, 2, 3), "b": (2, 3)})
        p.add_constraint("a", "b", lambda x, y: x < y)
        p.add_constraint("a", "b", lambda x, y: x + y == 4)
        self.assertEqual(solve(p), {"a": 1, "b": 3})


class GameTests(unittest.TestCase):
    def test_pruning(self):
        p = example_game()
        a, b = minimax(p), alpha_beta(p)
        self.assertEqual((a.action, a.value), (0, 4))
        self.assertEqual((a.action, a.value), (b.action, b.value))
        self.assertLess(b.visited, a.visited)
        _, utility = play(p)
        self.assertGreaterEqual(utility, 4)

    def test_deep_and_terminal_trees(self):
        p = TreeGame((((2, 1), (6, 0)), ((4, 3), (2, 5))))
        for maximizing in (True, False):
            a, b = minimax(p, maximizing=maximizing), alpha_beta(p, maximizing=maximizing)
            self.assertEqual((a.action, a.value), (b.action, b.value))
            self.assertLessEqual(b.visited, a.visited)
        self.assertEqual(alpha_beta(p, 7).value, 7)
        self.assertIsNone(alpha_beta(p, 7).action)


if __name__ == "__main__":
    unittest.main()
