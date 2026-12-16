import argparse

from local_search.algorithms import genetic_search, hill_climbing, simulated_annealing
from local_search.problems import NQueens, word_example
from local_search.constraint_problems import ConstraintObjective
from csp.examples import sudoku, scheduling, hamiltonian


def main():
    parser = argparse.ArgumentParser(description="Local search exercises")
    parser.add_argument("--problem", choices=("queens", "words", "sudoku", "scheduling", "hamiltonian"), default="queens")
    parser.add_argument("--algorithm", choices=("hill", "annealing", "genetic"), default="hill")
    parser.add_argument("--seed", type=int, default=123)
    args = parser.parse_args()
    problems = {"queens": NQueens, "words": word_example,
                "sudoku": lambda: ConstraintObjective(sudoku()),
                "scheduling": lambda: ConstraintObjective(scheduling()),
                "hamiltonian": lambda: ConstraintObjective(hamiltonian())}
    problem = problems[args.problem]()
    methods = {"hill": hill_climbing, "annealing": simulated_annealing, "genetic": genetic_search}
    result = methods[args.algorithm](problem, seed=args.seed)
    print("Solved:", result.solved)
    print("Conflicts:", result.conflicts)
    print("Iterations:", result.iterations)
    if args.problem == "queens":
        print(problem.display(result.state))
    elif isinstance(problem, ConstraintObjective):
        print(problem.assignment(result.state))
    else:
        print(result.state)


if __name__ == "__main__":
    main()
