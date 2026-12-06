#!/usr/bin/env python3
"""Render results/summary.md (markdown tables) from the CSV/JSON result files."""
import csv
import json
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")


def rows(name):
    with open(os.path.join(R, name), newline="") as fh:
        return list(csv.DictReader(fh))


def pct(a, b):
    return "%.1f%%" % (100.0 * int(a) / int(b))


def table(head, body):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"] +
                     ["| " + " | ".join(str(x) for x in r) + " |" for r in body]) + "\n"


out = []
out.append("### Experiment A - challenge model, all 10,368 legal tuples (exhaustive)\n")
for cfg in ("unrestricted", "legal_prior", "unrestricted+map"):
    out.append("Configuration `%s`\n" % cfg)
    body = [[r["n_obs"], r["trials"], pct(r["unique"], r["trials"]), pct(r["ambiguous"], r["trials"]),
             pct(r["insufficient"], r["trials"]), pct(r["next_determined"], r["trials"]),
             r["next_wrong"], pct(r["round_determined"], r["trials"]), r["round_wrong"], "%.2f" % float(r["mean_candidates"])]
            for r in rows("exp_a_observation_count.csv") if r["config"] == cfg]
    out.append(table(["n observed", "tuples", "unique (a,c)", "ambiguous", "insufficient", "next output determined",
                      "next wrong", "all 3 cards of a round determined", "round wrong", "mean #candidates"], body))
out.append("\n### Experiment B1 - challenge model by multiplier a (unrestricted analysis)\n")
body = [[r["group"], r["n_obs"], r["trials"], pct(r["unique"], r["trials"]), pct(r["round_determined"], r["trials"]), r["round_wrong"]]
        for r in rows("exp_b_challenge_by_multiplier.csv") if r["n_obs"] in ("2", "3")]
out.append(table(["group", "n", "tuples", "unique (a,c)", "round determined", "round wrong"], body))
out.append("\n### Experiment B2 - SYNTHETIC: 20,000 tuples uniform on Z_52^3 (seed 52001)\n")
body = [[r["group"], r["n_obs"], r["trials"], pct(r["unique"], r["trials"]), pct(r["ambiguous"], r["trials"]),
         pct(r["next_determined"], r["trials"]), r["next_wrong"], pct(r["round_determined"], r["trials"]), r["round_wrong"],
         "%.2f" % float(r["mean_candidates"])]
        for r in rows("exp_b_synthetic_by_class.csv") if r["n_obs"] in ("2", "3")]
out.append(table(["group", "n", "tuples", "unique (a,c)", "ambiguous", "next determined", "next wrong", "round determined", "round wrong", "mean #cand"], body))
out.append("\n### Experiment C - reset handling (3000 trials per row; n1 = 6 values before the boundary)\n")
body = [[r["reset_mode"] + (" (SYNTHETIC)" if r["synthetic"] == "True" else " (real challenge)"), r["n2"], r["analysis"], r["trials"], r["unique"], r["ambiguous"], r["inconsistent"],
         r["committed"], r["wrong_commit"], r["round_correct"]] for r in rows("exp_c_reset.csv")]
out.append(table(["reset mode", "n2", "analysis", "trials", "unique", "ambiguous", "inconsistent", "committed", "wrong commits", "3-card round correct"], body))
d = json.load(open(os.path.join(R, "exp_d_ambiguity.json")))
out.append("\n### Experiment D - ambiguity (challenge tuples: next output undetermined)\n")
out.append(table(["n observed", "tuples", "undetermined (unrestricted)", "undetermined (legal prior)"],
                 [[c["n_obs"], c["tuples"], c["next_undetermined_unrestricted"], c["next_undetermined_legal_prior"]] for c in d["counts"]]))
out.append("\nExample 1 (challenge parameters; disagreeing futures):\n\n```json\n%s\n```\n" % json.dumps(d["examples"]["disagreeing_futures"], sort_keys=True))
out.append("\nExample 2 (SYNTHETIC; ambiguous parameters, identical future):\n\n```json\n%s\n```\n" % json.dumps(d["examples"]["ambiguous_params_identical_future"], sort_keys=True))
out.append("\n### Experiment E - SYNTHETIC: other moduli (exhaustive if m^3 <= 20000, else 20,000 sampled tuples)\n")
body = [[r["model"], r["n_obs"], r["trials"], pct(r["unique"], r["trials"]), pct(r["next_determined"], r["trials"]),
         r["next_wrong"], r["round_wrong"], "%.2f" % float(r["mean_candidates"])] for r in rows("exp_e_other_moduli.csv")]
out.append(table(["modulus", "n", "tuples", "unique (a,c)", "next determined", "next wrong", "round wrong", "mean #cand"], body))
out.append("\n### Experiment F - original game played in-process with public information only (1000 sessions each)\n")
body = [[r["config"], r["sessions"], r["wins"], r["wrong_predicted_decisions"], "%.3f" % float(r["mean_rounds_to_win"]),
         r["max_rounds_to_win"], "%.2f" % float(r["mean_learning_rounds"]), r["rounds_histogram"]] for r in rows("exp_f_game.csv")]
out.append(table(["config", "sessions", "wins", "wrong predicted decisions", "mean rounds to win", "max", "mean learning rounds", "histogram {rounds: sessions}"], body))
with open(os.path.join(R, "summary.md"), "w") as fh:
    fh.write("\n".join(out))
print("wrote results/summary.md")
