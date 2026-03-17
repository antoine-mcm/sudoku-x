"""Basic tests for src/__init__.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import src


class TestSrcInit(unittest.TestCase):
    """Smoke tests for src package import."""

    def test_src_package_importable(self):
        self.assertIsNotNone(src)
