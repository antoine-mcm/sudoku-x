"""Main game logic"""

from typing import List, Set, Tuple, Optional


class SudokuBoard:
    """Represents the puzzle board.
    Note: 
    Uses 1 as initial/base index (not 0) for rows and cols
    which keeps it in line with how users would interact with the code.
    """

    
    def __init__(self, initial_state: List[List[int]]):
        """
        Initialize the board.
        Args:
            initial_state: 9x9 grid where 0 represents empty cell, 1-9 are values
        """
        self.board = [row[:] for row in initial_state]  # Deep copy

        # tracked fixed cells by (row, col) tuples; was messy
        # # fixed_coords = set()
        # # for i in range(len(initial_state)):
        # #     for j in range(len(initial_state[i])):
        # #         if initial_state[i][j] != 0:
        # #             fixed_coords.add((i, j))
        # # self.fixed = fixed_coords

        self.fixed = [[initial_state[i][j] != 0 for j in range(9)] for i in range(9)]
        self.move_history = []  # Stack of (row, col, old_value) tuples
        
    def get_value(self, row: int, col: int) -> int:
        """Get value at position. Uses 1 as initial/base index (not 0) for rows and cols."""
        return self.board[row - 1][col - 1]
    
    def set_value(self, row: int, col: int, value: int) -> bool:
        """
        Set value at position. Uses 1 as initial/base index (not 0) for rows and cols.
        Returns True if valid and set, False if invalid or fixed cell.
        """
        # convert to 0-based internal index
        row_idx = row - 1
        col_idx = col - 1
        
        # Can't modify fixed cells
        if self.fixed[row_idx][col_idx]:
            return False
            
        # Value must be 1-9
        if not (1 <= value <= 9):
            return False
            
        # Check constraints
        if not self._is_valid_move(row_idx, col_idx, value):
            return False
            
        # Record move for undo
        old_value = self.board[row_idx][col_idx]
        self.move_history.append((row_idx, col_idx, old_value))
        self.board[row_idx][col_idx] = value
        # print(f"set ({row},{col}) = {value}")
        return True
    
    def clear_cell(self, row: int, col: int) -> bool:
        """Clear a cell (set to 0). Returns False if cell is fixed."""
        row_idx = row - 1
        col_idx = col - 1
        
        if self.fixed[row_idx][col_idx]:
            return False
            
        old_value = self.board[row_idx][col_idx]
        self.move_history.append((row_idx, col_idx, old_value))
        self.board[row_idx][col_idx] = 0
        # print(f"cleared ({row},{col})")
        return True
    
    def undo(self) -> bool:
        """Undo the last move. Returns False if no moves to undo."""
        if not self.move_history:
            return False
        
        row, col, old_value = self.move_history.pop()
        self.board[row][col] = old_value
        return True
    
    def _is_valid_move(self, row: int, col: int, value: int) -> bool:
        """Check if placing value at (row, col) is valid (doesn't violate constraints)."""

        # row_vals = [v for v in self.board[row] if v != 0]
        # col_vals = [self.board[i][col] for i in range(9) if self.board[i][col] != 0]
        # if value in row_vals or value in col_vals:
        #     return False
        # return True

        # Temporarily place value
        old_value = self.board[row][col]
        self.board[row][col] = value
        
        # Check all constraints
        valid = (
            self._is_row_valid(row) and
            self._is_column_valid(col) and
            self._is_box_valid(row, col) and
            self._are_diagonals_valid()
        )
        
        # Restore old value
        self.board[row][col] = old_value
        return valid
    
    def _is_row_valid(self, row: int) -> bool:
        """Check if row has no duplicate non-zero values."""
        values = [v for v in self.board[row] if v != 0]
        return len(values) == len(set(values))
    
    def _is_column_valid(self, col: int) -> bool:
        """Check if column has no duplicate non-zero values."""
        values = [self.board[i][col] for i in range(9) if self.board[i][col] != 0]
        return len(values) == len(set(values))
    
    def _is_box_valid(self, row: int, col: int) -> bool:
        """Check if 3x3 box has no duplicate non-zero values."""
        box_row, box_col = (row // 3) * 3, (col // 3) * 3  # top-left corner of the 3x3 box
        values = []
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if self.board[i][j] != 0:
                    values.append(self.board[i][j])
        return len(values) == len(set(values))
    
    def _are_diagonals_valid(self) -> bool:
        """Check if both main diagonals have no duplicates (Sudoku X constraint)."""
        # Top-left to bottom-right diagonal
        diag1 = [self.board[i][i] for i in range(9) if self.board[i][i] != 0]
        if len(diag1) != len(set(diag1)):
            return False
        
        # Top-right to bottom-left diagonal
        diag2 = [self.board[i][8 - i] for i in range(9) if self.board[i][8 - i] != 0]
        if len(diag2) != len(set(diag2)):
            return False
        
        return True
    
    def is_solved(self) -> bool:
        """Check if the puzzle is completely solved with all constraints satisfied."""
        # All cells must be filled
        if any(self.board[i][j] == 0 for i in range(9) for j in range(9)):
            return False
        
        # Check all rows, columns, boxes
        for i in range(9):
            if not self._is_row_valid(i) or not self._is_column_valid(i):
                return False
        
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                if not self._is_box_valid(box_row, box_col):
                    return False
        
        # Check diagonals
        return self._are_diagonals_valid()
    
    def get_candidates(self, row: int, col: int) -> Set[int]:
        """Get possible values for an empty cell. Uses 1 as initial/base index (not 0) for rows and cols."""
        row_idx = row - 1
        col_idx = col - 1
        
        # Can't get candidates for fixed or filled cells
        if self.board[row_idx][col_idx] != 0:
            return set()
        
        candidates = set(range(1, 10))  # start with all digits, eliminate by constraints below

        # Remove values in the same row
        for val in self.board[row_idx]:
            candidates.discard(val)
        
        # Remove values in the same column
        for i in range(9):
            candidates.discard(self.board[i][col_idx])
        
        # Remove values in the same 3x3 box
        box_row, box_col = (row_idx // 3) * 3, (col_idx // 3) * 3  # top-left corner of the containing box
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                candidates.discard(self.board[i][j])
        
        # Remove values on the same diagonals (Sudoku X constraint)
        if row_idx == col_idx:  # On main diagonal
            for i in range(9):
                candidates.discard(self.board[i][i])
        
        if row_idx + col_idx == 8:  # On anti-diagonal
            for i in range(9):
                candidates.discard(self.board[i][8 - i])
        
        return candidates
    
    def get_all_candidates(self) -> dict:
        """Get candidates for all empty cells. Returns {(row, col): {candidates}}."""
        result = {}  # (row, col) -> set of valid digits
        for row in range(1, 10):
            for col in range(1, 10):
                if self.get_value(row, col) == 0:
                    candidates = self.get_candidates(row, col)
                    if candidates:
                        result[(row, col)] = candidates
        return result
    
    def copy(self) -> 'SudokuBoard':
        """Return a deep copy of the board."""
        new_board = SudokuBoard([[0] * 9 for _ in range(9)])
        new_board.board = [row[:] for row in self.board]
        new_board.fixed = [row[:] for row in self.fixed]
        new_board.move_history = self.move_history[:]  # independent copy so undo doesn't affect original
        return new_board
