# Experimental results

All numbers below are produced by `python scripts/run_analysis.py` and rendered by `python scripts/make_summary.py` (this page embeds `results/summary.md` verbatim). Raw machine-readable files are in `results/`. Methodology and metric definitions: `docs/methodology.md`. "SYNTHETIC" marks anything outside the challenge's legal parameter set.

## Findings (measured in this project)
1. **Threshold at three outputs (challenge model).** With 1 output nothing can be inferred; with 2 outputs exactly 52 `(a, c)` pairs survive for every one of the 10,368 legal tuples (8.33 on average if the legal-parameter prior is applied) and the next output is never determined, even with the prior. With >= 3 outputs, 100% of tuples are recovered uniquely and the following 3 cards are predicted correctly. No committed prediction was ever wrong (0 in every row of every experiment).
2. **One learning round is enough.** Because a Call Bluff reveals 3 cards, one round yields the 3 outputs needed. Playing the original game with public information only, 1000/1000 sessions won, each with exactly 1 learning round; 485 sessions won at round 5 and 515 at round 6 (mean 5.515), the difference being whether the learning call happened to be correct (streak credit). Resetting every 12 rounds therefore costs the attacker one learning round per block, not a new brute force.
3. **Ambiguity does not imply unpredictability.** On 20,000 SYNTHETIC tuples uniform on Z_52^3, only 21.3% have a unique `(a, c)` after 3 outputs (mean 7.57 candidates), yet 100% have a determined future, as the theorem in `docs/mathematical_model.md` predicts. Multipliers with `gcd(a,52) > 1` are never unique after 3 outputs but are still always predicted. The same holds for m in {4,13,26,53,64}.
4. **The challenge's own constraints remove all non-invertible cases.** In the legal space every difference is a unit mod 52 (proved, and checked exhaustively), so the ambiguity seen in synthetic data never occurs in the challenge.
5. **Resets.** In the real reset mode (parameters *and* state change) analysing the new block alone worked in 3000/3000 trials; naively concatenating the last 6 values of block 1 with block 2 produced a data set no affine map can explain in 3000/3000 trials (detected as `inconsistent`, so no prediction was made). In SYNTHETIC modes, a state-only reset allows joint multi-segment recovery (3000/3000), and gluing still failed 2949/3000 times (the 51 survivors predicted correctly by coincidence). Detection of gluing relies on exact, noise-free data and was measured only for `n1 = 6`.
6. **Successor map.** Adding the parameter-free successor map to the algebraic method changed no measured outcome (rows `unrestricted+map` equal `unrestricted`), because the algebraic method is already complete from 3 outputs. The map's stand-alone strength (it needs a repeated state, i.e. >= 13 values for a 12-cycle) follows from the cycle structure but was **not separately measured**.
7. **Cost** (single machine, Python 3.12, best of 3): algebraic recovery 13-87 microseconds per call versus 0.75-1.5 ms for exhaustive scan of all 2,704 pairs (`results/benchmarks.json`).

At n=2 in the synthetic space the next output is determined exactly when the two observed values are equal (checked: 1451/1451 determined cases).

## Tables
### Experiment A - challenge model, all 10,368 legal tuples (exhaustive)

Configuration `unrestricted`

| n observed | tuples | unique (a,c) | ambiguous | insufficient | next output determined | next wrong | all 3 cards of a round determined | round wrong | mean #candidates |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 10368 | 0.0% | 0.0% | 100.0% | 0.0% | 0 | 0.0% | 0 | 0.00 |
| 2 | 10368 | 0.0% | 100.0% | 0.0% | 0.0% | 0 | 0.0% | 0 | 52.00 |
| 3 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 4 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 5 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 6 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 7 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 8 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 9 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 12 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 13 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |

Configuration `legal_prior`

| n observed | tuples | unique (a,c) | ambiguous | insufficient | next output determined | next wrong | all 3 cards of a round determined | round wrong | mean #candidates |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 10368 | 0.0% | 0.0% | 100.0% | 0.0% | 0 | 0.0% | 0 | 0.00 |
| 2 | 10368 | 0.0% | 100.0% | 0.0% | 0.0% | 0 | 0.0% | 0 | 8.33 |
| 3 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 4 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 5 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 6 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 7 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 8 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 9 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 12 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 13 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |

Configuration `unrestricted+map`

| n observed | tuples | unique (a,c) | ambiguous | insufficient | next output determined | next wrong | all 3 cards of a round determined | round wrong | mean #candidates |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 10368 | 0.0% | 0.0% | 100.0% | 0.0% | 0 | 0.0% | 0 | 0.00 |
| 2 | 10368 | 0.0% | 100.0% | 0.0% | 0.0% | 0 | 0.0% | 0 | 52.00 |
| 3 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 4 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 5 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 6 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 7 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 8 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 9 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 12 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |
| 13 | 10368 | 100.0% | 0.0% | 0.0% | 100.0% | 0 | 100.0% | 0 | 1.00 |


### Experiment B1 - challenge model by multiplier a (unrestricted analysis)

| group | n | tuples | unique (a,c) | round determined | round wrong |
|---|---|---|---|---|---|
| a=17 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=17 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=25 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=25 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=29 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=29 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=33 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=33 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=37 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=37 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=41 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=41 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=45 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=45 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=49 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=49 | 3 | 1152 | 100.0% | 100.0% | 0 |
| a=9 | 2 | 1152 | 0.0% | 0.0% | 0 |
| a=9 | 3 | 1152 | 100.0% | 100.0% | 0 |


### Experiment B2 - SYNTHETIC: 20,000 tuples uniform on Z_52^3 (seed 52001)

| group | n | tuples | unique (a,c) | ambiguous | next determined | next wrong | round determined | round wrong | mean #cand |
|---|---|---|---|---|---|---|---|---|---|
| all | 2 | 20000 | 0.0% | 100.0% | 7.3% | 0 | 7.3% | 0 | 52.00 |
| all | 3 | 20000 | 21.3% | 78.7% | 100.0% | 0 | 100.0% | 0 | 7.57 |
| cycle<=2 | 2 | 3764 | 0.0% | 100.0% | 38.5% | 0 | 38.5% | 0 | 52.00 |
| cycle<=2 | 3 | 3764 | 4.4% | 95.6% | 100.0% | 0 | 100.0% | 0 | 27.44 |
| gcd(a,52)=1 | 2 | 9213 | 0.0% | 100.0% | 2.0% | 0 | 2.0% | 0 | 52.00 |
| gcd(a,52)=1 | 3 | 9213 | 46.2% | 53.8% | 100.0% | 0 | 100.0% | 0 | 3.85 |
| gcd(a,52)=13 | 2 | 767 | 0.0% | 100.0% | 25.4% | 0 | 25.4% | 0 | 52.00 |
| gcd(a,52)=13 | 3 | 767 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 26.19 |
| gcd(a,52)=2 | 2 | 4639 | 0.0% | 100.0% | 3.8% | 0 | 3.8% | 0 | 52.00 |
| gcd(a,52)=2 | 3 | 4639 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 5.83 |
| gcd(a,52)=26 | 2 | 382 | 0.0% | 100.0% | 47.6% | 0 | 47.6% | 0 | 52.00 |
| gcd(a,52)=26 | 3 | 382 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 38.39 |
| gcd(a,52)=4 | 2 | 4623 | 0.0% | 100.0% | 7.3% | 0 | 7.3% | 0 | 52.00 |
| gcd(a,52)=4 | 3 | 4623 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 7.50 |
| gcd(a,52)=52 | 2 | 376 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 52.00 |
| gcd(a,52)=52 | 3 | 376 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 52.00 |
| non-permutation | 2 | 10787 | 0.0% | 100.0% | 11.7% | 0 | 11.7% | 0 | 52.00 |
| non-permutation | 3 | 10787 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 10.75 |
| permutation | 2 | 9213 | 0.0% | 100.0% | 2.0% | 0 | 2.0% | 0 | 52.00 |
| permutation | 3 | 9213 | 46.2% | 53.8% | 100.0% | 0 | 100.0% | 0 | 3.85 |
| pure-cycle>2 | 2 | 10163 | 0.0% | 100.0% | 0.0% | 0 | 0.0% | 0 | 52.00 |
| pure-cycle>2 | 3 | 10163 | 40.3% | 59.7% | 100.0% | 0 | 100.0% | 0 | 2.57 |
| tail>0 | 2 | 6073 | 0.0% | 100.0% | 0.0% | 0 | 0.0% | 0 | 52.00 |
| tail>0 | 3 | 6073 | 0.0% | 100.0% | 100.0% | 0 | 100.0% | 0 | 3.64 |


### Experiment C - reset handling (3000 trials per row; n1 = 6 values before the boundary)

| reset mode | n2 | analysis | trials | unique | ambiguous | inconsistent | committed | wrong commits | 3-card round correct |
|---|---|---|---|---|---|---|---|---|---|
| params_and_state (real challenge) | 3 | independent_block2 | 3000 | 3000 | 0 | 0 | 3000 | 0 | 3000 |
| params_and_state (real challenge) | 3 | naive_concatenation | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| params_and_state (real challenge) | 3 | segment_joint | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| params_and_state (real challenge) | 6 | independent_block2 | 3000 | 3000 | 0 | 0 | 3000 | 0 | 3000 |
| params_and_state (real challenge) | 6 | naive_concatenation | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| params_and_state (real challenge) | 6 | segment_joint | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| state_only (SYNTHETIC) | 3 | independent_block2 | 3000 | 3000 | 0 | 0 | 3000 | 0 | 3000 |
| state_only (SYNTHETIC) | 3 | naive_concatenation | 3000 | 51 | 0 | 2949 | 51 | 0 | 51 |
| state_only (SYNTHETIC) | 3 | segment_joint | 3000 | 3000 | 0 | 0 | 3000 | 0 | 3000 |
| state_only (SYNTHETIC) | 6 | independent_block2 | 3000 | 3000 | 0 | 0 | 3000 | 0 | 3000 |
| state_only (SYNTHETIC) | 6 | naive_concatenation | 3000 | 51 | 0 | 2949 | 51 | 0 | 51 |
| state_only (SYNTHETIC) | 6 | segment_joint | 3000 | 3000 | 0 | 0 | 3000 | 0 | 3000 |
| params_only (SYNTHETIC) | 3 | independent_block2 | 3000 | 2759 | 241 | 0 | 3000 | 0 | 3000 |
| params_only (SYNTHETIC) | 3 | naive_concatenation | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| params_only (SYNTHETIC) | 3 | segment_joint | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| params_only (SYNTHETIC) | 6 | independent_block2 | 3000 | 2759 | 241 | 0 | 3000 | 0 | 3000 |
| params_only (SYNTHETIC) | 6 | naive_concatenation | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |
| params_only (SYNTHETIC) | 6 | segment_joint | 3000 | 0 | 0 | 3000 | 0 | 0 | 0 |


### Experiment D - ambiguity (challenge tuples: next output undetermined)

| n observed | tuples | undetermined (unrestricted) | undetermined (legal prior) |
|---|---|---|---|
| 2 | 10368 | 10368 | 10368 |
| 3 | 10368 | 0 | 0 |
| 4 | 10368 | 0 | 0 |


Example 1 (challenge parameters; disagreeing futures):

```json
{"alternative_next": 0, "alternative_params": [22, 40], "alternative_reproduces_prefix": true, "n_consistent_candidates": 52, "observed_prefix": [1, 10], "true_next": 39, "true_params": [9, 1]}
```


Example 2 (SYNTHETIC; ambiguous parameters, identical future):

```json
{"candidates_first5": [[1, 2], [27, 2]], "distinct_futures_over_12_steps": 1, "n_candidates": 2, "observed": [2, 4, 6], "synthetic": true}
```


### Experiment E - SYNTHETIC: other moduli (exhaustive if m^3 <= 20000, else 20,000 sampled tuples)

| modulus | n | tuples | unique (a,c) | next determined | next wrong | round wrong | mean #cand |
|---|---|---|---|---|---|---|---|
| m=4 | 2 | 64 | 0.0% | 50.0% | 0 | 0 | 4.00 |
| m=4 | 3 | 64 | 25.0% | 100.0% | 0 | 0 | 2.75 |
| m=4 | 4 | 64 | 25.0% | 100.0% | 0 | 0 | 2.75 |
| m=4 | 5 | 64 | 25.0% | 100.0% | 0 | 0 | 2.75 |
| m=13 | 2 | 2197 | 0.0% | 14.8% | 0 | 0 | 13.00 |
| m=13 | 3 | 2197 | 85.2% | 100.0% | 0 | 0 | 2.78 |
| m=13 | 4 | 2197 | 85.2% | 100.0% | 0 | 0 | 2.78 |
| m=13 | 5 | 2197 | 85.2% | 100.0% | 0 | 0 | 2.78 |
| m=26 | 2 | 17576 | 0.0% | 11.1% | 0 | 0 | 26.00 |
| m=26 | 3 | 17576 | 21.3% | 100.0% | 0 | 0 | 4.86 |
| m=26 | 4 | 17576 | 21.3% | 100.0% | 0 | 0 | 4.86 |
| m=26 | 5 | 17576 | 21.3% | 100.0% | 0 | 0 | 4.86 |
| m=52 | 2 | 20000 | 0.0% | 7.4% | 0 | 0 | 52.00 |
| m=52 | 3 | 20000 | 21.6% | 100.0% | 0 | 0 | 7.67 |
| m=52 | 4 | 20000 | 21.6% | 100.0% | 0 | 0 | 7.67 |
| m=52 | 5 | 20000 | 21.6% | 100.0% | 0 | 0 | 7.67 |
| m=53 | 2 | 20000 | 0.0% | 3.8% | 0 | 0 | 53.00 |
| m=53 | 3 | 20000 | 96.2% | 100.0% | 0 | 0 | 2.95 |
| m=53 | 4 | 20000 | 96.2% | 100.0% | 0 | 0 | 2.95 |
| m=53 | 5 | 20000 | 96.2% | 100.0% | 0 | 0 | 2.95 |
| m=64 | 2 | 20000 | 0.0% | 6.3% | 0 | 0 | 64.00 |
| m=64 | 3 | 20000 | 24.5% | 100.0% | 0 | 0 | 9.34 |
| m=64 | 4 | 20000 | 24.5% | 100.0% | 0 | 0 | 9.34 |
| m=64 | 5 | 20000 | 24.5% | 100.0% | 0 | 0 | 9.34 |


### Experiment F - original game played in-process with public information only (1000 sessions each)

| config | sessions | wins | wrong predicted decisions | mean rounds to win | max | mean learning rounds | histogram {rounds: sessions} |
|---|---|---|---|---|---|---|---|
| unrestricted | 1000 | 1000 | 0 | 5.515 | 6 | 1.00 | {"5": 485, "6": 515} |
| legal_prior | 1000 | 1000 | 0 | 5.515 | 6 | 1.00 | {"5": 485, "6": 515} |
| unrestricted+map | 1000 | 1000 | 0 | 5.515 | 6 | 1.00 | {"5": 485, "6": 515} |
