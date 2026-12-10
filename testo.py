"""Goldbach's conjecture: every even integer n > 2 is the sum of two primes.

Nobody has found a counterexample; computers have checked every even n up to at
least 4 * 10**18.  This file lists the Goldbach pairs (p, q), p <= q, in three
ways and times them against each other:

    goldbach_poly(n)       O(n^2): try every pair, test each prime from scratch
    goldbach_log(n)        sieve O(n log log n), then x*ln(x) steps, x = pi(n/2)
    goldbach_range(a, b)   one loop over range(a, b): poly, then log, must agree

"Logarithmic" here describes the partner lookup, not the whole function.  The
number of pairs for a single n is expected to grow like n / ln(n)**2 (the
Hardy-Littlewood heuristic), so merely returning all of them cannot take
O(log n).  What is logarithmic is each lookup: bisect on the sorted sequence of
primes costs O(log pi(n)), and it runs once per prime up to n/2.

Every pair is (p, q, consecutive).  `consecutive` is True when p and q are
neighbours in the sequence of primes (p < q, no prime strictly between), e.g.
3 + 5, but not 3 + 7 and not 5 + 5.  Only even n >= 4 are in scope; any other n
returns [].

    python3 testo.py                the table for range(0, 20), then the timings
    python3 -m doctest testo.py     run the examples below as tests
"""
from __future__ import annotations

from bisect import bisect_left
from collections.abc import Callable
from math import isqrt
from time import perf_counter

Pair = tuple[int, int, bool]        # (p, q, consecutive)
Row = tuple[int, int, int, bool]    # (n, p, q, consecutive)


def is_prime(k: int) -> bool:
    """Trial division up to sqrt(k).  Only the polynomial version uses it."""
    return k > 1 and all(k % d for d in range(2, isqrt(k) + 1))


def primes_upto(limit: int) -> list[int]:
    """Sieve of Eratosthenes: the primes <= limit, in ascending order.

    >>> primes_upto(20)
    [2, 3, 5, 7, 11, 13, 17, 19]
    """
    if limit < 2:
        return []
    flags = bytearray([1]) * (limit + 1)
    flags[:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if flags[i]:
            flags[i * i :: i] = bytes(len(range(i * i, limit + 1, i)))
    return [i for i, is_p in enumerate(flags) if is_p]


def goldbach_poly(n: int) -> list[Pair]:
    """The less elegant way, O(n^2): try every (p, q) and test each from scratch.

    >>> goldbach_poly(8)
    [(3, 5, True)]
    >>> goldbach_poly(10)
    [(3, 7, False), (5, 5, False)]
    """
    if n < 4 or n % 2:
        return []
    return [
        (p, q, p < q and not any(is_prime(r) for r in range(p + 1, q)))
        for p in range(2, n)
        for q in range(p, n)
        if p + q == n and is_prime(p) and is_prime(q)
    ]


def goldbach_log(n: int) -> list[Pair]:
    """Walk the primes in order and bisect the sorted sequence for the partner.

    Cost: the sieve, O(n log log n), then x iterations of an O(log x) lookup
    with x = pi(n/2), i.e. x*ln(x), about n/2 steps.  The lookup also returns
    the partner's index j, so "consecutive" is just j == i + 1.

    >>> goldbach_log(10)
    [(3, 7, False), (5, 5, False)]
    >>> goldbach_log(18)
    [(5, 13, False), (7, 11, True)]
    """
    if n < 4 or n % 2:
        return []
    primes = primes_upto(n)
    pairs: list[Pair] = []
    for i, p in enumerate(primes):
        q = n - p
        if q < p:  # past the midpoint: only mirror images are left
            break
        j = bisect_left(primes, q, i)  # primes before index i are < p <= q
        if j < len(primes) and primes[j] == q:
            pairs.append((p, q, j == i + 1))
    return pairs


def goldbach_range(start: int, stop: int) -> list[Row]:
    """One loop over range(start, stop): the polynomial version, then the log one.

    Returns the flat list of (n, p, q, consecutive) rows.  Raises if the two
    methods ever disagree (a real raise, so `python -O` cannot skip it).

    >>> goldbach_range(0, 13)  # doctest: +NORMALIZE_WHITESPACE
    [(4, 2, 2, False), (6, 3, 3, False), (8, 3, 5, True),
     (10, 3, 7, False), (10, 5, 5, False), (12, 5, 7, True)]
    """
    rows: list[Row] = []
    for n in range(start, stop):
        slow = goldbach_poly(n)
        fast = goldbach_log(n)
        if slow != fast:
            raise RuntimeError(f"n={n}: poly {slow} != log {fast}")
        rows += [(n, p, q, c) for p, q, c in fast]
    return rows


def bench(fn: Callable[[], object], budget: float = 0.05, repeats: int = 7) -> float:
    """Best-of-`repeats` mean seconds per call of fn(), timed with perf_counter.

    One call is timed first (a warm-up that also calibrates), then each repeat
    runs fn() as many times as fit in about `budget` seconds.  Noise (other
    processes, the OS) only ever adds time, so the minimum over repeats is the
    fairest estimate of the code's own cost.
    """
    t0 = perf_counter()
    fn()
    once = perf_counter() - t0
    loops = max(1, int(budget / max(once, 1e-9)))
    best = float("inf")
    for _ in range(repeats):
        t0 = perf_counter()
        for _ in range(loops):
            fn()
        best = min(best, (perf_counter() - t0) / loops)
    return best


def main(start: int = 0, stop: int = 20) -> None:
    rows = goldbach_range(start, stop)  # raises if poly and log ever disagree
    small = stop - start <= 40  # keep big runs readable: timings only
    if small:
        for n, p, q, consecutive in rows:
            print(f"{n:>2} = {p:>2} + {q:>2}" + ("   consecutive primes" if consecutive else ""))
        print()

    sweeps = [
        ("goldbach_poly", "O(n^2)", lambda: [goldbach_poly(n) for n in range(start, stop)]),
        ("goldbach_log", "sieve + x*ln(x)", lambda: [goldbach_log(n) for n in range(start, stop)]),
        ("goldbach_range", "poly + log, 1 loop", lambda: goldbach_range(start, stop)),
    ]
    results = [(name, how, bench(run)) for name, how, run in sweeps]
    base = results[0][2]

    print(f"{'function':<15}{'method':<20}{'us/sweep':>10}{'vs poly':>9}")
    for name, how, secs in results:
        print(f"{name:<15}{how:<20}{secs * 1e6:>10.1f}{secs / base:>8.2f}x")
    print(f"(one sweep = every n in range({start}, {stop}); best of several timed batches)")
    if small:
        print("At this size a sweep takes microseconds, so the gaps are small and noisy.")
        print('They widen with n:  python3 -c "import testo; testo.main(0, 200)"')


if __name__ == "__main__":
    main()
