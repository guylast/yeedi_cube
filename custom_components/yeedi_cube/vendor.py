"""Vendor path setup for Yeedi Cube."""

from __future__ import annotations

from pathlib import Path
import sys

DEPS_PATH = Path(__file__).parent / "deps"


def setup_vendor_path() -> None:
    """Make bundled dependencies importable."""
    if str(DEPS_PATH) not in sys.path:
        sys.path.insert(0, str(DEPS_PATH))
