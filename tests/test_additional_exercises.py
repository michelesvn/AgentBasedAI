import unittest

from adversarial_search.algorithms import minimax, alpha_beta
from adversarial_search.game import TicTacToe, MisereNim
from csp.backtracking import solve
from csp.examples import queens, sudoku, scheduling, hamiltonian
from local_search.algorithms import hill_climbing, genetic_search, simulated_annealing
from local_search.constraint_problems import ConstraintObjective
from search.advanced import depth_limited, iterative_deepening, ida_star, bidirectional_puzzle
from search.graph_search import graph_search
from search.problems import EightPuzzle, JumpingFrog


class AdvancedSearchTests(unittest.TestCase):
    def test_puzzle(self):
        p = EightPuzzle((1, 2, 3, 5, 0, 6, 4, 7, 8))
        expected = graph_search(p, "bfs").node.cost
        self.assertFalse(depth_limited(p, int(expected) - 1).solved)
        for method in (iterative_deepening, ida_star, bidirectional_puzzle):
            result = method(p)
            self.assertTrue(result.solved)
            self.assertEqual(result.node.cost, expected)
            path = result.node.path()
            for (_, state), (move, next_state) in zip(path, path[1:]):
                self.assertIn((move, next_state, 1), list(p.successors(state)))
            self.assertEqual(path[-1][1], p.goal)

    def test_unsolvable(self):
        p = EightPuzzle((2, 1, 3, 4, 5, 6, 7, 8, 0))
        self.assertFalse(bidirectional_puzzle(p).solved)
        self.assertFalse(iterative_deepening(p, 3).solved)
        self.assertFalse(ida_star(p, 3).solved)

    def test_invalid_search_inputs(self):
        class Problem:
            initial_state = 0

            def __init__(self, cost, h=0):
                self.cost, self.h = cost, h

            def goal_test(self, state):
                return state == 1

            def heuristic(self, state):
                return self.h

            def successors(self, state):
                return [(None, 1, self.cost)] if state == 0 else []

        for cost in (-1, float("nan"), float("inf")):
            for method in (lambda p: graph_search(p, "astar"),
                           lambda p: depth_limited(p, 1), ida_star):
                with self.assertRaises(ValueError):
                    method(Problem(cost))
        for method in (lambda p: graph_search(p, "astar"), ida_star):
            with self.assertRaises(ValueError):
                method(Problem(1, float("nan")))

    def test_frogs(self):
        for n in (1, 2, 3):
            p = JumpingFrog(n)
            bfs, astar = graph_search(p, "bfs"), graph_search(p, "astar")
            self.assertEqual(bfs.node.cost, n*n + 2*n)
            self.assertEqual(astar.node.cost, bfs.node.cost)
            self.assertEqual(astar.node.state, p.goal)
            self.assertEqual(p.heuristic(p.goal), 0)


class AdditionalCSPTests(unittest.TestCase):
    def test_exact_solvers(self):
        for factory in (queens, sudoku, scheduling, hamiltonian):
            p = factory()
            for ac, fc in ((True, True), (False, True), (False, False)):
                result = solve(p, use_ac3=ac, forward_checking=fc)
                self.assertIsNotNone(result, factory.__name__)
                self.assertTrue(p.solved(result))

    def test_local_objectives(self):
        for factory in (sudoku, scheduling, hamiltonian):
            p = factory()
            objective = ConstraintObjective(p)
            candidate = tuple(solve(p)[v] for v in objective.variables)
            self.assertEqual(objective.conflicts(candidate), 0)
            for method in (hill_climbing, simulated_annealing, genetic_search):
                result = method(objective)
                self.assertEqual(result.conflicts, objective.conflicts(result.state))
                self.assertEqual(result.solved, p.solved(objective.assignment(result.state)))


class AdditionalGameTests(unittest.TestCase):
    def test_nim(self):
        game = MisereNim()
        a, b = minimax(game), alpha_beta(game)
        self.assertEqual((a.action, a.value), (b.action, b.value))
        self.assertEqual(a.value, -1)  # equal piles of size two
        self.assertEqual(game.utility(((0, 0), False)), -1)
        self.assertEqual(game.utility(((0, 0), True)), 1)

    def test_tic_tac_toe(self):
        game = TicTacToe()
        state = ("X", "X", ".", "O", "O", ".", ".", ".", ".")
        a, b = minimax(game, state), alpha_beta(game, state)
        self.assertEqual((a.action, a.value), (2, 1))
        self.assertEqual((a.action, a.value), (b.action, b.value))
        self.assertTrue(game.terminal(game.result(state, 2)))
        self.assertEqual(alpha_beta(game).value, 0)
