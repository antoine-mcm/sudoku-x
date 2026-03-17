"""Basic tests for src/game.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.game import Game, GameState


class TestGameModule(unittest.TestCase):
    """Ttests for game state module."""

    def test_game_initial_state(self):
        game = Game()
        self.assertEqual(game.state, GameState.MAIN_MENU)

    def test_game_state_enum_contains_required_states(self):
        expected = {"MAIN_MENU", "PLAYING", "PAUSED", "COMPLETED", "QUIT"}
        actual = {state.name for state in GameState}
        self.assertTrue(expected.issubset(actual))
