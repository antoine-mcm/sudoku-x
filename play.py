#!/usr/bin/env python3
"""Quick start script for Sudoku X game."""

import os
import sys
import subprocess

def main():
    """Launch the Sudoku X game."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    try:
        # Try to run the game
        subprocess.run([sys.executable, "game/main.py"], check=False)
    except Exception as e:
        print(f"Error running game: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're in the 'main' directory")
        print("2. Make sure Python 3.6+ is installed")
        print("3. Try running: python game/main.py")


if __name__ == "__main__":
    main()
