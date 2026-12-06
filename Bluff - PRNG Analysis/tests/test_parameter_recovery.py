import random
import unittest

from bluff_prng.recover_parameters import (RecoveryStatus, ambiguity_by_factor, explains,
                                            recover, recover_via_crt)
from tests.reference import brute_candidates, gen


class TestRecovery(unittest.TestCase):
    def test_exhaustive_small_moduli_against_bruteforce(self):
        """Every (a, c, seed) and prefix length 1..6 for several small moduli."""
        for m in (4, 6, 9, 12, 13, 26):
            for a in range(m):
                for c in range(m):
                    for s in range(m):
                        seq = gen(a, c, m, s, 6)
                        for n in range(1, 7):
                            if n == 1:   # by design: no transition observed
                                self.assertEqual(recover(seq[:1], m).status, RecoveryStatus.INSUFFICIENT)
                                continue
                            got = list(recover(seq[:n], m).candidates)
                            self.assertEqual(got, brute_candidates([seq[:n]], m), (m, a, c, s, n))

    def test_mod52_sampled_against_bruteforce_and_crt(self):
        rng = random.Random(1234)
        for _ in range(1500):
            a, c, s = rng.randrange(52), rng.randrange(52), rng.randrange(52)
            n = rng.randrange(2, 12)
            seq = gen(a, c, 52, s, n)
            res = recover(seq)
            self.assertEqual(list(res.candidates), brute_candidates([seq], 52))
            self.assertEqual(recover_via_crt(seq).candidates, res.candidates)
            self.assertIn((a, c), res.candidates)      # truth always survives
            for cand in res.candidates:                # agreement with every transition
                self.assertTrue(explains(*cand, [seq], 52))

    def test_unique_recovery_when_difference_invertible(self):
        # a=9, c=3, seed=2 -> 21, 36, ...; d0 = 15 is coprime to 52
        seq = gen(9, 3, 52, 2, 3)
        d0 = (seq[1] - seq[0]) % 52
        self.assertEqual(__import__("math").gcd(d0, 52), 1)
        r = recover(seq)
        self.assertEqual(r.status, RecoveryStatus.UNIQUE)
        self.assertEqual(r.unique_params, (9, 3))

    def test_ambiguous_when_two_outputs_only(self):
        r = recover([3, 10])
        self.assertEqual(r.status, RecoveryStatus.AMBIGUOUS)
        self.assertEqual(len(r.candidates), 52)       # any a, c determined by a

    def test_insufficient(self):
        for obs in ([], [5], [[5], [7]]):
            self.assertEqual(recover(obs).status, RecoveryStatus.INSUFFICIENT)

    def test_inconsistent(self):
        # 0,1,3,4: d = 1,2,1 -> a=2 then 2*2=4 != 1.  No affine map fits.
        r = recover([0, 1, 3, 4])
        self.assertEqual(r.status, RecoveryStatus.INCONSISTENT)
        self.assertEqual(brute_candidates([[0, 1, 3, 4]], 52), [])

    def test_prior_distinguishes_inconsistent_from_excluded(self):
        seq = gen(2, 1, 52, 0, 4)          # a=2 is not a legal challenge multiplier
        r = recover(seq, allowed={(5, 1)})
        self.assertEqual(r.status, RecoveryStatus.INCONSISTENT)
        self.assertGreater(r.n_before_prior, 0)
        self.assertIn("excluded", r.reason)

    def test_segments_never_link_across_boundary(self):
        s1, s2 = gen(5, 1, 52, 0, 4), gen(5, 1, 52, 30, 4)      # same params, different state
        joint = recover([s1, s2])
        self.assertIn((5, 1), joint.candidates)
        self.assertEqual(list(joint.candidates), brute_candidates([s1, s2], 52))
        # gluing them (ignoring the reset) generally breaks consistency
        self.assertEqual(recover(s1 + s2).status, RecoveryStatus.INCONSISTENT)

    def test_crt_factor_counts_multiply(self):
        rng = random.Random(7)
        for _ in range(300):
            seq = gen(rng.randrange(52), rng.randrange(52), 52, rng.randrange(52), rng.randrange(2, 9))
            f = ambiguity_by_factor(seq)
            self.assertEqual(f[4] * f[13], len(recover(seq).candidates))

    def test_reproducible(self):
        seq = gen(9, 3, 52, 2, 5)
        self.assertEqual(recover(seq), recover(list(seq)))


if __name__ == "__main__":
    unittest.main()
