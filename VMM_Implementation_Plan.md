**PROJECT IMPLEMENTATION PLAN**

**Virtual Memory Management Simulator**

Paging • Page Replacement • Address Translation

+-----------------------------------------------------------------------+
| **Python • Streamlit • Plotly • Pandas • NumPy**                      |
|                                                                       |
| Interactive Web Application with Real-Time Simulation                 |
+-----------------------------------------------------------------------+

**1. Project Overview**

The Virtual Memory Management Simulator is an interactive, educational
web application built with Python and Streamlit. It visually
demonstrates and simulates the core concepts of virtual memory in modern
operating systems --- specifically Paging, Page Replacement Algorithms,
and Virtual-to-Physical Address Translation. Users can configure
parameters, step through operations, and observe real-time graphs and
tables to build an intuitive understanding.

**1.1 Project Objectives**

-   Simulate how an operating system manages virtual memory using
    paging.

-   Visualize virtual-to-physical address translation step by step.

-   Demonstrate and compare multiple page replacement algorithms (FIFO,
    LRU, Optimal, Clock, LFU).

-   Show real-time statistics: page faults, hit ratio, frame
    utilization.

-   Provide an interactive, light-themed UI suitable for academic
    presentations and demos.

-   Allow users to load custom reference strings or generate random
    ones.

**1.2 Target Audience**

-   Computer Science students studying Operating Systems.

-   Instructors and professors looking for live teaching tools.

-   Interview prep: OS concepts visualization.

-   Anyone curious about how virtual memory works under the hood.

+-----------------------------------------------------------------------+
| **Core Academic Concepts Covered**                                    |
|                                                                       |
| Paging \| Page Tables \| TLB (Translation Lookaside Buffer) \| Page   |
| Faults \| Frame Allocation \| Page Replacement Algorithms \| Address  |
| Space \| Fragmentation \| Working Set Model                           |
+-----------------------------------------------------------------------+

**2. Core Concepts & Theory**

This section details all the operating system concepts the simulator
will cover. Understanding these is critical to building the correct
simulation logic.

**2.1 Virtual Memory & Paging**

Virtual memory is a memory management technique that gives processes the
illusion of a large, contiguous address space, regardless of actual
physical RAM. Paging is the mechanism by which this is implemented.

  --------------------- -------------------------------------------------
  **Term**              **Definition**

  **Virtual Address     The logical address space visible to a process.
  Space**               Divided into fixed-size units called pages.

  **Physical Address    The actual RAM. Divided into fixed-size units
  Space**               called frames.

  **Page Size**         A fixed power-of-2 value (e.g., 4 KB, 8 KB).
                        Pages and frames are always the same size.

  **Page Table**        A per-process data structure that maps virtual
                        page numbers (VPN) to physical frame numbers
                        (PFN).

  **Page Fault**        Occurs when a process accesses a page not
                        currently loaded in physical memory. The OS must
                        load it.

  **TLB**               Translation Lookaside Buffer --- a hardware cache
                        for recent VPN-to-PFN translations. Speeds up
                        address translation.

  **Resident Set**      The set of pages of a process currently loaded in
                        physical memory.

  **Working Set**       The set of pages actively used by a process in a
                        recent window of memory references.
  --------------------- -------------------------------------------------

**2.2 Address Translation**

When a program accesses a virtual address, the hardware (Memory
Management Unit) translates it to a physical address:

1.  Program generates a Virtual Address (e.g., 12-bit address: 0x3A5).

2.  Split into: Virtual Page Number (VPN) = upper bits, Page Offset =
    lower bits.

3.  Check TLB: if VPN found (TLB Hit), get PFN directly --- fast path.

4.  TLB Miss: Walk the Page Table to find PFN. Update TLB entry.

5.  Page Not Present: Trigger Page Fault. OS selects a victim frame
    (using a replacement algorithm), loads the page from disk, updates
    the page table, then retries.

6.  Physical Address = PFN concatenated with Page Offset.

+-----------------------------------------------------------------------+
| **Address Translation Formula**                                       |
|                                                                       |
| Virtual Address = VPN \| Offset Physical Address = Frame_Number \|    |
| Offset VPN = Virtual_Address / Page_Size (integer division) Offset =  |
| Virtual_Address % Page_Size Physical Address = (Frame_Number \*       |
| Page_Size) + Offset                                                   |
+-----------------------------------------------------------------------+

**2.3 Page Replacement Algorithms**

When all frames are full and a new page must be loaded, the OS must
choose a victim page to evict. The algorithm used determines
performance.

**2.3.1 FIFO --- First In, First Out**

Evicts the page that has been in memory the longest. Simple to implement
using a queue. Suffers from Belady\'s Anomaly --- more frames can
sometimes cause more page faults.

**2.3.2 LRU --- Least Recently Used**

Evicts the page that was accessed least recently. Based on the principle
of temporal locality. More effective than FIFO. Requires tracking access
timestamps or using a stack. Expensive to implement in real hardware.

**2.3.3 Optimal (OPT / Belady\'s Algorithm)**

Evicts the page that will not be used for the longest time in the
future. Theoretically optimal --- produces the minimum possible page
faults. Not implementable in practice (requires future knowledge). Used
as a benchmark to evaluate other algorithms.

**2.3.4 Clock (Second Chance)**

An approximation of LRU using a circular list of frames with a reference
bit. When a page is accessed, its reference bit is set to 1. On
replacement, the clock hand sweeps: pages with bit=1 get a second chance
(bit set to 0), pages with bit=0 are evicted. Widely used in real OS
kernels.

**2.3.5 LFU --- Least Frequently Used**

Evicts the page with the lowest access frequency count. Can suffer from
pages that were frequently used in the past but are no longer needed
(\'cache pollution\'). Often combined with aging to reduce this effect.

  --------------------- ------------------------ ------------------------
  **Algorithm**         **Eviction Criterion**   **Notes**

  FIFO                  Arrival order            Simple, Belady\'s
                                                 anomaly possible

  LRU                   Least recently used      Good performance, costly
                                                 in hardware

  Optimal               Furthest future use      Best possible,
                                                 theoretical only

  Clock                 Reference bit sweep      Practical LRU
                                                 approximation

  LFU                   Lowest frequency         Frequency-based, needs
                                                 aging
  --------------------- ------------------------ ------------------------

**3. Application Architecture & File Structure**

**3.1 Recommended File Structure**

+-----------------------------------------------------------------------+
| **Project Directory Layout**                                          |
|                                                                       |
| vmm_simulator/ ├── app.py \# Main Streamlit entry point ├──           |
| requirements.txt \# Python dependencies ├── core/ │ ├──               |
| \_\_init\_\_.py │ ├── paging.py \# Page table, address translation    |
| logic │ ├── replacement.py \# All page replacement algorithms │ ├──   |
| tlb.py \# TLB simulation │ └── memory.py \# Frame/memory state        |
| management ├── ui/ │ ├── \_\_init\_\_.py │ ├── sidebar.py \# Sidebar  |
| config controls │ ├── charts.py \# All Plotly chart builders │ ├──    |
| address_view.py \# Address translation visual panel │ ├──             |
| page_table_view.py \# Page table display │ └── stats_view.py \# KPI   |
| metrics and comparison └── utils/ ├── \_\_init\_\_.py └──             |
| generators.py \# Random reference string generator                    |
+-----------------------------------------------------------------------+

**3.2 Technology Stack**

  ------------------ ----------------------------------------------------
  **Technology**     **Usage**

  **Python 3.10+**   Core simulation logic --- algorithms, data
                     structures, state management.

  **Streamlit        Web UI framework --- layout, widgets, session state,
  1.32+**            reactivity.

  **Plotly Express / All interactive charts --- frame timeline, hit/fault
  Graph Objects**    ratio, comparison bar charts.

  **Pandas**         DataFrames for page table display, reference string
                     history, step logs.

  **NumPy**          Numerical operations for address bit manipulation
                     and statistics.

  **st-aggrid        Enhanced interactive data grid for page table
  (optional)**       visualization.
  ------------------ ----------------------------------------------------

**4. Module Design & Implementation Details**

**4.1 core/paging.py --- Paging & Address Translation**

This is the mathematical heart of the simulator. It converts virtual
addresses to physical addresses.

+-----------------------------------------------------------------------+
| **Key Class: PageTable**                                              |
|                                                                       |
| class PageTable: def \_\_init\_\_(self, num_pages, num_frames,        |
| page_size) def translate(self, virtual_address) -\> PhysicalAddress   |
| \| PageFault def load_page(self, vpn, frame_number) def               |
| evict_page(self, vpn) def get_table_dataframe() -\> pd.DataFrame \#   |
| For display                                                           |
+-----------------------------------------------------------------------+

State tracked per page table entry:

-   Valid bit (V): Is the page currently in memory?

-   Frame number (PFN): Which physical frame holds this page?

-   Dirty bit (D): Has the page been modified (needs write-back on
    eviction)?

-   Reference bit (R): Has the page been accessed recently? (Used by
    Clock algorithm.)

-   Access count: Number of accesses (used by LFU).

-   Last access time: Timestamp of most recent access (used by LRU).

-   Load time: When the page was brought into memory (used by FIFO).

**4.2 core/replacement.py --- Page Replacement Algorithms**

All algorithms implement a common interface with a single
select_victim(frames, page_table, reference_string, current_index)
method. This makes it trivial to swap algorithms at runtime.

  --------------------- ----------------------------------------------------
  **Class**             **Logic**

  **FIFOReplacer**      Maintains a queue of frame load order. Victim = head
                        of queue.

  **LRUReplacer**       Tracks last-access timestamps. Victim = frame with
                        oldest timestamp.

  **OptimalReplacer**   Scans future reference string. Victim = frame whose
                        page is referenced furthest.

  **ClockReplacer**     Circular list + reference bits. Sweeps until finding
                        bit=0 page.

  **LFUReplacer**       Access frequency counters. Victim = lowest count,
                        LRU as tiebreaker.
  --------------------- ----------------------------------------------------

**4.3 core/tlb.py --- TLB Simulation**

The TLB is modeled as a small, fully-associative cache with configurable
size (default 4--16 entries). On every memory access, the TLB is checked
first.

-   TLB Hit: VPN found in TLB. Return PFN instantly. Increment hit
    counter.

-   TLB Miss: VPN not found. Fall back to page table walk. Update TLB
    (evict using LRU if full).

-   TLB Flush: On context switch simulation, all TLB entries are
    invalidated.

+-----------------------------------------------------------------------+
| **TLB Statistics Tracked**                                            |
|                                                                       |
| Total Accesses \| TLB Hits \| TLB Misses \| TLB Hit Rate (%) \|       |
| Average Access Latency (simulated cycles)                             |
+-----------------------------------------------------------------------+

**4.4 core/memory.py --- Physical Frame Management**

Tracks the state of all physical frames. Maintains which process/page
occupies each frame and supports visualization of frame allocation over
time.

-   Frame state: free / occupied (with VPN).

-   Logs every frame change (load/evict) as a time-series for the frame
    timeline chart.

-   Computes frame utilization percentage at each step.

**5. Streamlit UI Layout & Pages**

The app is organized as a multi-tab Streamlit interface. The sidebar
holds all configuration controls and applies globally. The main area is
divided into tabs for different simulation views.

**5.1 Sidebar --- Configuration Panel**

+-----------------------------------------------------------------------+
| **Sidebar Controls (Always Visible)**                                 |
|                                                                       |
| Configuration • Number of Frames (slider): 1 to 16 • Page Size        |
| (selectbox): 512 B, 1 KB, 2 KB, 4 KB • Address Bits (slider): 8, 12,  |
| 16, 24 • TLB Size (slider): 0 (disabled) to 16 entries Algorithm      |
| Selection • Radio: FIFO \| LRU \| Optimal \| Clock \| LFU Reference   |
| String • Manual entry (text input, comma-separated page numbers) •    |
| Random generation (button + length + max page number) • Preset        |
| Patterns: Sequential, Loop, Random, Working Set Simulation Control •  |
| \[Run Full Simulation\] button • \[Step Mode\] checkbox: enables      |
| step-by-step navigation • \[Previous Step\] and \[Next Step\] buttons |
| • \[Reset\] button                                                    |
+-----------------------------------------------------------------------+

**5.2 Main Area --- Tabs**

**Tab 1: 🏠 Simulation Overview**

This is the primary view. Shows the current simulation state at a
glance.

-   KPI Metric Cards (st.metric): Total Accesses, Page Faults, Page
    Fault Rate (%), TLB Hit Rate (%).

-   Reference String display --- colored chips: green = hit, red =
    fault, with current position highlighted.

-   Physical Memory Frame Grid --- a visual grid of boxes representing
    each frame, showing which page is currently loaded, using
    color-coded occupancy.

-   Step log --- a running table of each memory access: step number,
    virtual address, VPN, offset, TLB result, page table result, action
    taken (load/evict), frame used.

**Tab 2: 📊 Charts & Graphs**

All interactive Plotly visualizations are collected here.

-   Frame Timeline (Gantt-style chart): Shows which page occupied each
    frame at each time step. X-axis = time steps, Y-axis = frame number.
    Color = page number.

-   Cumulative Page Faults vs. Steps: Line chart showing how page faults
    accumulate over the reference string.

-   Page Hit/Fault Distribution: Stacked bar or pie chart of hits vs.
    faults.

-   TLB Hit vs. Miss Rate: Gauge chart or donut chart.

-   Frame Utilization Over Time: Area chart showing percentage of frames
    in use at each step.

-   Algorithm Comparison Bar Chart: Runs all 5 algorithms on the same
    reference string and shows total page faults side-by-side.

**Tab 3: 🗺️ Address Translation**

An interactive, step-by-step address translation panel.

-   User inputs a virtual address (decimal or hex). App shows the full
    translation pipeline visually.

-   Bit decomposition diagram: Binary representation split into VPN bits
    \| Offset bits.

-   TLB lookup result (hit/miss with entry shown).

-   Page table lookup result (valid/invalid, frame number).

-   Physical address construction: frame number \| offset = physical
    address.

-   Memory latency indicator: estimated cycles for TLB hit vs. page
    fault.

**Tab 4: 📜 Page Table View**

Displays the full page table as an interactive DataFrame (using
st.dataframe or AgGrid).

-   Columns: VPN, Valid, Frame (PFN), Dirty, Referenced, Access Count,
    Load Time, Last Access.

-   Color-coded rows: valid pages in light green, invalid in light gray,
    recently accessed in light blue.

-   Sortable and filterable. Highlights the current page being accessed.

**Tab 5: 🤓 Learn --- Concept Guide**

An educational tab with expandable explanations of every concept,
embedded directly in the app.

-   st.expander blocks for: Paging, Address Translation, each Algorithm
    (with pseudocode), TLB, Belady\'s Anomaly.

-   Worked examples inline with the current simulation parameters.

-   Complexity and trade-off comparison table.

**6. Charts & Visualizations --- Detailed Specification**

  --------------------- -------------------------------------------------
  **Chart**             **Specification**

  **Frame Timeline      Plotly go.Bar / timeline. X = step, Y = frame ID.
  (Gantt)**             Color = page number. Shows evictions as gaps.
                        Hover shows page, step, action.

  **Cumulative Faults   Plotly px.line. X = step number, Y = cumulative
  Line**                fault count. One line per algorithm (when in
                        compare mode).

  **Hit/Fault Pie       Plotly px.pie with hole (donut). Two segments:
  Chart**               Hits (green), Faults (red). Shows percentages and
                        counts.

  **TLB Performance     Plotly go.Indicator (gauge mode). Shows TLB hit
  Gauge**               rate 0-100%. Color zones: red 0-40, yellow 40-70,
                        green 70-100.

  **Frame Utilization   Plotly px.area. X = step, Y = % frames occupied.
  Area**                Shows how quickly frames fill up.

  **Algorithm           Plotly px.bar. X = algorithm name, Y = total page
  Comparison**          faults. Sorted ascending. Color highlights the
                        currently selected algorithm.

  **Reference String    Plotly px.imshow or custom grid. Pages on Y-axis,
  Heatmap**             time steps on X-axis. Green = in memory, red =
                        fault, empty = not accessed.
  --------------------- -------------------------------------------------

+-----------------------------------------------------------------------+
| **Styling Guidelines for All Charts**                                 |
|                                                                       |
| Background: white (#FFFFFF) or very light gray (#F8FAFC) Font: Arial, |
| 12-14px Primary color: #2563EB (blue) Fault color: #EF4444 (red) Hit  |
| color: #10B981 (green) Grid lines: light gray #E2E8F0 No dark         |
| backgrounds --- light theme throughout All charts:                    |
| config={\'displayModeBar\': True} --- allow user zoom/pan             |
+-----------------------------------------------------------------------+

**7. Step-by-Step Simulation Mode**

Step mode is a key feature for educational use. When enabled, the user
can advance the simulation one memory access at a time, seeing exactly
what happens at each step.

**7.1 Step Mode State (st.session_state)**

+-----------------------------------------------------------------------+
| **Session State Variables for Step Mode**                             |
|                                                                       |
| st.session_state\[\'step_index\'\] \# Current step (0-indexed)        |
| st.session_state\[\'frames\'\] \# Current frame contents list         |
| st.session_state\[\'page_table\'\] \# Current page table dict         |
| st.session_state\[\'tlb\'\] \# Current TLB state                      |
| st.session_state\[\'fault_history\'\] \# List of bool (fault per      |
| step) st.session_state\[\'frame_log\'\] \# List of frame snapshots    |
| per step st.session_state\[\'action_log\'\] \# List of action strings |
| (load/evict/hit) st.session_state\[\'cumulative_faults\'\]# Running   |
| fault count st.session_state\[\'reference_string\'\] \# Full          |
| reference string st.session_state\[\'running\'\] \# Simulation        |
| started flag                                                          |
+-----------------------------------------------------------------------+

**7.2 Step Mode Display**

-   Current Step Card: Shows step N of M, current page being accessed,
    result (HIT / FAULT).

-   Action taken: e.g., \'Page 5 loaded into Frame 2 (evicting Page 1
    via LRU)\'.

-   All charts update to reflect only steps up to and including the
    current one.

-   Previous/Next buttons use session state to move backward and
    forward.

-   Play button: Auto-advance with configurable speed (via st.slider for
    delay).

**8. Algorithm Pseudocode & Implementation Logic**

**8.1 FIFO Pseudocode**

+-----------------------------------------------------------------------+
| **FIFO Implementation**                                               |
|                                                                       |
| queue = \[\] \# Tracks order pages entered frames def access(page):   |
| if page in frames: return HIT \# PAGE FAULT if len(frames) \<         |
| num_frames: frames.add(page) queue.append(page) else: victim =        |
| queue.pop(0) \# Oldest page frames.remove(victim) frames.add(page)    |
| queue.append(page) return FAULT                                       |
+-----------------------------------------------------------------------+

**8.2 LRU Pseudocode**

+-----------------------------------------------------------------------+
| **LRU Implementation**                                                |
|                                                                       |
| access_time = {} \# {page: last_access_step} def access(page, step):  |
| if page in frames: access_time\[page\] = step return HIT \# PAGE      |
| FAULT if len(frames) \< num_frames: frames.add(page) else: victim =   |
| min(access_time, key=lambda p: access_time\[p\] if p in frames else   |
| inf) frames.remove(victim) del access_time\[victim\] frames.add(page) |
| access_time\[page\] = step return FAULT                               |
+-----------------------------------------------------------------------+

**8.3 Optimal Pseudocode**

+-----------------------------------------------------------------------+
| **Optimal Implementation**                                            |
|                                                                       |
| def access(page, step, future_refs): if page in frames: return HIT \# |
| PAGE FAULT if len(frames) \< num_frames: frames.add(page) else: def   |
| next_use(p): for i, ref in enumerate(future_refs\[step+1:\]): if ref  |
| == p: return i return float(\'inf\') \# Never used again -\> evict    |
| this victim = max(frames, key=next_use) frames.remove(victim)         |
| frames.add(page) return FAULT                                         |
+-----------------------------------------------------------------------+

**8.4 Clock Pseudocode**

+-----------------------------------------------------------------------+
| **Clock (Second Chance) Implementation**                              |
|                                                                       |
| clock_hand = 0 ref_bit = \[0\] \* num_frames \# Reference bits        |
| frame_list = \[None\] \* num_frames def access(page): if page in      |
| frame_list: idx = frame_list.index(page) ref_bit\[idx\] = 1 return    |
| HIT \# PAGE FAULT - find victim while True: if ref_bit\[clock_hand\]  |
| == 0: frame_list\[clock_hand\] = page ref_bit\[clock_hand\] = 1       |
| clock_hand = (clock_hand + 1) % num_frames return FAULT else:         |
| ref_bit\[clock_hand\] = 0 \# Give second chance clock_hand =          |
| (clock_hand + 1) % num_frames                                         |
+-----------------------------------------------------------------------+

**9. Sample Reference Strings & Test Cases**

These presets should be available in the sidebar. Each tests different
algorithmic behaviors.

  ------------------ ----------------------------------------------------
  **Preset Name**    **Reference String & Notes**

  **Classic FIFO     7 0 1 2 0 3 0 4 2 3 0 3 2 Frames=3. Expected FIFO
  Test**             faults=9.

  **Belady\'s        3 2 1 0 3 2 4 3 2 1 0 4 Frames=3 vs 4. FIFO has MORE
  Anomaly Demo**     faults with 4 frames.

  **LRU vs FIFO      1 2 3 4 1 2 5 1 2 3 4 5 Shows LRU outperforms FIFO
  Divergence**       significantly.

  **Loop / Thrashing 1 2 3 4 5 1 2 3 4 5 1 2 3 4 5 Frames=4. Shows
  Pattern**          thrashing --- constant faults.

  **Working Set      1 1 2 1 3 1 2 3 4 4 4 1 Locality of reference ---
  Pattern**          working set = {1,2,3}.

  **Random Stress    Auto-generated 20 random page refs, max page=8,
  Test**             frames=4.
  ------------------ ----------------------------------------------------

**10. Dependencies & Setup**

**10.1 requirements.txt**

+-----------------------------------------------------------------------+
| **Python Package Requirements**                                       |
|                                                                       |
| streamlit\>=1.32.0 plotly\>=5.18.0 pandas\>=2.1.0 numpy\>=1.26.0      |
| streamlit-aggrid\>=0.3.4 \# Optional: enhanced table display          |
+-----------------------------------------------------------------------+

**10.2 Running the App**

+-----------------------------------------------------------------------+
| **Setup & Launch Commands**                                           |
|                                                                       |
| \# 1. Clone or create the project directory mkdir vmm_simulator && cd |
| vmm_simulator \# 2. Create virtual environment python -m venv venv    |
| source venv/bin/activate \# On Windows: venv\\Scripts\\activate \# 3. |
| Install dependencies pip install -r requirements.txt \# 4. Run the    |
| Streamlit app streamlit run app.py \# App will open at                |
| http://localhost:8501                                                 |
+-----------------------------------------------------------------------+

**10.3 Streamlit Configuration**

+-----------------------------------------------------------------------+
| **.streamlit/config.toml --- Force Light Theme**                      |
|                                                                       |
| \[theme\] base = \"light\" primaryColor = \"#2563EB\" backgroundColor |
| = \"#FFFFFF\" secondaryBackgroundColor = \"#F1F5F9\" textColor =      |
| \"#1E293B\" font = \"sans serif\"                                     |
+-----------------------------------------------------------------------+

**11. Development Phases & Timeline**

  ------------------------ ----------------------------------------------
  **Phase**                **Tasks**

  **Phase 1 --- Core Logic Implement paging.py, replacement.py. Unit test
  (Days 1-2)**             all 5 algorithms with known reference strings.
                           Verify fault counts match expected.

  **Phase 2 --- TLB &      Implement tlb.py and address translation
  Address Translation (Day logic. Add bit-manipulation utilities in
  3)**                     utils.py.

  **Phase 3 --- Basic      Build sidebar, simulation runner, step mode
  Streamlit UI (Days       with session state. Display page table and
  4-5)**                   basic metrics.

  **Phase 4 --- Charts &   Add all Plotly charts. Frame timeline,
  Visualizations (Days     comparison chart, cumulative faults, TLB
  6-7)**                   gauge.

  **Phase 5 --- Address    Build interactive address translation visual
  Translation Tab (Day     panel with bit diagrams and pipeline display.
  8)**                     

  **Phase 6 --- Learn Tab  Add educational content, presets, custom
  & Polish (Days 9-10)**   reference string input. Full light theme
                           polish. Final testing.
  ------------------------ ----------------------------------------------

**12. Best Prompt Ideation Guide**

Use the following structured prompts when working with an AI to build
this project. Each prompt targets a specific module or feature.

**12.1 Core Logic Prompts**

+-----------------------------------------------------------------------+
| **Prompt 1 --- All Replacement Algorithms**                           |
|                                                                       |
| Build a Python module \`replacement.py\` that implements 5 page       |
| replacement algorithms: FIFO, LRU, Optimal, Clock, and LFU. Each must |
| be a class with a method \`select_victim(frames: list, page_table:    |
| dict, ref_string: list, current_idx: int) -\> int\` that returns the  |
| page to evict. Include full docstrings and unit tests for each        |
| algorithm using the reference string \[7,0,1,2,0,3,0,4,2,3,0,3,2\]    |
| with 3 frames. FIFO should return 9 faults.                           |
+-----------------------------------------------------------------------+

+-----------------------------------------------------------------------+
| **Prompt 2 --- Address Translation**                                  |
|                                                                       |
| Build a Python class \`PageTable\` in \`paging.py\` that simulates    |
| virtual-to-physical address translation. Parameters: num_pages,       |
| num_frames, page_size (in bytes, power of 2). Method                  |
| \`translate(virtual_address: int)\` should return a dict with: vpn,   |
| offset, pfn, physical_address, tlb_hit (bool), page_fault (bool).     |
| Implement address splitting using bitwise operations. Track dirty     |
| bit, reference bit, access count, and load timestamp per page.        |
+-----------------------------------------------------------------------+

**12.2 Streamlit UI Prompts**

+-----------------------------------------------------------------------+
| **Prompt 3 --- Main App Layout**                                      |
|                                                                       |
| Build a Streamlit app \`app.py\` for a Virtual Memory Management      |
| Simulator. Use a sidebar for config: num_frames (slider 1-16),        |
| page_size (selectbox 512B/1KB/2KB/4KB), algorithm (radio:             |
| FIFO/LRU/Optimal/Clock/LFU), reference_string (text_input), TLB size  |
| (slider 0-16). Use st.session_state for all simulation state. Main    |
| area: 5 tabs --- Overview, Charts, Address Translation, Page Table,   |
| Learn. Light theme only --- no dark colors.                           |
+-----------------------------------------------------------------------+

+-----------------------------------------------------------------------+
| **Prompt 4 --- Step Mode**                                            |
|                                                                       |
| Add step-by-step simulation mode to the Streamlit app. When \'Step    |
| Mode\' checkbox is enabled, show Previous/Next buttons. Each click    |
| advances or rewinds by one memory access. Display: step N of M,       |
| current page, result (HIT/FAULT in colored badge), action log entry.  |
| All charts should update to show state up to current step only. Use   |
| st.session_state\[\'step_index\'\] to track position.                 |
+-----------------------------------------------------------------------+

**12.3 Visualization Prompts**

+-----------------------------------------------------------------------+
| **Prompt 5 --- Frame Timeline Chart**                                 |
|                                                                       |
| Using Plotly, build a frame timeline (Gantt-style) chart function     |
| \`plot_frame_timeline(frame_log: list\[list\], num_frames: int)\`.    |
| frame_log is a list of snapshots: each snapshot is a list of length   |
| num_frames showing which page (or None) is in each frame at that      |
| step. X-axis = time step, Y-axis = frame number. Use distinct colors  |
| per unique page number. Show page evictions as gaps. Return a Plotly  |
| figure with white background, light grid, Arial font.                 |
+-----------------------------------------------------------------------+

+-----------------------------------------------------------------------+
| **Prompt 6 --- Algorithm Comparison Chart**                           |
|                                                                       |
| Build a function \`plot_algorithm_comparison(ref_string,              |
| num_frames)\` that runs all 5 page replacement algorithms (FIFO, LRU, |
| Optimal, Clock, LFU) on the same reference string and returns a       |
| Plotly horizontal bar chart showing total page faults for each        |
| algorithm, sorted ascending. Use color #2563EB for all bars,          |
| highlight the minimum fault algorithm in #10B981 (green). White       |
| background, Arial font, no dark theme.                                |
+-----------------------------------------------------------------------+

**12.4 Educational Tab Prompt**

+-----------------------------------------------------------------------+
| **Prompt 7 --- Learn Tab**                                            |
|                                                                       |
| Build the \'Learn\' tab of the Streamlit app. Use st.expander         |
| sections for: (1) What is Virtual Memory?, (2) How Paging Works, (3)  |
| Address Translation step-by-step with a worked example using the      |
| current sim parameters, (4) each algorithm                            |
| (FIFO/LRU/Optimal/Clock/LFU) with pseudocode in st.code blocks, (5)   |
| Belady\'s Anomaly explained with a live demo using the reference      |
| string \[3,2,1,0,3,2,4,3,2,1,0,4\]. Light colors, clear headings.     |
+-----------------------------------------------------------------------+

**12.5 Master Prompt (Full App)**

+-----------------------------------------------------------------------+
| **Master Prompt --- Build the Entire App**                            |
|                                                                       |
| Build a complete Python Streamlit app called \'Virtual Memory         |
| Management Simulator\' that teaches and simulates: (1) Paging with    |
| configurable page size and frame count, (2) Address translation from  |
| virtual to physical with bit decomposition, (3) TLB simulation with   |
| configurable size, (4) All 5 page replacement algorithms: FIFO, LRU,  |
| Optimal, Clock, LFU, (5) Step-by-step and full-run modes, (6) Plotly  |
| charts: frame timeline, cumulative faults, algorithm comparison, TLB  |
| gauge, hit/miss donut. Structure code in /core, /ui, /utils modules.  |
| Use light theme: white background, #2563EB primary, Arial font. No    |
| dark colors anywhere. Use session state for all simulation state.     |
| Include an educational \'Learn\' tab with expandable concept          |
| explanations.                                                         |
+-----------------------------------------------------------------------+

**13. Demo & Grading Checklist**

Use this checklist to verify the application is complete before
presentation.

  ----------------------- -------------------------------------------------
  **Feature**             **Verification**

  **Paging Simulation**   Correctly simulates frame loading and eviction
                          for all 5 algorithms.

  **Address Translation** Virtual address correctly split into VPN and
                          offset. Physical address correctly assembled.

  **TLB Simulation**      TLB hit/miss correctly detected. TLB eviction
                          works when full. Hit rate calculated.

  **Page Fault Count**    Page fault count matches expected values for
                          known reference strings.

  **Belady\'s Anomaly**   App can demonstrate FIFO anomaly with preset
                          reference string and 3 vs 4 frames.

  **Step Mode**           Forward and backward stepping works. Charts
                          update per step.

  **All Charts Render**   All 6+ charts render correctly with no errors.
                          Hover tooltips work.

  **Algorithm             Comparison chart runs all 5 algorithms and ranks
  Comparison**            correctly.

  **Light Theme**         No dark colors anywhere in UI. White/light gray
                          backgrounds throughout.

  **Reference String      Custom input, random generation, and presets all
  Input**                 work.

  **Learn Tab**           All 5 expander sections present with correct
                          explanations and pseudocode.

  **Page Table Display**  Table shows all columns with correct values and
                          color coding.

  **Mobile/Responsive**   App is usable on different screen sizes
                          (Streamlit handles this).
  ----------------------- -------------------------------------------------

+-----------------------------------------------------------------------+
| **Virtual Memory Management Simulator --- Implementation Plan**       |
|                                                                       |
| Python • Streamlit • Plotly • Pandas • NumPy                          |
+-----------------------------------------------------------------------+
