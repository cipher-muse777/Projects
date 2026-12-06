import unittest
from math import gcd

from bluff_prng.lcg import LCG, LCGParams, hull_dobell, prime_power_factors
from tests.reference import brute_period, gen


class TestLCG(unittest.TestCase):
    def test_transition_and_reduction(self):
        p = LCGParams(5, 7, 52)
        self.assertEqual(p.step(10), (5 * 10 + 7) % 52)   # 57 -> 5
        self.assertEqual(p.step(51), (5 * 51 + 7) % 52)   # 262 -> 2
        self.assertEqual(p.rollout(0, 4), (7, 42, 5 * 42 % 52 + 7, ((5 * 42 + 7) % 52 * 5 + 7) % 52))

    def test_matches_reference_generator(self):
        for a, c, s in [(9, 3, 0), (25, 1, 51), (17, 49, 20), (0, 5, 3), (13, 2, 4)]:
            self.assertEqual(list(LCG(LCGParams(a, c), s).take(40)), gen(a, c, 52, s, 40))

    def test_seed_is_not_an_output(self):
        g = LCG(LCGParams(5, 1), 7)
        self.assertEqual(g.next(), 36)   # first output is f(seed), not the seed

    def test_cycle_structure_matches_bruteforce(self):
        for a in range(0, 52, 3):
            for c in range(0, 52, 5):
                for s in range(0, 52, 7):
                    tail, cyc = LCGParams(a, c).cycle_structure(s)
                    self.assertEqual(cyc, brute_period(a, c, 52, gen(a, c, 52, s, tail + 1)[-1]))

    def test_hull_dobell_exhaustive(self):
        for m in (4, 12, 13, 26, 52):
            for a in range(m):
                for c in range(m):
                    full = all(brute_period(a, c, m, x) == m and len({(a * y + c) % m for y in range(m)}) == m
                               for x in range(m))
                    self.assertEqual(hull_dobell(a, c, m), full, (a, c, m))

    def test_mod52_full_period_only_for_a_equal_1(self):
        a_ok = {a for a in range(52) for c in range(52) if hull_dobell(a, c, 52)}
        self.assertEqual(a_ok, {1})

    def test_all_challenge_parameters_are_permutations(self):
        for a in (5, 9, 17, 21, 25, 29, 33, 37, 41, 45, 49):
            self.assertEqual(gcd(a, 52), 1)
            self.assertTrue(LCGParams(a, 1).is_permutation)

    def test_factorisation(self):
        self.assertEqual(prime_power_factors(52), [(2, 2, 4), (13, 1, 13)])
        self.assertEqual(prime_power_factors(13), [(13, 1, 13)])

    def test_invalid_inputs(self):
        for bad in [(52, 0, 52), (-1, 0, 52), (1, 52, 52), (1.5, 0, 52), (True, 0, 52)]:
            with self.assertRaises(ValueError):
                LCGParams(*bad)
        with self.assertRaises(ValueError):
            LCGParams(1, 1, 1)
        with self.assertRaises(ValueError):
            LCG(LCGParams(1, 1), 52)
        with self.assertRaises(ValueError):
            LCGParams(1, 1).rollout(0, -1)


if __name__ == "__main__":
    unittest.main()
