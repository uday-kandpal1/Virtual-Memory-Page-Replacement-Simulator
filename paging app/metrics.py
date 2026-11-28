"""
Hit/fault statistics computed from the step lists produced by algorithms.py.

Named metrics.py (not statistics.py) so it doesn't shadow Python's built-in
`statistics` module.
"""

from algorithms import ALGORITHMS

# Fault ratio at or above this is treated as thrashing.
THRASHING_THRESHOLD = 0.8


def summarize(steps):
    """Return hit/fault counts and ratios for one algorithm run."""
    total = len(steps)
    hits = sum(1 for s in steps if s["hit"])
    faults = total - hits
    return {
        "total": total,
        "hits": hits,
        "faults": faults,
        "hit_ratio": hits / total if total else 0.0,
        "fault_ratio": faults / total if total else 0.0,
    }


def compare_all(reference_string, frame_count):
    """
    Run every algorithm on the same input.

    Returns {algorithm name: summary dict}. Used for the bar chart comparing
    the three algorithms.
    """
    return {
        name: summarize(algo(reference_string, frame_count))
        for name, algo in ALGORITHMS.items()
    }


def fault_sweep(reference_string, max_frames):
    """
    Count page faults for every frame count from 1 to max_frames.

    Returns {algorithm name: [faults at 1 frame, faults at 2 frames, ...]}.
    Used for the faults-vs-frames line chart, which is also where Belady's
    anomaly and thrashing show up.
    """
    return {
        name: [
            summarize(algo(reference_string, n))["faults"]
            for n in range(1, max_frames + 1)
        ]
        for name, algo in ALGORITHMS.items()
    }


def find_belady_anomaly(fault_counts):
    """
    Look for Belady's anomaly in a list of fault counts (index 0 = 1 frame).

    Returns a list of (frames_before, frames_after, faults_before, faults_after)
    wherever adding one frame INCREASED the number of faults. Empty list means
    no anomaly.
    """
    return [
        (i + 1, i + 2, fault_counts[i], fault_counts[i + 1])
        for i in range(len(fault_counts) - 1)
        if fault_counts[i + 1] > fault_counts[i]
    ]


def is_thrashing(fault_ratio, frame_count, distinct_pages, threshold=THRASHING_THRESHOLD):
    """
    True if a run looks like thrashing: a very high fault ratio AND fewer frames
    than distinct pages. The second condition matters: with enough frames the
    only faults left are unavoidable first-time loads, which isn't thrashing.
    """
    return fault_ratio >= threshold and frame_count < distinct_pages


def thrashing_frames(sweep, reference_string, threshold=THRASHING_THRESHOLD):
    """
    Frame counts at which even the BEST algorithm thrashes.

    From a fault_sweep() result, returns the frame counts (1-based) where every
    algorithm's fault ratio is at or above `threshold` and there are still fewer
    frames than distinct pages. Since Optimal is the lower bound, "even Optimal
    faults this often" is a fair definition of "too few frames".
    """
    total = len(reference_string)
    distinct = len(set(reference_string))
    max_frames = max(len(c) for c in sweep.values())
    return [
        n for n in range(1, max_frames + 1)
        if n < distinct
        and min(counts[n - 1] for counts in sweep.values()) / total >= threshold
    ]


if __name__ == "__main__":
    textbook = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
    belady = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]

    print("Textbook string, 3 frames:")
    for name, s in compare_all(textbook, 3).items():
        print(f"  {name:8} faults={s['faults']:2}  hits={s['hits']:2}  "
              f"hit ratio={s['hit_ratio']:.0%}")

    print("\nBelady string, faults for 1..7 frames:")
    sweep = fault_sweep(belady, 7)
    for name, counts in sweep.items():
        print(f"  {name:8} {counts}")

    print("\nThrashing frame counts (textbook string, sweep 1..7):",
          thrashing_frames(fault_sweep(textbook, 7), textbook))
    print("Thrashing frame counts (Belady string):", thrashing_frames(sweep, belady))

    print("\nAnomalies found:")
    for name, counts in sweep.items():
        found = find_belady_anomaly(counts)
        print(f"  {name:8} {found if found else 'none'}")
