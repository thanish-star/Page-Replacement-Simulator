"""
simulator.py — Batch runner for all page replacement algorithms
---------------------------------------------------------------
Runs FIFO, LRU, LFU, and Optimal on the same input and
returns all results in one go for easy comparison.
"""

import random
from core import fifo, lru, lfu, optimal


def run_all(pages: list[int], n_frames: int) -> dict:
    """
    Run all four algorithms on the given reference string.

    Args:
        pages    : Page reference string as a list of integers.
        n_frames : Number of memory frames.

    Returns:
        Dict with keys 'fifo', 'lru', 'lfu', 'optimal',
        each containing the result dict from its algorithm.
    """
    return {
        "fifo"    : fifo.simulate(pages, n_frames),
        "lru"     : lru.simulate(pages, n_frames),
        "lfu"     : lfu.simulate(pages, n_frames),
        "optimal" : optimal.simulate(pages, n_frames),
    }


def generate_random_reference(length: int = 15, max_page: int = 8) -> list[int]:
    """
    Generate a random page reference string.

    Args:
        length   : Number of page accesses to generate.
        max_page : Highest page number (pages range 0..max_page-1).

    Returns:
        List of random page numbers.
    """
    return [random.randint(0, max_page - 1) for _ in range(length)]


def best_algorithm(results: dict) -> str:
    """
    Given results from run_all(), return the algorithm name
    that produced the fewest page faults.
    """
    return min(results, key=lambda k: results[k]["total_faults"])


def print_summary(results: dict) -> None:
    """Pretty-print a comparison summary to the terminal."""
    print("\n" + "=" * 56)
    print(f"{'Algorithm':<12} {'Faults':>8} {'Hits':>6} {'Hit Ratio':>10} {'Fault Rate':>11}")
    print("-" * 56)
    for name, res in results.items():
        print(
            f"{res['algorithm']:<12} "
            f"{res['total_faults']:>8} "
            f"{res['total_hits']:>6} "
            f"{res['hit_ratio']:>9.1%} "
            f"{res['fault_rate']:>10.1%}"
        )
    best = best_algorithm(results)
    print("=" * 56)
    print(f"  Best algorithm: {results[best]['algorithm']} "
          f"({results[best]['total_faults']} faults)\n")