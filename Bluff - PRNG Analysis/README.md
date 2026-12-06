# Bluff - Modular PRNG Predictability Analysis

A reproducible cryptanalysis of the linear congruential generator (LCG) `x' = (a x + c) mod 52` behind the CTF card-game
challenge **"Chance Is a Convenient Lie" (Bluff)**, including its 12-round parameter resets. Pure Python standard library.

**Research question.** How many observable outputs are needed to predict future outputs from an LCG modulo 52, and how do
parameter ambiguity, output mapping and periodic resets affect prediction reliability?

## Findings (all measured here; details in `docs/experimental_results.md`)
* **Three consecutive outputs suffice.** For all 10,368 legal challenge tuples (exhaustive), 2 outputs leave 52 consistent `(a, c)` pairs and no prediction; 3 outputs give a unique `(a, c)` and a correct prediction of the next 3 cards. 0 wrong committed predictions in every experiment.
* **Parameter ambiguity does not block prediction.** Theorem + tests: consistent candidates agree on the whole future from 3 outputs. On 20,000 synthetic mod-52 tuples only 21.3% are unique, 100% are predicted.
* **The challenge's own filters guarantee uniqueness** (every consecutive difference is invertible mod 52).
* **Resets cost one learning round per 12-round block.** Original game played with public information only: 1000/1000 wins, 1 learning round each. Gluing observations across a reset was detected as inconsistent in 3000/3000 trials.

## Scope and limitations
Noise-free full-state observations; supplied configuration only; claim-statistics leakage and non-contiguous observations are not analysed; some experiments are labelled SYNTHETIC. See `docs/limitations.md`.

## Install / test / reproduce
```bash
python -m venv .venv && . .venv/bin/activate       # optional
pip install -e .                                    # or: export PYTHONPATH=src
python -m unittest discover -s tests -t .           # 54 tests, ~35 s (pytest also works if installed)
python scripts/run_analysis.py                      # regenerate all results (~30 s)
python scripts/make_summary.py                      # results/summary.md
python scripts/run_benchmarks.py                    # timings (machine dependent)
```
Single experiment: `python scripts/run_analysis.py --only A C`. Results are byte-identical across runs.

## Minimal example
```python
from bluff_prng import predict, recover
cards = [21, 36, 15]                      # three consecutive dealt card numbers (0..51)
print(recover(cards).unique_params)       # (9, 3)
print(predict(cards, horizon=3).values)   # (34, 49, 28): next three cards, only if determined
```
Card text <-> number: `bluff_prng.observations.number_to_card / card_to_number`.

## Algorithm
Subtract adjacent LCG equations to get `a d_i = d_{i+1} (mod 52)`; solve each linear congruence without inverting non-units (g solutions or none), intersect over all differences, derive `c`, and validate each candidate against all observed transitions. Report unique / ambiguous / inconsistent / insufficient. Predict only where all candidates agree. Segments separated by a reset are never linked. Proofs: `docs/mathematical_model.md`.

## Repository structure
```
src/bluff_prng/   lcg.py  observations.py  recover_parameters.py  predict.py
                  challenge_model.py  reset_analysis.py  strategy.py  original.py  experiments.py
tests/            54 unittest tests + brute-force reference (reference.py) + real transcript fixture
scripts/          run_analysis.py  make_summary.py  run_benchmarks.py
original_challenge/  unmodified supplied files (ground truth only; contains the CTF flag - see README)
results/ docs/ data/
```
Not included by design: no placeholder modules. `challenge_model.py`, `strategy.py`, `original.py` were added beyond the suggested tree (independent model of the challenge, game-playing attacker, ground-truth loader).

## References and attribution
Hull & Dobell (1962), *SIAM Review* 4(3); Knuth, *TAOCP* vol. 2 s3.2.1. The challenge ("Chance Is a Convenient Lie") and its reference solver are the original author's work, preserved unmodified. License: MIT.
