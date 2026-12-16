"""A small finite two-player, zero-sum game tree.

Leaves are integer utilities for MAX; tuples are the available branches.
Players alternate turns. This is a textbook search exercise, not a game engine.
"""


class TreeGame:
    def __init__(self, tree):
        self.initial_state = tree

    def terminal(self, state):
        return isinstance(state, int)

    def actions(self, state):
        return () if self.terminal(state) else range(len(state))

    def result(self, state, action):
        return state[action]

    def utility(self, state):
        if not self.terminal(state):
            raise ValueError("Only terminal states have a utility.")
        return state


def example_game():
    # The first choice gives a guaranteed utility of 4 for MAX.
    return TreeGame(((4, 7, 9), (2, 8, 6), (3, 10, 5)))


class TicTacToe:
    """Abstract 3x3 board for evaluating two-player search."""
    lines = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7),
             (2, 5, 8), (0, 4, 8), (2, 4, 6))

    def __init__(self):
        self.initial_state = (".",) * 9

    def winner(self, state):
        for a, b, c in self.lines:
            if state[a] != "." and state[a] == state[b] == state[c]:
                return state[a]
        return None

    def terminal(self, state):
        return self.winner(state) is not None or "." not in state

    def actions(self, state):
        return () if self.terminal(state) else tuple(i for i, v in enumerate(state) if v == ".")

    def result(self, state, action):
        if action not in self.actions(state):
            raise ValueError("Invalid move.")
        symbol = "X" if state.count("X") == state.count("O") else "O"
        return state[:action] + (symbol,) + state[action + 1:]

    def utility(self, state):
        if not self.terminal(state):
            raise ValueError("Non-terminal board.")
        winner = self.winner(state)
        return 1 if winner == "X" else -1 if winner == "O" else 0


class MisereNim:
    """Two piles; the player who removes the last object loses."""

    def __init__(self, piles=(2, 2)):
        if not piles or any(type(n) is not int or n < 0 for n in piles) or not sum(piles):
            raise ValueError("Provide non-negative piles with at least one object.")
        self.initial_state = (tuple(piles), True)  # MAX to play

    def terminal(self, state):
        return sum(state[0]) == 0

    def actions(self, state):
        return tuple((i, count) for i, n in enumerate(state[0]) for count in range(1, n + 1))

    def result(self, state, action):
        if action not in self.actions(state):
            raise ValueError("Invalid move.")
        piles, max_turn = state
        i, count = action
        return (piles[:i] + (piles[i] - count,) + piles[i + 1:], not max_turn)

    def utility(self, state):
        if not self.terminal(state):
            raise ValueError("Objects remain.")
        # Whoever would play next is the winner.
        return 1 if state[1] else -1
