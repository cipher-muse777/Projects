# Methodology

Research question: *how many observable outputs are needed to predict future outputs of a mod-52 LCG, and how do parameter ambiguity, output mapping and periodic resets affect prediction reliability?*

## Definitions
* **Trial** = one hidden tuple `(a, c, seed)`; the observer sees outputs `x_1..x_n` (the seed is never shown); held-out truth is `x_{n+1..n+3}`.
* **Status** (`recover`): unique / ambiguous / inconsistent / insufficient (fewer than two consecutive outputs).
* **next determined**: all consistent candidates (and, in the `+map` configuration, the successor map) give one value for `x_{n+1}`. **round determined**: same for all of `x_{n+1..n+3}` (one dealer round).
* **wrong** counts committed predictions that differ from the held-out truth. A sound method must score 0.
* **Configurations**: `unrestricted` (all `(a,c)` in Z_52^2; equals what `solve.py` assumes), `legal_prior` (only the 216 `(a,c)` pairs occurring in `GOOD_PARAMS`), `unrestricted+map` (adds the successor map).
* **Training vs held-out**: recovery uses only `x_1..x_n`; scoring uses `x_{n+1..n+3}`, which are never shown to the analysis.

## Experiments
| ID | Question | Data | Seed / size |
|---|---|---|---|
| A | success vs number of outputs | all 10,368 legal tuples (exhaustive, no sampling) | n in {1..9,12,13} |
| B1 | per-multiplier coverage (challenge) | same tuples grouped by `a` | n in {2,3,4,6} |
| B2 | broader parameter space - **SYNTHETIC** | 20,000 tuples uniform in Z_52^3, grouped by gcd(a,52), permutation, tail/cycle class | seed 52001 |
| C | resets | 3,000 two-block streams per mode; independent vs naive concatenation (negative control) vs joint multi-segment | seed 52003; modes: `params_and_state` (the real challenge), `state_only` and `params_only` (**SYNTHETIC**) |
| D | ambiguous prefixes | counts over all legal tuples + constructed, machine-verified examples | exhaustive |
| E | other moduli - **SYNTHETIC** | m in {4,13,26,52,53,64}; exhaustive if m^3 <= 20,000 else 20,000 sampled (seed 52005+m) | |
| F | end-to-end | the *original* game played in-process via public information only | 1,000 sessions per config, `claim_seed = i` |

In C the observer holds the last `n1 = 6` values of block 1 and the first `n2 in {3, 6}` of block 2 and must predict the next 3 of block 2.

## Verification layers
1. Unit/property tests (54 tests, stdlib `unittest`) including an exhaustive brute-force reference for small moduli.
2. The independently derived challenge model equals the original's parameter list and dealt cards.
3. Every experiment records `*_wrong`; none is ever non-zero.
4. Results regenerate byte-identically from a clean copy (checked: A-F CSV/JSON identical). Wall-clock times are stored separately (`results/runtime.json`, `benchmarks.json`) because they are not deterministic.
