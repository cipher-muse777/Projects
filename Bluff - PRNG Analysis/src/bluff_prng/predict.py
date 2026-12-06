"""Future-output prediction from the surviving parameter candidates.

A prediction is *determined* at a step only if **every** consistent candidate
(and, optionally, the observed successor map) gives the same value.  The
function never guesses: when candidates disagree it stops and reports the
set of possible next values.

Two independent sources of certainty are combined:

1. **Candidate agreement** - every ``(a, c)`` that reproduces the data
   predicts the same next output (possible even if ``(a, c)`` is ambiguous).
2. **Successor map** (optional, parameter-free) - if the current state was
   already observed followed by some value, determinism of the generator
   (``x_{n+1}`` depends on ``x_n`` only) implies the same value follows again.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Collection, Dict, Optional, Tuple

from .lcg import DEFAULT_MODULUS
from .observations import Observations, as_segments
from .recover_parameters import (Candidate, RecoveryResult, RecoveryStatus,
                                 recover, transitions)


@dataclass(frozen=True)
class Prediction:
    recovery: RecoveryResult
    horizon: int
    values: Tuple[int, ...]         # determined prefix (may be shorter than horizon)
    next_options: Tuple[int, ...]   # possible values at the first undetermined step

    @property
    def fully_determined(self) -> bool:
        return len(self.values) == self.horizon


@dataclass(frozen=True)
class PredictionScore:
    determined: int   # number of steps the predictor committed to
    correct: bool     # every committed step matches the ground truth


def predict(observations: Observations, horizon: int = 1, m: int = DEFAULT_MODULUS,
            allowed: Optional[Collection[Candidate]] = None,
            use_successor_map: bool = False) -> Prediction:
    """Predict ``horizon`` outputs following the final observed value."""
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive int")
    rec = recover(observations, m, allowed)
    return predict_from_recovery(rec, observations, horizon, use_successor_map)


def predict_from_recovery(rec: RecoveryResult, observations: Observations, horizon: int,
                          use_successor_map: bool = False) -> Prediction:
    """Like :func:`predict` but reuses an existing recovery result."""
    m = rec.modulus
    if rec.status in (RecoveryStatus.INSUFFICIENT, RecoveryStatus.INCONSISTENT):
        return Prediction(rec, horizon, (), ())
    segs = as_segments(observations, m)
    cur = segs[-1][-1]
    succ: Dict[int, int] = {}
    if use_successor_map:
        for x, y in transitions(segs):
            succ[x] = y
    values = []
    for _ in range(horizon):
        options = {(a * cur + c) % m for a, c in rec.candidates}
        if cur in succ:
            options &= {succ[cur]}
            if not options:  # cannot happen for a deterministic generator
                raise RuntimeError("successor map contradicts all candidates")
        if len(options) != 1:
            return Prediction(rec, horizon, tuple(values), tuple(sorted(options)))
        cur = next(iter(options))
        values.append(cur)
    return Prediction(rec, horizon, tuple(values), ())


def score_prediction(pred: Prediction, actual: Tuple[int, ...]) -> PredictionScore:
    """Compare the committed prefix with ground-truth/held-out outputs."""
    k = len(pred.values)
    if len(actual) < k:
        raise ValueError("not enough ground truth to score the prediction")
    return PredictionScore(k, tuple(actual[:k]) == pred.values)
