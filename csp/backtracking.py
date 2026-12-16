"""Backtracking with MRV, LCV and optional arc consistency."""

from csp.ac3 import ac3


def solve(problem, initial=None, use_ac3=True, forward_checking=True):
    assignment = dict(initial or {})
    if not problem.consistent(assignment):
        return None
    domains = {var: list(values) for var, values in problem.domains.items()}
    for var, value in assignment.items():
        domains[var] = [value]
    if use_ac3:
        domains = ac3(problem, domains)
        if domains is None:
            return None

    def prune_assigned(var, value, current):
        for other in problem.neighbours(var):
            current[other] = [v for v in current[other]
                              if problem.compatible(var, value, other, v)]
            if not current[other]:
                return False
        return True

    if not use_ac3 and forward_checking:
        for var, value in assignment.items():
            if not prune_assigned(var, value, domains):
                return None

    def legal_values(var, state, current):
        return [v for v in current[var]
                if all(problem.compatible(var, v, other, value)
                       for other, value in state.items())]

    def search(state, current):
        if problem.solved(state):
            return state
        unassigned = [v for v in current if v not in state]
        if not unassigned:
            return None
        # Minimum remaining values, with degree as a tie-breaker.
        var = min(unassigned, key=lambda v: (
            len(legal_values(v, state, current)),
            -sum(n not in state for n in problem.neighbours(v))))
        values = legal_values(var, state, current)

        # Least constraining value: eliminate as few neighbour values as possible.
        def impact(value):
            return sum(not problem.compatible(var, value, other, candidate)
                       for other in problem.neighbours(var) if other not in state
                       for candidate in current[other])

        for value in sorted(values, key=impact):
            new_state = dict(state)
            new_state[var] = value
            new_domains = {v: list(d) for v, d in current.items()}
            new_domains[var] = [value]
            if use_ac3:
                new_domains = ac3(problem, new_domains)
                if new_domains is None:
                    continue
            elif forward_checking and not prune_assigned(var, value, new_domains):
                continue
            result = search(new_state, new_domains)
            if result is not None:
                return result
        return None

    return search(assignment, domains)
