"""The legal parameter space and block structure of the original challenge.

Everything here is re-derived *independently* of ``original_challenge/challenge.py``
from the documented rules (and tests/test_challenge_model.py checks that the two
agree exactly), so the analysis does not silently trust the code under audit.
"""

from __future__ import annotations

from typing import Dict, FrozenSet, Tuple

from .lcg import LCGParams

MODULUS = 52
ROUNDS_PER_BLOCK = 12
CARDS_PER_ROUND = 3
STREAK_TO_WIN = 5

# a = 1 (mod 4); a = 1 itself and a = 13 are excluded by the challenge author.
VALID_A: Tuple[int, ...] = tuple(a for a in range(5, MODULUS, 4) if a != 13)
# c odd and not a multiple of 13  (i.e. gcd(c, 52) = 1)
VALID_C: Tuple[int, ...] = tuple(c for c in range(1, MODULUS) if c % 2 == 1 and c % 13 != 0)


def is_good(a: int, c: int, seed: int) -> bool:
    """Challenge's acceptance rule: >= 2 distinct ranks on the orbit and a
    cycle length of 12 (or any length if a == 25)."""
    p = LCGParams(a, c, MODULUS)
    states = p.cycle_states(seed)
    if len({v % 13 for v in states}) < 2:
        return False
    return len(states) == 12 or a == 25


GOOD_PARAMS: Tuple[Tuple[int, int, int], ...] = tuple(
    (a, c, s) for a in VALID_A for c in VALID_C for s in range(MODULUS) if is_good(a, c, s))

#: legal (a, c) pairs (a "prior" an attacker who read the rules could use)
GOOD_AC: FrozenSet[Tuple[int, int]] = frozenset((a, c) for a, c, _ in GOOD_PARAMS)


def block_of_round(round_no: int) -> int:
    """0-based block index of a 1-based round number."""
    if round_no < 1:
        raise ValueError("rounds are numbered from 1")
    return (round_no - 1) // ROUNDS_PER_BLOCK


def position_in_block(round_no: int) -> int:
    """0-based position of the round inside its block."""
    if round_no < 1:
        raise ValueError("rounds are numbered from 1")
    return (round_no - 1) % ROUNDS_PER_BLOCK


def dealt_states(a: int, c: int, seed: int, n_rounds: int = ROUNDS_PER_BLOCK) -> Tuple[int, ...]:
    """The cards dealt in one block (3 per round); the seed itself is never dealt."""
    return LCGParams(a, c, MODULUS).rollout(seed, n_rounds * CARDS_PER_ROUND)


def cycle_length_by_a() -> Dict[int, int]:
    """Orbit length for each multiplier occurring in GOOD_PARAMS (-1 if it varies)."""
    out: Dict[int, set] = {}
    for a, c, s in GOOD_PARAMS:
        out.setdefault(a, set()).add(LCGParams(a, c, MODULUS).cycle_structure(s)[1])
    return {a: (next(iter(v)) if len(v) == 1 else -1) for a, v in out.items()}
