import csv
import os
import unittest

from bluff_prng import experiments as ex

RESULTS = os.path.join(os.path.dirname(__file__), "..", "results")


class TestExperimentReproducibility(unittest.TestCase):
    def test_same_seed_same_rows(self):
        self.assertEqual(ex.exp_c_reset(trials=60), ex.exp_c_reset(trials=60))
        self.assertEqual(ex.exp_e_other_moduli((13,), (2, 3), 2000), ex.exp_e_other_moduli((13,), (2, 3), 2000))

    def test_committed_results_regenerate_exactly(self):
        path = os.path.join(RESULTS, "exp_a_observation_count.csv")
        if not os.path.exists(path):
            self.skipTest("results not generated yet")
        fresh = ex.exp_a_observation_count((2, 3))
        with open(path, newline="") as fh:
            stored = [r for r in csv.DictReader(fh) if r["n_obs"] in ("2", "3")]
        self.assertEqual(len(fresh), len(stored))
        for f, s in zip(fresh, stored):
            for k in ("config", "n_obs", "trials", "unique", "ambiguous", "next_determined", "next_wrong"):
                self.assertEqual(str(f[k]), s[k], (k, f, s))

    def test_no_committed_prediction_is_ever_wrong(self):
        rows = ex.exp_e_other_moduli((12, 13), (2, 3, 4), 6000)
        self.assertTrue(all(r["next_wrong"] == 0 and r["round_wrong"] == 0 for r in rows))

    def test_exp_d_examples_verify(self):
        d = ex.exp_d_ambiguity((2, 3))
        e = d["examples"]["disagreeing_futures"]
        self.assertTrue(e["alternative_reproduces_prefix"])
        self.assertNotEqual(e["true_next"], e["alternative_next"])
        self.assertEqual(d["examples"]["ambiguous_params_identical_future"]["distinct_futures_over_12_steps"], 1)


if __name__ == "__main__":
    unittest.main()
