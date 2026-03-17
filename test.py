"""Tests for Sudoku X game logic."""

import unittest # Part of standard Python library for unit testing
import os
import sys
import tempfile
import shutil

# Add main/ to path so 'game' is importable
sys.path.insert(0, os.path.dirname(__file__))

from game.sudoku import SudokuBoard
from game.loader import PuzzleLoader
from game.hints import HintSystem
from game.persistence import Persistence


class TestSudoku(unittest.TestCase):
    """Tests for SudokuBoard constraint checking."""
    
    def test_create_board_empty(self):
        """Test creating an empty board."""
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        self.assertEqual(board.get_value(1, 1), 0)
    
    def test_set_cell_valid(self):
        """Test setting a valid value."""
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        
        # Should be able to set 1 at (1,1) in empty board
        self.assertTrue(board.set_value(1, 1, 1))
        self.assertEqual(board.get_value(1, 1), 1)
    
    def test_dupe_row(self):
        """Test that duplicate values in a row are prevented."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        
        # Should not be able to set another 1 in row 1
        self.assertFalse(board.set_value(1, 2, 1))
    
    def test_dupe_col(self):
        """Test that duplicate values in a column are prevented."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        
        # Should not be able to set another 1 in column 1
        self.assertFalse(board.set_value(2, 1, 1))
    
    def test_prevent_duplicate_in_box(self):
        """Test that duplicate values in a 3x3 box are prevented."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        
        # Should not be able to set another 1 in the same 3x3 box
        self.assertFalse(board.set_value(2, 2, 1))
    
    def test_dupe_x_down(self):
        """Test that duplicates on the top-left to bottom-right diagonal are prevented."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1  # Set (1,1) to 1
        board = SudokuBoard(initial)
        
        # Should not be able to set another 1 on the main diagonal
        self.assertFalse(board.set_value(5, 5, 1))
    
    def test_dupe_x_up(self):
        """Test that duplicates on the bottom-left to top-right diagonal are prevented."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][8] = 1  # Set (1,9) to 1
        board = SudokuBoard(initial)
        
        # Should not be able to set another 1 on the anti-diagonal
        self.assertFalse(board.set_value(5, 5, 1))
    
    def test_clear_cell(self):
        """Test clearing a cell."""
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        board.set_value(1, 1, 5)
        
        self.assertTrue(board.clear_cell(1, 1))
        self.assertEqual(board.get_value(1, 1), 0)
    
    def test_clear_cell_fixed(self):
        """Test that fixed cells cannot be cleared."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1  # Fixed cell
        board = SudokuBoard(initial)
        
        self.assertFalse(board.clear_cell(1, 1))
    
    def test_undo(self):
        """Test undoing the last move."""
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        board.set_value(1, 1, 5)
        board.set_value(1, 2, 3)
        
        self.assertTrue(board.undo())
        self.assertEqual(board.get_value(1, 2), 0)
        self.assertEqual(board.get_value(1, 1), 5)
    
    def test_get_candidates(self):
        """Test getting valid values for a cell."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        initial[1][1] = 2
        board = SudokuBoard(initial)
        
        candidates = board.get_candidates(1, 2)
        # Should not include 1 (in row) or 2 (in column)
        self.assertNotIn(1, candidates)
        self.assertNotIn(2, candidates)
        self.assertTrue(len(candidates) > 0)
    
    def test_is_solved(self):
        """Test puzzle solving detection."""
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        
        # Board is not solved while incomplete
        self.assertFalse(board.is_solved())


class TestLoader(unittest.TestCase):
    """Tests for PuzzleLoader."""
    
    def setup(self):
        """Create temporary puzzle files for testing."""
        self.test_dir = "test_puzzles"
        os.makedirs(self.test_dir, exist_ok=True)

    def clean(self):
        """Clean up test files."""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def setUp(self):
        self.setup()

    def tearDown(self):
        self.clean()
    
    def test_load_valid(self):
        """Test loading a valid puzzle."""
        puzzle_content = """53..7....
6..195...
.98....6.
8...6..3.
4..8.3..1
7...2...6
.6....28.
...419..5
....8..79
"""
        filepath = os.path.join(self.test_dir, "test.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)
        
        board = PuzzleLoader.load_puzzle(filepath)
        self.assertEqual(board.get_value(1, 1), 5)
        self.assertEqual(board.get_value(1, 2), 3)
        self.assertEqual(board.get_value(1, 3), 0)
    
    def test_load_invalid_dim(self):
        """Test that puzzles with wrong dimensions are rejected."""
        puzzle_content = """53..7....
6..195...
.98....6.
"""
        filepath = os.path.join(self.test_dir, "invalid.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)
        
        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)
    
    def test_load_invalid_chars(self):
        """Test that invalid characters are rejected."""
        puzzle_content = """53..7....
6..195...
.98....6.
8...6..3.
4..8.3..1
7...2...6
.6....28.
...419..5
....8..7X
"""
        filepath = os.path.join(self.test_dir, "invalid_char.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)
        
        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_row_rejected(self):
        """Test illegal givens in a row are rejected."""
        puzzle_content = """55.......
.........
.........
.........
.........
.........
.........
.........
.........
"""
        filepath = os.path.join(self.test_dir, "invalid_row.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_column_rejected(self):
        """Test illegal givens in a column are rejected."""
        puzzle_content = """5........
5........
.........
.........
.........
.........
.........
.........
.........
"""
        filepath = os.path.join(self.test_dir, "invalid_col.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_box_rejected(self):
        """Test illegal givens in a 3x3 box are rejected."""
        puzzle_content = """5........
.5.......
.........
.........
.........
.........
.........
.........
.........
"""
        filepath = os.path.join(self.test_dir, "invalid_box.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_diagonal_rejected(self):
        """Test illegal givens on diagonal are rejected."""
        puzzle_content = """5........
.........
.........
.........
....5....
.........
.........
.........
.........
"""
        filepath = os.path.join(self.test_dir, "invalid_diag.txt")
        with open(filepath, 'w') as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)


class TestHints(unittest.TestCase):
    """Tests for HintSystem."""

    def _solved_sudoku_x_grid(self):
        """Return a valid solved Sudoku X grid for deterministic hint tests."""
        return [
            [1, 2, 3, 4, 5, 6, 7, 8, 9],
            [4, 5, 6, 7, 8, 9, 1, 2, 3],
            [7, 8, 9, 1, 2, 3, 4, 5, 6],
            [9, 3, 5, 2, 4, 1, 8, 6, 7],
            [6, 1, 7, 5, 3, 8, 2, 9, 4],
            [8, 4, 2, 6, 9, 7, 5, 3, 1],
            [2, 9, 8, 3, 1, 4, 6, 7, 5],
            [3, 7, 1, 8, 6, 5, 9, 4, 2],
            [5, 6, 4, 9, 7, 2, 3, 1, 8],
        ]
    
    def test_naked_single(self):
        """Test naked single hint detection."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem._get_naked_single(board)
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))

    def test_hidden_single_returns_correct_move(self):
        """Test hidden single returns a move that is immediately valid."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        initial[0][1] = 0
        initial[6][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem._get_hidden_single(board)
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))
        self.assertTrue(board.set_value(row, col, value))

    def test_get_hint_respects_naked_selection(self):
        """Requesting a naked single should return only the naked single strategy."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem.get_hint(board, 'naked')
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))

    def test_get_hint_respects_hidden_selection(self):
        """Requesting a hidden single should not fall back to another hint type."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        initial[0][1] = 0
        initial[6][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem.get_hint(board, 'hidden')
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))

    def test_get_hint_returns_none_for_unknown_type(self):
        """Unknown hint type requests should not fall back to another strategy."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        self.assertIsNone(HintSystem.get_hint(board, 'not-a-hint-type'))

    def test_hint_never_suggests_immediate_conflict(self):
        """Hint suggestion must be placeable without violating constraints."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        initial[0][1] = 0
        board = SudokuBoard(initial)

        hint = HintSystem.get_hint(board)
        self.assertIsNotNone(hint)
        row, col, value, _ = hint

        board_copy = board.copy()
        self.assertTrue(board_copy.set_value(row, col, value))

    def test_reveal_hint_type_is_not_supported(self):
        """Reveal requests should return None in logic-only hint mode."""
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        self.assertIsNone(HintSystem.get_hint(board, 'reveal'))


class TestPersistence(unittest.TestCase):
    """Tests for save/load persistence details."""

    def setUp(self):
        self.save_dir = tempfile.mkdtemp(prefix="sudoku_save_")

    def tearDown(self):
        shutil.rmtree(self.save_dir)

    def test_save_and_load_preserves_hint_history(self):
        """Saved games should retain prior hints for later review."""
        board = SudokuBoard([[0] * 9 for _ in range(9)])
        persistence = Persistence(self.save_dir)
        hint_history = [
            {
                'type': 'Naked Single',
                'row': 1,
                'col': 1,
                'value': 5,
                'explanation': 'Cell (1, 1) has only one possible value: 5',
            }
        ]

        persistence.save_game(
            'test_puzzle',
            board,
            elapsed_seconds=42,
            hints_used=1,
            hint_history=hint_history,
            filename='hint_history_test.json',
        )

        puzzle_name, loaded_board, elapsed_seconds, hints_used, loaded_history = persistence.load_game(
            'hint_history_test.json'
        )

        self.assertEqual(puzzle_name, 'test_puzzle')
        self.assertEqual(elapsed_seconds, 42)
        self.assertEqual(hints_used, 1)
        self.assertEqual(loaded_history, hint_history)
        self.assertEqual(loaded_board.get_value(1, 1), 0)


if __name__ == '__main__':
    unittest.main()
