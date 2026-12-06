# Audit of the original "Bluff" challenge

Scope: the three supplied files (`challenge.py`, `server.py`, `solve.py`), preserved **unmodified** in
`original_challenge/` (SHA-256 prefixes `afc2772e…`, `c2a29956…`, `1de56d99…`, checked against the uploads).
Everything below is labelled **[verified]** (done by execution in this project), **[read]** (from reading the
source only) or **[unknown]**.

## Entry points and data flow
* `server.py` - TCP front end. `Handler.play()` creates `challenge.new_game()`, loops `start_round` -> prompt -> `play_choice`. [read]
* `challenge.py` - all game logic; no networking. `start_round()` advances the LCG and deals 3 cards; `make_claim()` produces the dealer's claim; `play_choice()` scores 1=Truth / 2=Call Bluff / 3=Pass. [read]
* `solve.py` - reference solver: Call Bluff to see cards, brute-force `(a, c)`, predict, answer. [read]

## The generator [verified unless noted]
* Recurrence: `x_next = (a*x + c) % 52` (`lcg_next`). Modulus exactly 52. Same recurrence for every block.
* Output map: the dealt card number **is** the state (`number_to_card(v)`, `0 <= v < 52`, one-to-one). No hidden output transformation. [read + test_edge_cases: encoding is a bijection]
* The seed (state before the first deal) is **never dealt**; the first visible value is `f(seed)`. [read; test_lcg `test_seed_is_not_an_output`]
* Legal parameters: `a` in `{5,9,17,21,25,29,33,37,41,45,49}` (a = 1 mod 4, excluding 1 and 13), `c` odd and not a multiple of 13 (24 values). `GOOD_PARAMS` keeps `(a, c, seed)` whose orbit has >= 2 distinct ranks (`v % 13`) and length 12 (any length if `a == 25`). Independently re-derived in `challenge_model.py`; the 10,368 tuples are identical to the original's list (`test_resets`).
* Every legal `(a, c)` is a **permutation** of Z_52 (gcd(a,52)=1), so every orbit is a pure cycle (no tail). Cycle length is 12 for the 8 multipliers {9,17,29,33,37,41,45,49} and 4 for `a = 25` (1,152 tuples each).
* Full period is impossible: Hull-Dobell for m = 52 forces `a = 1 (mod 52)` (checked by exhaustion over all `(a, c)`); the author's comment is correct.

## Resets [verified]
* A *block* is 12 rounds = 36 cards. At the first round of every block the state is set to a new seed and **new `(a, c, seed)`** are drawn; the code forces `(a, c)` to differ from the previous block.
* Dealt cards equal our model `rollout(seed, 36)` for 3 blocks x 5 sessions, read from the original game state (used as ground truth in tests only).
* Because the cycle length divides 36, each block replays its cycle 3 times (12-cycle) or 9 times (a = 25, 4-cycle).

## What the player observes
* Observable: the claim text (rank, count), the cards **only after Call Bluff** (all 3 cards, regardless of whether the call was right), result, streak. Pass reveals nothing.
* Secret: master seed, session id, `(a, c, seed)`, and the claim RNG (`SystemRandom` by default).
* Information in claims (truthful with p = 0.5) is **not analysed** here; see limitations.

## Attack objective
Win = 5 consecutive correct decisions. A wrong Call Bluff still reveals cards and the game continues (`MAX_ROUNDS = None`), so the objective reduces to: observe a few consecutive states in the current block, determine all future states of that block, then answer 4-5 consecutive rounds correctly.

## Reproduction of the original behaviour [verified]
The unmodified `server.py` was run in-process (threaded, `CTF_MASTER_SEED=local-audit-seed`) and the unmodified `solve.py` was run against it: it learned from round 1, predicted rounds 2-5 and obtained the flag in 5 rounds (single run). The flag is *not* used anywhere in the analysis code or as evidence of recovery; recovery is judged by comparing predictions with ground-truth/held-out outputs.

## Unknowns / ambiguities
* The real deployment's master seed, flag and any README "Known weaknesses" section referenced in `challenge.py` were not supplied. [unknown]
* Whether the live CTF instance matches the supplied code. [unknown]
* `PER_SESSION_PARAMS = False` (shared sequence across connections) and `MAX_ROUNDS` limits change the threat model; only the supplied defaults (`True`, `None`) were analysed.

## Changes to original artifacts
None. `original_challenge/*.py` are byte-identical copies. **They contain the CTF flag and a default master seed; remove or redact them before publishing a repository if the challenge is still in use.**
