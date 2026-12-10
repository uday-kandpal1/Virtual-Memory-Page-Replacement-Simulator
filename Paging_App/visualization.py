
"""
Tables and graphs for the Page Replacement Simulator.
 
Nothing here runs algorithms. Everything takes data produced by
algorithms.py / metrics.py and turns it into a pandas table or a matplotlib
figure, so app.py only has to display the results.
"""
 
import pandas as pd
from matplotlib.figure import Figure
 
# Colours (kept in one place so the table and charts match)
FAULT_BG = "#ec6d77"   # red  - page fault
HIT_BG =  "#81FF85"     # orange - page hit
LOADED_BG = "#F7FF82"  # green - page just loaded into a frame
THRASH_BG = "#f007b6"  # shaded "thrashing zone" on the line chart
COLORS = {"FIFO": "#4c78a8", "LRU": "#f58518", "Optimal": "#54a24b"}
 
 
def _blank(value):
    """Show empty frame slots as a dash instead of None/NaN."""
    return "-" if value is None else value
 
 
def frame_table(steps, upto=None):
    """
    Build the frame table as a DataFrame.
 
    Columns are steps 1..N. Rows are:
        Page      - the page requested at that step
        Frame 1.. - contents of each frame after that step
        Result    - "Hit" or "Fault"
        Evicted   - page removed to make room ("-" if none)
 
    `upto` limits the table to the first `upto` steps. That is what the
    step-by-step animation slider will use.
    """
    if upto is not None:
        steps = steps[:upto]
    if not steps:
        return pd.DataFrame()
 
    frame_count = len(steps[0]["frames"])
    columns = list(range(1, len(steps) + 1))
 
    data = {"Page": [s["page"] for s in steps]}
    for f in range(frame_count):
        data[f"Frame {f + 1}"] = [_blank(s["frames"][f]) for s in steps]
    data["Result"] = ["Hit" if s["hit"] else "Fault" for s in steps]
    data["Evicted"] = [_blank(s["evicted"]) for s in steps]
 
    # Rows <-> columns swap so each step is a column, like a textbook table.
    df = pd.DataFrame(data, index=columns).T
    df.columns.name = "Step"
    return df
 
 
def style_frame_table(df, steps):
    """
    Colour the frame table.
        Result row : red for Fault, purple for Hit
        Frame cells: blue where a new page was just loaded on a fault
    Returns a pandas Styler that Streamlit can display with st.dataframe.
    """
    steps = steps[: df.shape[1]]
    styles = pd.DataFrame("", index=df.index, columns=df.columns)
 
    for col, step in zip(df.columns, steps):
        styles.loc["Result", col] = (
            f"background-color: {HIT_BG}; color: black;font-weight: bold" if step["hit"]
            else f"background-color: {FAULT_BG}; color: black"
        )
        if not step["hit"]:
            slot = step["frames"].index(step["page"])
            styles.loc[f"Frame {slot + 1}", col] = (
                f"background-color: {LOADED_BG}; color: black; font-weight: bold"
            )
 
    return df.style.apply(lambda _: styles, axis=None)
 
 
def comparison_bar_chart(comparison):
    """
    Bar chart of page faults per algorithm.
 
    `comparison` is the output of metrics.compare_all(). Returns a Figure.
    """
    names = list(comparison)
    faults = [comparison[n]["faults"] for n in names]
 
    fig = Figure(figsize=(6, 4))
    ax = fig.subplots()
    bars = ax.bar(names, faults, color=[COLORS.get(n, "gray") for n in names])
    ax.bar_label(bars, padding=3)
    ax.set_ylabel("Page faults")
    ax.set_title("Page faults by algorithm")
    ax.set_ylim(0, max(faults) * 1.15 if faults else 1)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig
 
 
def faults_vs_frames_chart(sweep, belady_points=None, thrashing=None):
    """
    Line chart of faults against frame count, one line per algorithm.
 
    `sweep` is the output of metrics.fault_sweep(). `belady_points` is an
    optional list of (frames_before, frames_after, faults_before, faults_after)
    from metrics.find_belady_anomaly(); those stretches are marked on the chart.
    `thrashing` is an optional list of frame counts from metrics.thrashing_frames();
    those frame counts are shaded as the thrashing zone.
    """
    fig = Figure(figsize=(7, 4.5))
    ax = fig.subplots()
 
    for name, counts in sweep.items():
        xs = list(range(1, len(counts) + 1))
        ax.plot(xs, counts, marker="o", label=name, color=COLORS.get(name))
 
    for i, n in enumerate(thrashing or []):
        ax.axvspan(n - 0.5, n + 0.5, color=THRASH_BG, alpha=0.6, zorder=0,
                   label="Thrashing zone" if i == 0 else None)
 
    for before, after, f_before, f_after in belady_points or []:
        ax.plot([before, after], [f_before, f_after], color="red", linewidth=4,
                alpha=0.35, zorder=0)
        ax.annotate("Belady's anomaly", xy=(after, f_after),
                    xytext=(after + 0.2, f_after + 0.6), color="red",
                    arrowprops={"arrowstyle": "->", "color": "red"})
 
    max_frames = max(len(c) for c in sweep.values())
    ax.set_xticks(range(1, max_frames + 1))
    ax.set_xlabel("Number of frames")
    ax.set_ylabel("Page faults")
    ax.set_title("Page faults vs. number of frames")
    ax.legend()
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig
 
 
if __name__ == "__main__":
    # Writes sample output so you can check the visuals without the dashboard.
    from algorithms import fifo
    from metrics import compare_all, fault_sweep, find_belady_anomaly
 
    refs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
 
    steps = fifo(refs, 3)
    table = frame_table(steps)
    print(table.to_string())
    style_frame_table(table, steps).to_html("sample_frame_table.html")
 
    comparison_bar_chart(compare_all(refs, 3)).savefig("sample_bar.png", dpi=120)
 
    sweep = fault_sweep(refs, 7)
    anomalies = find_belady_anomaly(sweep["FIFO"])
    from metrics import thrashing_frames
    faults_vs_frames_chart(
        sweep, anomalies, thrashing_frames(sweep, refs)
    ).savefig("sample_line.png", dpi=120)
    print("\nSaved sample_frame_table.html, sample_bar.png, sample_line.png")