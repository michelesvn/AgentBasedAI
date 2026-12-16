"""Hill climbing, simulated annealing and genetic search."""

from dataclasses import dataclass
from math import exp
from random import Random


@dataclass
class LocalResult:
    state: tuple
    conflicts: int
    iterations: int

    @property
    def solved(self):
        return self.conflicts == 0


def random_state(problem, rng):
    return tuple(rng.choice(domain) for domain in problem.domains)


def neighbours(problem, state):
    for i, domain in enumerate(problem.domains):
        for value in domain:
            if value != state[i]:
                yield state[:i] + (value,) + state[i + 1:]


def hill_climbing(problem, restarts=30, seed=123):
    if restarts < 1:
        raise ValueError("At least one restart is required.")
    rng = Random(seed)
    best = None
    iterations = 0
    for _ in range(restarts):
        state = random_state(problem, rng)
        while True:
            score = problem.conflicts(state)
            if best is None or score < problem.conflicts(best):
                best = state
            if score == 0:
                return LocalResult(state, 0, iterations)
            candidates = list(neighbours(problem, state))
            if not candidates:
                break
            next_state = min(candidates, key=problem.conflicts)
            iterations += 1
            if problem.conflicts(next_state) >= score:
                break  # local minimum
            state = next_state
    return LocalResult(best, problem.conflicts(best), iterations)


def simulated_annealing(problem, steps=10000, temperature=3.0, cooling=0.999,
                        seed=123):
    if steps < 0 or temperature <= 0 or not 0 < cooling <= 1:
        raise ValueError("Invalid annealing parameters.")
    rng = Random(seed)
    state = best = random_state(problem, rng)
    for step in range(steps):
        if problem.conflicts(best) == 0:
            return LocalResult(best, 0, step)
        candidates = list(neighbours(problem, state))
        if not candidates or temperature < 1e-12:
            return LocalResult(best, problem.conflicts(best), step)
        candidate = rng.choice(candidates)
        delta = problem.conflicts(candidate) - problem.conflicts(state)
        if delta <= 0 or rng.random() < exp(-delta / temperature):
            state = candidate
        if problem.conflicts(state) < problem.conflicts(best):
            best = state
        temperature *= cooling
    return LocalResult(best, problem.conflicts(best), steps)


def genetic_search(problem, population_size=100, generations=300,
                   mutation_rate=0.15, seed=123):
    if population_size < 2 or generations < 0 or not 0 <= mutation_rate <= 1:
        raise ValueError("Invalid genetic search parameters.")
    rng = Random(seed)
    population = [random_state(problem, rng) for _ in range(population_size)]

    def select():
        # Tournament selection works even when all candidates have conflicts.
        return min(rng.sample(population, min(3, len(population))), key=problem.conflicts)

    for generation in range(generations + 1):
        best = min(population, key=problem.conflicts)
        score = problem.conflicts(best)
        if score == 0 or generation == generations:
            return LocalResult(best, score, generation)

        new_population = [best]  # keep the best candidate (elitism)
        while len(new_population) < population_size:
            a, b = select(), select()
            split = rng.randrange(1, len(a)) if len(a) > 1 else 1
            child = list(a[:split] + b[split:])
            if rng.random() < mutation_rate:
                i = rng.randrange(len(child))
                child[i] = rng.choice(problem.domains[i])
            new_population.append(tuple(child))
        population = new_population
