"""
address_view.py — Address Translation Visual Panel

Renders an interactive address translation view showing bit decomposition,
TLB lookup, page table walk, and physical address assembly.
"""

import streamlit as st
import math


def render_address_translation(config):
    """Render the Address Translation tab."""

    st.markdown(
        """
        <div style="background: linear-gradient(135deg, #EFF6FF 0%, #F0FDF4 100%);
                    border-radius: 12px; padding: 20px 25px; margin-bottom: 20px;
                    border: 1px solid #DBEAFE;">
            <h3 style="margin:0; color:#1E40AF;">🗺️ Virtual-to-Physical Address Translation</h3>
            <p style="color:#475569; margin:5px 0 0 0;">
                Enter a virtual address below to see the complete translation pipeline —
                bit decomposition, TLB lookup, page table walk, and physical address assembly.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_size = config["page_size"]
    address_bits = config["address_bits"]
    offset_bits = int(math.log2(page_size))
    vpn_bits = address_bits - offset_bits
    max_address = (2 ** address_bits) - 1
    num_pages = 2 ** vpn_bits

    # ── Configuration Summary ──────────────────────────────────────────
    cols = st.columns(4)
    with cols[0]:
        st.metric("Address Bits", f"{address_bits}-bit")
    with cols[1]:
        st.metric("Page Size", config["page_size_label"])
    with cols[2]:
        st.metric("VPN Bits", vpn_bits)
    with cols[3]:
        st.metric("Offset Bits", offset_bits)

    st.markdown("---")

    # ── Address Input ──────────────────────────────────────────────────
    col1, col2 = st.columns([2, 1])
    with col1:
        input_mode = st.radio("Input Format", ["Decimal", "Hexadecimal"], horizontal=True)
    with col2:
        st.caption(f"Valid range: 0 to {max_address} (0x{max_address:X})")

    if input_mode == "Decimal":
        va = st.number_input(
            "Virtual Address (Decimal)", min_value=0, max_value=max_address,
            value=min(925, max_address), step=1,
            help=f"Enter a decimal value between 0 and {max_address}."
        )
    else:
        hex_input = st.text_input(
            "Virtual Address (Hex)", value="3A5",
            help=f"Enter a hex value between 0x0 and 0x{max_address:X}."
        )
        try:
            va = int(hex_input, 16)
            if va > max_address:
                st.warning(f"Address exceeds {address_bits}-bit range. Clamping to {max_address}.")
                va = max_address
        except ValueError:
            st.error("Invalid hex value. Using 0.")
            va = 0

    if st.button("🔍 Translate Address", type="primary", use_container_width=True):
        _show_translation(va, page_size, address_bits, offset_bits, vpn_bits, config)


def _show_translation(va, page_size, address_bits, offset_bits, vpn_bits, config):
    """Show the full address translation pipeline."""

    # ── Step 1: Binary Decomposition ───────────────────────────────────
    binary = format(va, f'0{address_bits}b')
    vpn_part = binary[:vpn_bits]
    offset_part = binary[vpn_bits:]
    vpn = va // page_size
    offset = va % page_size

    st.markdown("### Step 1: Bit Decomposition")

    # Build a colored bit diagram
    vpn_html = "".join(
        f'<span style="display:inline-block; width:28px; height:32px; line-height:32px; '
        f'text-align:center; background:#DBEAFE; color:#1E40AF; '
        f'font-family:monospace; font-weight:600; font-size:15px; '
        f'border:1px solid #93C5FD; margin:1px; border-radius:4px;">{b}</span>'
        for b in vpn_part
    )
    offset_html = "".join(
        f'<span style="display:inline-block; width:28px; height:32px; line-height:32px; '
        f'text-align:center; background:#DCFCE7; color:#166534; '
        f'font-family:monospace; font-weight:600; font-size:15px; '
        f'border:1px solid #86EFAC; margin:1px; border-radius:4px;">{b}</span>'
        for b in offset_part
    )

    st.markdown(
        f"""
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px;
                    padding:20px; text-align:center; margin:10px 0;">
            <div style="font-size:13px; color:#64748B; margin-bottom:8px;">
                Virtual Address: <b>{va}</b> (0x{va:X})
            </div>
            <div style="margin-bottom:6px;">
                {vpn_html}{offset_html}
            </div>
            <div style="display:flex; justify-content:center; gap:30px; margin-top:10px;">
                <div>
                    <span style="display:inline-block; width:14px; height:14px;
                                 background:#DBEAFE; border:1px solid #93C5FD;
                                 border-radius:3px; vertical-align:middle;"></span>
                    <span style="font-size:12px; color:#475569;">
                        VPN = <b>{vpn}</b> ({vpn_bits} bits)
                    </span>
                </div>
                <div>
                    <span style="display:inline-block; width:14px; height:14px;
                                 background:#DCFCE7; border:1px solid #86EFAC;
                                 border-radius:3px; vertical-align:middle;"></span>
                    <span style="font-size:12px; color:#475569;">
                        Offset = <b>{offset}</b> ({offset_bits} bits)
                    </span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Step 2: TLB Lookup ─────────────────────────────────────────────
    st.markdown("### Step 2: TLB Lookup")

    tlb_size = config["tlb_size"]
    if tlb_size == 0:
        st.info("🔇 TLB is disabled (size = 0). Skipping directly to page table walk.")
        tlb_hit = False
    else:
        # Simulate TLB — check if page is in session state's simulation
        tlb_hit = False
        pfn_from_tlb = None
        if "sim_result" in st.session_state and st.session_state["sim_result"]:
            sim = st.session_state["sim_result"]
            step_idx = st.session_state.get("step_index", len(sim["faults"]) - 1)
            if step_idx >= 0 and step_idx < len(sim["frames_over_time"]):
                current_frames = sim["frames_over_time"][step_idx]
                if vpn in [p for p in current_frames if p is not None]:
                    frame_idx = current_frames.index(vpn)
                    tlb_hit = True
                    pfn_from_tlb = frame_idx

        if tlb_hit:
            st.markdown(
                f"""
                <div style="background:#F0FDF4; border:1px solid #86EFAC; border-radius:10px;
                            padding:15px 20px; text-align:center;">
                    <span style="font-size:20px;">✅</span>
                    <span style="font-size:16px; font-weight:600; color:#166534;">
                        TLB HIT — VPN {vpn} → PFN {pfn_from_tlb}
                    </span>
                    <div style="font-size:12px; color:#475569; margin-top:5px;">
                        Fast path! No page table walk needed. ~1 cycle latency.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div style="background:#FFF7ED; border:1px solid #FDBA74; border-radius:10px;
                            padding:15px 20px; text-align:center;">
                    <span style="font-size:20px;">❌</span>
                    <span style="font-size:16px; font-weight:600; color:#9A3412;">
                        TLB MISS — VPN {vpn} not found in TLB
                    </span>
                    <div style="font-size:12px; color:#475569; margin-top:5px;">
                        Falling back to page table walk. ~10-100 cycle latency.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ── Step 3: Page Table Lookup ──────────────────────────────────────
    st.markdown("### Step 3: Page Table Lookup")

    page_in_memory = False
    frame_number = -1
    if "sim_result" in st.session_state and st.session_state["sim_result"]:
        sim = st.session_state["sim_result"]
        step_idx = st.session_state.get("step_index", len(sim["faults"]) - 1)
        if step_idx >= 0 and step_idx < len(sim["frames_over_time"]):
            current_frames = sim["frames_over_time"][step_idx]
            if vpn in [p for p in current_frames if p is not None]:
                page_in_memory = True
                frame_number = current_frames.index(vpn)

    if page_in_memory:
        st.markdown(
            f"""
            <div style="background:#F0FDF4; border:1px solid #86EFAC; border-radius:10px;
                        padding:15px 20px;">
                <div style="text-align:center;">
                    <span style="font-size:16px; font-weight:600; color:#166534;">
                        ✅ Page {vpn} is VALID — mapped to Frame {frame_number}
                    </span>
                </div>
                <table style="width:100%; margin-top:10px; font-size:13px; border-collapse:collapse;">
                    <tr style="border-bottom:1px solid #DCFCE7;">
                        <td style="padding:5px; color:#475569;">Valid Bit</td>
                        <td style="padding:5px; font-weight:600; color:#166534;">1 (Valid)</td>
                    </tr>
                    <tr>
                        <td style="padding:5px; color:#475569;">Frame Number (PFN)</td>
                        <td style="padding:5px; font-weight:600; color:#1E40AF;">{frame_number}</td>
                    </tr>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div style="background:#FEF2F2; border:1px solid #FCA5A5; border-radius:10px;
                        padding:15px 20px; text-align:center;">
                <span style="font-size:20px;">🚨</span>
                <span style="font-size:16px; font-weight:600; color:#991B1B;">
                    PAGE FAULT — Page {vpn} is NOT in physical memory
                </span>
                <div style="font-size:12px; color:#475569; margin-top:5px;">
                    OS must load this page from disk. ~1,000,000+ cycle latency!
                    A victim page will be evicted using the {config['algorithm']} algorithm.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Step 4: Physical Address Assembly ──────────────────────────────
    if page_in_memory:
        st.markdown("### Step 4: Physical Address Assembly")

        physical_address = (frame_number * page_size) + offset
        frame_binary = format(frame_number, f'0{vpn_bits}b')
        offset_binary = format(offset, f'0{offset_bits}b')
        pa_binary = frame_binary + offset_binary

        frame_html = "".join(
            f'<span style="display:inline-block; width:28px; height:32px; line-height:32px; '
            f'text-align:center; background:#E0E7FF; color:#3730A3; '
            f'font-family:monospace; font-weight:600; font-size:15px; '
            f'border:1px solid #A5B4FC; margin:1px; border-radius:4px;">{b}</span>'
            for b in frame_binary
        )
        offset_html2 = "".join(
            f'<span style="display:inline-block; width:28px; height:32px; line-height:32px; '
            f'text-align:center; background:#DCFCE7; color:#166534; '
            f'font-family:monospace; font-weight:600; font-size:15px; '
            f'border:1px solid #86EFAC; margin:1px; border-radius:4px;">{b}</span>'
            for b in offset_binary
        )

        st.markdown(
            f"""
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px;
                        padding:20px; text-align:center; margin:10px 0;">
                <div style="font-size:14px; color:#1E293B; margin-bottom:12px; font-weight:600;">
                    Physical Address = Frame Number | Offset
                </div>
                <div style="margin-bottom:8px;">
                    {frame_html}{offset_html2}
                </div>
                <div style="display:flex; justify-content:center; gap:30px; margin-top:10px;">
                    <div>
                        <span style="display:inline-block; width:14px; height:14px;
                                     background:#E0E7FF; border:1px solid #A5B4FC;
                                     border-radius:3px; vertical-align:middle;"></span>
                        <span style="font-size:12px; color:#475569;">
                            PFN = <b>{frame_number}</b>
                        </span>
                    </div>
                    <div>
                        <span style="display:inline-block; width:14px; height:14px;
                                     background:#DCFCE7; border:1px solid #86EFAC;
                                     border-radius:3px; vertical-align:middle;"></span>
                        <span style="font-size:12px; color:#475569;">
                            Offset = <b>{offset}</b>
                        </span>
                    </div>
                </div>
                <div style="margin-top:15px; font-size:16px; font-weight:700; color:#1E40AF;">
                    Physical Address = {physical_address} (0x{physical_address:X})
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Latency Comparison ─────────────────────────────────────────
        st.markdown("### ⏱️ Memory Access Latency")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                """
                <div style="background:#F0FDF4; border-radius:8px; padding:15px; text-align:center;
                            border:1px solid #86EFAC;">
                    <div style="font-size:24px; font-weight:700; color:#166534;">~1 cycle</div>
                    <div style="font-size:12px; color:#475569;">TLB Hit</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                """
                <div style="background:#FFF7ED; border-radius:8px; padding:15px; text-align:center;
                            border:1px solid #FDBA74;">
                    <div style="font-size:24px; font-weight:700; color:#9A3412;">~100 cycles</div>
                    <div style="font-size:12px; color:#475569;">TLB Miss (Page Table Walk)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                """
                <div style="background:#FEF2F2; border-radius:8px; padding:15px; text-align:center;
                            border:1px solid #FCA5A5;">
                    <div style="font-size:24px; font-weight:700; color:#991B1B;">~10⁶ cycles</div>
                    <div style="font-size:12px; color:#475569;">Page Fault (Disk Access)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("🔧 Run the simulation first, then translate addresses to see which pages are in memory and get physical addresses.")
