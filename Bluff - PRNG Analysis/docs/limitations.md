# Limitations and unresolved items

**Established vs measured vs hypothesised**
* *Established (proved + tested):* recovery conditions, the three-output prediction theorem, uniqueness inside the challenge space, Hull-Dobell for 52.
* *Measured:* everything in `docs/experimental_results.md`.
* *Hypotheses / future work:* the items below.

**Threat model.** The attacker knows the recurrence form and modulus, sees exact card values (via Call Bluff), and the generator is not re-seeded from outside entropy. Results do not transfer to settings with truncated/noisy outputs, unknown modulus, or hidden state bits.

**Not done / not claimed**
* Claim-based leakage: the dealer's claims are truthful with p = 0.5 but the rank-selection and false-count weights are not symmetric (`make_claim`). An attacker who never calls bluff might extract a statistical edge; this was **not analysed**.
* Gaps: the strategy only advances when a full round is determined or revealed. Reconstruction from non-contiguous observations (skipped rounds with unknown cards) is not implemented.
* `PER_SESSION_PARAMS = False` and `MAX_ROUNDS` configurations were not analysed; the real master seed and any live deployment differences are unknown.
* Experiment F plays the original game in-process; the TCP path was exercised only once, with the unmodified `solve.py` (5 rounds, single run).
* Experiment C measured gluing detection only for `n1 = 6` and uniform legal parameters; the synthetic reset modes are my constructions, not features of the challenge.
* Experiment E/B2 sampling (20,000 tuples) is not exhaustive for m = 52, 53, 64 and is uniform over parameters, not weighted by any real distribution.
* Tools: Python 3.12.3 only; `pytest` was not installable offline, so the 54-test suite is `unittest` (pytest-compatible but **not run under pytest**). No CI, no coverage measurement.
* The original source contains the CTF flag and a default master seed in plaintext; see `original_challenge/README.md`.
