"""
Developer De-duplication Test Suite Package

This package contains comprehensive tests for the Developer De-duplication project:
- Unit tests (test_unit.py)
- Integration tests (test_integration.py)
- System tests (test_system.py)
- Robustness and acceptance tests (test_robustness_acceptance.py)
- Test runner (run_all_tests.py)

Usage:
    python run_all_tests.py          # Run all tests
    python -m unittest discover      # Run via unittest
    python test_unit.py              # Run specific suite

See README.md for detailed documentation.
"""

__version__ = "1.0.0"
__author__ = "Developer De-duplication Project"

import sys
from pathlib import Path

# Ensure parent directory is in path for imports
parent = str(Path(__file__).parent.parent)
if parent not in sys.path:
    sys.path.insert(0, parent)

__all__ = [
    'test_unit',
    'test_integration', 
    'test_system',
    'test_robustness_acceptance',
    'run_all_tests',
]
