"""Binary constraint satisfaction problems."""

from collections import defaultdict


class CSP:
    def __init__(self, domains):
        self.domains = {var: tuple(values) for var, values in domains.items()}
        self.constraints = defaultdict(list)

    def add_constraint(self, a, b, predicate):
        if a not in self.domains or b not in self.domains or a == b:
            raise ValueError("Constraints must connect two different variables.")
        # Store both directions, including asymmetric predicates.
        self.constraints[a, b].append(predicate)
        self.constraints[b, a].append(lambda y, x: predicate(x, y))

    def neighbours(self, var):
        return tuple(b for a, b in self.constraints if a == var)

    def compatible(self, a, x, b, y):
        return all(check(x, y) for check in self.constraints.get((a, b), ()))

    def consistent(self, assignment):
        return (all(var in self.domains and value in self.domains[var]
                    for var, value in assignment.items())
                and all(self.compatible(a, assignment[a], b, assignment[b])
                        for a, b in self.constraints
                        if a in assignment and b in assignment))

    def solved(self, assignment):
        return len(assignment) == len(self.domains) and self.consistent(assignment)
