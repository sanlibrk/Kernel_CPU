#!/usr/bin/env python3
"""Compatibility entry point for the unified weekly PDF builder."""
from pathlib import Path
import runpy
import sys

sys.argv.extend(["--weeks", "11-15"])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'belgeler'))
runpy.run_path(str(Path(__file__).resolve().parents[1] / "belgeler" / "build.py"), run_name="__main__")
