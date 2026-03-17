"""Main file for starting the game"""

import os
import sys
import time

# Ensure the parent directory (main/) is on sys.path so 'game' is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.game import Game, GameState
from game.loader import PuzzleLoader


def main():
    # Get the main/ directory (parent of game/)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Set up paths
    puzzle_dir = os.path.join(base_dir, "puzzles")
    save_dir = os.path.join(base_dir, "saves")
    
    # Ensure puzzle directory exists
    if not os.path.exists(puzzle_dir):
        print(f"Error: Puzzle directory not found at {puzzle_dir}")
        sys.exit(1)
    
    # Create game and run
    game = Game(puzzle_dir=puzzle_dir, save_dir=save_dir)

    # Grading requirement: auto-load gradingboard.txt when present.
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # check game/, main/, and cwd in case the game is run from different directories
    gradingboard_candidates = [
        os.path.join(script_dir, "gradingboard.txt"),
        os.path.join(base_dir, "gradingboard.txt"),
        os.path.join(os.getcwd(), "gradingboard.txt"),
    ]
    gradingboard_path = next((p for p in gradingboard_candidates if os.path.exists(p)), None)  # first match, or None

    if gradingboard_path:
        try:
            game.board = PuzzleLoader.load_puzzle(gradingboard_path)
            game.current_puzzle_name = "gradingboard"
            game.start_time = time.time()
            game.hints_used = 0
            game.state = GameState.PLAYING
            print("Detected gradingboard.txt. Starting game with grading board.")
        except ValueError as e:
            print(f"Error loading gradingboard.txt: {e}")
            sys.exit(1)

    game.run()
    
    print("Game has exited. Thank you for playing.")


if __name__ == "__main__":
    main()
