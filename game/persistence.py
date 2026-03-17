"""Save and load game state."""

import json
import os
from datetime import datetime
from typing import Optional, Dict, List
from game.sudoku import SudokuBoard


class GameState:
    """Represents saved game state."""
    
    def __init__(self, puzzle_name: str, board_state: List[List[int]], 
                 fixed_cells: List[List[bool]], elapsed_seconds: int = 0,
                 hints_used: int = 0, hint_history: List[dict] = None,
                 timestamp: str = None):
        self.puzzle_name = puzzle_name
        self.board_state = board_state
        self.fixed_cells = fixed_cells
        self.elapsed_seconds = elapsed_seconds
        self.hints_used = hints_used
        self.hint_history = hint_history or []
        self.timestamp = timestamp or datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for saving game state as JSON."""
        return {
            'puzzle_name': self.puzzle_name,
            'board_state': self.board_state,
            'fixed_cells': self.fixed_cells,
            'elapsed_seconds': self.elapsed_seconds,
            'hints_used': self.hints_used,
            'hint_history': self.hint_history,
            'timestamp': self.timestamp
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'GameState':
        """Create GameState from dictionary."""
        return GameState(
            puzzle_name=data['puzzle_name'],
            board_state=data['board_state'],
            fixed_cells=data['fixed_cells'],
            elapsed_seconds=data.get('elapsed_seconds', 0),
            hints_used=data.get('hints_used', 0),
            hint_history=data.get('hint_history', []),
            timestamp=data['timestamp']
        )


class Persistence:
    """Handle saving and loading game state."""
    
    def __init__(self, save_dir: str = "saves"):
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)  # create directory if it doesn't exist yet
        self.stats_file = os.path.join(save_dir, "stats.json")
    
    def save_game(self, puzzle_name: str, board: SudokuBoard,
                  elapsed_seconds: int = 0, hints_used: int = 0,
                  hint_history: List[dict] = None,
                  filename: str = None) -> str:
        """
        Save a game state.
        
        Args:
            puzzle_name: Name of the puzzle
            board: SudokuBoard instance
            filename: Optional custom filename (default: auto-generated)
            
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"save_{puzzle_name}_{timestamp}.json"  # auto-generated timestamp filename
        
        filepath = os.path.join(self.save_dir, filename)
        
        game_state = GameState(
            puzzle_name=puzzle_name,
            board_state=board.board,
            fixed_cells=board.fixed,
            elapsed_seconds=elapsed_seconds,
            hints_used=hints_used,
            hint_history=hint_history
        )
        
        with open(filepath, 'w') as f:
            json.dump(game_state.to_dict(), f, indent=2)
        
        return filepath
    
    def load_game(self, filename: str) -> tuple:
        """
        Load a saved game.
        
        Args:
            filename: Name of save file
            
        Returns:
            Tuple of (puzzle_name, SudokuBoard, elapsed_seconds, hints_used, hint_history)
        """
        filepath = os.path.join(self.save_dir, filename)
        
        if not os.path.exists(filepath):
            raise ValueError(f"Save file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        game_state = GameState.from_dict(data)
        
        # Reconstruct the board
        board = SudokuBoard(game_state.board_state)
        board.fixed = game_state.fixed_cells  # restore fixed cells; SudokuBoard re-computes them from board_state on init
        
        return (
            game_state.puzzle_name,
            board,
            game_state.elapsed_seconds,
            game_state.hints_used,
            game_state.hint_history,
        )
    
    def get_saved_games(self) -> List[Dict]:
        """Get list of all saved games."""
        saved_games = []
        
        if not os.path.exists(self.save_dir):
            return saved_games
        
        for filename in sorted(os.listdir(self.save_dir)):
            if filename.endswith('.json') and filename != 'stats.json':  # exclude stats file from save list
                filepath = os.path.join(self.save_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    game_state = GameState.from_dict(data)
                    saved_games.append({
                        'filename': filename,
                        'puzzle_name': game_state.puzzle_name,
                        'timestamp': game_state.timestamp
                    })
                except Exception as e:
                    print(f"Error reading save file {filename}: {e}")
        
        return saved_games
    
    def delete_save(self, filename: str) -> bool:
        """Delete a saved game. Returns True if successful."""
        filepath = os.path.join(self.save_dir, filename)
        
        if not os.path.exists(filepath):
            return False
        
        try:
            os.remove(filepath)
            return True
        except Exception as e:
            print(f"Error deleting save file: {e}")
            return False
    
    def save_stats(self, stats: Dict) -> None:
        """Save game statistics."""
        with open(self.stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
    
    def load_stats(self) -> Dict:
        """Load game statistics. Returns empty dict if no stats file."""
        if not os.path.exists(self.stats_file):
            return {}
        
        try:
            with open(self.stats_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading stats: {e}")
            return {}
    
    def update_stats(self, puzzle_name: str, time_taken: float, 
                    hints_used: int = 0) -> None:
        """Update statistics for a completed puzzle."""
        stats = self.load_stats()
        
        if 'puzzles' not in stats:
            stats['puzzles'] = {}
        
        if puzzle_name not in stats['puzzles']:
            stats['puzzles'][puzzle_name] = {
                'completed': 0,
                'best_time': None,
                'total_hints': 0
            }
        
        puzzle_stats = stats['puzzles'][puzzle_name]
        puzzle_stats['completed'] += 1
        puzzle_stats['total_hints'] += hints_used
        
        if puzzle_stats['best_time'] is None or time_taken < puzzle_stats['best_time']:  # first completion or new personal best
            puzzle_stats['best_time'] = time_taken
        
        self.save_stats(stats)
