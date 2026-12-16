import argparse

from search.graph_search import graph_search
from search.advanced import depth_limited, iterative_deepening, ida_star, bidirectional_puzzle
from search.problems import EightPuzzle, RoadProblem, WaterPouringProblem, JumpingFrog


def main():
    parser = argparse.ArgumentParser(description="State-space search exercises")
    parser.add_argument("--problem", choices=("roads", "puzzle", "water", "frogs"), default="roads")
    parser.add_argument("--strategy", choices=("bfs", "dfs", "random", "ucs", "greedy", "astar", "dls", "iddfs", "ida-star", "bidirectional"),
                        default="astar")
    parser.add_argument("--metric", choices=("actions", "water"), default="actions")
    parser.add_argument("--limit", type=int, default=31, help="Depth or cost bound for limited search")
    args = parser.parse_args()
    if args.problem == "roads":
        # Fictional graph, not real geographical data.
        roads = {"A": ("B", "C"), "B": ("A", "D"), "C": ("A", "D", "E"),
                 "D": ("B", "C", "E"), "E": ("C", "D")}
        coordinates = {"A": (0, 0), "B": (0, 4), "C": (2, 1), "D": (4, 4), "E": (5, 1)}
        problem = RoadProblem(roads, coordinates, "A", "E")
    elif args.problem == "puzzle":
        problem = EightPuzzle((1, 2, 3, 5, 0, 6, 4, 7, 8))
        if not problem.is_solvable():
            print("Unsolvable configuration.")
            return
    elif args.problem == "frogs":
        problem = JumpingFrog()
    else:
        problem = WaterPouringProblem((5, 3), 4, metric=args.metric)

    if args.strategy == "bidirectional":
        if args.problem != "puzzle":
            parser.error("Bidirectional search is implemented for the 8-puzzle.")
        result = bidirectional_puzzle(problem)
    elif args.strategy == "dls":
        result = depth_limited(problem, args.limit)
    elif args.strategy == "iddfs":
        result = iterative_deepening(problem, args.limit)
    elif args.strategy == "ida-star":
        if args.problem == "water" and args.metric == "water":
            parser.error("IDA* requires positive step costs.")
        result = ida_star(problem, args.limit)
    else:
        result = graph_search(problem, args.strategy)
    print("Expanded states:", result.expanded)
    if not result.solved:
        print("No solution found.")
        return
    for action, state in result.node.path():
        print(f"{action or 'initial'}: {state}")
    print(f"Path cost: {result.node.cost:.3f}")


if __name__ == "__main__":
    main()
