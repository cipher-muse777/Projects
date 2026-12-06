"""Loader for the preserved original challenge (used ONLY as ground truth).

The attack code in this package never imports it; tests and the game-level
experiment use it to (a) validate our independent model and (b) play real
game sessions.  Importing ``original_challenge/challenge.py`` reads
``CTF_MASTER_SEED`` (default placeholder) and does not touch the network.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_CACHE = None


def original_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "original_challenge"


def load_original_challenge():
    """Import and return the unmodified ``challenge.py`` module."""
    global _CACHE
    if _CACHE is None:
        path = original_dir() / "challenge.py"
        if not path.exists():
            raise FileNotFoundError("original challenge not found at %s" % path)
        spec = importlib.util.spec_from_file_location("original_bluff_challenge", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CACHE = mod
    return _CACHE
