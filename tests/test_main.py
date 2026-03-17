"""Basic tests for src/main.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import src.main as main_module


class TestMainModule(unittest.TestCase):
    """Tests for startup module."""

    def test_main_module_imports(self):
        self.assertTrue(hasattr(main_module, "main"))
        self.assertTrue(callable(main_module.main))
