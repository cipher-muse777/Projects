import os
import unittest

from bluff_prng.observations import (RoundRecord, Segment, as_segments, card_to_number,
                                      number_to_card, parse_revealed_cards, parse_transcript,
                                      validate_values)
from bluff_prng.recover_parameters import recover

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "sample_transcript.txt")


class TestObservations(unittest.TestCase):
    def test_card_roundtrip_bijection(self):
        names = [number_to_card(v) for v in range(52)]
        self.assertEqual(len(set(names)), 52)
        self.assertEqual([card_to_number(n) for n in names], list(range(52)))
        self.assertEqual(number_to_card(11), "Q\u2660")
        self.assertEqual(number_to_card(13), "A\u2665")

    def test_invalid_inputs_rejected(self):
        for bad in ([52], [-1], [1.0], ["3"], [True]):
            with self.assertRaises(ValueError):
                validate_values(bad)
        with self.assertRaises(ValueError):
            card_to_number("1X")
        with self.assertRaises(ValueError):
            number_to_card(52)
        with self.assertRaises(ValueError):
            as_segments([1, [2, 3]])
        with self.assertRaises(ValueError):
            Segment((1, 99))
        with self.assertRaises(ValueError):
            recover([1, 2, 3], m=1)

    def test_order_preserved(self):
        self.assertEqual(Segment((5, 3, 9)).values, (5, 3, 9))
        self.assertEqual(as_segments([[3, 1], [2]]), [(3, 1), (2,)])

    def test_real_transcript_fixture(self):
        with open(FIX, encoding="utf-8") as fh:
            text = fh.read()
        recs = parse_transcript(text)
        self.assertEqual([r.round_no for r in recs], [1, 2, 3, 4])
        self.assertEqual(sum(r.revealed is not None for r in recs), 3)
        self.assertIsNone(recs[3].revealed)       # round 4 was never answered
        self.assertEqual(len(parse_revealed_cards(text)), 3)
        flat = tuple(v for r in recs[:3] for v in r.revealed)
        res = recover(flat)                       # genuine game data must be consistent
        self.assertNotEqual(res.status.value, "inconsistent")
        self.assertEqual(len(flat), 9)

    def test_parser_rejects_unknown_rank(self):
        with self.assertRaises(ValueError):
            parse_transcript('Round 1\n\nDealer:\n"I have 1 Banana."\n')


if __name__ == "__main__":
    unittest.main()
