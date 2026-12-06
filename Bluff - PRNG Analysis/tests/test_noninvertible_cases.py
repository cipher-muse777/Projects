import unittest

from bluff_prng.recover_parameters import RecoveryStatus, recover, solve_linear_congruence
from tests.reference import brute_candidates, gen


class TestNonInvertible(unittest.TestCase):
    def test_linear_congruence_exhaustive(self):
        for m in (4, 12, 13, 26, 52):
            for coef in range(-m, 2 * m):
                for rhs in range(-m, 2 * m):
                    want = [x for x in range(m) if (coef * x - rhs) % m == 0]
                    self.assertEqual(solve_linear_congruence(coef, rhs, m), want, (m, coef, rhs))

    def test_even_difference_gives_multiple_a(self):
        # first difference 26 = gcd(26,52): two values of a mod 52 satisfy 26 a = d1
        seq = [0, 26, 0]                # d0 = 26, d1 = 26 (mod 52): 26*a = 26 holds for every odd a
        r = recover(seq)
        self.assertEqual(list(r.candidates), brute_candidates([seq], 52))
        self.assertGreater(len(r.candidates), 1)
        self.assertEqual(r.status, RecoveryStatus.AMBIGUOUS)

    def test_difference_divisible_by_13(self):
        # find a start whose first difference is a nonzero multiple of 13 (non-invertible mod 52)
        seq = next(q for q in (gen(9, 5, 52, st, 3) for st in range(52))
                   if (q[1] - q[0]) % 13 == 0 and (q[1] - q[0]) % 52 != 0)
        r = recover(seq)
        self.assertEqual(list(r.candidates), brute_candidates([seq], 52))
        self.assertGreater(len(r.candidates), 1)

    def test_zero_difference(self):
        r = recover([7, 7, 7, 7])        # a x + c = x fixed point; many (a, c) fit
        self.assertEqual(list(r.candidates), brute_candidates([[7, 7, 7, 7]], 52))
        self.assertEqual(r.status, RecoveryStatus.AMBIGUOUS)

    def test_no_solution_branch(self):
        self.assertEqual(solve_linear_congruence(26, 1, 52), [])
        self.assertEqual(recover([0, 26, 27]).status, RecoveryStatus.INCONSISTENT)  # 26a = 1 impossible


if __name__ == "__main__":
    unittest.main()
