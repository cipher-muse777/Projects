"""Reset behaviour: segmentation of observations and synthetic reset models.

What the original source does (see docs/audit.md)
--------------------------------------------------
Every 12 rounds (36 dealt cards) a new *block* starts: fresh ``(a, c, seed)``
are drawn (with ``(a, c)`` guaranteed different from the previous block) and
the state is set to the new seed.  So in the real challenge a reset changes
**both** parameters and state.  The other two modes below (``state_only``,
``params_only``) are *synthetic* and exist only for controlled experiments.
"""

from __future__ import annotations

import random
from typing import List, Sequence, Tuple

from .challenge_model import (CARDS_PER_ROUND, GOOD_PARAMS, MODULUS, ROUNDS_PER_BLOCK,
                              block_of_round)
from .lcg import LCGParams
from .observations import RoundRecord, Segment

_SEEDS_FOR = {}
for _a, _c, _s in GOOD_PARAMS:
    _SEEDS_FOR.setdefault((_a, _c), []).append(_s)

RESET_MODES = ("params_and_state", "state_only", "params_only")


def segment_records(records: Sequence[RoundRecord]) -> List[Segment]:
    """Group revealed rounds into maximal runs of consecutive states.

    A new segment starts at a block boundary *or* whenever a round is not
    revealed (skipped rounds leave unknown states, so adjacency is lost).
    Rounds must be given in increasing order.
    """
    segs: List[Segment] = []
    cur: List[int] = []
    prev_round = None
    prev_block = None
    label = ""
    for r in records:
        if prev_round is not None and r.round_no <= prev_round:
            raise ValueError("records must be in strictly increasing round order")
        blk = block_of_round(r.round_no)
        contiguous = prev_round is not None and r.round_no == prev_round + 1 and blk == prev_block
        if r.revealed is None or not contiguous:
            if cur:
                segs.append(Segment(tuple(cur), MODULUS, label))
                cur = []
        if r.revealed is not None:
            if not cur:
                label = "block%d@round%d" % (blk, r.round_no)
            cur.extend(r.revealed)
        prev_round, prev_block = r.round_no, blk
    if cur:
        segs.append(Segment(tuple(cur), MODULUS, label))
    return segs


def naive_concatenate(segments: Sequence[Segment]) -> Segment:
    """NEGATIVE CONTROL: glue all segments into one run, ignoring resets."""
    vals: Tuple[int, ...] = ()
    for s in segments:
        vals += s.values
    return Segment(vals, MODULUS, "naive-concatenation")


def synthetic_stream(mode: str, rng: random.Random, n_blocks: int = 2,
                     per_block: int = ROUNDS_PER_BLOCK * CARDS_PER_ROUND) -> List[Tuple[int, ...]]:
    """Generate ``n_blocks`` blocks of outputs under a documented reset mode.

    * ``params_and_state`` - the real challenge: new (a,c) (different from the
      previous) and new seed each block.
    * ``state_only``       - SYNTHETIC: same (a,c), new legal seed each block.
    * ``params_only``      - SYNTHETIC: new (a,c) but the state carries on (so the state may
      lie on an orbit that is *not* legal for the new parameters).
    Parameters are drawn uniformly from the challenge's legal set.
    """
    if mode not in RESET_MODES:
        raise ValueError("unknown reset mode %r" % (mode,))
    a, c, seed = rng.choice(GOOD_PARAMS)
    state = seed
    blocks = []
    for _ in range(n_blocks):
        p = LCGParams(a, c, MODULUS)
        out = p.rollout(state, per_block)
        blocks.append(out)
        if mode == "state_only":
            state = rng.choice(_SEEDS_FOR[(a, c)])      # a new seed that is legal for the same (a, c)
        elif mode == "params_only":
            state = out[-1]
            while True:
                na, nc, _ = rng.choice(GOOD_PARAMS)
                if (na, nc) != (a, c):
                    a, c = na, nc
                    break
        else:
            while True:
                na, nc, ns = rng.choice(GOOD_PARAMS)
                if (na, nc) != (a, c):
                    a, c, state = na, nc, ns
                    break
    return blocks
