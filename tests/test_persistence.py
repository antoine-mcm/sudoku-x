"""Tests for src/persistence.py."""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.persistence import Persistence
from src.sudoku import SudokuBoard


class TestPersistence(unittest.TestCase):
    """Tests for save/load persistence details."""

    def setUp(self):
        self.save_dir = tempfile.mkdtemp(prefix="sudoku_save_")

    def tearDown(self):
        shutil.rmtree(self.save_dir)

    def test_save_and_load_preserves_hint_history(self):
        board = SudokuBoard([[0] * 9 for _ in range(9)])
        persistence = Persistence(self.save_dir)
        hint_history = [
            {
                "type": "Naked Single",
                "row": 1,
                "col": 1,
                "value": 5,
                "explanation": "Cell (1, 1) has only one possible value: 5",
            }
        ]

        persistence.save_game(
            "test_puzzle",
            board,
            elapsed_seconds=42,
            hints_used=1,
            hint_history=hint_history,
            filename="hint_history_test.json",
        )

        puzzle_name, loaded_board, elapsed_seconds, hints_used, loaded_history = persistence.load_game(
            "hint_history_test.json"
        )

        self.assertEqual(puzzle_name, "test_puzzle")
        self.assertEqual(elapsed_seconds, 42)
        self.assertEqual(hints_used, 1)
        self.assertEqual(loaded_history, hint_history)
        self.assertEqual(loaded_board.get_value(1, 1), 0)
