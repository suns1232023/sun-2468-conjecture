#!/usr/bin/env python3
"""
verify_n_star.py
================
Existence and exact representation-count checks for Sun's (2,4,6,8)
binomial representation problem.

Author: Scott Sun (ORCID: 0009-0002-1095-6228)
Repository: https://github.com/suns1232023/sun-2468-conjecture
Historical paper provenance: V23.4 Final (OSF DOI: 10.17605/OSF.IO/CAQXH /
Zenodo DOI: 10.5281/zenodo.22139197)
Current index convention: README.md, V48.1 documentation

The V23.4 reference records the historical source of this audit code; the
implementation below follows the canonical index ranges documented in V48.1.
"""

import math
import time

import numpy as np
from numba import njit


def build_seq(k: int, minimum_index: int, limit: int) -> list[tuple[int, int]]:
    """
    Return (index, C(index, k)) terms at or above minimum_index with value <= limit.

    If the range starts below k, its zero-valued boundary term is included
    once; positive terms begin at index k.
    """
    if k < 1 or minimum_index < 0:
        raise ValueError("k must be positive and minimum_index non-negative.")

    terms = []
    index = minimum_index
    if index < k:
        terms.append((index, 0))
        index = k

    while True:
        value = math.comb(index, k)
        if value > limit:
            break
        terms.append((index, value))
        index += 1
    return terms


def _term_arrays(k: int, minimum_index: int, limit: int):
    terms = build_seq(k, minimum_index, limit)
    indices = np.fromiter(
        (index for index, _ in terms), dtype=np.int64, count=len(terms)
    )
    values = np.fromiter(
        (value for _, value in terms), dtype=np.int64, count=len(terms)
    )
    return indices, values


def _triangular_residues(modulus: int) -> np.ndarray:
    residues = np.zeros(modulus, dtype=np.bool_)
    # T(index) modulo modulus repeats after 2 * modulus.
    for index in range(2 * modulus):
        residues[index * (index - 1) // 2 % modulus] = True
    return residues


# These exact residue filters reject non-triangular values before square checks.
_TRIANGULAR_MOD_2_16 = _triangular_residues(1 << 16)
_TRIANGULAR_MOD_30030 = _triangular_residues(30_030)


@njit
def _triangular_index(
    value: int, residues_2_16: np.ndarray, residues_30030: np.ndarray
) -> int:
    if value < 1:
        return -1
    if not residues_2_16[value & 65_535] or not residues_30030[value % 30_030]:
        return -1

    discriminant = 8 * value + 1
    # Correct the floating-point estimate before checking the square in integers.
    root = int(math.sqrt(discriminant))
    while (root + 1) * (root + 1) <= discriminant:
        root += 1
    while root * root > discriminant:
        root -= 1
    if root * root != discriminant or root % 2 == 0:
        return -1

    index = (root + 1) // 2
    return index if index >= 2 else -1


@njit
def _verify_kernel(
    n: int,
    s4_indices: np.ndarray,
    s4_values: np.ndarray,
    s6_indices: np.ndarray,
    s6_values: np.ndarray,
    s8_indices: np.ndarray,
    s8_values: np.ndarray,
    residues_2_16: np.ndarray,
    residues_30030: np.ndarray,
):
    n_zy = 0
    n_xyz = 0
    for iz in range(s8_values.size):
        v8 = s8_values[iz]
        rem8 = n - v8
        if rem8 < 0:
            break
        for iy in range(s6_values.size):
            v6 = s6_values[iy]
            rem6 = rem8 - v6
            if rem6 < 0:
                break
            n_zy += 1

            low = 0
            high = s4_values.size
            while low < high:
                middle = (low + high) // 2
                if s4_values[middle] <= rem6:
                    low = middle + 1
                else:
                    high = middle
            n_xyz += low

            for ix in range(low):
                w = _triangular_index(
                    rem6 - s4_values[ix], residues_2_16, residues_30030
                )
                if w >= 2:
                    return (
                        w,
                        s4_indices[ix],
                        s6_indices[iy],
                        s8_indices[iz],
                        n_zy,
                        n_xyz,
                    )
    return -1, -1, -1, -1, n_zy, n_xyz


@njit
def _count_kernel(
    targets: np.ndarray,
    s4_values: np.ndarray,
    s6_values: np.ndarray,
    s8_values: np.ndarray,
    residues_2_16: np.ndarray,
    residues_30030: np.ndarray,
) -> np.ndarray:
    counts = np.zeros(targets.size, dtype=np.int64)
    max_target = targets.max()
    for v8 in s8_values:
        if v8 > max_target:
            break
        for v6 in s6_values:
            if v6 > max_target - v8:
                break
            partial = v8 + v6
            for v4 in s4_values:
                if v4 > max_target - partial:
                    break
                partial_total = partial + v4
                for target_index in range(targets.size):
                    w = _triangular_index(
                        targets[target_index] - partial_total,
                        residues_2_16,
                        residues_30030,
                    )
                    if w >= 2:
                        counts[target_index] += 1
    return counts


def _term_arrays_for_limit(limit: int):
    s4_indices, s4_values = _term_arrays(4, 3, limit)
    s6_indices, s6_values = _term_arrays(6, 5, limit)
    s8_indices, s8_values = _term_arrays(8, 7, limit)
    return s4_indices, s4_values, s6_indices, s6_values, s8_indices, s8_values


def verify_n_star(n: int = 896_315_812_331_399):
    """
    Check whether n has a canonical representation, returning the first
    witness as (W, X, Y, Z), its original binomial indices.

    The return tuple remains (found, n_zy, n_xyz, runtime_seconds).
    """
    assert (
        8 * n + 1 < 2**53
    ), "Discriminant exceeds IEEE 754 float64 exact precision limit"
    s4_indices, s4_values, s6_indices, s6_values, s8_indices, s8_values = (
        _term_arrays_for_limit(n)
    )

    started = time.perf_counter()
    result = _verify_kernel(
        n,
        s4_indices,
        s4_values,
        s6_indices,
        s6_values,
        s8_indices,
        s8_values,
        _TRIANGULAR_MOD_2_16,
        _TRIANGULAR_MOD_30030,
    )
    runtime = time.perf_counter() - started
    w, x, y, z, n_zy, n_xyz = (int(value) for value in result)
    found = None if w < 0 else (w, x, y, z)
    return found, n_zy, n_xyz, runtime


def count_representations_many(values: tuple[int, ...]) -> tuple[int, ...]:
    """Count multiple targets in one traversal of the canonical term triples."""
    if not values:
        return ()
    if any(value < 0 for value in values):
        raise ValueError("Representation counts require non-negative integers.")
    max_value = max(values)
    assert (
        8 * max_value + 1 < 2**53
    ), "Discriminant exceeds IEEE 754 float64 exact precision limit"

    _, s4_values, _, s6_values, _, s8_values = _term_arrays_for_limit(max_value)
    targets = np.asarray(values, dtype=np.int64)
    counts = _count_kernel(
        targets,
        s4_values,
        s6_values,
        s8_values,
        _TRIANGULAR_MOD_2_16,
        _TRIANGULAR_MOD_30030,
    )
    return tuple(int(count) for count in counts)


def count_representations(n: int) -> int:
    """Return the exact number R(n) of canonical (W, X, Y, Z) representations."""
    return count_representations_many((n,))[0]


def run_unit_tests():
    """Validate existence, index witnesses, and exact representation counts."""
    for k, minimum_index in ((4, 3), (6, 5), (8, 7)):
        assert build_seq(k, minimum_index, 0) == [(minimum_index, 0)]

    test_cases = [1, 4, 9590, 24935, 33845]
    print("=== Running Correctness Validation Unit Tests ===")
    for test_n in test_cases:
        res, zy, xyz, _ = verify_n_star(test_n)
        assert (
            res is not None or test_n == 0
        ), f"Failed verification for known representable n = {test_n}"
        if test_n == 1:
            assert (
                res == (2, 3, 5, 7)
            ), f"Expected canonical indices (2, 3, 5, 7), got {res}"
        print(f"[PASS] Test n = {test_n:5d} -> Found representation: {res}")
    assert count_representations(1) == 1, "Expected R(1) = 1"
    print("[PASS] Exact count R(1) = 1")

    target_n = 896_315_812_331_399
    started = time.perf_counter()
    counts = count_representations_many((target_n - 1, target_n, target_n + 1))
    count_runtime = time.perf_counter() - started
    assert counts == (89, 0, 67), f"Expected neighbor counts (89, 0, 67), got {counts}"
    print(f"[PASS] Exact count regressions R(N-1), R(N), R(N+1) = {counts}")
    print(f"Exact count regression runtime: {count_runtime:.2f} seconds")
    print("All unit tests passed successfully!\n")


if __name__ == "__main__":
    # 1. Run sanity check unit tests
    run_unit_tests()

    # 2. Run target candidate counterexample audit
    target_n = 896_315_812_331_399
    print(f"=== Starting Exhaustive Computational Audit for n* = {target_n:,} ===")

    found_sol, num_zy, num_xyz, elapsed_time = verify_n_star(target_n)

    print(f"Total Admissible (z, y) Pairs Searched:   {num_zy:,}")
    print(f"Total Admissible (z, y, x) Triples Searched: {num_xyz:,}")
    print(f"Solution Found:                              {found_sol}")
    print(f"Execution Time:                              {elapsed_time:.2f} seconds")

    if found_sol is None:
        print("\nAUDIT RESULT: No representation exists within the complete finite search domain.")
        print("STATUS: [COMP_VERIF_CANDIDATE, PENDING_INDEPENDENT_VERIFICATION]")
