# Page Replacement Simulator

An interactive dashboard that simulates and compares the **FIFO**, **LRU** and **Optimal** page replacement algorithms. Enter a reference string and a number of frames, and see exactly what happens in memory at every step, how many page faults each algorithm causes, and how the results change as you add frames. It also demonstrates **Belady's anomaly** and **thrashing** using your own input.

Built with Python and Streamlit.
Link: https://virtual-memory-page-replacement-simulator-bxakwvcul5fvrqfstgcm.streamlit.app/

## Features

- FIFO, LRU and Optimal (Belady's MIN) page replacement
- Your own reference string and frame count, with input validation
- Frame table showing the contents of every frame after every reference, colour-coded for hits, faults and newly loaded pages
- Hit count, fault count, hit ratio and fault ratio
- Side-by-side comparison of all three algorithms (bar chart and table)
- Faults-vs-frames line chart for changing the frame count
- Automatic detection of **Belady's anomaly** and **thrashing**, with explanations
- Step-by-step animation using a slider
- CSV export of the frame table
- One-click Belady's anomaly example

## Screenshots

<!-- Add your own screenshots to a "screenshots" folder and keep these names, or change the paths. -->

| Simulation tab | 
|---|
| !<img width="1897" height="886" alt="image" src="https://github.com/user-attachments/assets/89954040-020d-42be-8d28-4c14ca2e4ba1" />
| Compare algorithms tab |
|---|
 | !<img width="1875" height="752" alt="image" src="https://github.com/user-attachments/assets/1b684cbf-07cf-4ead-b860-7902129db7bd" />
 |

| Belady's anomaly and thrashing tab |
|---|
| <img width="1891" height="865" alt="image" src="https://github.com/user-attachments/assets/dc96ba41-2581-473f-ba30-73e0f00b3111" />
 |

## Project structure

```
PageReplacementSimulator/
    app.py              Streamlit dashboard (inputs, validation, layout)
    algorithms.py       FIFO, LRU and Optimal
    metrics.py          Hit/fault statistics, frame sweeps, anomaly and thrashing detection
    visualization.py    Frame table and charts
    requirements.txt    Dependencies
    README.md           This file
```

`metrics.py` is deliberately not called `statistics.py`, because that name would shadow Python's built-in `statistics` module.

## Requirements

- Python 3.9 or later
- The packages in `requirements.txt`: streamlit, pandas, matplotlib, jinja2

## Installation

1. Put all the project files in one folder.
2. Open a terminal in that folder and install the dependencies:

```
pip install -r requirements.txt
```
## Running on Ubuntu / Linux

These steps were written for Ubuntu 22.04 and later. They work in a normal Ubuntu terminal and in Ubuntu on Windows (WSL).

### 1. Install Python and the virtual environment tools

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip
```

### 2. Go to the project folder

```bash
cd ~/PageReplacementSimulator
ls
```

`ls` should list `app.py`, `algorithms.py`, `metrics.py`, `visualization.py` and `requirements.txt`. If it doesn't, you are in the wrong folder.

### 3. Create a virtual environment and install the dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

A virtual environment is needed because recent Ubuntu versions block a plain `pip install` with an "externally-managed-environment" error. When it is active, `(venv)` appears at the start of the terminal prompt.

### 4. Start the dashboard

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser if it does not open automatically.

### Next time

You only need to repeat the last two steps:

```bash
cd ~/PageReplacementSimulator
source venv/bin/activate
streamlit run app.py
```

Type `deactivate` to leave the virtual environment.

### Ubuntu notes

- If the folder name contains a space, put it in quotes: `cd "paging app"`.
- In WSL, Windows files are under `/mnt/c/`, for example `cd "/mnt/c/Users/yourname/Desktop/paging app"`.
- On a remote server, use `streamlit run app.py --server.headless true`, then open `http://<server-ip>:8501`. Port 8501 may need to be opened in the firewall.

## Running the dashboard

From inside the project folder:

```
streamlit run app.py
```

A browser tab opens at `http://localhost:8501`. All the `.py` files must be in the same folder as `app.py`.

If the folder path contains a space (for example `paging app`), either change into the folder first as above, or put the whole path in quotes:

```
streamlit run "C:\Users\you\Desktop\paging app\app.py"
```

## How to use

**Sidebar**

- **Reference string:** page numbers separated by commas or spaces, for example `7,0,1,2,0,3,0,4`
- **Number of frames:** 1 to 20
- **Algorithm to inspect:** which algorithm the Simulation tab shows
- **Run simulation:** runs the current input
- **Load Belady's anomaly example:** fills in the classic Belady string with 3 frames and runs it immediately

**Tabs**

1. **Simulation:** the four statistics, the colour-coded frame table for the chosen algorithm, a slider to show the table up to any step, and a CSV download. A warning appears if the run looks like thrashing.
2. **Compare algorithms:** a bar chart and summary table of faults and hits for all three algorithms at the chosen frame count.
3. **Belady's anomaly & thrashing:** faults against frame count for each algorithm, with any anomaly marked and the thrashing zone shaded, plus written explanations using your numbers.

**Table colours**

| Colour | Meaning |
|---|---|
| Green Result cell | Hit |
| Red Result cell | Fault |
| Yellow frame cell | A page was just loaded into this frame |

The colours can be changed at the top of `visualization.py`.

Limits: up to 200 references, 1 to 20 frames, whole-number pages only.

## The algorithms

| Algorithm | Evicts | Notes |
|---|---|---|
| FIFO | The page that has been in memory longest | Simple, but ignores how much a page is used. Can show Belady's anomaly. |
| LRU | The page whose last use is furthest in the past | Uses recency. Never shows Belady's anomaly. |
| Optimal | The page whose next use is furthest in the future (or never) | Needs future knowledge, so it is a benchmark and not usable in a real system. Gives the minimum possible faults. |

**Tie-break rule for Optimal:** if several pages are never used again, the one in the lowest-numbered frame is evicted.

**Frame slots:** a page stays in the same frame row until it is evicted, so the table matches the tables in operating systems textbooks.

## Belady's anomaly and thrashing

**Belady's anomaly** is when giving FIFO more frames makes it fault more. Try the example button: the string `1,2,3,4,1,2,5,1,2,3,4,5` gives FIFO 9 faults with 3 frames but 10 with 4. LRU and Optimal never do this.

**Thrashing** is when a process has too few frames, so nearly every reference faults. The app flags a run as possible thrashing when both of these are true:

- the fault ratio is 80% or more, and
- there are fewer frames than distinct pages in the string.

The second condition avoids false alarms: if a string only contains distinct pages, every reference faults whatever the frame count, but those are unavoidable first-time loads and not thrashing. On the chart, the thrashing zone is shaded at frame counts where even Optimal faults on at least 80% of references. The 80% cutoff is `THRASHING_THRESHOLD` in `metrics.py`.

## Example inputs and expected results

| Reference string | Frames | FIFO | LRU | Optimal |
|---|---|---|---|---|
| `7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1` | 3 | 15 faults | 12 faults | 9 faults |
| `1,2,3,4,1,2,5,1,2,3,4,5` | 3 | 9 faults | 10 faults | 7 faults |
| `1,2,3,4,1,2,5,1,2,3,4,5` | 4 | 10 faults | 8 faults | 6 faults |

The last two rows show Belady's anomaly: FIFO goes from 9 to 10 faults when a frame is added.

## Testing

Each logic file has a self-test that runs when the file is executed directly:

```
python algorithms.py       # checks the fault counts in the table above
python metrics.py          # prints a comparison, a frame sweep, and anomaly and thrashing results
python visualization.py    # writes sample_frame_table.html, sample_bar.png and sample_line.png
```

`algorithms.py` should end with `All tests passed.`

## Troubleshooting

| Problem | Fix |
|---|---|
| `Streamlit requires raw Python (.py) files` | The path has a space. Put it in quotes or `cd` into the folder first. |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt`, and make sure all `.py` files are in the same folder as `app.py`. |
| Table text is hard to read in dark mode | Force the light theme: create `.streamlit/config.toml` in the project folder containing `[theme]` and `base = "light"`, then restart the app. |
| `app.py` not found | Windows may be hiding the extension, so the file is really `app.py.txt`. Turn on File name extensions in File Explorer. |
| Error message under the input | The reference string is empty, contains a non-integer, or is longer than 200 pages. |

## Limitations

- Simulates the replacement decision only: no page tables, address translation, disk timing or multiple processes.
- Optimal needs the whole string in advance, so it is a benchmark only.
- Thrashing is detected from a fault-ratio threshold, which simplifies the working-set model used in real systems.
- Results depend on the input: one string does not show how the algorithms rank on every workload.

## Possible extensions

- More algorithms (Second Chance, Clock, LFU, NRU). Each only has to return steps in the shared format and be added to the `ALGORITHMS` dictionary in `algorithms.py`.
- Random reference string generation, and strings with controllable locality.
- A working-set model for a more realistic thrashing demonstration.
- A formal pytest suite.

## How the code fits together

Every algorithm has the signature `algorithm(reference_string, frame_count)` and returns a list of steps, one per page reference:

```python
{
    "page":    7,            # page requested
    "frames":  [7, 0, None], # frame contents after this step (None = empty)
    "hit":     False,        # True if the page was already in a frame
    "evicted": None,         # page removed to make room, or None
}
```

The statistics, the frame table, the charts and the animation are all built from this list, so none of them needs to know which algorithm produced it.
