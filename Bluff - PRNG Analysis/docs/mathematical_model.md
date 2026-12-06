# Mathematical model

Notation: `m = 52 = 4 x 13`, `f(x) = a x + c (mod m)`, observed consecutive outputs `x_0, x_1, ..., x_{n-1}` with `x_{i+1} = f(x_i)`
(re-indexed: `x_0` is the first *observed* value, not the hidden seed). Differences `d_i = x_{i+1} - x_i`.

## 1. State vs output
In Bluff, output = state (identity, injective into the 52 cards). Hence there is no information loss between
observation and state; the only hidden quantities are the seed and `(a, c)`. The *rank* used by claims is `x mod 13`
(the CRT component modulo 13) and the suit is `floor(x/13)`, which is **not** a CRT component.

## 2. Parameter recovery
Subtracting `x_{i+1} = a x_i + c` from `x_{i+2} = a x_{i+1} + c` gives `a d_i = d_{i+1} (mod m)`.
The congruence `a d = e (mod m)` with `g = gcd(d, m)`:
* has no solution unless `g | e` (the data are then **inconsistent**),
* otherwise has exactly `g` solutions `a = a_0 + k m/g`, `a_0 = (e/g)(d/g)^{-1} mod m/g`.

So `a` is unique from one pair of differences iff `gcd(d_i, 52) = 1`. Otherwise it is only fixed modulo `52/g`.
The implementation (`solve_linear_congruence`, `recover`) never inverts a non-invertible element: it intersects the
solution sets over all adjacent differences, sets `c = x_1 - a x_0`, and then re-checks every candidate against every
transition. (The difference conditions plus `c` from the first transition are sufficient inside one segment, because
`x_{i+2} - a x_{i+1} - (x_{i+1} - a x_i) = d_{i+1} - a d_i = 0`; the explicit check also covers multi-segment data.)
Outcomes: `unique`, `ambiguous`, `inconsistent`, `insufficient` (< 1 transition). With exactly **two** outputs there is one
transition and no constraint on `a`: all 52 pairs `(a, c = x_1 - a x_0)` survive.

## 3. The factorisation 52 = 4 x 13
`x -> a x + c (mod 52)` holds iff it holds mod 4 and mod 13, and CRT is a bijection `Z_52 = Z_4 x Z_13`. Therefore the *set* of
consistent pairs is exactly the Cartesian product of the consistent sets mod 4 and mod 13, so counts multiply
(tested: `test_crt_factor_counts_multiply`, and `recover_via_crt == recover`). Uniqueness mod 52 requires uniqueness
mod 4 **and** mod 13; the factors do not give a unique answer merely because each is solved separately. Mod 13 (a field) `a`
is unique as soon as some `d_i != 0 (mod 13)`; mod 4 it is unique only if some `d_i` is odd.

## 4. Theorem: three consecutive outputs determine the whole future
*Claim.* If `x_0, x_1, x_2` are consecutive outputs of some LCG mod m, every `(a', c')` consistent with them produces the same
`x_3, x_4, ...` - even when `(a, c)` is not unique.

*Proof.* Let `(a, c)` and `(a', c')` both be consistent. Then `a d_0 = a' d_0 = d_1`, so `(a'-a) d_0 = 0`. Future differences
satisfy `d_{k+1} = a d_k`, hence `d_k = a^k d_0`. For `k >= 1`, `a'^k d_0 - a^k d_0 = (a'-a)(a'^{k-1} + ... + a^{k-1}) d_0 = 0` because
the factor `(a'-a) d_0` vanishes. Equal differences and equal `x_2` give equal outputs. QED

Checked exhaustively for m in {4,6,12,13,26} (all `(a,c,seed)`, 7 future steps) and on 3,000 random tuples for m = 52 (`test_prediction`).
Consequence: **unique parameters are not necessary for prediction** (Experiment B2: only 21.3% of random mod-52 tuples are unique after 3 outputs, yet 100% are predicted).
With two outputs the theorem does not apply and candidates generally disagree (Experiment D).

## 5. Why the challenge's own constraints make recovery *unique*
For any state `x` on a legal orbit, `d = f(x) - x = (a-1)x + c`.
* mod 4: `a = 1 (mod 4)` and `c` odd give `d = c` odd -> invertible mod 4.
* mod 13: no legal `a` is 1 mod 13, so `(a-1)` is invertible and `d = 0 (mod 13)` iff `x` is the fixed point of `f` mod 13. A state on the cycle that is a mod-13 fixed point forces the *entire* cycle to have the same `x mod 13`, i.e. one rank, which the `GOOD_PARAMS` filter (>= 2 ranks) rejects.
Hence every consecutive difference of a legal sequence is a unit mod 52, `a` is unique from `a d_0 = d_1`, and 3 cards identify `(a, c)` uniquely.
Verified by exhaustion over all 10,368 legal tuples (`test_challenge_space_is_always_uniquely_recoverable_from_three_cards`). The sanity constraints intended to make the sequence "interesting" therefore also remove every non-invertible case.

## 6. Parameter-free prediction
`f` depends only on the state, so if `x_n` was seen before followed by `y`, then `x_{n+1} = y`. In a pure cycle of length 12 this predicts everything after 13 observed values without ever recovering `(a, c)` (`use_successor_map=True`). It is sound for any deterministic generator whose output is its full state.

## 7. Resets
At a reset in the challenge both `(a, c)` and the state change. Observations before and after the boundary must not be fused: there is no relation `x_{first of block k+1} = f(x_{last of block k})`. Segments are therefore analysed separately (`reset_analysis.segment_records`). Experiment C measures the negative control.

## 8. Hull-Dobell
Full period `m` needs `gcd(c,m)=1`, `a = 1 mod p` for every prime `p | m` and `a = 1 mod 4` if `4 | m`. For 52 this is `a = 1 mod 52`; the challenge intentionally excludes `a = 1`, so its generator has period 12 (or 4), not 52.
