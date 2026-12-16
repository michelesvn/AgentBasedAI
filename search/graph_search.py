"""State-space search with a frontier and parent links."""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import inf, isfinite
from random import Random


@dataclass
class Node:
    state: object
    parent: object = None
    action: object = None
    cost: float = 0

    def path(self):
        path = []
        node = self
        while node is not None:
            path.append((node.action, node.state))
            node = node.parent
        return path[::-1]


@dataclass
class SearchResult:
    node: Node | None
    expanded: int

    @property
    def solved(self):
        return self.node is not None


def graph_search(problem, strategy="astar", seed=123):
    """Problems supply initial_state, goal_test, successors and heuristic.

    Successors are triples (action, successor_state, step_cost). States must
    be hashable. UCS and A* reopen a state if a cheaper path is discovered.
    """
    if strategy not in ("bfs", "dfs", "random", "ucs", "greedy", "astar"):
        raise ValueError(f"Unknown strategy: {strategy}")
    root = Node(problem.initial_state)
    frontier = deque()
    priority_queue = []
    order = count()
    rng = Random(seed)
    weighted = strategy in ("ucs", "astar")
    priority = strategy in ("ucs", "greedy", "astar")

    def push(node):
        if priority:
            h = problem.heuristic(node.state) if strategy != "ucs" else 0
            if not isfinite(h):
                raise ValueError("Search requires finite heuristic values.")
            rank = h if strategy == "greedy" else node.cost + h
            heappush(priority_queue, (rank, next(order), node))
        else:
            frontier.append(node)

    def pop():
        if priority:
            return heappop(priority_queue)[-1]
        if strategy == "bfs":
            return frontier.popleft()
        if strategy == "random":
            i = rng.randrange(len(frontier))
            frontier.rotate(-i)
            node = frontier.popleft()
            frontier.rotate(i)
            return node
        return frontier.pop()

    discovered = {root.state}
    best_cost = {root.state: 0}
    expanded = 0
    push(root)
    while priority_queue or frontier:
        node = pop()
        if weighted and node.cost > best_cost[node.state]:
            continue  # obsolete entry
        if problem.goal_test(node.state):
            return SearchResult(node, expanded)
        expanded += 1
        for action, state, step_cost in problem.successors(node.state):
            if step_cost < 0 or not isfinite(step_cost):
                raise ValueError("Search requires finite, non-negative costs.")
            new_cost = node.cost + step_cost
            if weighted:
                if new_cost >= best_cost.get(state, inf):
                    continue
                best_cost[state] = new_cost
            else:
                if state in discovered:
                    continue
                discovered.add(state)
            push(Node(state, node, action, new_cost))
    return SearchResult(None, expanded)
