"""Tests for src/sudoku.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.sudoku import SudokuBoard


class TestSudoku(unittest.TestCase):
    """Tests for SudokuBoard constraint checking."""

    def test_create_board_empty(self):
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        self.assertEqual(board.get_value(1, 1), 0)

    def test_set_cell_valid(self):
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        self.assertTrue(board.set_value(1, 1, 1))
        self.assertEqual(board.get_value(1, 1), 1)

    def test_dupe_row(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.set_value(1, 2, 1))

    def test_dupe_col(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.set_value(2, 1, 1))

    def test_prevent_duplicate_in_box(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.set_value(2, 2, 1))

    def test_dupe_x_down(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.set_value(5, 5, 1))

    def test_dupe_x_up(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][8] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.set_value(5, 5, 1))

    def test_clear_cell(self):
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        board.set_value(1, 1, 5)
        self.assertTrue(board.clear_cell(1, 1))
        self.assertEqual(board.get_value(1, 1), 0)

    def test_clear_cell_fixed(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.clear_cell(1, 1))

    def test_undo(self):
        initial = [[0] * 9 for _ in range(9)]
        board = SudokuBoard(initial)
        board.set_value(1, 1, 5)
        board.set_value(1, 2, 3)
        self.assertTrue(board.undo())
        self.assertEqual(board.get_value(1, 2), 0)
        self.assertEqual(board.get_value(1, 1), 5)

    def test_get_candidates(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        initial[1][1] = 2
        board = SudokuBoard(initial)
        candidates = board.get_candidates(1, 2)
        self.assertNotIn(1, candidates)
        self.assertNotIn(2, candidates)
        self.assertTrue(len(candidates) > 0)

    def test_is_solved(self):
        initial = [[0] * 9 for _ in range(9)]
        initial[0][0] = 1
        board = SudokuBoard(initial)
        self.assertFalse(board.is_solved())
