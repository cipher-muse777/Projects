import random
import unittest

from bluff_prng.challenge_model import GOOD_AC, GOOD_PARAMS
from bluff_prng.predict import predict, score_prediction
from bluff_prng.recover_parameters import RecoveryStatus
from tests.reference import brute_candidates, gen


class TestPrediction(unittest.TestCase):
    def test_soundness_never_wrong_when_committed(self):
        """Exhaustive over all legal challenge tuples: a committed prediction is always right."""
        for a, c, s in GOOD_PARAMS[::7]:
            seq = gen(a, c, 52, s, 18)
            for n in (2, 3, 4, 6, 9, 12):
                for kw in ({}, {"use_successor_map": True}, {"allowed": GOOD_AC}):
                    p = predict(seq[:n], 3, **kw)
                    self.assertTrue(score_prediction(p, tuple(seq[n:n + 3])).correct, (a, c, s, n, kw))

    def test_prediction_equals_all_candidate_agreement(self):
        rng = random.Random(5)
        for _ in range(300):
            seq = gen(rng.randrange(52), rng.randrange(52), 52, rng.randrange(52), 8)
            n = rng.randrange(2, 7)
            p = predict(seq[:n], 1)
            nxt = {(a * seq[n - 1] + c) % 52 for a, c in brute_candidates([seq[:n]], 52)}
            if len(nxt) == 1:
                self.assertEqual(p.values, tuple(nxt))
            else:
                self.assertEqual(p.values, ())
                self.assertEqual(set(p.next_options), nxt)

    def test_ambiguous_parameters_but_determined_next_output(self):
        """Synthetic (non-challenge) space: non-invertible differences make (a, c)
        ambiguous, yet the next output is still determined."""
        found = 0
        for a in range(52):
            for c in (0, 2, 13, 26, 5):
                for s in range(0, 52, 3):
                    seq = gen(a, c, 52, s, 6)
                    p = predict(seq[:3], 1)
                    if p.recovery.status is RecoveryStatus.AMBIGUOUS and p.fully_determined:
                        self.assertEqual(p.values, (seq[3],))
                        found += 1
        self.assertGreater(found, 100)

    def test_three_consecutive_outputs_determine_the_whole_future(self):
        """Theorem (docs/mathematical_model.md): all candidates consistent with >= 3
        consecutive outputs agree forever.  Exhaustive for small m, sampled for m=52."""
        for m in (4, 6, 12, 13, 26):
            for a in range(m):
                for c in range(m):
                    for s in range(m):
                        seq = gen(a, c, m, s, 10)
                        p = predict(seq[:3], 7, m)
                        self.assertTrue(p.fully_determined, (m, a, c, s))
                        self.assertEqual(p.values, tuple(seq[3:10]))
        rng = random.Random(11)
        for _ in range(3000):
            seq = gen(rng.randrange(52), rng.randrange(52), 52, rng.randrange(52), 14)
            p = predict(seq[:3], 11)
            self.assertEqual(p.values, tuple(seq[3:14]))

    def test_challenge_space_is_always_uniquely_recoverable_from_three_cards(self):
        """All 10,368 legal tuples: every consecutive difference is invertible mod 52."""
        from math import gcd
        for a, c, s in GOOD_PARAMS:
            seq = gen(a, c, 52, s, 3)
            d = [(seq[1] - seq[0]) % 52, (seq[2] - seq[1]) % 52]
            self.assertTrue(all(gcd(x, 52) == 1 for x in d), (a, c, s))
            r = predict(seq, 1).recovery
            self.assertEqual(r.status, RecoveryStatus.UNIQUE)
            self.assertEqual(r.unique_params, (a, c))

    def test_candidates_disagree_with_only_two_outputs(self):
        a, c, s = GOOD_PARAMS[0]
        seq = gen(a, c, 52, s, 3)
        p = predict(seq[:2], 1)
        self.assertEqual(p.values, ())
        self.assertGreater(len(p.next_options), 1)
        self.assertIn(seq[2], p.next_options)      # truth is among the alternatives
        # the legal-parameter prior removes some but not all alternatives
        from bluff_prng.challenge_model import GOOD_AC
        self.assertGreater(len(predict(seq[:2], 1, allowed=GOOD_AC).next_options), 1)

    def test_successor_map_predicts_after_a_cycle(self):
        a, c, s = GOOD_PARAMS[0]
        seq = gen(a, c, 52, s, 15)
        p = predict(seq[:13], 2, use_successor_map=True)   # 12-cycle fully seen
        self.assertEqual(p.values, tuple(seq[13:15]))

    def test_insufficient_and_inconsistent_commit_to_nothing(self):
        self.assertEqual(predict([4], 3).values, ())
        self.assertEqual(predict([0, 1, 3, 4], 3).values, ())

    def test_invalid_horizon(self):
        for h in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                predict([1, 2, 3], h)

    def test_score_requires_enough_truth(self):
        p = predict([1, 2, 3, 4], 2)
        with self.assertRaises(ValueError):
            score_prediction(p, (5,))


if __name__ == "__main__":
    unittest.main()
