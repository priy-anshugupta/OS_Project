"""
page_table_view.py — Page Table Display
"""
import streamlit as st
import pandas as pd
import math


def render_page_table(config):
    st.markdown(
        '<div style="background:linear-gradient(135deg,#F5F3FF,#EFF6FF);border-radius:12px;'
        'padding:20px 25px;margin-bottom:20px;border:1px solid #DDD6FE;">'
        '<h3 style="margin:0;color:#5B21B6;">📜 Page Table</h3>'
        '<p style="color:#475569;margin:5px 0 0 0;">Maps virtual page numbers to physical frames. '
        'Each entry tracks metadata used by the OS and algorithms.</p></div>',
        unsafe_allow_html=True,
    )

    if "sim_result" not in st.session_state or not st.session_state["sim_result"]:
        st.info("▶️ Run the simulation to see the page table.")
        _show_empty_table(config)
        return

    sim = st.session_state["sim_result"]
    step_idx = st.session_state.get("step_index", len(sim["faults"]) - 1)
    step_idx = max(0, min(step_idx, len(sim["frames_over_time"]) - 1))
    current_frames = sim["frames_over_time"][step_idx]
    ref_string = sim["ref_string"]
    num_pages = max(ref_string) + 1 if ref_string else 8
    current_page = ref_string[step_idx] if step_idx < len(ref_string) else -1

    rows = []
    for vpn in range(num_pages):
        in_memory = vpn in [p for p in current_frames if p is not None]
        frame_num = current_frames.index(vpn) if in_memory else "—"
        access_count = sum(1 for s in range(min(step_idx+1, len(ref_string))) if ref_string[s] == vpn)
        last_access = "—"
        load_time = "—"
        for s in range(min(step_idx+1, len(ref_string))-1, -1, -1):
            if ref_string[s] == vpn:
                if last_access == "—":
                    last_access = s
                if sim["faults"][s] and in_memory:
                    load_time = s
                    break

        rows.append({
            "VPN": vpn, "Valid": "✅" if in_memory else "❌",
            "Frame": frame_num,
            "Dirty": "🟡" if in_memory and access_count > 1 else "⚪",
            "Ref": "🔵" if in_memory else "⚪",
            "Accesses": access_count, "Loaded At": load_time, "Last Used": last_access,
            "Status": "🔍 Current" if vpn == current_page else ("🟢 Loaded" if in_memory else "⚫"),
        })

    df = pd.DataFrame(rows)
    st.markdown(f'<div style="background:#EFF6FF;border-radius:8px;padding:10px 15px;'
                f'border:1px solid #BFDBFE;margin-bottom:10px;font-size:13px;">'
                f'📍 <b>Step {step_idx}</b> of {len(ref_string)-1} | '
                f'Accessing: <b>Page {current_page}</b></div>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True,
                 height=min(400, len(rows)*40+50))

    with st.expander("📖 Column Descriptions"):
        st.markdown("""
| Column | Description |
|--------|-------------|
| **VPN** | Virtual Page Number |
| **Valid** | Page in physical memory? |
| **Frame** | Physical Frame Number |
| **Dirty** | Modified since load? |
| **Ref** | Recently accessed? |
| **Accesses** | Total access count (LFU) |
| **Loaded At** | Step when loaded (FIFO) |
| **Last Used** | Most recent access step (LRU) |
""")


def _show_empty_table(config):
    address_bits = config.get("address_bits", 12)
    page_size = config.get("page_size", 4096)
    vpn_bits = address_bits - int(math.log2(page_size))
    num_pages = min(2 ** vpn_bits, 16)
    rows = [{"VPN": v, "Valid": "❌", "Frame": "—", "Dirty": "⚪", "Ref": "⚪",
             "Accesses": 0, "Loaded At": "—", "Last Used": "—", "Status": "⚫"} for v in range(num_pages)]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
