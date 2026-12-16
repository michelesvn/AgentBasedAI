"""Local optimization problems represented by complete assignments."""

from itertools import combinations


class NQueens:
    def __init__(self, n=8):
        if n < 1:
            raise ValueError("Board size must be positive.")
        self.n = n
        self.domains = tuple(tuple(range(n)) for _ in range(n))

    def conflicts(self, state):
        # One queen per column; count pairs attacking each other.
        return sum(state[i] == state[j] or abs(state[i] - state[j]) == j - i
                   for i, j in combinations(range(self.n), 2))

    def display(self, state):
        return "\n".join(" ".join("Q" if state[c] == r else "." for c in range(self.n))
                         for r in range(self.n))


class WordPuzzle:
    def __init__(self, vocabulary, lengths, crossings):
        self.domains = tuple(tuple(sorted({w.lower() for w in vocabulary if len(w) == n}))
                             for n in lengths)
        if any(not domain for domain in self.domains):
            raise ValueError("Every word slot needs at least one candidate.")
        self.crossings = tuple(crossings)
        for i, j, a, b in self.crossings:
            if not (0 <= i < len(lengths) and 0 <= j < len(lengths)
                    and 0 <= a < lengths[i] and 0 <= b < lengths[j] and i != j):
                raise ValueError("Invalid intersection.")

    def conflicts(self, state):
        return sum(state[i][a] != state[j][b] for i, j, a, b in self.crossings)


def word_example():
    # A small hand-written vocabulary; no external dictionary is needed.
    words = ("planet", "castle", "bright", "flower", "garden",
             "weather", "history", "science", "orchard", "morning",
             "hat", "sun", "dog", "map", "sea")
    return WordPuzzle(words, (6, 7, 3), ((0, 1, 4, 1), (1, 2, 4, 0)))
