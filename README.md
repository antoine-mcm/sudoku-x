# Sudoku X (CLI, Python)

This is the completed assignment for CECS 455 Homework 1, Sudoku X.

## Table of Contents

- [Sudoku X rules summary](#sudoku-x-rules-summary)
- [How to run](#how-to-run)
  - [Running the game](#running-the-game)
  - [Running test cases](#running-test-cases)
- [Controls](#controls)
- [File format for puzzles](#file-format-for-puzzles)
- [Included puzzles](#included-puzzles)
- [Hint system](#hint-system)
- [Legality feedback mode](#legality-feedback-mode)
- [Save/load and records format](#saveload-and-records-format)
- [Notes](#notes)
- [Known issues](#known-issues)
- [Citations](#citations)

## Sudoku X rules summary

- Standard Sudoku rules:
  - each row has 1-9 exactly once
  - each column has 1-9 exactly once
  - each 3x3 box has 1-9 exactly once
- Additional Sudoku X Rule:
  - both main diagonals also must contain 1-9 exactly once

## How to run

### Running the Game

#### Option 1: Shortcut (`play.py`)

From the root folder:

```bash
python play.py
```

#### Option 2: Direct (`main.py`)

From the root folder/directory:

```bash
python src/main.py
```

From the `src` folder/directory:

```bash
python main.py
```

#### Loading the Grading Board (`gradingboard.txt`)

※ `gradingboard.txt` is auto-loaded at startup if it exists in one of these locations:

- root directory (where `play.py` is)
- src directory (`/src/`, where `main.py` is)
- puzzles directory (`/puzzles/`)

### Running Test Cases

From the root folder:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Or use the test runner within root folder:

```bash
python -m unittest test -v
```

There are 32 test cases.

## Controls

- `set r c v` - Set cell at row r, column c to value v (e.g., `set 1 1 5`)
- `clear r c` - Clear cell at row r, column c (e.g., `clear 1 1`)
- `hint` - Open hint menu to select hint type or view history
- `undo` - Undo the last move
- `save` - Prompt for save name, then save game with auto-generated filename or custom name
- `save name` - Save game with custom name (e.g., `save my_run` → saves as `save_my_run.json`)
- `load` - Show list of available saves to load from
- `load filename` - Load a specific save file (e.g., `load save_my_run.json`)
- `stats` - Show game statistics and completion records
- `menu` - Return to main menu
- `quit` - Exit the game

Rows and columns use 1 as initial/base index (not 0).

**Note on save/load naming:** 
- All save files are automatically prefixed with `save_` and saved with `.json` extension
- When using `save name`, omit the prefix and extension (they're added automatically)
- Duplicate save names are not allowed (choose a different name if a save already exists)

## File format for puzzles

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

### Save Files
Save files are written to the `/saves/` directory/folder and automatically named with format:
- Prefix: `save_` (automatically applied)
- Format: `save_<name>.json`
- Examples: `save_mysave.json`, `save_quick_run.json`, `save_puzzle1_attempt2.json`

### Loading Saves

The `load` command presents two options:

1. **Loading by list** 
   - In main menu: Type: `2` for "Load saved game"
   - In-game: Type: `load`
   - Shows menu of all available saves with puzzle name and timestamp
   - Select by number
   - Works from both main menu and mid-game.

2. **Loading by direct file**
   - In-game: Type: `load <filename>` (e.g., `load save_mysave.json`)
   - Load specific save by full filename
   - Only works mid-game.

### Save File Contents
Save files are JSON format and include:

- `puzzle_name` - Name of the puzzle that was being played
- `board_state` - Current grid state (2D array of values 1-9, 0 for empty)
- `fixed_cells` - Which cells are fixed/given (cannot be cleared)
- `elapsed_seconds` - Time spent playing
- `hints_used` - Number of hints used
- `hint_history` - List of all hints shown (type, position, explanation)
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
- Visible timer only updates on user input due to the use of input() within Python.
  * This does not affect the timer itself, only the display of the timer.

## Citations

- Structure based on suggestions from assignment where:
  * `Grid`: stores fixed + current values, provides getters/setters  
  * `Rules`: functions that check legality and compute candidates  
  * `Units`: precomputed lists of cell coordinates for rows/cols/boxes/diagonals  
  * `HintEngine`:  
    * `compute_candidates(grid) -> map[cell] = set(digits)` 
    * `find_naked_single(...) ` 
    * `find_hidden_single(...) ` 
  * `Game`: state machine + orchestration  
  * `Renderer`: console or GUI  
  * `Persistence`: save/load + records

- sudoku-puzzles.net for generation of valid puzzles to use in the game
  * https://sudoku-puzzles.net/