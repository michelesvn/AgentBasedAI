"""Depth-limited search, iterative deepening and bidirectional puzzle search."""

from math import inf, isfinite

from search.graph_search import Node, SearchResult


def depth_limited(problem, limit):
    if limit < 0:
        raise ValueError("Depth limit must be non-negative.")
    expanded = 0

    def visit(node, remaining, path):
        nonlocal expanded
        if problem.goal_test(node.state):
            return node
        if remaining == 0:
            return None
        expanded += 1
        for action, state, cost in problem.successors(node.state):
            if cost < 0 or not isfinite(cost):
                raise ValueError("Search requires finite, non-negative costs.")
            if state not in path:
                result = visit(Node(state, node, action, node.cost + cost),
                               remaining - 1, path | {state})
                if result is not None:
                    return result
        return None

    root = Node(problem.initial_state)
    node = visit(root, limit, {root.state})
    return SearchResult(node, expanded)


def iterative_deepening(problem, max_depth=31):
    if max_depth < 0:
        raise ValueError("Depth limit must be non-negative.")
    expanded = 0
    for limit in range(max_depth + 1):
        result = depth_limited(problem, limit)
        expanded += result.expanded
        if result.solved:
            return SearchResult(result.node, expanded)
    return SearchResult(None, expanded)


def ida_star(problem, max_cost=31):
    """Iterative deepening A*: increase the f-cost threshold between passes."""
    if max_cost < 0:
        raise ValueError("Maximum cost must be non-negative.")
    root = Node(problem.initial_state)
    def heuristic(state):
        value = problem.heuristic(state)
        if not isfinite(value):
            raise ValueError("IDA* requires finite heuristic values.")
        return value

    threshold = heuristic(root.state)
    expanded = 0

    def visit(node, bound, path):
        nonlocal expanded
        f = node.cost + heuristic(node.state)
        if f > bound:
            return None, f
        if problem.goal_test(node.state):
            return node, f
        expanded += 1
        next_bound = inf
        for action, state, cost in problem.successors(node.state):
            if state not in path:
                if cost <= 0 or not isfinite(cost):
                    raise ValueError("IDA* requires finite, positive step costs.")
                found, value = visit(Node(state, node, action, node.cost + cost),
                                     bound, path | {state})
                if found is not None:
                    return found, value
                next_bound = min(next_bound, value)
        return None, next_bound

    while threshold <= max_cost:
        found, threshold = visit(root, threshold, {root.state})
        if found is not None:
            return SearchResult(found, expanded)
        if threshold == inf:
            break
    return SearchResult(None, expanded)


def bidirectional_puzzle(problem):
    """Bidirectional BFS on reversible, unit-cost 8-puzzle moves."""
    if not problem.is_solvable():
        return SearchResult(None, 0)
    root, goal = Node(problem.initial_state), Node(problem.goal)
    if root.state == goal.state:
        return SearchResult(root, 0)
    frontiers = [[root], [goal]]
    reached = [{root.state: root}, {goal.state: goal}]
    expanded = 0
    inverse = {"up": "down", "down": "up", "left": "right", "right": "left"}
    side = 0
    while all(frontiers):
        next_layer = []
        meetings = []
        for node in frontiers[side]:
            expanded += 1
            for action, state, cost in problem.successors(node.state):
                if state in reached[side]:
                    continue
                child = Node(state, node, action, node.cost + cost)
                reached[side][state] = child
                next_layer.append(child)
                if state in reached[1 - side]:
                    meetings.append(state)
        if meetings:
            meet = min(meetings, key=lambda s: reached[0][s].cost + reached[1][s].cost)
            tail = reached[0][meet]
            back = reached[1][meet]
            while back.parent is not None:
                tail = Node(back.parent.state, tail, inverse[back.action], tail.cost + 1)
                back = back.parent
            return SearchResult(tail, expanded)
        frontiers[side] = next_layer
        side = 1 - side
    return SearchResult(None, expanded)
