# Bluff: predictability of a modulus-52 LCG - technical report

## 1. Abstract
We audit a CTF card-game challenge whose dealer "luck" is `x' = (a x + c) mod 52` with parameters re-drawn every 12 rounds. We derive and implement a parameter-recovery method that is correct for non-invertible differences, prove that three consecutive outputs fix the entire future of any LCG regardless of parameter ambiguity, show that the challenge's own parameter filters make parameters unique from three cards, and measure on all 10,368 legal parameter tuples (exhaustively) and on synthetic data that prediction becomes perfect at n = 3 observed outputs with 0 wrong committed predictions. Playing the original game with public information only wins 1000/1000 sessions with one learning round each. Periodic resets cost one learning round per block.

## 2. Research question and motivation
How many observable outputs are needed to predict future outputs from an LCG operating modulo 52, and how do parameter ambiguity, output mapping and periodic resets affect prediction reliability? Motivation: card-game "luck" generators are often small LCGs; this shows concretely why that is predictable and what makes analysis non-trivial for composite moduli.

## 3. The original challenge
Dealer deals 3 cards per round (card number = LCG state), makes a truthful-or-false claim; the player answers Truth / Call Bluff / Pass; 5 consecutive correct answers win. Call Bluff reveals the cards. Every 12 rounds a new `(a, c, seed)` (with different `(a, c)`) is drawn. Details and verified facts: `docs/audit.md`.

## 4. Formal model
`x_{n+1} = a x_n + c mod 52`, output = state, seed never shown. Legal `a` in an 11-element list (9 occurring), `c` in 24 odd non-multiples of 13, 10,368 legal `(a, c, seed)` tuples, all maps are permutations, cycle length 12 (a = 25: 4).

## 5. Parameter recovery
`a d_i = d_{i+1} (mod 52)`; solve each congruence (g solutions or none), intersect, derive `c`, validate every candidate against every transition. Statuses: unique / ambiguous / inconsistent / insufficient. See `docs/mathematical_model.md` s2.

## 6. Considerations specific to 52
Non-invertible differences (even or multiples of 13) leave `a` determined only mod `52/g`; solution counts factor through CRT as (mod 4) x (mod 13). Full period impossible except a = 1.

## 7. Parameter ambiguity
Theorem (s4 of the model): consistent candidates agree on all future outputs once three consecutive outputs are known. Measured: 21.3% unique vs 100% predicted on synthetic mod-52 tuples at n = 3. With two outputs, 52 candidates survive and disagree (verified example in `results/exp_d_ambiguity.json`).

## 8. Resets and segmentation
Reset changes parameters and state, so segments must not be merged. Measured: per-block analysis succeeded 3000/3000; gluing across the boundary was detected as inconsistent 3000/3000 (n1 = 6). Synthetic state-only resets allow joint multi-segment recovery.

## 9. Methodology
`docs/methodology.md`: exhaustive challenge-space enumeration, fixed seeds, held-out scoring, byte-reproducible outputs.

## 10. Results
`docs/experimental_results.md` (tables embedded from `results/summary.md`).

## 11. Failure cases and limitations
`docs/limitations.md`. Notably: claim leakage and non-contiguous observations are not analysed; synthetic reset modes are constructions; one TCP run.

## 12. Security implications
The generator has 52 states, a linear transition, and the game reveals complete states. An observer of three consecutive outputs recovers the future of the block deterministically; resets every 36 cards do not help because each block needs just one revealed round. Linear structure plus full-state output is the vulnerability, independent of the small modulus. This is **not** a claim that every LCG is equally weak in every application: truncated-output LCGs with large moduli require lattice-style attacks, and an attacker who cannot observe outputs has no foothold. For a game that is merely a simulation this may be acceptable; for anything where outcomes carry value (gambling, tokens, session IDs) it is not.

## 13. Mitigations
Use a cryptographically secure generator (`secrets` / OS CSPRNG) for the dealer's decisions; keep generator state server-side and never reveal raw consecutive states (reveal only what the game needs, or re-randomise after each reveal); do not rely on periodic parameter resets (they only add one learning round); treat a challenge's "interesting sequence" filters as potential information leaks (here they guarantee invertibility).

## 14. Conclusion
For this challenge, three consecutive revealed cards suffice for unique parameter recovery and perfect prediction of the rest of the block; in general three outputs suffice for prediction even when parameters stay ambiguous. A rigorous characterisation of the ambiguity (which exists for synthetic parameters, not for the challenge's) is part of the result.

## 15. References
* Hull, T. E.; Dobell, A. R. (1962), "Random Number Generators", *SIAM Review* 4(3), 230-254 (full-period conditions for LCGs).
* Knuth, D. E., *The Art of Computer Programming, Vol. 2: Seminumerical Algorithms*, section 3.2.1 (LCGs); Chinese Remainder Theorem in any number-theory text.
* Python docs: `secrets` module (CSPRNG for security-sensitive randomness).
Claims about this generator are proved in `docs/mathematical_model.md` or measured in this repository; the remarks about other LCG settings in section 12 are general background that this project did not test.
