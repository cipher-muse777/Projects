"""Observation containers, card encoding and transcript parsing.

Cards use the challenge's encoding: ``value = 13 * suit_index + rank_index``
with ranks A,2..10,J,Q,K and suits in the order spade, heart, diamond, club.
Because ``value`` ranges over 0..51 and the map is one-to-one, a revealed card
identifies the LCG state exactly (there is no information loss).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Tuple, Union

from .lcg import DEFAULT_MODULUS, check_modulus, check_residue

RANK_SYMBOLS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
RANK_NAMES = ["Ace", "Two", "Three", "Four", "Five", "Six", "Seven",
              "Eight", "Nine", "Ten", "Jack", "Queen", "King"]
SUITS = ["\u2660", "\u2665", "\u2666", "\u2663"]  # spades, hearts, diamonds, clubs

_CARD_RE = re.compile(r"(10|[A2-9JQK])([\u2660\u2665\u2666\u2663])")
_ROUND_RE = re.compile(r'Round (\d+)\s*\n\s*Dealer:\s*\n"I have (\d+) (\w+)\."')
_CARDS_BLOCK_RE = re.compile(r"The actual cards were:\s*\n((?:\s*(?:10|[A2-9JQK])[\u2660\u2665\u2666\u2663]\s*\n)+)")


def number_to_card(value: int) -> str:
    check_residue("card value", value, 52)
    return RANK_SYMBOLS[value % 13] + SUITS[value // 13]


def card_to_number(text: str) -> int:
    m = _CARD_RE.fullmatch(text.strip())
    if not m:
        raise ValueError("not a card: %r" % (text,))
    return SUITS.index(m.group(2)) * 13 + RANK_SYMBOLS.index(m.group(1))


def card_rank(value: int) -> int:
    check_residue("card value", value, 52)
    return value % 13


def rank_word(rank: int, count: int) -> str:
    name = RANK_NAMES[rank]
    return name if count == 1 else name + ("es" if name.endswith("x") else "s")


_WORD_TO_RANK = {}
for _i, _n in enumerate(RANK_NAMES):
    _WORD_TO_RANK[_n] = _i
    _WORD_TO_RANK[_n + ("es" if _n.endswith("x") else "s")] = _i


def validate_values(values: Iterable[int], m: int = DEFAULT_MODULUS) -> Tuple[int, ...]:
    """Return ``values`` as a tuple after checking every item is in ``[0, m)``."""
    check_modulus(m)
    out = tuple(values)
    for i, v in enumerate(out):
        check_residue("observation[%d]" % i, v, m)
    return out


@dataclass(frozen=True)
class Segment:
    """A run of *consecutive* LCG outputs under a single parameter set.

    Consecutive means ``values[i+1] = f(values[i])`` with no skipped steps.
    Order is preserved exactly as supplied.
    """

    values: Tuple[int, ...]
    modulus: int = DEFAULT_MODULUS
    label: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "values", validate_values(self.values, self.modulus))

    def __len__(self) -> int:
        return len(self.values)


Observations = Union[Sequence[int], Sequence[Segment], Sequence[Sequence[int]]]


def as_segments(obs: Observations, m: int = DEFAULT_MODULUS) -> List[Tuple[int, ...]]:
    """Normalise a flat int sequence, a list of int sequences or Segments."""
    check_modulus(m)
    obs = list(obs)
    if not obs:
        return []
    if all(isinstance(o, Segment) for o in obs):
        for s in obs:
            if s.modulus != m:
                raise ValueError("segment modulus %d != %d" % (s.modulus, m))
        return [s.values for s in obs]
    if all(isinstance(o, int) and not isinstance(o, bool) for o in obs):
        return [validate_values(obs, m)]
    if all(isinstance(o, (list, tuple)) for o in obs):
        return [validate_values(o, m) for o in obs]
    raise ValueError("observations must be ints, int sequences, or Segments (not mixed)")


@dataclass(frozen=True)
class RoundRecord:
    """What a player sees in one round of the original game."""

    round_no: int
    claim_count: int
    claim_rank: int
    revealed: Optional[Tuple[int, ...]]  # card numbers, only after a Call Bluff


def parse_revealed_cards(text: str) -> List[Tuple[int, ...]]:
    """Every 'The actual cards were:' block in ``text`` as tuples of card numbers."""
    return [tuple(card_to_number(c.group(0)) for c in _CARD_RE.finditer(blk.group(1)))
            for blk in _CARDS_BLOCK_RE.finditer(text)]


def parse_transcript(text: str) -> List[RoundRecord]:
    """Parse a raw server transcript into per-round records.

    A round's reveal is printed *after* the player's choice, i.e. between that
    round's header and the next round's header, so we split on headers.
    Raises ``ValueError`` if a claim names an unknown rank word.
    """
    heads = list(_ROUND_RE.finditer(text))
    records = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        reveals = parse_revealed_cards(text[h.end():end])
        if len(reveals) > 1 or (reveals and len(reveals[0]) != 3):
            raise ValueError("malformed reveal in round %s" % h.group(1))
        word = h.group(3)
        if word not in _WORD_TO_RANK:
            raise ValueError("unknown rank word %r" % word)
        records.append(RoundRecord(int(h.group(1)), int(h.group(2)), _WORD_TO_RANK[word],
                                   reveals[0] if reveals else None))
    return records
