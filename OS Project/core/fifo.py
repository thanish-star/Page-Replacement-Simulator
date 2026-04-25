"""
FIFO (First-In, First-Out) Page Replacement Algorithm
------------------------------------------------------
Evicts the page that has been in memory the LONGEST.
Uses a simple queue: first page loaded is first page removed.
"""

from collections import deque


def simulate(pages: list[int], n_frames: int) -> dict:
    """
    Run FIFO page replacement simulation.

    Args:
        pages    : List of page numbers to access (reference string).
        n_frames : Number of available memory frames.

    Returns:
        A dict with full trace, total faults, and total hits.
    """
    frames = []          # current pages in memory
    queue  = deque()     # tracks insertion order (front = oldest)
    faults = 0
    hits   = 0
    trace  = []          # step-by-step record

    for i, page in enumerate(pages):
        is_hit = page in frames

        if is_hit:
            hits += 1
        else:
            faults += 1
            if len(frames) < n_frames:
                # Memory not full yet — just load the page
                frames.append(page)
                queue.append(page)
            else:
                # Memory full — evict the oldest page (front of queue)
                evicted = queue.popleft()
                frames[frames.index(evicted)] = page
                queue.append(page)

        trace.append({
            "step"    : i,
            "page"    : page,
            "frames"  : list(frames),          # snapshot of memory
            "hit"     : is_hit,
            "faults"  : faults,
            "hits"    : hits,
        })

    return {
        "algorithm"    : "FIFO",
        "trace"        : trace,
        "total_faults" : faults,
        "total_hits"   : hits,
        "hit_ratio"    : round(hits / len(pages), 4) if pages else 0,
        "fault_rate"   : round(faults / len(pages), 4) if pages else 0,
    }