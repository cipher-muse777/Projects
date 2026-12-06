"""Recovery of LCG parameters ``(a, c)`` from observed consecutive outputs.

Derivation (all arithmetic mod m)
---------------------------------
Observed consecutive outputs satisfy ``x_{i+1} = a x_i + c``.  Subtracting two
consecutive equations eliminates ``c``::

    a * d_i = d_{i+1}   where  d_i = x_{i+1} - x_i.

This is a *linear congruence* in ``a``.  Let ``g = gcd(d_i, m)``.  It has

* no solution unless ``g | d_{i+1}``  (=> the data is inconsistent), and
* exactly ``g`` solutions ``a = a0 + k*(m/g)`` otherwise.

So when ``d_i`` is invertible mod ``m`` (g = 1) ``a`` is unique, but when it is
not (e.g. d_i even or divisible by 13 for m = 52) ``a`` is determined only
modulo ``m/g``.  We never divide by a non-invertible element: we solve each
congruence with :func:`solve_linear_congruence` and *intersect* the solution
sets over all pairs of adjacent differences.  For each surviving ``a`` we set
``c = x_1 - a x_0`` and then **re-validate the pair against every observed
transition**, so no candidate is returned unless it reproduces the data.

Multiple segments (runs separated by a reset) are supported: each segment only
contributes constraints from its own internal transitions; no constraint ever
links the last value of one segment to the first of the next.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from itertools import product
from math import gcd
from typing import Collection, Iterable, List, Optional, Sequence, Set, Tuple

from .lcg import DEFAULT_MODULUS, check_modulus, prime_power_factors
from .observations import Observations, as_segments

Candidate = Tuple[int, int]


class RecoveryStatus(str, Enum):
    UNIQUE = "unique"              # exactly one (a, c) reproduces all data
    AMBIGUOUS = "ambiguous"        # several (a, c) reproduce all data
    INCONSISTENT = "inconsistent"  # no (a, c) in the model reproduces the data
    INSUFFICIENT = "insufficient"  # < 1 transition observed: nothing to constrain


@dataclass(frozen=True)
class RecoveryResult:
    status: RecoveryStatus
    candidates: Tuple[Candidate, ...]
    modulus: int
    n_transitions: int
    n_before_prior: int  # candidates before applying the optional ``allowed`` prior
    reason: str = ""

    @property
    def unique_params(self) -> Optional[Candidate]:
        return self.candidates[0] if self.status is RecoveryStatus.UNIQUE else None


def solve_linear_congruence(coef: int, rhs: int, m: int) -> List[int]:
    """All ``x`` in ``[0, m)`` with ``coef * x = rhs (mod m)``, sorted.

    Works for non-invertible ``coef``: with ``g = gcd(coef, m)`` there are
    ``g`` solutions when ``g | rhs`` and none otherwise.
    """
    check_modulus(m)
    coef %= m
    rhs %= m
    g = gcd(coef, m)          # gcd(0, m) == m
    if rhs % g:
        return []
    mg = m // g
    if mg == 1:               # coef = 0 and rhs = 0: every x works
        return list(range(m))
    x0 = ((rhs // g) * pow(coef // g, -1, mg)) % mg
    return [x0 + k * mg for k in range(g)]


def transitions(segments: Sequence[Sequence[int]]) -> List[Tuple[int, int]]:
    """All adjacent ``(x_i, x_{i+1})`` pairs inside segments (never across)."""
    return [(s[i], s[i + 1]) for s in segments for i in range(len(s) - 1)]


def explains(a: int, c: int, segments: Sequence[Sequence[int]], m: int) -> bool:
    """Independent validation: does ``(a, c)`` reproduce every transition?"""
    return all((a * x + c) % m == y for x, y in transitions(segments))


def recover(observations: Observations, m: int = DEFAULT_MODULUS,
            allowed: Optional[Collection[Candidate]] = None) -> RecoveryResult:
    """Recover every ``(a, c)`` in Z_m x Z_m consistent with the observations.

    ``allowed`` optionally restricts the model (e.g. the challenge's legal
    parameter pairs).  Candidates excluded by it are counted in
    ``n_before_prior`` so "data inconsistent" can be told apart from "data
    consistent only with parameters the model forbids".
    """
    check_modulus(m)
    segs = as_segments(observations, m)
    trans = transitions(segs)
    if not trans:
        return RecoveryResult(RecoveryStatus.INSUFFICIENT, (), m, 0, 0,
                              "need at least two consecutive outputs")
    a_set: Optional[Set[int]] = None
    for s in segs:
        d = [(s[i + 1] - s[i]) % m for i in range(len(s) - 1)]
        for i in range(len(d) - 1):
            sol = set(solve_linear_congruence(d[i], d[i + 1], m))
            a_set = sol if a_set is None else a_set & sol
            if not a_set:
                break
        if a_set is not None and not a_set:
            break
    if a_set is None:
        a_set = set(range(m))      # a single transition constrains nothing on a
    x0, y0 = trans[0]
    found = []
    for a in sorted(a_set):
        c = (y0 - a * x0) % m
        if explains(a, c, segs, m):          # validate against *all* data
            found.append((a, c))
    n_before = len(found)
    if allowed is not None:
        allow = allowed if isinstance(allowed, (set, frozenset)) else set(allowed)
        found = [p for p in found if p in allow]
    return _classify(found, m, len(trans), n_before)


def _classify(found: List[Candidate], m: int, n_trans: int, n_before: int) -> RecoveryResult:
    cands = tuple(found)
    if not cands:
        why = ("data fit only parameters excluded by the model" if n_before
               else "no (a, c) reproduces the observations")
        return RecoveryResult(RecoveryStatus.INCONSISTENT, cands, m, n_trans, n_before, why)
    st = RecoveryStatus.UNIQUE if len(cands) == 1 else RecoveryStatus.AMBIGUOUS
    return RecoveryResult(st, cands, m, n_trans, n_before)


def _crt_pair(r1: int, m1: int, r2: int, m2: int) -> int:
    """Smallest x >= 0 with x = r1 (mod m1), x = r2 (mod m2); gcd(m1, m2) = 1."""
    return (r1 + m1 * (((r2 - r1) * pow(m1, -1, m2)) % m2)) % (m1 * m2)


def recover_via_crt(observations: Observations, m: int = DEFAULT_MODULUS) -> RecoveryResult:
    """Recover by solving independently modulo each prime power of ``m`` and
    combining with the Chinese Remainder Theorem.

    This is exact, not heuristic: ``x -> a x + c`` mod ``m`` is equivalent to
    the same map mod every ``q = p^e`` simultaneously, and CRT is a bijection
    ``Z_m = prod Z_q``.  Hence the solution *set* is the Cartesian product of
    the per-factor solution sets (so its size is the product of their sizes).
    Uniqueness mod each factor separately is what makes the whole unique.
    """
    check_modulus(m)
    segs = as_segments(observations, m)
    trans = transitions(segs)
    if not trans:
        return RecoveryResult(RecoveryStatus.INSUFFICIENT, (), m, 0, 0,
                              "need at least two consecutive outputs")
    parts = []
    for _, _, q in prime_power_factors(m):
        sub = recover([tuple(v % q for v in s) for s in segs], q)
        if not sub.candidates:
            return RecoveryResult(RecoveryStatus.INCONSISTENT, (), m, len(trans), 0,
                                  "inconsistent modulo %d" % q)
        parts.append((q, sub.candidates))
    found = []
    for combo in product(*[cs for _, cs in parts]):
        a = c = 0
        mod = 1
        for (q, _), (aq, cq) in zip(parts, combo):
            a, c = _crt_pair(a, mod, aq, q), _crt_pair(c, mod, cq, q)
            mod *= q
        found.append((a, c))
    found.sort()
    return _classify(found, m, len(trans), len(found))


def ambiguity_by_factor(observations: Observations, m: int = DEFAULT_MODULUS) -> dict:
    """Number of consistent ``(a, c)`` pairs modulo each prime power of ``m``."""
    segs = as_segments(observations, m)
    return {q: len(recover([tuple(v % q for v in s) for s in segs], q).candidates)
            for _, _, q in prime_power_factors(m)}
