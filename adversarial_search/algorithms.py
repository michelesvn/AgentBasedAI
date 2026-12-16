from dataclasses import dataclass
from math import inf
from random import Random


@dataclass
class Decision:
    action: object
    value: int
    visited: int


def minimax(game, state=None, maximizing=True, pruning=False):
    """Minimax, optionally using alpha-beta bounds."""
    if state is None:
        state = game.initial_state
    visited = 0

    def evaluate(node, max_turn, alpha, beta):
        nonlocal visited
        visited += 1
        if game.terminal(node):
            return game.utility(node), None

        best = -inf if max_turn else inf
        action = None
        for move in game.actions(node):
            value, _ = evaluate(game.result(node, move), not max_turn, alpha, beta)
            if action is None or (value > best if max_turn else value < best):
                best, action = value, move
            if pruning:
                if max_turn:
                    alpha = max(alpha, best)
                else:
                    beta = min(beta, best)
                if alpha >= beta:
                    break
        if action is None:
            raise ValueError("Non-terminal states must have at least one action.")
        return best, action

    value, move = evaluate(state, maximizing, -inf, inf)
    return Decision(move, value, visited)


def alpha_beta(game, state=None, maximizing=True):
    return minimax(game, state, maximizing, pruning=True)


def play(game, seed=123):
    """MAX plays minimax; MIN chooses random legal moves."""
    rng = Random(seed)
    state = game.initial_state
    maximizing = True
    moves = []
    while not game.terminal(state):
        if maximizing:
            move = alpha_beta(game, state, maximizing=True).action
        else:
            move = rng.choice(list(game.actions(state)))
        moves.append(move)
        state = game.result(state, move)
        maximizing = not maximizing
    return moves, game.utility(state)
