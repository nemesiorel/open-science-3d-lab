#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Point d'entrée unique de la suite de tests d'open-science-3d-lab.

Usage (zéro dépendance externe, Python 3.10+) :
    python3 run_tests.py
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(ROOT / "tests"), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
