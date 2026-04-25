"""
LFU (Least Frequently Used) Page Replacement Algorithm
-------------------------------------------------------
Evicts the page used the FEWEST times overall.
Tie-break: if two pages have the same frequency, evict the one
used LEAST RECENTLY (LRU tie-break).
"""


def simulate(pages: list[int], n_frames: int) -> dict:
    """
    Run LFU page replacement simulation.

    Args:
        pages    : List of page numbers to access (reference string).
        n_frames : Number of available memory frames.

    Returns:
        A dict with full trace, total faults, and total hits.
    """
    frames    = []   # current pages in memory
    freq      = {}   # page → how many times accessed
    last_used = {}   # page → last step index it was used (for tie-break)
    faults    = 0
    hits      = 0
    trace     = []

    for i, page in enumerate(pages):
        is_hit = page in frames

        if is_hit:
            hits += 1
            freq[page]      += 1
            last_used[page]  = i
        else:
            faults += 1
            if len(frames) < n_frames:
                frames.append(page)
                freq[page]      = 1
                last_used[page] = i
            else:
                # Find the page with minimum frequency
                min_freq = min(freq[f] for f in frames)
                # Among ties, pick the one used least recently
                candidates = [f for f in frames if freq[f] == min_freq]
                evicted = min(candidates, key=lambda f: last_used[f])

                # Replace evicted page
                idx = frames.index(evicted)
                frames[idx] = page
                del freq[evicted]
                del last_used[evicted]
                freq[page]      = 1
                last_used[page] = i

        trace.append({
            "step"   : i,
            "page"   : page,
            "frames" : list(frames),
            "hit"    : is_hit,
            "faults" : faults,
            "hits"   : hits,
        })

    return {
        "algorithm"    : "LFU",
        "trace"        : trace,
        "total_faults" : faults,
        "total_hits"   : hits,
        "hit_ratio"    : round(hits / len(pages), 4) if pages else 0,
        "fault_rate"   : round(faults / len(pages), 4) if pages else 0,
    }