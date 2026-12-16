"""AC-3: enforce arc consistency using domain pruning."""

from collections import deque


def ac3(problem, domains=None):
    if domains is None:
        domains = problem.domains
    if domains.keys() != problem.domains.keys():
        raise ValueError("Domain keys do not match the problem.")
    if any(not set(values).issubset(problem.domains[var])
           for var, values in domains.items()):
        raise ValueError("Provided domains must be subsets of the original domains.")
    domains = {var: list(values) for var, values in domains.items()}
    if any(not values for values in domains.values()):
        return None
    queue = deque(problem.constraints)
    while queue:
        a, b = queue.popleft()
        revised = [x for x in domains[a]
                   if any(problem.compatible(a, x, b, y) for y in domains[b])]
        if len(revised) == len(domains[a]):
            continue
        if not revised:
            return None
        domains[a] = revised
        for neighbour in problem.neighbours(a):
            if neighbour != b:
                queue.append((neighbour, a))
    return domains
