"""Reuse constraint formulations as local-search objectives."""


class ConstraintObjective:
    def __init__(self, problem):
        self.problem = problem
        self.variables = tuple(problem.domains)
        self.domains = tuple(problem.domains[v] for v in self.variables)
        indices = {v: i for i, v in enumerate(self.variables)}
        self.pairs = tuple((a, b, indices[a], indices[b]) for a, b in problem.constraints
                           if indices[a] < indices[b])

    def assignment(self, state):
        return dict(zip(self.variables, state))

    def conflicts(self, state):
        return sum(not self.problem.compatible(a, state[i], b, state[j])
                   for a, b, i, j in self.pairs)
