"""Tests for src/hints.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.hints import HintSystem
from src.sudoku import SudokuBoard


class TestHints(unittest.TestCase):
    """Tests for HintSystem."""

    def _solved_sudoku_x_grid(self):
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
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem._get_naked_single(board)
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))

    def test_hidden_single_returns_correct_move(self):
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
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem.get_hint(board, "naked")
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))

    def test_get_hint_respects_hidden_selection(self):
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        initial[0][1] = 0
        initial[6][0] = 0
        board = SudokuBoard(initial)

        hint = HintSystem.get_hint(board, "hidden")
        self.assertIsNotNone(hint)
        row, col, value, _ = hint
        self.assertEqual((row, col, value), (1, 1, 1))

    def test_get_hint_returns_none_for_unknown_type(self):
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        self.assertIsNone(HintSystem.get_hint(board, "not-a-hint-type"))

    def test_hint_never_suggests_immediate_conflict(self):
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
        initial = self._solved_sudoku_x_grid()
        initial[0][0] = 0
        board = SudokuBoard(initial)

        self.assertIsNone(HintSystem.get_hint(board, "reveal"))
