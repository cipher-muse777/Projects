"""Block-aware attacker that plays the *original game* using only public info.

Public information = the dealer's claim, revealed cards after Call Bluff, and
the streak counter.  The strategy never reads generator parameters or seeds.

Policy per round
----------------
1. Reset knowledge at each 12-round block boundary (parameters change there).
2. Try to predict all 3 cards of the round from the data collected in this
   block.  If the prediction is fully determined, answer Truth/Call Bluff by
   evaluating the claim on the predicted cards and append them to the block's
   run (sound: they are certain), so later rounds stay contiguous.
3. Otherwise Call Bluff purely to *learn* (the cards are revealed whether or
   not the call is right) and append the revealed cards.
"""

from __future__ import annotations

from typing import Collection, List, Optional, Tuple

from .challenge_model import CARDS_PER_ROUND, MODULUS, block_of_round
from .predict import predict
from .recover_parameters import Candidate

TRUTH, BLUFF = 1, 2


def claim_is_true(cards: Tuple[int, ...], rank: int, count: int) -> bool:
    return sum(1 for v in cards if v % 13 == rank) == count


class BlockAttacker:
    def __init__(self, allowed: Optional[Collection[Candidate]] = None,
                 use_successor_map: bool = False) -> None:
        self.allowed = allowed
        self.use_map = use_successor_map
        self._block: Optional[int] = None
        self._seq: List[int] = []
        self._pending: Optional[Tuple[int, ...]] = None

    def choose(self, round_no: int, claim_rank: int, claim_count: int) -> Tuple[int, bool]:
        """Return ``(choice, predicted)``; ``predicted`` tells whether the
        decision relied on a fully determined prediction (vs. a learning call)."""
        blk = block_of_round(round_no)
        if blk != self._block:
            self._block, self._seq = blk, []
        self._pending = None
        if len(self._seq) >= 2:
            pr = predict(self._seq, CARDS_PER_ROUND, MODULUS, self.allowed, self.use_map)
            if pr.fully_determined:
                self._pending = pr.values
                ok = claim_is_true(pr.values, claim_rank, claim_count)
                return (TRUTH if ok else BLUFF), True
        return BLUFF, False

    def observe(self, revealed: Optional[Tuple[int, ...]]) -> None:
        """Feed the outcome of the round just played."""
        if self._pending is not None:
            self._seq.extend(self._pending)
        elif revealed is not None:
            self._seq.extend(revealed)
