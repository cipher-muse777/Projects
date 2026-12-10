# Day 1 — Timing Leakage Baseline

## Objective

Establish whether a deliberately introduced,
class-dependent execution-time difference can
be detected using statistical measurements.

## Experimental setup

- Language: C
- Compiler: GCC 11.4.0
- Optimization: -O2
- Timing source: CLOCK_MONOTONIC_RAW
- CPU affinity: CPU 2
- Measurements per run: 10,000
- Measurement sessions: 4 per experiment
- Classes: 0 and 1

## Results

### Leaky experiment

| Session | Mean difference (ns) | ROC AUC |
|---|---:|---:|
| 1 | 840.67 | 0.9846 |
| 2 | 832.62 | 0.9814 |
| 3 | 892.98 | 0.9871 |
| 4 | 834.88 | 0.9850 |

All four 95% confidence intervals exclude zero.

### Control experiment

| Session | Mean difference (ns) | ROC AUC |
|---|---:|---:|
| 1 | -10.18 | 0.4934 |
| 2 | 3.62 | 0.5054 |
| 3 | 14.42 | 0.5130 |
| 4 | -8.66 | 0.4981 |

All four 95% confidence intervals include zero.

## Initial interpretation

The deliberately introduced timing difference is
consistently detectable across repeated runs.

The control experiment does not show a comparable
class-dependent timing signal.

## Limitations

- All measurements were collected on one machine.
- Repeated runs do not establish cross-machine
  generalizability.
- The timing difference is deliberately large.
- The experiment does not yet model a complete
  cryptographic attack.
- Temporal correlation and measurement drift have
  not yet been investigated.
- Session 1 used the original harness without an
  explicitly recorded random seed.

## Next steps

1. Improve experimental controls.
2. Investigate temporal correlation and drift.
3. Introduce tunable leakage magnitudes.
4. Evaluate statistical decision rules.
5. Build a noisy-oracle attack simulation.
