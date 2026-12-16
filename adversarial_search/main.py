import argparse

from adversarial_search.algorithms import alpha_beta, minimax, play
from adversarial_search.game import example_game, TicTacToe, MisereNim


def main():
    parser = argparse.ArgumentParser(description="Adversarial search exercises")
    games = {"tree": example_game, "tic-tac-toe": TicTacToe, "nim": MisereNim}
    parser.add_argument("--problem", choices=games, default="tree")
    args = parser.parse_args()
    game = games[args.problem]()
    full = minimax(game)
    pruned = alpha_beta(game)
    for name, result in (("Minimax", full), ("Alpha-beta", pruned)):
        print(f"{name}: action={result.action}, value={result.value}, visited={result.visited}")
    moves, utility = play(game)
    print(f"Match against random player: moves={moves}, utility={utility}")


if __name__ == "__main__":
    main()
