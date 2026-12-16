# AgentBasedAI

Python coursework on classical AI: state-space search, local optimization, constraint satisfaction, and adversarial search.

## Overview

A collection based on the Agent-Based Artificial Intelligence course. The exercises focus on the formulation of states, actions, goals, heuristics and constraints, and on the way different search algorithms explore the resulting problem spaces.

## Exercises

| Exercise | Algorithms | Examples |
| --- | --- | --- |
| [State-space search](search/) | BFS, DFS, random graph search, uniform-cost, greedy, A*, depth-limited, iterative deepening, IDA*, bidirectional BFS | Route finding, 8-puzzle, water pouring, jumping frogs |
| [Local search](local_search/) | Hill climbing with restarts, simulated annealing, genetic search | Eight queens, word intersections, Sudoku, class scheduling, Hamiltonian tour |
| [Constraint satisfaction](csp/) | Backtracking, MRV, degree heuristic, LCV, forward checking, AC-3 | Map coloring, word intersections, queens, Sudoku, class scheduling, Hamiltonian tour |
| [Adversarial search](adversarial_search/) | Minimax, alpha-beta pruning | Finite game tree, tic-tac-toe, simplified misère Nim |

## Implementation

- Graph search maintains a frontier and parent links to reconstruct the solution path. Uniform-cost search and A* update the best known path cost and can reopen a state.
- Depth-limited search, iterative deepening, IDA* and bidirectional BFS complement the frontier-based implementations. The 8-puzzle uses Manhattan distance. The water-pouring problem can minimize the number of operations or the amount of water filled from the tap. For the latter objective, the A* heuristic is zero.
- Local search represents each candidate as a complete assignment and minimizes the number of conflicts. It reports whether a conflict-free solution has actually been found.
- Constraint satisfaction separates domains and binary constraints from the search algorithm. Forward checking prunes values conflicting with the last assignment, while AC-3 enforces arc consistency. Backtracking completes the assignment if possible. Sudoku, scheduling and Hamiltonian tours reuse the same constraint formulations for local search and CSP.
- Minimax and alpha-beta pruning evaluate the same game tree or abstract game state. The number of visited nodes is reported to illustrate the effect of pruning.

The algorithms use small, self-contained examples rather than external data or graphical libraries. The stochastic exercises use a fixed default seed.

## Technologies

Python 3.10+ and its standard library; no external libraries are required.

## Project Structure

```text
AgentBasedAI/
├── search/                 # Graph search and problem formulations
├── local_search/           # Local optimization algorithms and examples
├── csp/                    # Constraint representation, AC-3 and backtracking
├── adversarial_search/     # Game tree, minimax and alpha-beta
├── tests/                  # Functional checks
├── .gitignore
└── README.md
```

## Usage

Run the commands from the repository directory with Python 3.10 or later.

### State-space search

```bash
python -m search.main --problem roads --strategy astar
python -m search.main --problem puzzle --strategy bfs
python -m search.main --problem water --strategy ucs --metric water
python -m search.main --problem frogs --strategy astar
python -m search.main --problem puzzle --strategy ida-star --limit 31
python -m search.main --problem puzzle --strategy bidirectional
```

Available problems: `roads`, `puzzle`, `water`, `frogs`.

Available strategies: `bfs`, `dfs`, `random`, `ucs`, `greedy`, `astar`, `dls`, `iddfs`, `ida-star`, `bidirectional`. Bidirectional BFS is provided for the reversible 8-puzzle; IDA* requires positive costs. Use `--limit` to set the depth or f-cost bound for limited search.

The default water-pouring metric is the number of actions. Use `--metric water` to minimize water intake instead. BFS minimizes action count on unit-cost problems; UCS and A* are appropriate for non-negative weighted costs. Greedy, DFS and random graph search do not guarantee an optimal path.

### Local search

```bash
python -m local_search.main --problem queens --algorithm hill
python -m local_search.main --problem queens --algorithm annealing
python -m local_search.main --problem words --algorithm genetic
python -m local_search.main --problem sudoku --algorithm hill
python -m local_search.main --problem scheduling --algorithm hill
python -m local_search.main --problem hamiltonian --algorithm hill
```

Use `--seed` to change the random seed. Local search may stop at a non-optimal assignment, so the number of remaining conflicts is always reported.

### Constraint satisfaction

```bash
python -m csp.main --problem map
python -m csp.main --problem words
python -m csp.main --problem words --no-ac3
python -m csp.main --problem queens
python -m csp.main --problem sudoku
python -m csp.main --problem scheduling
python -m csp.main --problem hamiltonian
```

Use `--no-ac3` for forward checking instead of arc consistency, or add `--no-forward-checking` for backtracking without either pruning method.

### Adversarial search

```bash
python -m adversarial_search.main
python -m adversarial_search.main --problem nim
python -m adversarial_search.main --problem tic-tac-toe
```

For the included game tree, minimax and alpha-beta both return utility 4. With the given move ordering, minimax visits 13 nodes and alpha-beta visits 9.

### Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover path reconstruction, weighted search, constraint propagation, unsatisfiable examples, local-search results and equivalence between minimax and alpha-beta pruning.

## Academic Context

Based on personal exercises and exam preparation for the Agent-Based Artificial Intelligence course, part of the MSc in Computer Engineering (Artificial Intelligence and Data Science) at Politecnico di Bari.

The different versions of the personal coursework were consolidated and algorithm implementations were reworked for this repository. The water-pouring exercise retains the original problem formulation and operations, with corrected transitions and cost evaluation. The examples, tests and command-line scripts were revised or added during repository preparation. The original course archives, lecture materials, shared dictionaries and graphical assets are not included.

This is an educational collection of classical artificial intelligence algorithms, not an official course distribution or a framework for LLM agents.

## License

No open-source license is specified. Any applicable third-party rights remain unaffected.
