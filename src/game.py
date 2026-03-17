"""Maintains game state and main game loop."""

import os
import time
from enum import Enum
from src.sudoku import SudokuBoard
from src.loader import PuzzleLoader
from src.ui import UI
from src.hints import HintSystem
from src.persistence import Persistence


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
        
        # Message persistence
        self.last_message = None
        self.last_message_type = None  # 'error' or 'success'
    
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
                self._show_error("Invalid choice. Please try again.")
    
    def _puzzle_selection(self):
        """Handle puzzle selection."""
        puzzles = PuzzleLoader.get_available_puzzles(self.puzzle_dir)
        
        if not puzzles:
            self._show_error("No puzzles found!")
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
                        self._show_error(f"Failed to load puzzle: {e}")
                else:
                    self._show_error("Invalid choice!")
            except ValueError:
                self._show_error("Please enter a number!")
    
    def _load_game_menu(self):
        """Handle loading a saved game."""
        saved_games = self.persistence.get_saved_games()
        
        if not saved_games:
            self._show_error("No saved games found!")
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
                        self._show_error(f"Failed to load game: {e}")
                else:
                    self._show_error("Invalid choice!")
            except ValueError:
                self._show_error("Please enter a number!")
    
    def _show_error(self, message: str):
        """Display error message and persist it for next turn."""
        print(f"\nError: {message}\n")
        self.last_message = message
        self.last_message_type = 'error'
    
    def _show_success(self, message: str):
        """Display success message and persist it for next turn."""
        print(f"\nOK: {message}\n")
        self.last_message = message
        self.last_message_type = 'success'
    
    def _clear_message(self):
        """Clear the last message."""
        self.last_message = None
        self.last_message_type = None
    
    def _print_persistent_message(self):
        """Display the last message if it exists, then clear it."""
        if self.last_message:
            if self.last_message_type == 'error':
                print(f"\nError: {self.last_message}\n")
            elif self.last_message_type == 'success':
                print(f"\nOK: {self.last_message}\n")
            self._clear_message()
    
    def _play_game(self):
        """Main game playing loop."""
        while self.state == GameState.PLAYING:
            UI.clear_screen()
            UI.print_header(f"Playing: {self.current_puzzle_name}")
            UI.print_board(self.board)
            
            # Display any message from the previous command
            self._print_persistent_message()
            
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
            elif command == 'save':
                self._handle_save_command()
            elif command == 'load':
                self._handle_load_command()
            elif command.startswith('save '):
                # Support direct save with: save <name>
                parts = command.split(maxsplit=1)
                save_name = parts[1].strip()
                try:
                    elapsed_now = int(time.time() - self.start_time)
                    self.persistence.save_game(
                        self.current_puzzle_name,
                        self.board,
                        elapsed_seconds=elapsed_now,
                        hints_used=self.hints_used,
                        hint_history=self.hint_history,
                        filename=save_name,
                    )
                    self._show_success(f"Game saved as '{save_name}'!")
                except Exception as e:
                    self._show_error(f"Failed to save: {e}")
            elif command.startswith('load '):
                # Support direct load with: load <filename>
                parts = command.split(maxsplit=1)
                filename = parts[1].strip()
                try:
                    (
                        self.current_puzzle_name,
                        self.board,
                        elapsed_seconds,
                        self.hints_used,
                        self.hint_history,
                    ) = self.persistence.load_game(filename)
                    self.start_time = time.time() - elapsed_seconds  # offset so elapsed resumes from saved value
                    self._show_success("Game loaded successfully!")
                except Exception as e:
                    self._show_error(f"Failed to load: {e}")
            elif command == 'stats':
                stats = self.persistence.load_stats()
                UI.print_statistics(stats)
            elif command == 'hint':
                self._handle_hint_command()
            elif command == 'undo':
                if self.board.undo():
                    self._show_success("Move undone!")
                else:
                    self._show_error("No moves to undo!")
            elif command.startswith('set '):
                self._handle_set_command(command)
            elif command.startswith('clear '):
                self._handle_clear_command(command)
            else:
                self._show_error("Unknown command. Type 'menu' for help.")

    def _handle_save_command(self):
        """Handle save command - prompt for save name."""
        print("\nEnter a save name (will be auto-prefixed and saved as .json):")
        save_name = UI.get_input("Save name: ").strip()
        
        if not save_name:
            self._show_error("Save name cannot be empty.")
            return
        
        try:
            elapsed_now = int(time.time() - self.start_time)
            self.persistence.save_game(
                self.current_puzzle_name,
                self.board,
                elapsed_seconds=elapsed_now,
                hints_used=self.hints_used,
                hint_history=self.hint_history,
                filename=save_name,
            )
            self._show_success(f"Game saved as '{save_name}'!")
        except Exception as e:
            self._show_error(f"Failed to save: {e}")
    
    def _handle_load_command(self):
        """Handle load command - show list of available saves."""
        saves = self.persistence.get_available_saves()
        
        if not saves:
            self._show_error("No saved games found!")
            return
        
        while True:
            UI.clear_screen()
            UI.print_header("LOAD SAVED GAME")
            UI.print_available_saves(saves)
            
            choice = UI.get_input()
            
            try:
                choice_num = int(choice)
                
                if choice_num == len(saves) + 1:
                    # Back option selected
                    break
                elif 1 <= choice_num <= len(saves):
                    filename, _ = saves[choice_num - 1]
                    try:
                        (
                            self.current_puzzle_name,
                            self.board,
                            elapsed_seconds,
                            self.hints_used,
                            self.hint_history,
                        ) = self.persistence.load_game(filename)
                        self.start_time = time.time() - elapsed_seconds
                        self._show_success("Game loaded successfully!")
                        return
                    except Exception as e:
                        self._show_error(f"Failed to load game: {e}")
                else:
                    self._show_error("Invalid choice!")
            except ValueError:
                self._show_error("Please enter a number!")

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
            self._show_error("Invalid hint selection.")
            UI.wait_for_enter()
            return

        hint = HintSystem.get_hint(self.board, hint_type)
        if not hint:
            hint_name = HintSystem.HINT_TYPES[hint_type]
            self._show_error(f"No {hint_name.lower()} is available on this board.")
            UI.wait_for_enter()
            return

        # Hint was successfully found - increment counter and record it
        row, col, value, explanation = hint
        hint_label = HintSystem.HINT_TYPES[hint_type]
        self.hints_used += 1
        self.hint_history.append({
            'type': hint_label,
            'row': row,
            'col': col,
            'value': value,
            'explanation': explanation,
        })
        UI.print_hint(row, col, value, explanation)

        print("What would you like to do?")
        print("  1. View hint only and return")
        print("  2. Apply this hint")
        hint_action = UI.get_input("Select option [1-2]: ")

        if hint_action == '2':
            if self.board.set_value(row, col, value):
                self._show_success(f"Applied hint: set ({row}, {col}) to {value}")
            else:
                self._show_error("Could not apply hint on current board state.")

        UI.wait_for_enter()
    
    def _handle_set_command(self, command: str):
        """Handle 'set r c v' command."""
        
        # nums = command[4:].split()
        # row, col, value = int(nums[0]), int(nums[1]), int(nums[2])

        parts = command.split()
        if len(parts) != 4:
            self._show_error("Format: set r c v (e.g., set 1 1 5)")
            return
        
        try:
            row = int(parts[1])
            col = int(parts[2])
            value = int(parts[3])
            
            if not (1 <= row <= 9 and 1 <= col <= 9 and 1 <= value <= 9):
                self._show_error("Row, column, and value must be between 1 and 9")
                return
            
            if self.board.set_value(row, col, value):
                self._show_success(f"Set ({row}, {col}) to {value}")
            else:
                self._show_error(f"Cannot set ({row}, {col}) to {value}. Invalid move or fixed cell.")
        except ValueError:
            self._show_error("Invalid input. Use: set r c v (all numbers)")
    
    def _handle_clear_command(self, command: str):
        """Handle 'clear r c' command."""
        parts = command.split()
        if len(parts) != 3:
            self._show_error("Format: clear r c (e.g., clear 1 1)")
            return
        
        try:
            row = int(parts[1])
            col = int(parts[2])
            
            if not (1 <= row <= 9 and 1 <= col <= 9):
                self._show_error("Row and column must be between 1 and 9")
                return
            
            if self.board.clear_cell(row, col):
                self._show_success(f"Cleared ({row}, {col})")
            else:
                self._show_error(f"Cannot clear ({row}, {col}). Fixed cell or already empty.")
        except ValueError:
            self._show_error("Invalid input. Use: clear r c (both numbers)")
    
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
                # Prompt for save name (auto-generates if omitted)
                print("\nEnter a save name (leave blank to auto-generate with timestamp):")
                save_name = input("Save name: ").strip()
                
                try:
                    elapsed_now = int(time.time() - self.start_time)
                    self.persistence.save_game(
                        self.current_puzzle_name,
                        self.board,
                        elapsed_seconds=elapsed_now,
                        hints_used=self.hints_used,
                        hint_history=self.hint_history,
                        filename=save_name if save_name else None,
                    )
                    self._show_success("Game saved successfully!")
                except Exception as e:
                    self._show_error(f"Failed to save: {e}")
            elif choice == '3':
                self.state = GameState.MAIN_MENU
            else:
                self._show_error("Invalid choice!")
    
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
