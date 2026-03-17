"""Puzzle loading and validation."""

import os
from typing import List, Tuple
from game.sudoku import SudokuBoard


class PuzzleLoader:
    """Load and validate Sudoku X puzzles from files."""
    
    @staticmethod
    def load_puzzle(filepath: str) -> SudokuBoard:
        """
        Load a puzzle from a file.
        File format: 9 lines, each with 9 characters (1-9 or .)
        
        Args:
            filepath: Path to puzzle file
            
        Returns:
            SudokuBoard instance
            
        Raises:
            ValueError: If puzzle is invalid
        """
        if not os.path.exists(filepath):
            raise ValueError(f"Puzzle file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            lines = f.readlines()

        # strip whitespace, discard blank lines
        lines = [line.strip() for line in lines if line.strip()]
        
        if len(lines) != 9:
            raise ValueError(f"Puzzle must have exactly 9 rows, got {len(lines)}")
        
        board = []
        for i, line in enumerate(lines):
            if len(line) != 9:
                raise ValueError(f"Row {i + 1} has {len(line)} characters, expected 9")
            
            row = []
            for j, char in enumerate(line):
                if char == '.':
                    row.append(0)
                elif char.isdigit() and 1 <= int(char) <= 9:
                    row.append(int(char))
                else:
                    raise ValueError(f"Invalid character '{char}' at row {i + 1}, col {j + 1}")
            
            board.append(row)
        
        # Validate the initial puzzle state
        # print(f"Loaded {len(board)}x{len(board[0])} board from {filepath}")
        puzzle = SudokuBoard(board)
        PuzzleLoader._validate_initial_state(puzzle)
        
        return puzzle
    
    @staticmethod
    def _validate_initial_state(board: SudokuBoard) -> None:
        """Validate that the initial puzzle doesn't violate Sudoku X rules."""
        # Check rows
        for i in range(9):
            values = [board.board[i][j] for j in range(9) if board.board[i][j] != 0]
            if len(values) != len(set(values)):
                raise ValueError(f"Row {i + 1} has duplicate values")
        
        # Check columns
        for j in range(9):
            values = [board.board[i][j] for i in range(9) if board.board[i][j] != 0]
            if len(values) != len(set(values)):
                raise ValueError(f"Column {j + 1} has duplicate values")
        
        # Check 3x3 boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                values = []
                for i in range(box_row, box_row + 3):
                    for j in range(box_col, box_col + 3):
                        if board.board[i][j] != 0:
                            values.append(board.board[i][j])
                if len(values) != len(set(values)):
                    raise ValueError(f"3x3 box at ({box_row}, {box_col}) has duplicate values")
        
        # Check diagonals (Sudoku X)
        diag1 = [board.board[i][i] for i in range(9) if board.board[i][i] != 0]
        if len(diag1) != len(set(diag1)):
            raise ValueError("Main diagonal has duplicate values")
        
        diag2 = [board.board[i][8 - i] for i in range(9) if board.board[i][8 - i] != 0]
        if len(diag2) != len(set(diag2)):
            raise ValueError("Anti-diagonal has duplicate values")
    
    @staticmethod
    def get_available_puzzles(puzzle_dir: str) -> List[Tuple[str, str]]:
        """
        Get list of available puzzles.
        
        Args:
            puzzle_dir: Directory containing puzzle files
            
        Returns:
            List of (filename, display_name) tuples
        """
        if not os.path.exists(puzzle_dir):
            return []
        
        puzzles = []
        for filename in sorted(os.listdir(puzzle_dir)):
            if filename.endswith('.txt'):
                filepath = os.path.join(puzzle_dir, filename)
                # strip .txt, replace underscores with spaces, capitalize
                display_name = filename[:-4].replace('_', ' ').title()
                puzzles.append((filename, display_name))
        
        return puzzles
