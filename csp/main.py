import argparse

from csp.ac3 import ac3
from csp.backtracking import solve
from csp.examples import crossword, map_coloring, queens, sudoku, scheduling, hamiltonian


def main():
    parser = argparse.ArgumentParser(description="Constraint satisfaction exercises")
    problems = {"map": map_coloring, "words": crossword, "queens": queens,
                "sudoku": sudoku, "scheduling": scheduling, "hamiltonian": hamiltonian}
    parser.add_argument("--problem", choices=problems, default="map")
    parser.add_argument("--no-ac3", action="store_true")
    parser.add_argument("--no-forward-checking", action="store_true", help="Disable forward checking with --no-ac3")
    args = parser.parse_args()
    problem = problems[args.problem]()
    if not args.no_ac3:
        print("Arc-consistent domains:", ac3(problem))
    solution = solve(problem, use_ac3=not args.no_ac3, forward_checking=not args.no_forward_checking)
    print("Solution:", solution)
    print("Valid:", solution is not None and problem.solved(solution))


if __name__ == "__main__":
    main()
