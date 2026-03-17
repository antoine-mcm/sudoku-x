"""Tests for src/loader.py."""

import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.loader import PuzzleLoader


class TestLoader(unittest.TestCase):
    """Tests for PuzzleLoader."""

    def setUp(self):
        self.test_dir = "test_puzzles"
        os.makedirs(self.test_dir, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_load_valid(self):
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
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        board = PuzzleLoader.load_puzzle(filepath)
        self.assertEqual(board.get_value(1, 1), 5)
        self.assertEqual(board.get_value(1, 2), 3)
        self.assertEqual(board.get_value(1, 3), 0)

    def test_load_invalid_dim(self):
        puzzle_content = """53..7....
6..195...
.98....6.
"""
        filepath = os.path.join(self.test_dir, "invalid.txt")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_load_invalid_chars(self):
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
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_row_rejected(self):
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
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_column_rejected(self):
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
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_box_rejected(self):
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
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)

    def test_illegal_givens_diagonal_rejected(self):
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
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(puzzle_content)

        with self.assertRaises(ValueError):
            PuzzleLoader.load_puzzle(filepath)
