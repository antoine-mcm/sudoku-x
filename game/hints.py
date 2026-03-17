"""Hint system for Sudoku X."""

from typing import List, Optional, Tuple
from game.sudoku import SudokuBoard


class HintSystem:
    """Generate hints for Sudoku X puzzles."""

    HINT_TYPES = {
        "naked": "Naked Single",
        "hidden": "Hidden Single",
        "auto": "Any Valid Hint",
    }
    
    @staticmethod
    def get_hint(board: SudokuBoard, hint_type: str = "auto") -> Optional[Tuple[int, int, int, str]]:
        """
        Get a hint for the puzzle.
        
        Returns:
            Tuple of (row, col, value, explanation) or None if no hint available
            Uses 1 as initial/base index (not 0) for rows and cols
        """
        normalized_type = hint_type.strip().lower()

        if normalized_type == "naked":
            return HintSystem._get_naked_single(board)

        if normalized_type == "hidden":
            return HintSystem._get_hidden_single(board)

        if normalized_type != "auto":
            return None

        # Strategy 1: Naked single (cell with only one candidate)
        hint = HintSystem._get_naked_single(board)
        if hint:
            return hint
        
        # Strategy 2: Hidden single (value that can only go in one place)
        hint = HintSystem._get_hidden_single(board)
        if hint:
            return hint
        
        # No solver fallback: this project uses logic-only hints
        return None
    
    @staticmethod
    def _get_naked_single(board: SudokuBoard) -> Optional[Tuple[int, int, int, str]]:
        """Find a cell with exactly one candidate."""

        # for col in range(1, 10):
        #     for row in range(1, 10):
        
        # for each column in each row, check if empty and only one candidate
        for row in range(1, 10):
            for col in range(1, 10):
                if board.get_value(row, col) == 0:
                    candidates = board.get_candidates(row, col)
                    if len(candidates) == 1:
                        value = candidates.pop()  # only one candidate, forced move
                        blocked = HintSystem._blocked_digits_for_cell(board, row, col)
                        # keep explanation readable in one console line
                        blocked_text = "; ".join(blocked[:4]) if blocked else "other digits are blocked by Sudoku X constraints"
                        explanation = (
                            f"Naked single at ({row}, {col}): only {value} fits. "
                            f"Blocked digits: {blocked_text}."
                        )
                        return (row, col, value, explanation)
        
        return None
    
    @staticmethod
    def _get_hidden_single(board: SudokuBoard) -> Optional[Tuple[int, int, int, str]]:
        """Find a value that can only go in one place in a row/column/box/diagonal."""
        # Check rows
        for row in range(1, 10):
            for value in range(1, 10):
                if HintSystem._value_in_row(board, row, value):
                    continue  # already placed in this row
                # Find empty cells in this row where value can go
                valid_cols = []
                for col in range(1, 10):
                    if board.get_value(row, col) == 0:
                        candidates = board.get_candidates(row, col)
                        if value in candidates:
                            valid_cols.append(col)
                
                if len(valid_cols) == 1:
                    col = valid_cols[0]
                    blocked = HintSystem._blocked_cells_in_row(board, row, value, col)
                    # keep first few concrete blockers, avoid wall of text
                    blocked_text = "; ".join(blocked[:3]) if blocked else "all other open cells in this row reject it by constraints"
                    explanation = (
                        f"Hidden single in row {row}: value {value} can only go at column {col}. "
                        f"Other cells are blocked: {blocked_text}."
                    )
                    return (row, col, value, explanation)
        
        # Check columns
        for col in range(1, 10):
            for value in range(1, 10):
                if HintSystem._value_in_col(board, col, value):
                    continue  # already placed in this column
                # Find empty cells in this column where value can go
                valid_rows = []
                for row in range(1, 10):
                    if board.get_value(row, col) == 0:
                        candidates = board.get_candidates(row, col)
                        if value in candidates:
                            valid_rows.append(row)
                
                if len(valid_rows) == 1:
                    row = valid_rows[0]
                    blocked = HintSystem._blocked_cells_in_col(board, col, value, row)
                    # keep first few concrete blockers, avoid wall of text
                    blocked_text = "; ".join(blocked[:3]) if blocked else "all other open cells in this column reject it by constraints"
                    explanation = (
                        f"Hidden single in column {col}: value {value} can only go at row {row}. "
                        f"Other cells are blocked: {blocked_text}."
                    )
                    return (row, col, value, explanation)
        
        # Check boxes
        for box_row in range(1, 10, 3):
            for box_col in range(1, 10, 3):
                for value in range(1, 10):
                    if HintSystem._value_in_box(board, box_row, box_col, value):
                        continue  # already placed in this box
                    # Find empty cells in this box where value can go
                    valid_positions = []
                    for i in range(box_row, box_row + 3):
                        for j in range(box_col, box_col + 3):
                            if board.get_value(i, j) == 0:
                                candidates = board.get_candidates(i, j)
                                if value in candidates:
                                    valid_positions.append((i, j))
                    
                    if len(valid_positions) == 1:
                        row, col = valid_positions[0]
                        blocked = HintSystem._blocked_cells_in_box(board, box_row, box_col, value, row, col)
                        # keep first few concrete blockers, avoid wall of text
                        blocked_text = "; ".join(blocked[:3]) if blocked else "all other open cells in this box reject it by constraints"
                        explanation = (
                            f"Hidden single in box ({box_row}-{box_row+2}, {box_col}-{box_col+2}): "
                            f"value {value} can only go at ({row}, {col}). "
                            f"Other cells are blocked: {blocked_text}."
                        )
                        return (row, col, value, explanation)
        
        # Check diagonals (Sudoku X)
        # Main diagonal
        for value in range(1, 10):
            if HintSystem._value_in_diagonal(board, True, value):
                continue
            valid_positions = []
            for i in range(1, 10):
                if board.get_value(i, i) == 0:
                    candidates = board.get_candidates(i, i)
                    if value in candidates:
                        valid_positions.append((i, i))
            
            if len(valid_positions) == 1:
                row, col = valid_positions[0]
                blocked = HintSystem._blocked_cells_in_main_diagonal(board, value, row)
                # keep first few concrete blockers, avoid wall of text
                blocked_text = "; ".join(blocked[:3]) if blocked else "all other main-diagonal empties reject it by constraints"
                explanation = (
                    f"Hidden single on main diagonal: value {value} can only go at ({row}, {col}). "
                    f"Other diagonal cells are blocked: {blocked_text}."
                )
                return (row, col, value, explanation)
        
        # Anti-diagonal
        for value in range(1, 10):
            if HintSystem._value_in_antidiagonal(board, value):
                continue
            valid_positions = []
            for i in range(1, 10):
                j = 9 - i + 1  # 1-based anti-diagonal column
                if board.get_value(i, j) == 0:
                    candidates = board.get_candidates(i, j)
                    if value in candidates:
                        valid_positions.append((i, j))
            
            if len(valid_positions) == 1:
                row, col = valid_positions[0]
                blocked = HintSystem._blocked_cells_in_anti_diagonal(board, value, row, col)
                # keep first few concrete blockers, avoid wall of text
                blocked_text = "; ".join(blocked[:3]) if blocked else "all other anti-diagonal empties reject it by constraints"
                explanation = (
                    f"Hidden single on anti-diagonal: value {value} can only go at ({row}, {col}). "
                    f"Other diagonal cells are blocked: {blocked_text}."
                )
                return (row, col, value, explanation)
        
        return None
    
    @staticmethod
    def _blocked_reason_for_value(board: SudokuBoard, row: int, col: int, value: int) -> str:
        """Return one concrete reason why value cannot be placed at (row, col)."""
        for other_col in range(1, 10):
            if other_col != col and board.get_value(row, other_col) == value:
                return f"row {row} already has {value} at ({row}, {other_col})"

        for other_row in range(1, 10):
            if other_row != row and board.get_value(other_row, col) == value:
                return f"column {col} already has {value} at ({other_row}, {col})"

        # top-left corner of this 3x3 box (1-based indexing)
        box_row = ((row - 1) // 3) * 3 + 1
        box_col = ((col - 1) // 3) * 3 + 1
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if (r != row or c != col) and board.get_value(r, c) == value:
                    return (
                        f"box ({box_row}-{box_row+2}, {box_col}-{box_col+2}) "
                        f"already has {value} at ({r}, {c})"
                    )

        if row == col:
            for i in range(1, 10):
                if i != row and board.get_value(i, i) == value:
                    return f"main diagonal already has {value} at ({i}, {i})"

        if row + col == 10:
            for i in range(1, 10):
                j = 10 - i
                if i != row and board.get_value(i, j) == value:
                    return f"anti-diagonal already has {value} at ({i}, {j})"

        # normally not reached, but keeps fallback text explicit
        return f"{value} is not a valid candidate at ({row}, {col})"

    @staticmethod
    def _blocked_digits_for_cell(board: SudokuBoard, row: int, col: int) -> List[str]:
        """Explain why non-candidate digits are blocked for one cell."""
        candidates = board.get_candidates(row, col)
        details = []
        for value in range(1, 10):
            if value not in candidates:
                reason = HintSystem._blocked_reason_for_value(board, row, col, value)
                details.append(f"{value} blocked: {reason}")
        return details

    @staticmethod
    def _blocked_cells_in_row(board: SudokuBoard, row: int, value: int, target_col: int) -> List[str]:
        """Explain why value cannot go in other row cells."""
        details = []
        for col in range(1, 10):
            if col == target_col or board.get_value(row, col) != 0:
                continue
            if value not in board.get_candidates(row, col):
                reason = HintSystem._blocked_reason_for_value(board, row, col, value)
                details.append(f"({row}, {col}) blocked because {reason}")
        return details

    @staticmethod
    def _blocked_cells_in_col(board: SudokuBoard, col: int, value: int, target_row: int) -> List[str]:
        """Explain why value cannot go in other column cells."""
        details = []
        for row in range(1, 10):
            if row == target_row or board.get_value(row, col) != 0:
                continue
            if value not in board.get_candidates(row, col):
                reason = HintSystem._blocked_reason_for_value(board, row, col, value)
                details.append(f"({row}, {col}) blocked because {reason}")
        return details

    @staticmethod
    def _blocked_cells_in_box(
        board: SudokuBoard,
        box_row: int,
        box_col: int,
        value: int,
        target_row: int,
        target_col: int,
    ) -> List[str]:
        """Explain why value cannot go in other box cells."""
        details = []
        for row in range(box_row, box_row + 3):
            for col in range(box_col, box_col + 3):
                if (row == target_row and col == target_col) or board.get_value(row, col) != 0:
                    continue
                if value not in board.get_candidates(row, col):
                    reason = HintSystem._blocked_reason_for_value(board, row, col, value)
                    details.append(f"({row}, {col}) blocked because {reason}")
        return details

    @staticmethod
    def _blocked_cells_in_main_diagonal(board: SudokuBoard, value: int, target_row: int) -> List[str]:
        """Explain why value cannot go in other main-diagonal cells."""
        details = []
        for row in range(1, 10):
            if row == target_row or board.get_value(row, row) != 0:
                continue
            if value not in board.get_candidates(row, row):
                reason = HintSystem._blocked_reason_for_value(board, row, row, value)
                details.append(f"({row}, {row}) blocked because {reason}")
        return details

    @staticmethod
    def _blocked_cells_in_anti_diagonal(
        board: SudokuBoard, value: int, target_row: int, target_col: int
    ) -> List[str]:
        """Explain why value cannot go in other anti-diagonal cells."""
        details = []
        for row in range(1, 10):
            col = 10 - row
            if (row == target_row and col == target_col) or board.get_value(row, col) != 0:
                continue
            if value not in board.get_candidates(row, col):
                reason = HintSystem._blocked_reason_for_value(board, row, col, value)
                details.append(f"({row}, {col}) blocked because {reason}")
        return details
    
    @staticmethod
    def _value_in_row(board: SudokuBoard, row: int, value: int) -> bool:
        """Check if value already exists in row."""
        for col in range(1, 10):
            if board.get_value(row, col) == value:
                return True
        return False
    
    @staticmethod
    def _value_in_col(board: SudokuBoard, col: int, value: int) -> bool:
        """Check if value already exists in column."""
        for row in range(1, 10):
            if board.get_value(row, col) == value:
                return True
        return False
    
    @staticmethod
    def _value_in_box(board: SudokuBoard, box_row: int, box_col: int, value: int) -> bool:
        """Check if value already exists in 3x3 box."""
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if board.get_value(i, j) == value:
                    return True
        return False
    
    @staticmethod
    def _value_in_diagonal(board: SudokuBoard, is_main: bool, value: int) -> bool:
        """Check if value already exists in diagonal."""
        if is_main:
            for i in range(1, 10):
                if board.get_value(i, i) == value:
                    return True
        return False
    
    @staticmethod
    def _value_in_antidiagonal(board: SudokuBoard, value: int) -> bool:
        """Check if value already exists in anti-diagonal."""
        for i in range(1, 10):
            j = 9 - i + 1  # 1-based anti-diagonal column
            if board.get_value(i, j) == value:
                return True
        return False
