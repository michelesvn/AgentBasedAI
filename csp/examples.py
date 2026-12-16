from csp.problem import CSP
from local_search.problems import word_example


def map_coloring():
    # Fictional adjacent regions and three colours.
    problem = CSP({v: ("red", "green", "blue") for v in "ABCDEF"})
    for a, b in ("AB", "AC", "BC", "BD", "CD", "CE", "DE", "DF", "EF"):
        problem.add_constraint(a, b, lambda x, y: x != y)
    return problem


def crossword():
    puzzle = word_example()
    problem = CSP(dict(enumerate(puzzle.domains)))
    for i, j, a, b in puzzle.crossings:
        problem.add_constraint(i, j, lambda x, y, a=a, b=b: x[a] == y[b])
    return problem


def queens(n=8):
    if n < 1:
        raise ValueError("Board size must be positive.")
    p = CSP({column: range(n) for column in range(n)})
    for a in range(n):
        for b in range(a + 1, n):
            p.add_constraint(a, b, lambda x, y, d=b-a: x != y and abs(x-y) != d)
    return p


def sudoku():
    """4x4 Sudoku; fixed cells retain singleton domains."""
    from itertools import combinations

    givens = {(1, 0): 4, (2, 0): 1, (2, 2): 4, (2, 3): 2, (3, 3): 3}
    cells = [(r, c) for r in range(4) for c in range(4)]
    p = CSP({cell: (givens[cell],) if cell in givens else range(1, 5) for cell in cells})
    for a, b in combinations(cells, 2):
        same_block = (a[0] // 2, a[1] // 2) == (b[0] // 2, b[1] // 2)
        if a[0] == b[0] or a[1] == b[1] or same_block:
            p.add_constraint(a, b, lambda x, y: x != y)
    return p


def scheduling():
    """Assign available lecturers to fixed lesson intervals (in minutes)."""
    from itertools import combinations

    calendar = {
        "C1": (480, 540, ("A", "C")),
        "C2": (510, 570, ("A",)),
        "C3": (540, 600, ("B", "C")),
        "C4": (540, 600, ("B", "C")),
        "C5": (630, 690, ("A", "B")),
    }
    p = CSP({lesson: info[2] for lesson, info in calendar.items()})
    for a, b in combinations(calendar, 2):
        start_a, end_a, _ = calendar[a]
        start_b, end_b, _ = calendar[b]
        if max(start_a, start_b) < min(end_a, end_b):
            p.add_constraint(a, b, lambda x, y: x != y)
    return p


def hamiltonian():
    """Find a cycle with each vertex visited once, including the closing edge."""
    from itertools import combinations

    graph = {"A": ("B", "E", "C"), "C": ("A", "E", "D"),
             "B": ("A", "E", "F", "D"), "D": ("B", "E", "C", "F"),
             "E": ("A", "B", "C", "D"), "F": ("B", "D")}
    n = len(graph)
    p = CSP({i: ("A",) if i == 0 else tuple(graph) for i in range(n)})
    for a, b in combinations(range(n), 2):
        p.add_constraint(a, b, lambda x, y: x != y)
    for i in range(n):
        p.add_constraint(i, (i + 1) % n, lambda x, y: y in graph[x])
    return p
