
"""
Page replacement algorithms: FIFO, LRU, Optimal.
 
Every algorithm has the same signature:
 
    algorithm(reference_string, frame_count) -> list[Step]
 
Each Step is a dict describing what happened for ONE page reference:
 
    {
        "page":    the page that was requested,
        "frames":  snapshot of the frames AFTER this step (list, None = empty slot),
        "hit":     True if the page was already in a frame,
        "evicted": the page that was removed to make room (None if no eviction),
    }
 
Frames are kept as fixed slots so a frame table can be drawn directly:
a page stays in the same row until it is evicted.
"""
 
 
def _validate(reference_string, frame_count):
    if not reference_string:
        raise ValueError("Reference string is empty.")
    if not isinstance(frame_count, int) or frame_count < 1:
        raise ValueError("Frame count must be an integer of at least 1.")
 
 
def _make_step(page, frames, hit, evicted):
    return {
        "page": page,
        "frames": list(frames),  # copy, so later changes don't alter history
        "hit": hit,
        "evicted": evicted,
    }
 
 
def fifo(reference_string, frame_count):
    """First-In First-Out: evict the page that has been in memory longest."""
    _validate(reference_string, frame_count)
 
    frames = [None] * frame_count
    next_victim = 0  # slots are replaced in a circle, which equals FIFO order
    steps = []
 
    for page in reference_string:
        if page in frames:
            steps.append(_make_step(page, frames, True, None))
            continue
 
        evicted = None
        if None in frames:
            frames[frames.index(None)] = page  # free slot available
        else:
            evicted = frames[next_victim]
            frames[next_victim] = page
            next_victim = (next_victim + 1) % frame_count
        steps.append(_make_step(page, frames, False, evicted))
 
    return steps
 
 
def lru(reference_string, frame_count):
    """Least Recently Used: evict the page whose last use is furthest in the past."""
    _validate(reference_string, frame_count)
 
    frames = [None] * frame_count
    last_used = {}  # page -> index of its most recent reference
    steps = []
 
    for time, page in enumerate(reference_string):
        if page in frames:
            last_used[page] = time  # a hit still refreshes recency
            steps.append(_make_step(page, frames, True, None))
            continue
 
        evicted = None
        if None in frames:
            frames[frames.index(None)] = page
        else:
            victim = min(frames, key=lambda p: last_used[p])
            slot = frames.index(victim)
            evicted = victim
            frames[slot] = page
        last_used[page] = time
        steps.append(_make_step(page, frames, False, evicted))
 
    return steps
 
 
def optimal(reference_string, frame_count):
    """
    Optimal (Belady's MIN): evict the page whose next use is furthest in the future.
 
    Tie-break rule: pages that are never used again are all "infinitely far",
    so the one in the lowest-numbered frame is evicted first.
    """
    _validate(reference_string, frame_count)
 
    frames = [None] * frame_count
    steps = []
 
    def next_use(page, start):
        """Index of the next reference to `page` at or after `start`, or infinity."""
        for i in range(start, len(reference_string)):
            if reference_string[i] == page:
                return i
        return float("inf")
 
    for time, page in enumerate(reference_string):
        if page in frames:
            steps.append(_make_step(page, frames, True, None))
            continue
 
        evicted = None
        if None in frames:
            frames[frames.index(None)] = page
        else:
            # max() returns the first maximal item, which gives the tie-break above
            distances = [next_use(p, time + 1) for p in frames]
            slot = distances.index(max(distances))
            evicted = frames[slot]
            frames[slot] = page
        steps.append(_make_step(page, frames, False, evicted))
 
    return steps
 
 
# Handy lookup for the dashboard and the comparison graph.
ALGORITHMS = {
    "FIFO": fifo,
    "LRU": lru,
    "Optimal": optimal,
}
 
 
if __name__ == "__main__":
    # Quick self-test with known textbook answers.
    tests = [
        # (reference string, frames, expected faults for FIFO, LRU, Optimal)
        ([7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1], 3, (15, 12, 9)),
        # Belady's anomaly: FIFO gets worse with more frames
        ([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3, (9, 10, 7)),
        ([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 4, (10, 8, 6)),
    ]
 
    all_ok = True
    for refs, n, expected in tests:
        got = tuple(
            sum(1 for s in algo(refs, n) if not s["hit"])
            for algo in (fifo, lru, optimal)
        )
        ok = got == expected
        all_ok &= ok
        print(f"{'PASS' if ok else 'FAIL'}  frames={n}  "
              f"FIFO/LRU/Optimal faults = {got}  expected = {expected}")
 
    print("\nAll tests passed." if all_ok else "\nSome tests FAILED.")
 
