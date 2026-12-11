"""
Pytest configuration for SHAPE test suite.
Ensures the repo root is on sys.path so `import shape` works from any test file.
"""
import sys
import pathlib

# repo root = parent of this file's directory
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
