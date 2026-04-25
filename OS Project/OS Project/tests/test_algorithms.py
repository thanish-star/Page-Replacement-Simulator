"""
tests/test_algorithms.py
------------------------
Unit tests for all four page replacement algorithms.
Run with:  pytest tests/test_algorithms.py -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core import fifo, lru, lfu, optimal


# ─── Classic textbook example ─────────────────────────────────────────────────
# Reference string: 7 0 1 2 0 3 0 4 2 3 0 3 2   Frames: 3
# Verified correct results → FIFO:10  LRU:9  LFU:8  OPT:7

PAGES   = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
FRAMES  = 3


class TestFIFO:
    def test_fault_count(self):
        r = fifo.simulate(PAGES, FRAMES)
        assert r["total_faults"] == 10

    def test_hit_count(self):
        r = fifo.simulate(PAGES, FRAMES)
        assert r["total_hits"] == 3

    def test_hit_ratio(self):
        r = fifo.simulate(PAGES, FRAMES)
        total = len(PAGES)
        assert abs(r["hit_ratio"] - 3 / total) < 0.001

    def test_trace_length(self):
        r = fifo.simulate(PAGES, FRAMES)
        assert len(r["trace"]) == len(PAGES)

    def test_empty_input(self):
        r = fifo.simulate([], 3)
        assert r["total_faults"] == 0
        assert r["hit_ratio"] == 0

    def test_single_frame(self):
        r = fifo.simulate([1, 1, 1, 2], 1)
        assert r["total_faults"] == 2    # fault on 1, then fault on 2
        assert r["total_hits"]   == 2


class TestLRU:
    def test_fault_count(self):
        r = lru.simulate(PAGES, FRAMES)
        assert r["total_faults"] == 9

    def test_hit_count(self):
        r = lru.simulate(PAGES, FRAMES)
        assert r["total_hits"] == 4

    def test_repeated_page(self):
        # Accessing the same page repeatedly should only fault once
        r = lru.simulate([5, 5, 5, 5], 2)
        assert r["total_faults"] == 1
        assert r["total_hits"]   == 3

    def test_trace_has_correct_keys(self):
        r = lru.simulate([1, 2, 3], 2)
        for step in r["trace"]:
            assert "step" in step
            assert "page" in step
            assert "frames" in step
            assert "hit" in step


class TestLFU:
    def test_fault_count_classic(self):
        r = lfu.simulate(PAGES, FRAMES)
        # LFU verified result: 8 faults for this reference string
        assert r["total_faults"] == 8

    def test_hit_count_sanity(self):
        r = lfu.simulate(PAGES, FRAMES)
        assert r["total_faults"] + r["total_hits"] == len(PAGES)

    def test_lfu_evicts_least_frequent(self):
        # Pages 1 is used 3 times, page 2 once, page 3 once
        # With frame=2: after 1,1,1,2 → frames={1,2}. Access 3 → evict 2 (freq=1) not 1 (freq=3)
        pages = [1, 1, 1, 2, 3]
        r = lfu.simulate(pages, 2)
        # Step 4 (page=3): frame should contain 1 and 3, not 2
        last_frames = r["trace"][-1]["frames"]
        assert 1 in last_frames
        assert 3 in last_frames


class TestOptimal:
    def test_fault_count(self):
        r = optimal.simulate(PAGES, FRAMES)
        assert r["total_faults"] == 7   # theoretical minimum for this input

    def test_optimal_leq_all_others(self):
        # Optimal must always have fewer or equal faults than any practical algorithm
        opt_faults  = optimal.simulate(PAGES, FRAMES)["total_faults"]
        fifo_faults = fifo.simulate(PAGES, FRAMES)["total_faults"]
        lru_faults  = lru.simulate(PAGES, FRAMES)["total_faults"]
        lfu_faults  = lfu.simulate(PAGES, FRAMES)["total_faults"]

        assert opt_faults <= fifo_faults
        assert opt_faults <= lru_faults
        assert opt_faults <= lfu_faults

    def test_never_used_again_pages_evicted_first(self):
        # Page 9 is never used after step 0 — optimal should evict it first
        pages = [9, 1, 2, 9]   # page 9 appears, then 1 & 2, then 9 again
        r = optimal.simulate(pages, 2)
        # At step 3 (page=9 again), it should be a HIT if optimal kept it
        assert r["trace"][3]["hit"] == True


class TestEdgeCases:
    def test_frames_larger_than_unique_pages(self):
        pages = [1, 2, 3]
        for algo in [fifo, lru, lfu, optimal]:
            r = algo.simulate(pages, 10)
            assert r["total_faults"] == 3   # every page faults once, then fits

    def test_single_page_repeated(self):
        pages = [4] * 10
        for algo in [fifo, lru, lfu, optimal]:
            r = algo.simulate(pages, 1)
            assert r["total_faults"] == 1
            assert r["total_hits"]   == 9

    def test_fault_rate_plus_hit_ratio_equals_one(self):
        for algo in [fifo, lru, lfu, optimal]:
            r = algo.simulate(PAGES, FRAMES)
            assert abs(r["fault_rate"] + r["hit_ratio"] - 1.0) < 0.001