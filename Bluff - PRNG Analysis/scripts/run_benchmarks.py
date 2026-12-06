#!/usr/bin/env python3
"""Micro-benchmark: algebraic recovery vs. an exhaustive (a, c) scan.  Writes results/benchmarks.json.
Timings are machine-dependent and therefore NOT part of the deterministic result files."""
import json
import os
import platform
import random
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from bluff_prng.lcg import LCGParams  # noqa: E402
from bluff_prng.recover_parameters import recover  # noqa: E402


def exhaustive(seq, m=52):
    pairs = list(zip(seq, seq[1:]))
    return [(a, c) for a in range(m) for c in range(m) if all((a * x + c) % m == y for x, y in pairs)]


def bench(fn, seqs, reps=3):
    best = None
    for _ in range(reps):
        t = time.perf_counter()
        for s in seqs:
            fn(s)
        dt = (time.perf_counter() - t) / len(seqs)
        best = dt if best is None else min(best, dt)
    return best * 1e6  # microseconds per call


def main():
    rng = random.Random(1)
    out = {"python": platform.python_version(), "platform": platform.platform(), "unit": "microseconds per call (best of 3)", "rows": []}
    for n in (2, 3, 6, 12, 36):
        seqs = [LCGParams(rng.randrange(52), rng.randrange(52)).rollout(rng.randrange(52), n) for _ in range(300)]
        assert all(recover(s).candidates == tuple(exhaustive(s)) for s in seqs[:50])
        out["rows"].append({"n_obs": n, "algebraic_us": round(bench(recover, seqs), 1),
                            "exhaustive_us": round(bench(exhaustive, seqs), 1)})
    path = os.path.join(ROOT, "results", "benchmarks.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
