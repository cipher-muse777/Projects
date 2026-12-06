#!/usr/bin/env python3
"""Regenerate every result file.  Usage: python scripts/run_analysis.py [--only A B C D E F] [--out results]

Result CSV/JSON files are deterministic (byte-identical across runs).  Wall-clock
times are written separately to ``<out>/runtime.json`` and are NOT deterministic.
"""
import argparse
import json
import os
import platform
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from bluff_prng import experiments as ex  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=list("ABCDEF"))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    rt_path = os.path.join(args.out, "runtime.json")
    runtime = json.load(open(rt_path)) if os.path.exists(rt_path) else {}
    runtime["python"] = platform.python_version()
    runtime["platform"] = platform.platform()
    p = lambda f: os.path.join(args.out, f)
    for exp in args.only:
        t = time.time()
        if exp == "A":
            ex.write_csv(p("exp_a_observation_count.csv"), ex.exp_a_observation_count(), ex.TRIAL_FIELDS)
        elif exp == "B":
            r = ex.exp_b_parameter_coverage()
            ex.write_csv(p("exp_b_challenge_by_multiplier.csv"), r["challenge_by_a"], ex.TRIAL_FIELDS)
            ex.write_csv(p("exp_b_synthetic_by_class.csv"), r["synthetic_by_class"], ex.TRIAL_FIELDS)
        elif exp == "C":
            ex.write_csv(p("exp_c_reset.csv"), ex.exp_c_reset(), ex.C_FIELDS)
        elif exp == "D":
            ex.write_json(p("exp_d_ambiguity.json"), ex.exp_d_ambiguity())
        elif exp == "E":
            ex.write_csv(p("exp_e_other_moduli.csv"), ex.exp_e_other_moduli(), ex.TRIAL_FIELDS)
        elif exp == "F":
            ex.write_csv(p("exp_f_game.csv"), ex.exp_f_game(), ex.F_FIELDS)
        else:
            sys.exit("unknown experiment %r" % exp)
        runtime["exp_" + exp + "_seconds"] = round(time.time() - t, 2)
        print("experiment", exp, "done in %.1fs" % (time.time() - t), flush=True)
    ex.write_json(rt_path, runtime)
    ex.write_json(p("metadata.json"), {"seeds": ex.SEEDS, "horizon": ex.HORIZON, "modulus": 52,
                                       "challenge_tuples": len(ex.GOOD_PARAMS), "configs": ex.CONFIGS})


if __name__ == "__main__":
    main()
