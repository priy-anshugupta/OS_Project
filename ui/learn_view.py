"""
learn_view.py — Educational Content Tab
"""
import streamlit as st
from core.replacement import run_simulation


def render_learn_tab(config):
    st.markdown(
        '<div style="background:linear-gradient(135deg,#FFF7ED,#FFFBEB);border-radius:12px;'
        'padding:20px 25px;margin-bottom:20px;border:1px solid #FED7AA;">'
        '<h3 style="margin:0;color:#9A3412;">🤓 Learn — Concept Guide</h3>'
        '<p style="color:#475569;margin:5px 0 0 0;">Expandable explanations of every OS concept '
        'covered by this simulator, with pseudocode and examples.</p></div>',
        unsafe_allow_html=True,
    )

    # ── 1. Virtual Memory ──────────────────────────────────────────────
    with st.expander("🧠 What is Virtual Memory?", expanded=False):
        st.markdown("""
**Virtual Memory** is a memory management technique that provides an *illusion* of a very large, contiguous address space to each process, regardless of actual physical RAM.

**Why is it needed?**
- Programs can be larger than physical memory
- Multiple programs share RAM safely via isolation
- Simplifies programming — no need to manage physical addresses

**Key Idea:** The OS + hardware translate *virtual addresses* (used by programs) to *physical addresses* (actual RAM locations) on every memory access.

| Concept | Meaning |
|---------|---------|
| **Virtual Address Space** | Logical addresses visible to a process |
| **Physical Address Space** | Actual RAM addresses |
| **Memory Management Unit (MMU)** | Hardware that performs translation |
| **Swap Space** | Disk area used to store pages not in RAM |
        """)

    # ── 2. Paging ──────────────────────────────────────────────────────
    with st.expander("📄 How Paging Works", expanded=False):
        st.markdown(f"""
**Paging** divides both virtual and physical memory into fixed-size blocks:
- **Pages** = virtual memory blocks
- **Frames** = physical memory blocks
- Pages and frames are always the **same size** (e.g., {config.get('page_size_label', '4 KB')})

**Page Table:** A per-process table that maps each Virtual Page Number (VPN) to a Physical Frame Number (PFN).

```
Virtual Address Space          Physical Memory (RAM)
┌──────────┐                   ┌──────────┐
│  Page 0  │ ──────────────▶   │ Frame 2  │
│  Page 1  │ ──────────────▶   │ Frame 0  │
│  Page 2  │    (not loaded)   │ Frame 1  │
│  Page 3  │ ──────────────▶   │ Frame 3  │
└──────────┘                   └──────────┘
```

**Advantages:** No external fragmentation, simple allocation, easy swapping.

**Current Config:** {config.get('num_frames', 3)} frames × {config.get('page_size_label', '4 KB')} = {config.get('num_frames', 3) * config.get('page_size', 4096)} bytes of physical memory.
        """)

    # ── 3. Address Translation ─────────────────────────────────────────
    with st.expander("🔢 Address Translation Step-by-Step", expanded=False):
        import math
        page_size = config.get("page_size", 4096)
        addr_bits = config.get("address_bits", 12)
        offset_bits = int(math.log2(page_size))
        vpn_bits = addr_bits - offset_bits

        st.markdown(f"""
**With your current settings:** {addr_bits}-bit addresses, {config.get('page_size_label', '4 KB')} pages

| Parameter | Value |
|-----------|-------|
| Address bits | {addr_bits} |
| Offset bits (log₂ page_size) | {offset_bits} |
| VPN bits | {vpn_bits} |
| Max pages | {2**vpn_bits} |
| Max address | {2**addr_bits - 1} (0x{2**addr_bits - 1:X}) |

**Translation Steps:**
1. **Split** the virtual address into VPN (upper {vpn_bits} bits) and Offset (lower {offset_bits} bits)
2. **Check TLB** — if VPN found → TLB Hit (fast, ~1 cycle)
3. **TLB Miss** → walk the Page Table to find PFN
4. **Page not valid** → Page Fault (OS loads from disk, ~10⁶ cycles!)
5. **Assemble** physical address: PFN | Offset

```
Virtual Address:  [ VPN ({vpn_bits} bits) | Offset ({offset_bits} bits) ]
                         ↓                        ↓
Page Table Lookup:  VPN → PFN               (unchanged)
                         ↓                        ↓
Physical Address: [ PFN ({vpn_bits} bits) | Offset ({offset_bits} bits) ]
```
        """)

    # ── 4. Algorithms ──────────────────────────────────────────────────
    _algo_section("FIFO — First In, First Out", """
Evicts the page that has been in memory the **longest** (oldest arrival).

**Properties:** Simple queue, O(1). Can suffer from **Belady's Anomaly**.
""", """
queue = []
def access(page):
    if page in frames: return HIT
    if len(frames) < capacity:
        frames.add(page)
        queue.append(page)
    else:
        victim = queue.pop(0)   # Oldest page
        frames.remove(victim)
        frames.add(page)
        queue.append(page)
    return FAULT
""")

    _algo_section("LRU — Least Recently Used", """
Evicts the page that was accessed **least recently**. Based on temporal locality.

**Properties:** Better than FIFO, no Belady's Anomaly. Costly to implement in hardware.
""", """
access_time = {}
def access(page, step):
    if page in frames:
        access_time[page] = step
        return HIT
    if len(frames) < capacity:
        frames.add(page)
    else:
        victim = min(frames, key=lambda p: access_time[p])
        frames.remove(victim)
        frames.add(page)
    access_time[page] = step
    return FAULT
""")

    _algo_section("Optimal — Bélády's Algorithm", """
Evicts the page that won't be used for the **longest time** in the future.

**Properties:** Theoretically optimal (fewest faults). **Not implementable** in practice — requires future knowledge. Used as a benchmark.
""", """
def access(page, step, future):
    if page in frames: return HIT
    if len(frames) < capacity:
        frames.add(page)
    else:
        def next_use(p):
            try: return future[step+1:].index(p)
            except: return infinity
        victim = max(frames, key=next_use)
        frames.remove(victim)
        frames.add(page)
    return FAULT
""")

    _algo_section("LFU — Least Frequently Used", """
Evicts the page with the **lowest access count**. Uses LRU as a tiebreaker.

**Properties:** Good for skewed workloads. Can suffer from 'cache pollution' — old popular pages blocking new ones. Often combined with aging.
""", """
freq = {}
def access(page):
    if page in frames:
        freq[page] += 1
        return HIT
    if len(frames) < capacity:
        frames.add(page)
        freq[page] = 1
    else:
        victim = min(frames, key=lambda p: freq[p])
        frames.remove(victim)
        del freq[victim]
        frames.add(page)
        freq[page] = 1
    return FAULT
""")

    # ── 5. Belady's Anomaly ────────────────────────────────────────────
    with st.expander("🤯 Belady's Anomaly — Live Demo", expanded=False):
        st.markdown("""
**Belady's Anomaly** is a counter-intuitive phenomenon where **increasing the number of frames causes MORE page faults** with FIFO.

This ONLY occurs with FIFO. LRU and Optimal are immune (they are *stack algorithms*).
        """)

        ref = [3, 2, 1, 0, 3, 2, 4, 3, 2, 1, 0, 4]
        st.code(f"Reference String: {ref}", language=None)

        r3 = run_simulation(ref, 3, "FIFO")
        r4 = run_simulation(ref, 4, "FIFO")

        c1, c2 = st.columns(2)
        with c1:
            color3 = "#10B981" if r3["fault_count"] <= r4["fault_count"] else "#EF4444"
            st.markdown(
                f'<div style="background:#F0FDF4;border:2px solid {color3};border-radius:10px;'
                f'padding:20px;text-align:center;">'
                f'<div style="font-size:14px;color:#475569;">3 Frames (FIFO)</div>'
                f'<div style="font-size:36px;font-weight:800;color:{color3};">{r3["fault_count"]} faults</div></div>',
                unsafe_allow_html=True,
            )
        with c2:
            color4 = "#EF4444" if r4["fault_count"] > r3["fault_count"] else "#10B981"
            st.markdown(
                f'<div style="background:#FEF2F2;border:2px solid {color4};border-radius:10px;'
                f'padding:20px;text-align:center;">'
                f'<div style="font-size:14px;color:#475569;">4 Frames (FIFO)</div>'
                f'<div style="font-size:36px;font-weight:800;color:{color4};">{r4["fault_count"]} faults</div></div>',
                unsafe_allow_html=True,
            )

        if r4["fault_count"] > r3["fault_count"]:
            st.error(f"🤯 **Anomaly confirmed!** 4 frames = {r4['fault_count']} faults > 3 frames = {r3['fault_count']} faults!")
        elif r4["fault_count"] == r3["fault_count"]:
            st.warning("Same fault count — anomaly not triggered with this configuration.")
        else:
            st.success("No anomaly — more frames helped as expected.")

    # ── 6. Comparison Table ────────────────────────────────────────────
    with st.expander("📊 Algorithm Comparison Table", expanded=False):
        st.markdown("""
| Algorithm | Eviction Criterion | Belady's Anomaly? | Complexity | Used in Practice? |
|-----------|-------------------|-------------------|------------|-------------------|
| **FIFO** | Oldest arrival | ✅ Yes | O(1) | Rarely alone |
| **LRU** | Least recently used | ❌ No | O(n) | Approximated in hardware |
| **Optimal** | Furthest future use | ❌ No | O(n·m) | Never (theoretical) |
| **LFU** | Lowest frequency | ❌ No | O(n) | Database caches |

**Key Insight:** No real-world algorithm can beat Optimal. LFU is often used in caches.
        """)


def _algo_section(title, description, pseudocode):
    with st.expander(f"⚙️ {title}", expanded=False):
        st.markdown(description)
        st.code(pseudocode, language="python")
