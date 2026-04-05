# Connections Planner

Connections Planner is a brute-force optimizer for the 8-word, 2-category endgame in Connections-style puzzles.

Given 8 distinct words, the project models every possible split into two hidden groups of 4 and computes an optimal guessing policy under the feedback rules implemented in the planner:

- A correct guess solves the puzzle.
- A miss is either `one_away` for a 3-1 split against a true group.
- A miss is `not_one_away` for a 2-2 split.

## What the project does

- Computes the optimal success probability within a fixed guess budget.
- Builds and prints an optimal policy tree.
- Supports filtering the hidden-state space with custom constraints.
- Evaluates a fixed three-guess strategy against the optimal search space.

## Requirements

- Python 3.10+

The project currently uses only the Python standard library.

## Quick Start

Run the demo scenarios:

```powershell
python connections-planner.py
```

You can also run the package directly:

```powershell
python -m connections_planner
```

## Running Tests

```powershell
python -m unittest discover -s tests -v
```

## Documentation

- See `docs/optimal-guess-tree.md` for a focused explanation of how the planner computes the optimal guess tree.

## Project Layout

```text
.
|-- .github/workflows/ci.yml
|-- .gitignore
|-- .gitattributes
|-- .editorconfig
|-- connections-planner.py
|-- connections_planner/
|   |-- __init__.py
|   |-- __main__.py
|   |-- constraints.py
|   |-- demo.py
|   |-- planner.py
|   `-- strategies.py
|-- docs/
|   `-- optimal-guess-tree.md
|-- pyproject.toml
|-- README.md
`-- tests/
    `-- test_connections_planner.py
```

## Module Layout

- `connections_planner/planner.py` contains the core planner state, policy tree, and search logic.
- `connections_planner/constraints.py` contains reusable truth-filter helpers.
- `connections_planner/strategies.py` contains fixed-strategy evaluation helpers.
- `connections_planner/demo.py` contains the demo entrypoint and formatted console output.
- `connections-planner.py` remains as a thin compatibility runner.

## AI Assistance Disclosure

This repository includes code and documentation written or revised with AI assistance.

- GitHub Copilot was used to help draft and edit parts of the source code.
- GitHub Copilot was also used to help draft and edit project documentation, including this README.
- AI-generated output should be treated as reviewed project material rather than as an independent guarantee of correctness.

## Notes

- Licensed under the MIT License. See LICENSE.