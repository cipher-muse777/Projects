"""Linear congruential generator (LCG) primitives.

The recurrence analysed in this project is::

    x_{n+1} = (a * x_n + c) mod m

In the original "Bluff" challenge ``m = 52``.  This module is deliberately
generic in ``m`` so that the same code can be used for the supplementary
experiments on other moduli.

State versus output
-------------------
* The *state* is the hidden internal value ``x_n``.
* An *output* is whatever the observer sees.  In Bluff the dealt card number
  (0..51) **is** the state, i.e. the output map is the identity, which is a
  bijection onto the cards.  The *seed* (the state before the first deal) is
  never dealt, so the first observable value is ``x_1 = f(seed)``.

The helpers here only deal with states; mapping states to card text lives in
:mod:`bluff_prng.observations`.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd
from typing import List, Tuple

DEFAULT_MODULUS = 52


def check_modulus(m: int) -> int:
    """Return ``m`` if it is an integer >= 2, else raise ``ValueError``."""
    if isinstance(m, bool) or not isinstance(m, int) or m < 2:
        raise ValueError("modulus must be an integer >= 2, got %r" % (m,))
    return m


def check_residue(name: str, value: int, m: int) -> int:
    """Validate that ``value`` is an int in ``[0, m)``."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%s must be an int, got %r" % (name, value))
    if not 0 <= value < m:
        raise ValueError("%s=%d outside [0, %d)" % (name, value, m))
    return value


def lcg_step(x: int, a: int, c: int, m: int = DEFAULT_MODULUS) -> int:
    """One unvalidated LCG transition (hot-loop helper)."""
    return (a * x + c) % m


def prime_power_factors(m: int) -> List[Tuple[int, int, int]]:
    """Factor ``m`` into ``(p, e, p**e)`` triples, e.g. 52 -> [(2,2,4),(13,1,13)]."""
    check_modulus(m)
    out, n, p = [], m, 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out.append((p, e, p ** e))
        p += 1
    if n > 1:
        out.append((n, 1, n))
    return out


@dataclass(frozen=True)
class LCGParams:
    """Validated LCG parameters ``(a, c, m)`` with ``0 <= a, c < m``."""

    a: int
    c: int
    m: int = DEFAULT_MODULUS

    def __post_init__(self) -> None:
        check_modulus(self.m)
        check_residue("a", self.a, self.m)
        check_residue("c", self.c, self.m)

    def step(self, x: int) -> int:
        """Apply the transition to a validated state."""
        check_residue("state", x, self.m)
        return (self.a * x + self.c) % self.m

    def rollout(self, x: int, n: int) -> Tuple[int, ...]:
        """The ``n`` states that follow ``x`` (``x`` itself is not included)."""
        check_residue("state", x, self.m)
        if n < 0:
            raise ValueError("n must be >= 0")
        out = []
        for _ in range(n):
            x = (self.a * x + self.c) % self.m
            out.append(x)
        return tuple(out)

    @property
    def is_permutation(self) -> bool:
        """``x -> a x + c`` is a bijection of Z_m iff gcd(a, m) == 1."""
        return gcd(self.a, self.m) == 1

    def cycle_structure(self, x: int) -> Tuple[int, int]:
        """Return ``(tail_length, cycle_length)`` of the orbit of ``x``."""
        check_residue("state", x, self.m)
        seen = {}
        i = 0
        while x not in seen:
            seen[x] = i
            x = (self.a * x + self.c) % self.m
            i += 1
        return seen[x], i - seen[x]

    def cycle_states(self, x: int) -> Tuple[int, ...]:
        """States on the cycle reached from ``x`` (in cycle order)."""
        tail, length = self.cycle_structure(x)
        for _ in range(tail):
            x = (self.a * x + self.c) % self.m
        return (x,) + self.rollout(x, length - 1)

    def satisfies_hull_dobell(self) -> bool:
        return hull_dobell(self.a, self.c, self.m)


def hull_dobell(a: int, c: int, m: int) -> bool:
    """Hull-Dobell full-period conditions for ``x -> a x + c (mod m)``.

    Full period ``m`` (for every seed) iff (1) gcd(c, m) = 1, (2) a-1 is
    divisible by every prime factor of m, (3) a-1 is divisible by 4 if 4 | m.
    For m = 52 = 4*13 this forces a = 1 (mod 52); see docs/mathematical_model.md.
    """
    check_modulus(m)
    if gcd(c, m) != 1:
        return False
    if any((a - 1) % p for p, _, _ in prime_power_factors(m)):
        return False
    return not (m % 4 == 0 and (a - 1) % 4 != 0)


class LCG:
    """Stateful generator.  ``next()`` advances then returns the new state,
    exactly like the challenge's ``state = lcg_next(state); deal(state)``."""

    def __init__(self, params: LCGParams, seed: int) -> None:
        check_residue("seed", seed, params.m)
        self.params = params
        self.state = seed

    def next(self) -> int:
        self.state = (self.params.a * self.state + self.params.c) % self.params.m
        return self.state

    def take(self, n: int) -> Tuple[int, ...]:
        if n < 0:
            raise ValueError("n must be >= 0")
        return tuple(self.next() for _ in range(n))
