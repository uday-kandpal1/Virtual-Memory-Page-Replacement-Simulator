"""
Page Replacement Simulator - Streamlit dashboard.

Run with:   streamlit run app.py
"""

import re

import pandas as pd
import streamlit as st

from algorithms import ALGORITHMS
from metrics import (
    THRASHING_THRESHOLD,
    compare_all,
    fault_sweep,
    find_belady_anomaly,
    is_thrashing,
    summarize,
    thrashing_frames,
)
from visualization import (
    comparison_bar_chart,
    faults_vs_frames_chart,
    frame_table,
    style_frame_table,
)

DEFAULT_REFS = "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1"
BELADY_REFS = "1,2,3,4,1,2,5,1,2,3,4,5"
MAX_REFS = 200      # keep the Optimal algorithm and tables fast and readable
MAX_FRAMES = 20
MAX_SWEEP = 20


# ---------------------------------------------------------------- input helpers
def parse_reference_string(text):
    """
    Turn "7, 0, 1 2" into [7, 0, 1, 2].
    Returns (pages, error_message). Exactly one of the two is None.
    """
    tokens = [t for t in re.split(r"[,\s]+", text.strip()) if t]
    if not tokens:
        return None, "Enter a reference string, for example 7,0,1,2,0,3."
    try:
        pages = [int(t) for t in tokens]
    except ValueError:
        bad = next(t for t in tokens if not re.fullmatch(r"-?\d+", t))
        return None, f"'{bad}' is not a whole number. Use integers separated by commas or spaces."
    if len(pages) > MAX_REFS:
        return None, f"Reference string is too long ({len(pages)} pages). The limit is {MAX_REFS}."
    return pages, None


def load_belady_example():
    st.session_state["refs_text"] = BELADY_REFS
    st.session_state["frames"] = 3
    # Run it straight away so the user sees the anomaly without a second click.
    st.session_state["run"] = {
        "pages": [int(p) for p in BELADY_REFS.split(",")],
        "frames": 3,
    }


# ------------------------------------------------------------------------- page
st.set_page_config(page_title="Page Replacement Simulator", layout="wide")
st.title("Page Replacement Simulator")
st.caption("Compare FIFO, LRU and Optimal page replacement on your own reference string.")

# ---------------------------------------------------------------------- sidebar
# Defaults live in session state so the "load example" button can overwrite them.
st.session_state.setdefault("refs_text", DEFAULT_REFS)
st.session_state.setdefault("frames", 3)

with st.sidebar:
    st.header("Input")
    st.text_input(
        "Reference string",
        key="refs_text",
        help="Page numbers separated by commas or spaces.",
    )
    st.number_input(
        "Number of frames", min_value=1, max_value=MAX_FRAMES, step=1, key="frames"
    )
    st.selectbox("Algorithm to inspect", list(ALGORITHMS), key="algo_name")

    run_clicked = st.button("Run simulation", type="primary")
    st.button(
        "Load Belady's anomaly example",
        on_click=load_belady_example,
    )

# Keep the last successful run in session state so moving the step slider
# (which reruns the script) doesn't throw the results away.
if run_clicked or "run" not in st.session_state:
    pages, error = parse_reference_string(st.session_state["refs_text"])
    if error:
        st.error(error)
        if "run" not in st.session_state:
            st.stop()
    else:
        st.session_state["run"] = {
            "pages": pages,
            "frames": int(st.session_state["frames"]),
        }

pages = st.session_state["run"]["pages"]
frames = st.session_state["run"]["frames"]
distinct = len(set(pages))

st.write(f"**Running on:** `{', '.join(map(str, pages))}`  |  **Frames:** {frames}")
if frames > distinct:
    st.info(
        f"The string only has {distinct} distinct pages, so frames beyond {distinct} "
        "are never needed. Faults can't drop below the number of distinct pages."
    )

tab_sim, tab_compare, tab_belady = st.tabs(
    ["Simulation", "Compare algorithms", "Belady's anomaly & thrashing"]
)

# -------------------------------------------------------------------- tab 1
with tab_sim:
    algo_name = st.session_state["algo_name"]
    steps = ALGORITHMS[algo_name](pages, frames)
    stats = summarize(steps)

    st.subheader(f"{algo_name}: step by step")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Page faults", stats["faults"])
    c2.metric("Page hits", stats["hits"])
    c3.metric("Fault ratio", f"{stats['fault_ratio']:.0%}")
    c4.metric("Hit ratio", f"{stats['hit_ratio']:.0%}")

    if is_thrashing(stats["fault_ratio"], frames, distinct):
        st.warning(
            f"**Possible thrashing:** the fault ratio is {stats['fault_ratio']:.0%} with only "
            f"{frames} frame(s) for {distinct} distinct pages. Try more frames and watch "
            "the faults drop."
        )

    shown = st.slider(
        "Steps shown (drag to animate)", min_value=1, max_value=len(steps), value=len(steps)
    )
    table = frame_table(steps, upto=shown).astype(str)
    st.dataframe(style_frame_table(table, steps))
    st.caption("Yellow = page just loaded, red = fault, green = hit.")

    full_table = frame_table(steps)
    st.download_button(
        "Download table as CSV",
        data=full_table.to_csv().encode("utf-8"),
        file_name=f"{algo_name.lower()}_{frames}_frames.csv",
        mime="text/csv",
    )

# -------------------------------------------------------------------- tab 2
with tab_compare:
    comparison = compare_all(pages, frames)
    st.subheader(f"All algorithms, {frames} frames")

    left, right = st.columns([1, 1])
    with left:
        st.pyplot(comparison_bar_chart(comparison))
    with right:
        summary = pd.DataFrame(comparison).T[["faults", "hits", "fault_ratio", "hit_ratio"]]
        summary.columns = ["Faults", "Hits", "Fault ratio", "Hit ratio"]
        summary["Fault ratio"] = summary["Fault ratio"].map("{:.0%}".format)
        summary["Hit ratio"] = summary["Hit ratio"].map("{:.0%}".format)
        st.dataframe(summary)
        st.write(
            "Optimal looks ahead in the string, so it's a lower bound that no real "
            "algorithm can beat. It's used as the yardstick for FIFO and LRU."
        )

# -------------------------------------------------------------------- tab 3
with tab_belady:
    sweep_max = min(max(distinct + 1, frames), MAX_SWEEP)
    sweep = fault_sweep(pages, sweep_max)
    anomalies = {name: find_belady_anomaly(counts) for name, counts in sweep.items()}

    st.subheader("Faults vs. number of frames")
    thrash_zone = thrashing_frames(sweep, pages)
    st.pyplot(faults_vs_frames_chart(sweep, anomalies["FIFO"], thrash_zone))
    if thrash_zone:
        st.caption(
            f"Red shading = thrashing zone: frame counts where even Optimal faults on "
            f"at least {THRASHING_THRESHOLD:.0%} of references."
        )

    st.markdown("#### Belady's anomaly")
    st.write(
        "Normally more frames means fewer faults. Belady's anomaly is the surprising "
        "case where giving FIFO *more* frames makes it fault *more*. FIFO evicts by "
        "load order, not by usefulness, so a bigger memory can change the eviction "
        "order in a way that throws out pages that are about to be needed. LRU and "
        "Optimal never do this, because adding frames always keeps a superset of the "
        "pages they would have kept with fewer."
    )
    found_any = False
    for name, found in anomalies.items():
        for before, after, f_before, f_after in found:
            found_any = True
            st.warning(
                f"**{name}**: {before} frames gave {f_before} faults, but "
                f"{after} frames gave {f_after} faults."
            )
    if not found_any:
        st.success(
            "No anomaly appears for this reference string. "
            "Try the button in the sidebar to load one that has it."
        )

    st.markdown("#### Thrashing")
    one_frame = sweep["FIFO"][0]
    best = sweep["Optimal"][-1]
    st.write(
        "Thrashing happens when a process has too few frames to hold the pages it keeps "
        "using, so almost every reference faults and the system spends its time swapping "
        "pages instead of doing useful work. The red-shaded area on the graph marks "
        "this zone. With very few "
        f"frames, this string faults on {one_frame} of {len(pages)} references "
        f"({one_frame / len(pages):.0%}). With enough frames it drops to {best} "
        f"({best / len(pages):.0%}). The fix in a real OS is to give each process enough "
        "frames for its working set, or to reduce the number of running processes."
    )
