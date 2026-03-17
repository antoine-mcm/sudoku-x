"""Maintains game state and main game loop."""

import os
import time
from enum import Enum
from game.sudoku import SudokuBoard
from game.loader import PuzzleLoader
from game.ui import UI
from game.hints import HintSystem
from game.persistence import Persistence


class GameState(Enum):
    """Game states."""
    MAIN_MENU = 1
    PUZZLE_SELECT = 2
    PLAYING = 3
    PAUSED = 4
    COMPLETED = 5
    QUIT = 6


class Game:
    """Main game class managing game logic and state."""
    
    def __init__(self, puzzle_dir: str = "puzzles", save_dir: str = "saves"):
        self.puzzle_dir = puzzle_dir
        self.persistence = Persistence(save_dir)
        self.state = GameState.MAIN_MENU
        
        # Current game state
        self.board = None
        self.current_puzzle_name = None
        self.start_time = None
        self.hints_used = 0
        self.hint_history = []
    
    def run(self):
        """Main game loop."""
        
        # handlers = {
        #     GameState.MAIN_MENU: self._main_menu,
        #     GameState.PUZZLE_SELECT: self._puzzle_selection,
        #     GameState.PLAYING: self._play_game,
        #     GameState.COMPLETED: self._show_completion,
        #     GameState.PAUSED: self._paused_menu,
        # }
        # while self.state != GameState.QUIT:
        #     handlers[self.state]()
        
        while self.state != GameState.QUIT:
            if self.state == GameState.MAIN_MENU:
                self._main_menu()
            elif self.state == GameState.PUZZLE_SELECT:
                self._puzzle_selection()
            elif self.state == GameState.PLAYING:
                self._play_game()
            elif self.state == GameState.COMPLETED:
                self._show_completion()
            elif self.state == GameState.PAUSED:
                self._paused_menu()
    
    def _main_menu(self):
        """Handle main menu state."""
        while self.state == GameState.MAIN_MENU:
            UI.print_main_menu()
            choice = UI.get_input()
            
            if choice == '1':
                self.state = GameState.PUZZLE_SELECT
            elif choice == '2':
                self._load_game_menu()
            elif choice == '3':
                UI.print_how_to_play()
            elif choice == '4':
                stats = self.persistence.load_stats()
                UI.print_statistics(stats)
            elif choice == '5':
                self.state = GameState.QUIT
            else:
                UI.print_error("Invalid choice. Please try again.")
    
    def _puzzle_selection(self):
        """Handle puzzle selection."""
        puzzles = PuzzleLoader.get_available_puzzles(self.puzzle_dir)
        
        if not puzzles:
            UI.print_error("No puzzles found!")
            self.state = GameState.MAIN_MENU
            return
        
        while self.state == GameState.PUZZLE_SELECT:
            UI.clear_screen()
            UI.print_header("SELECT PUZZLE")
            UI.print_puzzle_selection(puzzles)
            
            choice = UI.get_input()
            
            try:
                choice_num = int(choice)
                
                if choice_num == len(puzzles) + 1:
                    self.state = GameState.MAIN_MENU
                elif 1 <= choice_num <= len(puzzles):
                    filename, display_name = puzzles[choice_num - 1]
                    try:
                        filepath = os.path.join(self.puzzle_dir, filename)
                        self.board = PuzzleLoader.load_puzzle(filepath)
                        self.current_puzzle_name = filename[:-4]  # strip .txt extension
                        self.start_time = time.time()
                        self.hints_used = 0
                        self.hint_history = []
                        self.state = GameState.PLAYING
                    except ValueError as e:
                        UI.print_error(f"Failed to load puzzle: {e}")
                else:
                    UI.print_error("Invalid choice!")
            except ValueError:
                UI.print_error("Please enter a number!")
    
    def _load_game_menu(self):
        """Handle loading a saved game."""
        saved_games = self.persistence.get_saved_games()
        
        if not saved_games:
            UI.print_error("No saved games found!")
            return
        
        while True:
            UI.clear_screen()
            UI.print_header("LOAD SAVED GAME")
            UI.print_saved_games(saved_games)
            
            choice = UI.get_input()
            
            try:
                choice_num = int(choice)
                
                if choice_num == len(saved_games) + 1:
                    break
                elif 1 <= choice_num <= len(saved_games):
                    game = saved_games[choice_num - 1]
                    try:
                        (
                            self.current_puzzle_name,
                            self.board,
                            elapsed_seconds,
                            self.hints_used,
                            self.hint_history,
                        ) = self.persistence.load_game(game['filename'])
                        self.start_time = time.time() - elapsed_seconds  # offset so elapsed resumes from saved value
                        self.state = GameState.PLAYING
                        return
                    except Exception as e:
                        UI.print_error(f"Failed to load game: {e}")
                else:
                    UI.print_error("Invalid choice!")
            except ValueError:
                UI.print_error("Please enter a number!")
    
    def _play_game(self):
        """Main game playing loop."""
        while self.state == GameState.PLAYING:
            UI.clear_screen()
            UI.print_header(f"Playing: {self.current_puzzle_name}")
            UI.print_board(self.board)
            
            # Calculate elapsed time
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            print(f"Time: {minutes:02d}:{seconds:02d} | Hints used: {self.hints_used}")
            
            # Check if solved
            if self.board.is_solved():
                self.state = GameState.COMPLETED
                break
            
            UI.print_game_menu()
            command = UI.get_input()
            
            if command == 'quit':
                self.state = GameState.QUIT
                break
            elif command == 'menu':
                self.state = GameState.PAUSED
            elif command.startswith('save '):
                parts = command.split(maxsplit=1)
                if len(parts) != 2 or not parts[1].strip():
                    UI.print_error("Format: save filename")
                    continue
                try:
                    elapsed_now = int(time.time() - self.start_time)
                    self.persistence.save_game(
                        self.current_puzzle_name,
                        self.board,
                        elapsed_seconds=elapsed_now,
                        hints_used=self.hints_used,
                        hint_history=self.hint_history,
                        filename=parts[1].strip(),
                    )
                    UI.print_success("Game saved successfully!")
                except Exception as e:
                    UI.print_error(f"Failed to save: {e}")
            elif command.startswith('load '):
                parts = command.split(maxsplit=1)
                if len(parts) != 2 or not parts[1].strip():
                    UI.print_error("Format: load filename")
                    continue
                try:
                    (
                        self.current_puzzle_name,
                        self.board,
                        elapsed_seconds,
                        self.hints_used,
                        self.hint_history,
                    ) = self.persistence.load_game(parts[1].strip())
                    self.start_time = time.time() - elapsed_seconds  # offset so elapsed resumes from saved value
                    UI.print_success("Game loaded successfully!")
                except Exception as e:
                    UI.print_error(f"Failed to load: {e}")
            elif command == 'stats':
                stats = self.persistence.load_stats()
                UI.print_statistics(stats)
            elif command == 'hint':
                self._handle_hint_command()
            elif command == 'undo':
                if self.board.undo():
                    UI.print_success("Move undone!")
                else:
                    UI.print_error("No moves to undo!")
            elif command.startswith('set '):
                self._handle_set_command(command)
            elif command.startswith('clear '):
                self._handle_clear_command(command)
            else:
                UI.print_error("Unknown command. Type 'menu' for help.")

    def _handle_hint_command(self):
        """Handle hint flow with type selection and show/apply options."""
        print("\nSelect hint type:")
        print("  1. Naked Single")
        print("  2. Hidden Single")
        print("  3. Any Valid Hint")
        print("  4. View Hint History")
        print("  5. Cancel")

        hint_choice = UI.get_input("Choose hint type [1-5]: ")
        hint_type_map = {  # hint choice number -> hint type key
            '1': 'naked',
            '2': 'hidden',
            '3': 'auto',
        }

        if hint_choice == '4':
            UI.print_hint_history(self.hint_history)
            UI.wait_for_enter()
            return

        if hint_choice == '5':
            return

        hint_type = hint_type_map.get(hint_choice)
        if hint_type is None:
            UI.print_error("Invalid hint selection.")
            UI.wait_for_enter()
            return

        hint = HintSystem.get_hint(self.board, hint_type)
        if not hint:
            hint_name = HintSystem.HINT_TYPES[hint_type]
            UI.print_error(f"No {hint_name.lower()} is available on this board.")
            UI.wait_for_enter()
            return

        row, col, value, explanation = hint
        hint_label = HintSystem.HINT_TYPES[hint_type]
        self.hint_history.append({
            'type': hint_label,
            'row': row,
            'col': col,
            'value': value,
            'explanation': explanation,
        })
        UI.print_hint(row, col, value, explanation)
        self.hints_used += 1

        print("Hint options:")
        print("  1. Show only")
        print("  2. Apply this hint")
        print("  3. Cancel")
        hint_action = UI.get_input("Select option [1-3]: ")

        if hint_action == '2':
            if self.board.set_value(row, col, value):
                UI.print_success(f"Applied hint: set ({row}, {col}) to {value}")
            else:
                UI.print_error("Could not apply hint on current board state.")
        elif hint_action == '3':
            UI.print_success("Hint canceled.")

        UI.wait_for_enter()
    
    def _handle_set_command(self, command: str):
        """Handle 'set r c v' command."""
        
        # nums = command[4:].split()
        # row, col, value = int(nums[0]), int(nums[1]), int(nums[2])

        parts = command.split()
        if len(parts) != 4:
            UI.print_error("Format: set r c v (e.g., set 1 1 5)")
            return
        
        try:
            row = int(parts[1])
            col = int(parts[2])
            value = int(parts[3])
            
            if not (1 <= row <= 9 and 1 <= col <= 9 and 1 <= value <= 9):
                UI.print_error("Row, column, and value must be between 1 and 9")
                return
            
            if self.board.set_value(row, col, value):
                UI.print_success(f"Set ({row}, {col}) to {value}")
            else:
                UI.print_error(f"Cannot set ({row}, {col}) to {value}. Invalid move or fixed cell.")
        except ValueError:
            UI.print_error("Invalid input. Use: set r c v (all numbers)")
    
    def _handle_clear_command(self, command: str):
        """Handle 'clear r c' command."""
        parts = command.split()
        if len(parts) != 3:
            UI.print_error("Format: clear r c (e.g., clear 1 1)")
            return
        
        try:
            row = int(parts[1])
            col = int(parts[2])
            
            if not (1 <= row <= 9 and 1 <= col <= 9):
                UI.print_error("Row and column must be between 1 and 9")
                return
            
            if self.board.clear_cell(row, col):
                UI.print_success(f"Cleared ({row}, {col})")
            else:
                UI.print_error(f"Cannot clear ({row}, {col}). Fixed cell or already empty.")
        except ValueError:
            UI.print_error("Invalid input. Use: clear r c (both numbers)")
    
    def _paused_menu(self):
        """Handle paused state."""
        while self.state == GameState.PAUSED:
            UI.clear_screen()
            UI.print_header("PAUSED")
            print("\n1. Resume Game")
            print("2. Save Game")
            print("3. Return to Main Menu\n")
            
            choice = UI.get_input()
            
            if choice == '1':
                self.state = GameState.PLAYING
            elif choice == '2':
                try:
                    elapsed_now = int(time.time() - self.start_time)
                    self.persistence.save_game(
                        self.current_puzzle_name,
                        self.board,
                        elapsed_seconds=elapsed_now,
                        hints_used=self.hints_used,
                        hint_history=self.hint_history,
                    )
                    UI.print_success("Game saved successfully!")
                except Exception as e:
                    UI.print_error(f"Failed to save: {e}")
            elif choice == '3':
                self.state = GameState.MAIN_MENU
            else:
                UI.print_error("Invalid choice!")
    
    def _show_completion(self):
        """Show completion screen and update stats."""
        elapsed = int(time.time() - self.start_time)  # total seconds played
        
        UI.clear_screen()
        UI.print_header("PUZZLE COMPLETED!")
        UI.print_board(self.board)
        UI.print_congratulations(elapsed, self.hints_used)
        
        # Update statistics
        try:
            self.persistence.update_stats(self.current_puzzle_name, elapsed, self.hints_used)
        except Exception as e:
            print(f"Warning: Could not save statistics: {e}")
        
        print("1. Play Another Puzzle")
        print("2. Return to Main Menu")
        print("3. Quit\n")
        
        choice = UI.get_input()
        
        if choice == '1':
            self.state = GameState.PUZZLE_SELECT
        elif choice == '2':
            self.state = GameState.MAIN_MENU
        elif choice == '3':
            self.state = GameState.QUIT
        else:
            self.state = GameState.MAIN_MENU
