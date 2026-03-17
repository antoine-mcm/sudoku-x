# Sudoku X (CLI, Python)

This is the completed assignment for CECS 455 Homework 1, Sudoku X.

## Table of Contents

- [Rules](#rules)
- [Instructions](#instructions)
  - [Running the Game](#running-the-game)
  - [Running Test Cases](#running-test-cases)
- [Commands (in-game)](#commands-in-game)
- [Puzzle files](#puzzle-files)
- [Included puzzles](#included-puzzles)
- [Hint system](#hint-system)
- [Legality feedback mode](#legality-feedback-mode)
- [Save/load and records format](#saveload-and-records-format)
- [Notes](#notes)
- [Known issues](#known-issues)

## Rules

- Standard Sudoku Rules:
- each row has 1-9 exactly once
  - each column has 1-9 exactly once
  - each 3x3 box has 1-9 exactly once
- Additional Sudoku X Rule:
  - both main diagonals also must contain 1-9 exactly once

## Instructions 

### Running the Game

#### Option 1: Shortcut (`play.py`)

From the root folder:

```bash
python play.py
```

#### Option 2: Direct (`main.py`)

From the root folder/directory:

```bash
python game/main.py
```

From the `game` folder/directory:

```bash
python main.py
```

#### Loading the Grading Board (`gradingboard.txt`)

※ `gradingboard.txt` is auto-loaded at startup if it exists in one of these locations:

- root directory (where `play.py` is)
- game directory (`/game/`, where `main.py` is)
- puzzles directory (`/puzzles/`)

### Running Test Cases

From the root folder:

```bash
python -m unittest test -v
```

There are 27 test cases.

## Commands (in-game)

- `set r c v` (example: `set 1 1 5`)
- `clear r c` (example: `clear 1 1`)
- `hint` (choose `Naked Single`, `Hidden Single`, `Any Valid Hint`, or view hint history)
- `undo`
- `save filename` (example: `save my_run.json`)
- `load filename` (example: `load my_run.json`)
- `stats`
- `menu`
- `quit`

Rows and columns use 1 as initial/base index (not 0).

## Puzzle files

Puzzles are stored in the `/puzzles/` directory/folder.

Format:

- exactly 9 lines
- each line has exactly 9 characters
- `1-9` means fixed value
- `.` means empty cell

## Included puzzles

- easy_1.txt
- easy_2.txt
- medium_1.txt
- medium_2.txt
- hard_1.txt
- hard_2.txt

## Hint system

Implemented hint types:

- Naked Single
- Hidden Single

Hint selection:

- The `hint` command opens a menu where you can select between either a `Naked Single` or `Hidden Single` hint.
- If you choose `Any Valid Hint`, the game checks naked single first, then hidden single.
- The same menu also lets you review previously shown hints without spending a new hint.

How correctness is guaranteed:

- Naked/Hidden single hints come from candidate checks against row, column, box, and diagonal constraints.
- If no naked/hidden single is available, no hint is returned for that request.
- Hints never use random suggestions.

## Legality feedback mode

This project uses **strict mode**:

- illegal moves are rejected immediately
- completion requires full Sudoku X validity

## Save/load and records format
Save files are written to the `/saves/` directory/folder.

Save files are JSON and include:

- `puzzle_name`
- `board_state`
- `fixed_cells`
- `elapsed_seconds`
- `hints_used`
- `hint_history`
- `timestamp`

Statistics file (`stats.json`) stores per-puzzle data:

- `completed`
- `best_time`
- `total_hints`

## Notes

- Stats are stored in JSON in the same folder.
- Save filenames must match exactly when using `load filename`.
- No GUI, only CLI

## Known issues

- When no naked or hidden single is available, `Any Valid Hint` returns no hint.
- Save files must be loaded using the exact filename that was saved.
