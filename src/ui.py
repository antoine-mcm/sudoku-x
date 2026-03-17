"""CLI User Interface for Sudoku X."""

import os
from src.sudoku import SudokuBoard


class UI:
    """Command-line interface for Sudoku X."""
    
    @staticmethod
    def clear_screen():
        """Clear the console screen."""
        os.system('cls' if os.name == 'nt' else 'clear')  # cls for Windows, clear for Unix
    
    @staticmethod
    def print_header(title: str):
        """Print a formatted header."""
        print("\n" + "=" * 50)
        print(f"  {title.center(46)}")
        print("=" * 50)
    
    @staticmethod
    def print_board(board: SudokuBoard):
        """Print the sudoku board in a formatted way."""

        # ver before grid separation
        # for r in range(1, 10):
        #     print(" ".join(
        #         str(board.get_value(r, c)) if board.get_value(r, c) != 0 else "."
        #         for c in range(1, 10)
        #     ))
    
        print("\n     1 2 3   4 5 6   7 8 9")
        print("   +" + "-" * 7 + "+" + "-" * 7 + "+" + "-" * 7 + "+")
        
        for row in range(1, 10):
            if row % 3 == 1 and row != 1:
                print("   +" + "-" * 7 + "+" + "-" * 7 + "+" + "-" * 7 + "+")
            
            row_str = f" {row} |"
            for col in range(1, 10):
                value = board.get_value(row, col)
                if value == 0:
                    row_str += " ."
                else:
                    row_str += f" {value}"
                
                if col % 3 == 0:
                    row_str += " |"
            
            print(row_str)
        
        print("   +" + "-" * 7 + "+" + "-" * 7 + "+" + "-" * 7 + "+")
        print()
    
    @staticmethod
    def print_main_menu():
        """Print the main menu."""
        UI.clear_screen()
        UI.print_header("SUDOKU X GAME")
        print("\n1. New Game")
        print("2. Load Saved Game")
        print("3. How to Play")
        print("4. Statistics")
        print("5. Quit\n")
    
    @staticmethod
    def print_puzzle_selection(puzzles):
        """Print puzzle selection menu."""
        print("\nSelect a puzzle:\n")
        for i, (filename, display_name) in enumerate(puzzles, 1):
            print(f"{i}. {display_name}")
        print(f"{len(puzzles) + 1}. Back to Menu\n")
    
    @staticmethod
    def print_game_menu():
        """Print the in-game menu."""
        print("\nGame Commands:")
        commands = [
            ("set <row> <column> <value>", "Set cell at row r, column c to value v (1-9)"),
            ("clear <row> <column>", "Clear cell at row r, column c"),
            ("hint", "Choose a hint type, then show/apply/cancel"),
            ("undo", "Undo last move"),
            ("save <save name>", "Save the game to a file"),
            ("load <exact filename>", "Load a game from a file"),
            ("stats", "Show game stats"),
            ("menu", "Return to main menu"),
            ("quit", "Quit the game"),
        ]

        # Align command names so descriptions start at the same column.
        for command, description in commands:
            print(f"  {command:<26} - {description}")
        print()
    
    @staticmethod
    def print_how_to_play():
        """Print how to play instructions."""
        UI.clear_screen()
        UI.print_header("HOW TO PLAY SUDOKU X")
        
        print("""
SUDOKU X RULES:
===============

The goal is to fill a 9×9 grid with digits 1-9 such that:

1. Each row contains digits 1-9 exactly once
2. Each column contains digits 1-9 exactly once
3. Each 3×3 box contains digits 1-9 exactly once
4. Each main diagonal (corner to corner) contains 1-9 exactly once
   (This is the "X" constraint!)

GAMEPLAY:
=========

Commands:
  set r c v    - Set cell (r=row, c=col, v=value 1-9)
                 Example: set 1 1 5
  
  clear r c    - Clear cell (remove your value)
                 Example: clear 1 1
  
    hint         - Choose a hint type for your next move
                                 Types: Naked Single, Hidden Single, or Any Valid Hint
                                 You can also review previous hints without generating a new one
                                 You can choose to apply the hint automatically
  
  undo         - Undo your last move
  
    save filename - Save your progress and come back later
                                 Example: save mygame.json

    load filename - Load a saved game
                                 Example: load mygame.json
  
  stats        - View your best times and completion stats
  
  menu         - Return to main menu
  
  quit         - Exit the game

POSITION NUMBERING:
===================
  Rows go from 1 (top) to 9 (bottom)
  Columns go from 1 (left) to 9 (right)

Example board position:
  (1,1) is top-left corner
  (1,9) is top-right corner
  (9,1) is bottom-left corner
  (9,9) is bottom-right corner

Press ENTER to continue...
        """)
        input()
    
    @staticmethod
    def print_statistics(stats: dict):
        """Print game statistics."""
        UI.clear_screen()
        UI.print_header("STATISTICS")
        
        if not stats or 'puzzles' not in stats:
            print("\nNo statistics yet. Complete a puzzle to see stats!\n")
        else:
            print("\nPuzzle Statistics:")
            print()
            print(f"{'Puzzle':<20} {'Completed':<12} {'Best Time':<15}")
            print()
            
            for puzzle_name, data in stats['puzzles'].items():
                completed = data.get('completed', 0)
                best_time = data.get('best_time')
                
                if best_time:
                    time_str = f"{int(best_time)} seconds"
                else:
                    time_str = "N/A"
                
                print(f"{puzzle_name:<20} {completed:<12} {time_str:<15}")
            
            print()
        
        print("\nPress ENTER to continue...")
        input()
    
    @staticmethod
    def print_saved_games(saved_games):
        """Print list of saved games."""
        print("\nLoad a saved game:\n")
        for i, game in enumerate(saved_games, 1):
            time_str = game['timestamp'].replace('T', ' ')[:16]  # trim seconds from ISO timestamp
            print(f"{i}. {game['puzzle_name']} (saved: {time_str})")
            print(f"   File: {game['filename']}")
        print(f"{len(saved_games) + 1}. Back to Menu\n")
    
    @staticmethod
    def print_available_saves(saves):
        """Print list of available saves for selection (similar to puzzle selection)."""
        print("\nSelect a save to load:\n")
        for i, (filename, display_name) in enumerate(saves, 1):
            print(f"{i}. {display_name}")
            print(f"   File: {filename}")
        print(f"{len(saves) + 1}. Back\n")
    
    @staticmethod
    def print_error(message: str):
        """Print an error message."""
        print(f"\nError: {message}\n")
    
    @staticmethod
    def print_success(message: str):
        """Print a success message."""
        print(f"\nOK: {message}\n")
    
    @staticmethod
    def print_hint(row: int, col: int, value: int, explanation: str):
        """Print a hint."""
        print(f"\nHINT: Place {value} at ({row}, {col})")
        print(f"   Why: {explanation}\n")

    @staticmethod
    def print_hint_history(hint_history):
        """Print previously requested hints without generating a new one."""
        print("\nHint History:")
        if not hint_history:
            print("  No hints have been requested yet.\n")
            return

        print()
        for index, hint in enumerate(hint_history, 1):
            print(
                f"  {index}. [{hint['type']}] Place {hint['value']} at "
                f"({hint['row']}, {hint['col']})"
            )
            print(f"     Why: {hint['explanation']}")
        print()

    @staticmethod
    def wait_for_enter():
        """Pause until user presses ENTER."""
        input("Press ENTER to continue...")
    
    @staticmethod
    def print_congratulations(time_taken: int, hints_used: int):
        """Print congratulations message."""
        print()
        print("  CONGRATULATIONS!")
        print()
        print(f"You completed the puzzle in {time_taken} seconds!")
        print(f"Hints used: {hints_used}")
        print()
    
    @staticmethod
    def get_input(prompt: str = "> ") -> str:
        """Get user input."""
        return input(prompt).strip().lower()  # normalize case
    
    @staticmethod
    def print_pause_menu():
        """Print pause/in-game menu info."""
        print("\nActions available during game:")
        print("  Type 'menu' to see all commands")
        print("  Type a command to execute it\n")
