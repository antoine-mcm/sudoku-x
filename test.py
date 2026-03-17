"""Test runner for /tests/."""

import os
import unittest


def load_tests(loader, tests, pattern):
    """Discover all tests in main/tests/ for unittest entrypoints."""
    test_dir = os.path.join(os.path.dirname(__file__), "tests")
    return loader.discover(start_dir=test_dir, pattern="test_*.py")


if __name__ == "__main__":
    unittest.main(verbosity=2)
