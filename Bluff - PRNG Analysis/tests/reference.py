"""Independent brute-force reference implementations (no shared code with src)."""
import itertools


def brute_candidates(segments, m):
    """All (a, c) in Z_m^2 reproducing every adjacent pair, by exhaustive search."""
    pairs = [(s[i], s[i + 1]) for s in segments for i in range(len(s) - 1)]
    return [(a, c) for a in range(m) for c in range(m)
            if all((a * x + c) % m == y for x, y in pairs)]


def brute_period(a, c, m, x):
    seen, i = {}, 0
    while x not in seen:
        seen[x] = i
        x = (a * x + c) % m
        i += 1
    return i - seen[x]


def gen(a, c, m, seed, n):
    out, x = [], seed
    for _ in range(n):
        x = (a * x + c) % m
        out.append(x)
    return out
