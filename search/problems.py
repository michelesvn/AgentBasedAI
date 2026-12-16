"""Small problems for uninformed and informed search."""

from math import dist


class RoadProblem:
    def __init__(self, roads, coordinates, start, goal):
        self.roads = roads
        self.coordinates = coordinates
        self.initial_state = start
        self.goal = goal

    def goal_test(self, state):
        return state == self.goal

    def successors(self, state):
        for neighbour in self.roads.get(state, ()):
            yield f"to {neighbour}", neighbour, dist(self.coordinates[state], self.coordinates[neighbour])

    def heuristic(self, state):
        # Straight-line distance is a lower bound for these edge costs.
        return dist(self.coordinates[state], self.coordinates[self.goal])


class WaterPouringProblem:
    def __init__(self, capacities, target, initial=(0, 0), metric="actions"):
        if (len(capacities) != 2 or any(type(c) is not int or c <= 0 for c in capacities)
                or type(target) is not int or target < 0 or target > max(capacities)):
            raise ValueError("Invalid jug capacities or target.")
        if len(initial) != 2 or any(type(v) is not int or not 0 <= v <= c
                                    for v, c in zip(initial, capacities)):
            raise ValueError("Invalid initial state.")
        if metric not in ("actions", "water"):
            raise ValueError("The metric must be actions or water.")
        self.capacities = tuple(capacities)
        self.initial_state = tuple(initial)
        self.target = target
        self.metric = metric

    def goal_test(self, state):
        return self.target in state

    def actions(self, state):
        possible = []
        a, b = state
        c1, c2 = self.capacities
        if a < c1:
            possible.append("fill1")
        if b < c2:
            possible.append("fill2")
        if a > 0:
            possible.append("dump1")
        if b > 0:
            possible.append("dump2")
        if a > 0 and b < c2:
            possible.append("pour1to2")
        if b > 0 and a < c1:
            possible.append("pour2to1")
        return possible

    def result(self, state, action):
        if action not in self.actions(state):
            raise ValueError(f"Invalid operation {action} for state {state}.")
        a, b = state
        c1, c2 = self.capacities
        if action == "fill1":
            return c1, b
        if action == "fill2":
            return a, c2
        if action == "dump1":
            return 0, b
        if action == "dump2":
            return a, 0
        if action == "pour1to2":
            amount = min(a, c2 - b)
            return a - amount, b + amount
        amount = min(b, c1 - a)
        return a + amount, b - amount

    def cost(self, state, action):
        if self.metric == "actions":
            return 1
        if action == "fill1":
            return self.capacities[0] - state[0]
        if action == "fill2":
            return self.capacities[1] - state[1]
        return 0

    def successors(self, state):
        for action in self.actions(state):
            yield action, self.result(state, action), self.cost(state, action)

    def heuristic(self, state):
        # At least one action is necessary in any non-goal state.
        # With water consumption as cost, an action may cost zero.
        return int(not self.goal_test(state)) if self.metric == "actions" else 0


class EightPuzzle:
    goal = (1, 2, 3, 4, 5, 6, 7, 8, 0)

    def __init__(self, initial):
        if len(initial) != 9 or set(initial) != set(range(9)):
            raise ValueError("The board must contain each number from 0 to 8 once.")
        self.initial_state = tuple(initial)

    def goal_test(self, state):
        return state == self.goal

    def successors(self, state):
        zero = state.index(0)
        row, col = divmod(zero, 3)
        for action, dr, dc in (("up", -1, 0), ("down", 1, 0),
                               ("left", 0, -1), ("right", 0, 1)):
            r, c = row + dr, col + dc
            if 0 <= r < 3 and 0 <= c < 3:
                other = 3 * r + c
                board = list(state)
                board[zero], board[other] = board[other], board[zero]
                yield action, tuple(board), 1

    def heuristic(self, state):
        # Manhattan distance, excluding the blank tile.
        distance = 0
        for pos, tile in enumerate(state):
            if tile:
                r, c = divmod(pos, 3)
                gr, gc = divmod(tile - 1, 3)
                distance += abs(r - gr) + abs(c - gc)
        return distance

    def is_solvable(self):
        tiles = [t for t in self.initial_state if t]
        inversions = sum(a > b for i, a in enumerate(tiles) for b in tiles[i + 1:])
        return inversions % 2 == 0


class JumpingFrog:
    """Left and right frogs swap sides by sliding or jumping over opponents."""

    def __init__(self, n=2):
        if n < 1:
            raise ValueError("At least one frog per side is required.")
        self.n = n
        self.initial_state = ("L",) * n + (".",) + ("R",) * n
        self.goal = self.initial_state[::-1]

    def goal_test(self, state):
        return state == self.goal

    def successors(self, state):
        blank = state.index(".")
        for i, frog in enumerate(state):
            delta = blank - i if frog == "L" else i - blank
            if frog == "." or delta not in (1, 2):
                continue
            if delta == 2 and state[(i + blank) // 2] == frog:
                continue
            new = list(state)
            new[i], new[blank] = new[blank], new[i]
            yield (i, blank), tuple(new), 1

    def heuristic(self, state):
        # Each operation moves just one frog; every frog on the wrong side
        # must move at least once.
        return sum(frog == "L" and i <= self.n or frog == "R" and i >= self.n
                   for i, frog in enumerate(state))
