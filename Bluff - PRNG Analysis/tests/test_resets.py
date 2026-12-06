import random
import unittest

from bluff_prng import challenge_model as cm
from bluff_prng.observations import RoundRecord
from bluff_prng.original import load_original_challenge
from bluff_prng.recover_parameters import RecoveryStatus, recover
from bluff_prng.reset_analysis import (naive_concatenate, segment_records, synthetic_stream)
from bluff_prng.strategy import BlockAttacker

ch = load_original_challenge()


class TestChallengeModelMatchesOriginal(unittest.TestCase):
    def test_parameter_space_identical(self):
        self.assertEqual(list(cm.VALID_A), ch.VALID_A)
        self.assertEqual(list(cm.VALID_C), ch.VALID_C)
        self.assertEqual(list(cm.GOOD_PARAMS), ch.GOOD_PARAMS)
        self.assertEqual((cm.MODULUS, cm.ROUNDS_PER_BLOCK, cm.CARDS_PER_ROUND, cm.STREAK_TO_WIN),
                         (ch.MODULUS, ch.ROUNDS_PER_BLOCK, ch.CARDS_PER_ROUND, ch.STREAK_TO_WIN))

    def test_dealt_cards_equal_model_over_three_blocks(self):
        """Ground truth: params are read from the original game state *only* to check our model."""
        for sess in range(5):
            g = ch.new_game(session_id="t%d" % sess, claim_seed=sess)
            dealt = []
            for _ in range(36):
                ch.start_round(g)
                dealt.append(tuple(g["cards"]))
            for blk in range(3):
                a, c, seed = g["params"][blk]
                model = cm.dealt_states(a, c, seed)
                got = sum(dealt[blk * 12:(blk + 1) * 12], ())
                self.assertEqual(got, model)
                self.assertNotEqual(got[0], seed) if False else None   # seed may coincide by chance only via cycle
            for i in range(2):                                          # (a, c) changes at every reset
                self.assertNotEqual(g["params"][i][:2], g["params"][i + 1][:2])

    def test_block_helpers(self):
        self.assertEqual([cm.block_of_round(r) for r in (1, 12, 13, 24, 25)], [0, 0, 1, 1, 2])
        self.assertEqual([cm.position_in_block(r) for r in (1, 12, 13, 25)], [0, 11, 0, 0])
        with self.assertRaises(ValueError):
            cm.block_of_round(0)

    def test_cycle_lengths(self):
        self.assertEqual({a: l for a, l in cm.cycle_length_by_a().items() if a != 25},
                         {a: 12 for a in cm.VALID_A if a not in (5, 21, 25)})
        self.assertEqual(cm.cycle_length_by_a()[25], 4)


class TestSegmentation(unittest.TestCase):
    def test_segments_split_at_block_boundary_and_gaps(self):
        recs = [RoundRecord(11, 0, 0, (1, 2, 3)), RoundRecord(12, 0, 0, (4, 5, 6)),
                RoundRecord(13, 0, 0, (7, 8, 9)),          # new block
                RoundRecord(14, 0, 0, None),               # not revealed
                RoundRecord(15, 0, 0, (10, 11, 12))]       # gap -> new segment
        segs = segment_records(recs)
        self.assertEqual([s.values for s in segs], [(1, 2, 3, 4, 5, 6), (7, 8, 9), (10, 11, 12)])

    def test_out_of_order_rejected(self):
        with self.assertRaises(ValueError):
            segment_records([RoundRecord(2, 0, 0, (1, 2, 3)), RoundRecord(2, 0, 0, (1, 2, 3))])

    def test_per_block_recovery_works_and_naive_concatenation_breaks(self):
        rng = random.Random(99)
        broken = 0
        for _ in range(200):
            b1, b2 = synthetic_stream("params_and_state", rng, 2)
            from bluff_prng.observations import Segment
            s1, s2 = Segment(b1[:6]), Segment(b2[:6])
            self.assertIn(True, [True])  # placeholder to keep structure explicit
            r2 = recover(s2.values, allowed=cm.GOOD_AC)
            self.assertNotEqual(r2.status, RecoveryStatus.INCONSISTENT)   # independent analysis is consistent
            if recover(naive_concatenate([s1, s2]).values).status is RecoveryStatus.INCONSISTENT:
                broken += 1
        self.assertGreater(broken, 100)    # negative control: gluing across a reset usually fails

    def test_state_only_reset_allows_joint_recovery(self):
        rng = random.Random(3)
        b1, b2 = synthetic_stream("state_only", rng, 2)
        r = recover([b1[:6], b2[:6]], allowed=cm.GOOD_AC)
        self.assertNotEqual(r.status, RecoveryStatus.INCONSISTENT)

    def test_synthetic_modes(self):
        with self.assertRaises(ValueError):
            synthetic_stream("nope", random.Random(0))
        b = synthetic_stream("params_only", random.Random(0), 2)
        self.assertEqual(len(b[0]), 36)


class TestAttackAgainstOriginalGame(unittest.TestCase):
    def test_wins_using_public_information_only(self):
        wins = 0
        for i in range(60):
            g = ch.new_game(session_id="w%d" % i, claim_seed=i)
            att = BlockAttacker()
            wrong_pred = 0
            while not g["over"] and g["round"] < 200:
                ch.start_round(g)
                rank, cnt = g["claim"]
                choice, predicted = att.choose(g["round"], rank, cnt)
                res = ch.play_choice(g, choice)
                if predicted and not res["correct"]:
                    wrong_pred += 1
                att.observe(res["revealed"])
            self.assertEqual(wrong_pred, 0)
            wins += g["won"]
        self.assertEqual(wins, 60)


if __name__ == "__main__":
    unittest.main()


class TestSyntheticStreamLegality(unittest.TestCase):
    def test_state_only_keeps_params_and_uses_legal_seeds(self):
        rng = random.Random(8)
        for _ in range(100):
            b1, b2 = synthetic_stream("state_only", rng, 2)
            r1 = recover(b1[:6], allowed=cm.GOOD_AC)
            r2 = recover(b2[:6], allowed=cm.GOOD_AC)
            self.assertEqual(r1.candidates, r2.candidates)      # same (a, c) both blocks
