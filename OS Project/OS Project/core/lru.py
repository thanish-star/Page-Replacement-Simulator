"""
LRU (Least Recently Used) Page Replacement Algorithm
------------------------------------------------------
Evicts the page that has NOT been used for the longest time.
Tracks usage order — most recently used stays, least recently used goes.
"""


def simulate(pages: list[int], n_frames: int) -> dict:
    """
    Run LRU page replacement simulation.

    Args:
        pages    : List of page numbers to access (reference string).
        n_frames : Number of available memory frames.

    Returns:
        A dict with full trace, total faults, and total hits.
    """
    frames    = []   # current pages in memory
    recency   = []   # ordered by recency: index 0 = LRU, last = MRU
    faults    = 0
    hits      = 0
    trace     = []

    for i, page in enumerate(pages):
        is_hit = page in frames

        if is_hit:
            hits += 1
            # Move to end → most recently used
            recency.remove(page)
            recency.append(page)
        else:
            faults += 1
            if len(frames) < n_frames:
                # Space available — load without eviction
                frames.append(page)
                recency.append(page)
            else:
                # Evict the front of recency list (least recently used)
                lru_page = recency.pop(0)
                frames[frames.index(lru_page)] = page
                recency.append(page)

        trace.append({
            "step"   : i,
            "page"   : page,
            "frames" : list(frames),
            "hit"    : is_hit,
            "faults" : faults,
            "hits"   : hits,
        })

    return {
        "algorithm"    : "LRU",
        "trace"        : trace,
        "total_faults" : faults,
        "total_hits"   : hits,
        "hit_ratio"    : round(hits / len(pages), 4) if pages else 0,
        "fault_rate"   : round(faults / len(pages), 4) if pages else 0,
    }