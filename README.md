# Virtual Memory Manager (VMM) Simulator

An interactive, educational web application built with Streamlit to visualize and simulate virtual memory concepts, address translation, and page replacement algorithms.

## Features

- **Page Replacement Algorithms:** Simulate and compare different page replacement strategies:
  - **FIFO** (First-In, First-Out)
  - **LRU** (Least Recently Used)
  - **Optimal** (Furthest future use)
  - **LFU** (Least Frequently Used)
- **TLB (Translation Lookaside Buffer) Simulation:** Visualize TLB hits/misses and gauge TLB hit rates.
- **Address Translation:** Step-by-step breakdown of virtual address to physical address translation.
- **Page Table Visualization:** Real-time table showing page access counts, dirty bits, reference states, and currently loaded frames.
- **Interactive Analytics:** Rich visualizations (using Plotly) to track cumulative page faults, hit/miss ratios, frame utilization, and algorithm comparisons.
- **Interactive Learning:** Built-in educational views illustrating concepts like Belady's Anomaly and step-by-step algorithm behaviors.

## Project Structure

```text
├── app.py                     # Main Streamlit application entry point
├── requirements.txt           # Python dependencies (Streamlit, Pandas, Plotly, etc.)
├── core/                      # Core simulation engine
│   ├── memory.py              # Physical memory representation
│   ├── paging.py              # Page and Page Table simulations
│   ├── replacement.py         # Page replacement algorithm implementations
│   └── tlb.py                 # TLB simulation
├── ui/                        # Streamlit UI components and views
│   ├── address_view.py        # Address translation visualization
│   ├── charts.py              # Plotly chart generation (faults, hits, etc.)
│   ├── learn_view.py          # Educational content and algorithm deep-dives
│   ├── page_table_view.py     # Live page table rendering
│   ├── sidebar.py             # App sidebar configuration controls
│   └── stats_view.py          # Summary statistics and metrics
└── utils/                     # Utility modules
    └── generators.py          # Reference string and workload generators
```

## Installation

1. **Clone the repository** (or navigate to the project directory).
2. **Ensure Python 3.8+ is installed.**
3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the App

To start the interactive simulation, run the following command in your terminal:

```bash
streamlit run app.py
```

This will start a local server and open the VMM Simulator in your default web browser (usually at `http://localhost:8501`).

## How to Use

1. Use the **sidebar** to configure the system:
   - Set the number of physical frames.
   - Choose the replacement algorithm (FIFO, LRU, Optimal, LFU).
   - Configure the TLB size.
   - Select a workload sequence (e.g., Random, Sequential, Locality, or Custom).
2. Click **Run Simulation** or step through the simulation manually to observe page faults, frame updates, and TLB behavior.
3. Switch between different views (e.g., Simulation, Charts, Learn) using the application tabs to gain deeper insights into the virtual memory management process.
