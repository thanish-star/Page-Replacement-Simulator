"""
Optimal (Bélády's) Page Replacement Algorithm
----------------------------------------------
Evicts the page that will NOT be needed for the LONGEST time in the future.
This is a theoretical algorithm — it requires knowledge of future accesses.
Used as a benchmark to compare other algorithms against.
"""


def simulate(pages: list[int], n_frames: int) -> dict:
    """
    Run Optimal page replacement simulation.

    Args:
        pages    : List of page numbers to access (reference string).
        n_frames : Number of available memory frames.

    Returns:
        A dict with full trace, total faults, and total hits.
    """
    frames = []
    faults = 0
    hits   = 0
    trace  = []

    for i, page in enumerate(pages):
        is_hit = page in frames

        if is_hit:
            hits += 1
        else:
            faults += 1
            if len(frames) < n_frames:
                frames.append(page)
            else:
                # Look into the FUTURE for each page currently in frames
                # Find when each will next be used
                future = pages[i + 1:]   # remaining reference string

                def next_use(p):
                    """Returns the index of next use, or infinity if never used again."""
                    try:
                        return future.index(p)
                    except ValueError:
                        return float('inf')   # never used again → best candidate to evict

                # Evict the page with the farthest next use
                evicted = max(frames, key=next_use)
                frames[frames.index(evicted)] = page

        trace.append({
            "step"   : i,
            "page"   : page,
            "frames" : list(frames),
            "hit"    : is_hit,
            "faults" : faults,
            "hits"   : hits,
        })

    return {
        "algorithm"    : "Optimal",
        "trace"        : trace,
        "total_faults" : faults,
        "total_hits"   : hits,
        "hit_ratio"    : round(hits / len(pages), 4) if pages else 0,
        "fault_rate"   : round(faults / len(pages), 4) if pages else 0,
    }