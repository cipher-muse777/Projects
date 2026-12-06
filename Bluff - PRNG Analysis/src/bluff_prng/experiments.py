"""Reproducible experiments A-F (see docs/methodology.md for definitions).

All randomness comes from ``random.Random(seed)`` with seeds fixed in
``SEEDS``.  Challenge-model experiments enumerate *every* legal
``(a, c, seed)`` tuple (10,368), so they involve no sampling at all.
Anything outside the challenge's legal parameter set is labelled SYNTHETIC.
"""

from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict
from math import gcd
from typing import Callable, Dict, Iterable, List, Optional, Sequence

from .challenge_model import (CARDS_PER_ROUND, GOOD_AC, GOOD_PARAMS, MODULUS, VALID_A)
from .lcg import LCGParams
from .predict import predict_from_recovery
from .recover_parameters import RecoveryStatus, recover
from .reset_analysis import RESET_MODES, synthetic_stream
from .strategy import BLUFF, BlockAttacker

SEEDS = {"synthetic_z52": 52001, "other_moduli": 52005, "reset": 52003, "game_master": "bluff-experiment-master"}
HORIZON = 3     # one dealer round = 3 cards; "round_*" metrics ask for all 3

TRIAL_FIELDS = ["model", "config", "group", "n_obs", "trials", "unique", "ambiguous", "inconsistent",
                "insufficient", "next_determined", "next_wrong", "round_determined", "round_wrong",
                "mean_candidates"]

CONFIGS = {   # name -> (use legal-parameter prior, use successor map)
    "unrestricted": (False, False),   # what solve.py effectively does
    "legal_prior": (True, False),
    "unrestricted+map": (False, True),
}


def write_csv(path: str, rows: List[dict], fields: Sequence[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(fields), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (("%.6f" % v) if isinstance(v, float) else v) for k, v in r.items()})


def write_json(path: str, obj) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, sort_keys=True)
        fh.write("\n")


def run_observation_trials(tuples: Sequence[tuple], m: int, n_values: Sequence[int],
                           group_fn: Callable[[tuple], List[str]], model: str,
                           config: str) -> List[dict]:
    """For each ``(a, c, seed)`` observe the first ``n`` outputs, recover, predict
    the next ``HORIZON`` outputs and score against the held-out truth.

    ``next_*`` = first held-out output; ``round_*`` = all three.  A prediction
    that is committed but wrong is counted in ``*_wrong`` (must be 0 for a
    sound method on data that really comes from an LCG).
    """
    prior, use_map = CONFIGS[config]
    allowed = GOOD_AC if prior else None
    acc: Dict[tuple, Counter] = defaultdict(Counter)
    ncand: Dict[tuple, int] = defaultdict(int)
    nmax = max(n_values)
    for t in tuples:
        a, c, s = t
        seq = LCGParams(a, c, m).rollout(s, nmax + HORIZON)
        groups = group_fn(t)
        for n in n_values:
            obs = seq[:n]
            rec = recover(obs, m, allowed)
            pred = predict_from_recovery(rec, obs, HORIZON, use_map) if obs else None
            truth = seq[n:n + HORIZON]
            for g in groups:
                k = (g, n)
                cnt = acc[k]
                cnt["trials"] += 1
                cnt[rec.status.value] += 1
                ncand[k] += len(rec.candidates)
                v = pred.values if pred else ()
                if len(v) >= 1:
                    cnt["next_determined"] += 1
                    cnt["next_wrong"] += v[0] != truth[0]
                if len(v) == HORIZON:
                    cnt["round_determined"] += 1
                    cnt["round_wrong"] += tuple(v) != tuple(truth)
    rows = []
    for (g, n), cnt in sorted(acc.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        rows.append({"model": model, "config": config, "group": g, "n_obs": n,
                     "trials": cnt["trials"], "unique": cnt["unique"], "ambiguous": cnt["ambiguous"],
                     "inconsistent": cnt["inconsistent"], "insufficient": cnt["insufficient"],
                     "next_determined": cnt["next_determined"], "next_wrong": cnt["next_wrong"],
                     "round_determined": cnt["round_determined"], "round_wrong": cnt["round_wrong"],
                     "mean_candidates": ncand[(g, n)] / cnt["trials"]})
    return rows


def exp_a_observation_count(n_values: Sequence[int] = (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13)) -> List[dict]:
    """Exhaustive over all 10,368 legal tuples; three analysis configurations."""
    rows: List[dict] = []
    for cfg in CONFIGS:
        rows += run_observation_trials(GOOD_PARAMS, MODULUS, n_values, lambda t: ["all"],
                                       "challenge", cfg)
    return rows


def exp_b_parameter_coverage(n_values: Sequence[int] = (2, 3, 4, 6), n_synth: int = 20000) -> dict:
    """(i) challenge tuples grouped by multiplier; (ii) SYNTHETIC tuples drawn
    uniformly from all of Z_52^3 (including degenerate / non-permutation maps)."""
    chal = run_observation_trials(GOOD_PARAMS, MODULUS, n_values, lambda t: ["a=%d" % t[0]],
                                  "challenge", "unrestricted")
    rng = random.Random(SEEDS["synthetic_z52"])
    synth_tuples = [(rng.randrange(52), rng.randrange(52), rng.randrange(52)) for _ in range(n_synth)]

    def classify(t):
        a, c, s = t
        p = LCGParams(a, c, MODULUS)
        tail, cyc = p.cycle_structure(s)
        g = ["all"]
        g.append("permutation" if p.is_permutation else "non-permutation")
        g.append("cycle<=2" if cyc <= 2 else ("tail>0" if tail > 0 else "pure-cycle>2"))
        g.append("gcd(a,52)=%d" % gcd(a, 52))
        return g

    synth = run_observation_trials(synth_tuples, MODULUS, n_values, classify, "synthetic_z52", "unrestricted")
    return {"challenge_by_a": chal, "synthetic_by_class": synth}


def exp_c_reset(trials: int = 3000, n1: int = 6, n2_values: Sequence[int] = (3, 6)) -> List[dict]:
    """Compare per-segment analysis against gluing across a reset (negative control)."""
    rows = []
    for mode in RESET_MODES:
        rng = random.Random(SEEDS["reset"])
        streams = [synthetic_stream(mode, rng, 2) for _ in range(trials)]
        for n2 in n2_values:
            tally: Dict[str, Counter] = defaultdict(Counter)
            for b1, b2 in streams:
                tail1, head2 = tuple(b1[-n1:]), tuple(b2[:n2])
                truth = tuple(b2[n2:n2 + HORIZON])
                analyses = {"independent_block2": [head2],
                            "naive_concatenation": [tail1 + head2],
                            "segment_joint": [tail1, head2]}
                for name, obs in analyses.items():
                    rec = recover(obs, MODULUS)
                    pred = predict_from_recovery(rec, obs, HORIZON)
                    c = tally[name]
                    c["trials"] += 1
                    c[rec.status.value] += 1
                    if pred.values:
                        c["committed"] += 1
                        c["wrong_commit"] += pred.values != truth[:len(pred.values)]
                    c["round_correct"] += pred.values == truth
            for name, c in tally.items():
                rows.append({"reset_mode": mode, "synthetic": mode != "params_and_state", "n1": n1,
                             "n2": n2, "analysis": name, "trials": c["trials"], "unique": c["unique"],
                             "ambiguous": c["ambiguous"], "inconsistent": c["inconsistent"],
                             "committed": c["committed"], "wrong_commit": c["wrong_commit"],
                             "round_correct": c["round_correct"]})
    return rows


C_FIELDS = ["reset_mode", "synthetic", "n1", "n2", "analysis", "trials", "unique", "ambiguous",
            "inconsistent", "committed", "wrong_commit", "round_correct"]


def exp_d_ambiguity(n_values: Sequence[int] = (2, 3, 4)) -> dict:
    """Different parameters, same observed prefix, different (or identical) futures."""
    out: dict = {"counts": [], "examples": {}}
    first = None
    for n in n_values:
        undetermined = prior_undetermined = 0
        for a, c, s in GOOD_PARAMS:
            seq = LCGParams(a, c, MODULUS).rollout(s, n + 1)
            rec = recover(seq[:n], MODULUS)
            p = predict_from_recovery(rec, seq[:n], 1)
            if not p.fully_determined:
                undetermined += 1
                if first is None and n == 2:
                    first = (a, c, s, seq, p)
            rp = recover(seq[:n], MODULUS, GOOD_AC)
            if not predict_from_recovery(rp, seq[:n], 1).fully_determined:
                prior_undetermined += 1
        out["counts"].append({"n_obs": n, "tuples": len(GOOD_PARAMS), "next_undetermined_unrestricted": undetermined,
                              "next_undetermined_legal_prior": prior_undetermined})
    a, c, s, seq, p = first
    prefix = seq[:2]
    alt_val = next(v for v in p.next_options if v != seq[2])
    a2, c2 = next((x, y) for x, y in p.recovery.candidates if (x * prefix[-1] + y) % MODULUS == alt_val)
    ok = all((a2 * x + c2) % MODULUS == y for x, y in zip(prefix, prefix[1:]))
    out["examples"]["disagreeing_futures"] = {
        "observed_prefix": list(prefix), "true_params": [a, c], "true_next": seq[2],
        "alternative_params": [a2, c2], "alternative_next": (a2 * prefix[-1] + c2) % MODULUS,
        "alternative_reproduces_prefix": ok, "n_consistent_candidates": len(p.recovery.candidates)}
    # SYNTHETIC: parameters ambiguous after 3 outputs but futures identical
    for a0 in range(MODULUS):
        for c0 in range(MODULUS):
            for s0 in range(MODULUS):
                sq = LCGParams(a0, c0, MODULUS).rollout(s0, 3)
                r = recover(sq, MODULUS)
                if r.status is RecoveryStatus.AMBIGUOUS and len(set(sq)) == 3:   # non-degenerate example
                    futures = {LCGParams(x, y, MODULUS).rollout(sq[-1], 12) for x, y in r.candidates}
                    out["examples"]["ambiguous_params_identical_future"] = {
                        "observed": list(sq), "n_candidates": len(r.candidates),
                        "candidates_first5": [list(t) for t in r.candidates[:5]],
                        "distinct_futures_over_12_steps": len(futures), "synthetic": True}
                    return out
    return out


def exp_e_other_moduli(moduli: Sequence[int] = (4, 13, 26, 52, 53, 64), n_values: Sequence[int] = (2, 3, 4, 5),
                       n_sample: int = 20000) -> List[dict]:
    """SYNTHETIC supplementary study: uniform (a, c, seed) over Z_m (exhaustive if m^3 <= n_sample)."""
    rows = []
    for m in moduli:
        if m ** 3 <= n_sample:
            tuples = [(a, c, s) for a in range(m) for c in range(m) for s in range(m)]
        else:
            rng = random.Random(SEEDS["other_moduli"] + m)
            tuples = [(rng.randrange(m), rng.randrange(m), rng.randrange(m)) for _ in range(n_sample)]
        rows += run_observation_trials(tuples, m, n_values, lambda t: ["all"], "m=%d" % m, "unrestricted")
    return rows


def exp_f_game(sessions: int = 1000, max_rounds: int = 300) -> List[dict]:
    """Play the *original* game in-process using only public information."""
    from .original import load_original_challenge
    ch = load_original_challenge()
    rows = []
    for name, (prior, use_map) in CONFIGS.items():
        wins = wrong = 0
        rounds_to_win: List[int] = []
        learning: List[int] = []
        for i in range(sessions):
            g = ch.new_game(master_seed=SEEDS["game_master"], session_id="exp-f-%d" % i, claim_seed=i)
            att = BlockAttacker(GOOD_AC if prior else None, use_map)
            learn = 0
            while not g["over"] and g["round"] < max_rounds:
                ch.start_round(g)
                rank, cnt = g["claim"]
                choice, predicted = att.choose(g["round"], rank, cnt)
                res = ch.play_choice(g, choice)
                if predicted and not res["correct"]:
                    wrong += 1
                learn += not predicted
                att.observe(res["revealed"])
            wins += g["won"]
            if g["won"]:
                rounds_to_win.append(g["round"])
                learning.append(learn)
        hist = Counter(rounds_to_win)
        rows.append({"config": name, "sessions": sessions, "wins": wins, "wrong_predicted_decisions": wrong,
                     "mean_rounds_to_win": sum(rounds_to_win) / max(1, len(rounds_to_win)),
                     "max_rounds_to_win": max(rounds_to_win) if rounds_to_win else 0,
                     "mean_learning_rounds": sum(learning) / max(1, len(learning)),
                     "rounds_histogram": json.dumps(dict(sorted(hist.items())))})
    return rows


F_FIELDS = ["config", "sessions", "wins", "wrong_predicted_decisions", "mean_rounds_to_win",
            "max_rounds_to_win", "mean_learning_rounds", "rounds_histogram"]
