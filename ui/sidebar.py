"""
sidebar.py — Sidebar Configuration Controls

Renders the Streamlit sidebar with all configuration parameters,
algorithm selection, reference string input, and simulation controls.
"""

import streamlit as st
from utils.generators import PRESETS, generate_random, parse_reference_string


def render_sidebar():
    """Render the sidebar and return the configuration dict."""

    st.sidebar.markdown(
        """
        <div style="text-align:center; padding: 10px 0 5px 0;">
            <span style="font-size: 2rem;">🧠</span>
            <h2 style="margin: 0; color: #2563EB; font-weight: 700;">VMM Simulator</h2>
            <p style="color: #64748B; font-size: 0.85rem; margin-top: 2px;">Virtual Memory Management</p>
        </div>
        <hr style="border: none; border-top: 2px solid #E2E8F0; margin: 5px 0 15px 0;">
        """,
        unsafe_allow_html=True,
    )

    # ── Memory Configuration ──────────────────────────────────────────
    st.sidebar.markdown("#### ⚙️ Memory Configuration")

    num_frames = st.sidebar.slider(
        "Number of Frames", min_value=1, max_value=16, value=3,
        help="Physical memory frames available for page storage."
    )

    page_size_options = {"512 B": 512, "1 KB": 1024, "2 KB": 2048, "4 KB": 4096}
    page_size_label = st.sidebar.selectbox(
        "Page Size", list(page_size_options.keys()), index=3,
        help="Size of each page/frame (power of 2)."
    )
    page_size = page_size_options[page_size_label]

    address_bits = st.sidebar.select_slider(
        "Address Bits", options=[8, 12, 16, 24], value=12,
        help="Number of bits in the virtual address."
    )

    tlb_size = st.sidebar.slider(
        "TLB Size (0 = disabled)", min_value=0, max_value=16, value=4,
        help="Number of TLB entries. Set to 0 to disable TLB."
    )

    st.sidebar.markdown("---")

    # ── Algorithm Selection ───────────────────────────────────────────
    st.sidebar.markdown("#### 🔄 Replacement Algorithm")

    algorithm = st.sidebar.radio(
        "Select Algorithm",
        ["FIFO", "LRU", "Optimal", "LFU"],
        index=0,
        help="Page replacement algorithm to use when frames are full.",
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")

    # ── Reference String Input ────────────────────────────────────────
    st.sidebar.markdown("#### 📝 Reference String")

    ref_mode = st.sidebar.radio(
        "Input Mode",
        ["Manual", "Preset", "Random"],
        horizontal=True,
        label_visibility="collapsed",
    )

    ref_string = []

    if ref_mode == "Manual":
        ref_input = st.sidebar.text_input(
            "Enter page numbers (comma or space separated)",
            value="7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2",
            help="Enter page numbers separated by commas or spaces.",
        )
        ref_string = parse_reference_string(ref_input)

    elif ref_mode == "Preset":
        preset_name = st.sidebar.selectbox(
            "Choose Preset", list(PRESETS.keys()),
            help="Pre-defined reference strings for testing specific behaviors."
        )
        preset = PRESETS[preset_name]
        if preset["string"] is not None:
            ref_string = preset["string"]
        else:
            ref_string = generate_random(20, 8)

        st.sidebar.info(f"📌 {preset['description']}")

        # Auto-set recommended frames
        if st.sidebar.checkbox("Use recommended frames", value=True):
            num_frames = preset["frames"]

    elif ref_mode == "Random":
        col1, col2 = st.sidebar.columns(2)
        with col1:
            rand_length = st.number_input("Length", 5, 50, 20, key="rand_len")
        with col2:
            rand_max = st.number_input("Max Page", 3, 20, 8, key="rand_max")

        if st.sidebar.button("🎲 Generate Random", use_container_width=True):
            ref_string = generate_random(int(rand_length), int(rand_max))
            st.session_state["generated_ref"] = ref_string

        if "generated_ref" in st.session_state:
            ref_string = st.session_state["generated_ref"]

    # Display the reference string
    if ref_string:
        display = ", ".join(str(p) for p in ref_string)
        st.sidebar.code(f"[{display}]", language=None)
        st.sidebar.caption(f"📊 {len(ref_string)} accesses • {len(set(ref_string))} unique pages")

    st.sidebar.markdown("---")

    # ── Simulation Controls ───────────────────────────────────────────
    st.sidebar.markdown("#### 🎮 Simulation Controls")

    step_mode = st.sidebar.checkbox(
        "🔬 Step Mode", value=False,
        help="Enable step-by-step simulation. Advance one access at a time."
    )

    col1, col2 = st.sidebar.columns(2)
    with col1:
        run_btn = st.button("▶️ Run Full", use_container_width=True, type="primary")
    with col2:
        reset_btn = st.button("🔄 Reset", use_container_width=True)

    if step_mode:
        st.sidebar.markdown("##### Step Navigation")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            prev_btn = st.button("⬅️ Prev", use_container_width=True)
        with col2:
            next_btn = st.button("➡️ Next", use_container_width=True)

        speed = st.sidebar.slider(
            "Auto-play Speed (sec)", 0.1, 3.0, 0.5, 0.1,
            help="Delay between auto-play steps."
        )
        auto_play = st.sidebar.button("⏩ Auto Play", use_container_width=True)
    else:
        prev_btn = False
        next_btn = False
        speed = 0.5
        auto_play = False

    return {
        "num_frames": num_frames,
        "page_size": page_size,
        "page_size_label": page_size_label,
        "address_bits": address_bits,
        "tlb_size": tlb_size,
        "algorithm": algorithm,
        "ref_string": ref_string,
        "step_mode": step_mode,
        "run_btn": run_btn,
        "reset_btn": reset_btn,
        "prev_btn": prev_btn,
        "next_btn": next_btn,
        "speed": speed,
        "auto_play": auto_play,
    }
