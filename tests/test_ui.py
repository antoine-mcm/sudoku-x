"""Basic tests for src/ui.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.ui import UI


class TestUiModule(unittest.TestCase):
    """Smoke tests for UI module symbols."""

    def test_ui_class_has_core_render_methods(self):
        self.assertTrue(hasattr(UI, "print_board"))
        self.assertTrue(callable(UI.print_board))
        self.assertTrue(hasattr(UI, "print_main_menu"))
        self.assertTrue(callable(UI.print_main_menu))
