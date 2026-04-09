"""
app.py — Virtual Memory Management Simulator
Main Streamlit entry point.

An interactive educational web app that simulates paging, page replacement
algorithms (FIFO, LRU, Optimal, LFU), TLB, and address translation.
"""

import streamlit as st
import time
from core.replacement import run_simulation
from ui.sidebar import render_sidebar
from ui.stats_view import render_overview
from ui.charts import (
    plot_frame_timeline, plot_cumulative_faults, plot_hit_fault_donut,
    plot_tlb_gauge, plot_frame_utilization, plot_algorithm_comparison,
    plot_reference_heatmap, plot_cumulative_faults_comparison,
)
from ui.address_view import render_address_translation
from ui.page_table_view import render_page_table
from ui.learn_view import render_learn_tab

# ─── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="VMM Simulator — Virtual Memory Management",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Light theme overrides */
    .stApp { background-color: #FFFFFF; }
    section[data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #F1F5F9;
        border-radius: 10px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 600;
        font-size: 14px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    div[data-testid="stMetric"] {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 16px;
    }
    h1, h2, h3 { color: #1E293B; }
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ─── Header ──────────────────────────────────────────────────────────────────

st.markdown(
    """
    <div style="background: linear-gradient(135deg, #EFF6FF 0%, #F0FDF4 50%, #FFFBEB 100%);
                border-radius: 16px; padding: 25px 30px; margin-bottom: 20px;
                border: 1px solid #DBEAFE;">
        <div style="display:flex; align-items:center; gap:15px;">
            <span style="font-size: 3rem;">🧠</span>
            <div>
                <h1 style="margin:0; font-size:1.8rem; color:#1E40AF;">
                    Virtual Memory Management Simulator
                </h1>
                <p style="margin:3px 0 0 0; color:#475569; font-size:0.95rem;">
                    Interactive simulation of Paging, Page Replacement Algorithms, TLB & Address Translation
                </p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Session State Init ──────────────────────────────────────────────────────

if "sim_result" not in st.session_state:
    st.session_state["sim_result"] = None
if "step_index" not in st.session_state:
    st.session_state["step_index"] = -1
if "running" not in st.session_state:
    st.session_state["running"] = False

# ─── Sidebar ─────────────────────────────────────────────────────────────────

config = render_sidebar()

# ─── Simulation Logic ────────────────────────────────────────────────────────

def run_full_simulation():
    """Run the complete simulation with current config."""
    if not config["ref_string"]:
        st.warning("⚠️ Please enter a reference string first.")
        return
    result = run_simulation(config["ref_string"], config["num_frames"], config["algorithm"])
    st.session_state["sim_result"] = result
    st.session_state["step_index"] = len(result["faults"]) - 1
    st.session_state["running"] = True


def reset_simulation():
    """Reset all simulation state."""
    st.session_state["sim_result"] = None
    st.session_state["step_index"] = -1
    st.session_state["running"] = False
    if "generated_ref" in st.session_state:
        del st.session_state["generated_ref"]


# Handle buttons
if config["reset_btn"]:
    reset_simulation()
    st.rerun()

if config["run_btn"]:
    run_full_simulation()
    st.rerun()

# Step mode navigation
if config["step_mode"] and config["ref_string"]:
    # Run simulation if not already done
    if st.session_state["sim_result"] is None:
        result = run_simulation(config["ref_string"], config["num_frames"], config["algorithm"])
        st.session_state["sim_result"] = result
        st.session_state["step_index"] = 0
        st.session_state["running"] = True

    max_step = len(st.session_state["sim_result"]["faults"]) - 1

    if config["next_btn"] and st.session_state["step_index"] < max_step:
        st.session_state["step_index"] += 1
        st.rerun()
    if config["prev_btn"] and st.session_state["step_index"] > 0:
        st.session_state["step_index"] -= 1
        st.rerun()

    # Auto-play
    if config["auto_play"]:
        progress = st.empty()
        for i in range(st.session_state["step_index"], max_step + 1):
            st.session_state["step_index"] = i
            progress.info(f"⏩ Auto-playing step {i + 1} of {max_step + 1}...")
            time.sleep(config["speed"])
        progress.success("✅ Auto-play complete!")
        st.rerun()

# ─── Main Tabs ────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏠 Overview", "📊 Charts & Graphs", "🗺️ Address Translation",
    "📜 Page Table", "🤓 Learn"
])

# ── Step Mode Indicator ───────────────────────────────────────────────────────

if config["step_mode"] and st.session_state["sim_result"]:
    sim = st.session_state["sim_result"]
    si = st.session_state["step_index"]
    total = len(sim["faults"])
    current_page = sim["ref_string"][si] if si < len(sim["ref_string"]) else "?"
    is_fault = sim["faults"][si] if si < len(sim["faults"]) else False
    result_badge = "🔴 FAULT" if is_fault else "🟢 HIT"

    st.markdown(
        f'<div style="background:#EFF6FF;border:2px solid #2563EB;border-radius:12px;'
        f'padding:12px 20px;margin-bottom:15px;display:flex;align-items:center;'
        f'justify-content:space-between;flex-wrap:wrap;gap:10px;">'
        f'<div><b style="color:#1E40AF;">🔬 Step Mode</b> — '
        f'Step <b>{si + 1}</b> of <b>{total}</b></div>'
        f'<div>Page: <b>{current_page}</b> → <b>{result_badge}</b></div>'
        f'<div style="font-size:12px;color:#475569;">{sim["actions"][si]}</div></div>',
        unsafe_allow_html=True,
    )

# ── Tab 1: Overview ───────────────────────────────────────────────────────────

with tab1:
    render_overview(config)

# ── Tab 2: Charts ─────────────────────────────────────────────────────────────

with tab2:
    st.markdown(
        '<div style="background:linear-gradient(135deg,#EFF6FF,#F5F3FF);border-radius:12px;'
        'padding:20px 25px;margin-bottom:20px;border:1px solid #BFDBFE;">'
        '<h3 style="margin:0;color:#1E40AF;">📊 Charts & Visualizations</h3>'
        '<p style="color:#475569;margin:5px 0 0 0;">Interactive Plotly charts. '
        'Hover for details, drag to zoom, double-click to reset.</p></div>',
        unsafe_allow_html=True,
    )

    if st.session_state["sim_result"]:
        sim = st.session_state["sim_result"]
        si = st.session_state.get("step_index", len(sim["faults"]) - 1)
        max_s = si if config["step_mode"] else None

        # Row 1: Frame Timeline
        st.plotly_chart(
            plot_frame_timeline(sim["frames_over_time"], sim["num_frames"], max_s),
            use_container_width=True, config={"displayModeBar": True},
        )

        # Row 2: Two columns
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                plot_cumulative_faults(sim["cumulative_faults"], sim["algorithm"], max_s),
                use_container_width=True,
            )
        with c2:
            st.plotly_chart(
                plot_hit_fault_donut(sim["hit_count"], sim["fault_count"]),
                use_container_width=True,
            )

        # Row 3: Two columns
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                plot_frame_utilization(sim["frame_utilization"], max_s),
                use_container_width=True,
            )
        with c2:
            st.plotly_chart(plot_tlb_gauge(0), use_container_width=True)

        # Row 4: Heatmap
        st.plotly_chart(
            plot_reference_heatmap(
                sim["frames_over_time"], sim["ref_string"],
                sim["num_frames"], sim["faults"], max_s
            ),
            use_container_width=True,
        )

        # Row 5: Algorithm Comparison
        st.markdown("---")
        st.markdown("### 🏆 Algorithm Comparison")
        st.plotly_chart(
            plot_algorithm_comparison(
                config["ref_string"], config["num_frames"], config["algorithm"]
            ),
            use_container_width=True,
        )

        # Cumulative comparison
        st.plotly_chart(
            plot_cumulative_faults_comparison(config["ref_string"], config["num_frames"]),
            use_container_width=True,
        )
    else:
        st.info("▶️ Run the simulation to generate charts.")

# ── Tab 3: Address Translation ────────────────────────────────────────────────

with tab3:
    render_address_translation(config)

# ── Tab 4: Page Table ─────────────────────────────────────────────────────────

with tab4:
    render_page_table(config)

# ── Tab 5: Learn ──────────────────────────────────────────────────────────────

with tab5:
    render_learn_tab(config)

# ─── Footer ──────────────────────────────────────────────────────────────────

st.markdown(
    """
    <div style="text-align:center; padding:30px 0 10px 0; color:#94A3B8; font-size:12px;
                border-top:1px solid #E2E8F0; margin-top:40px;">
        🧠 Virtual Memory Management Simulator &nbsp;•&nbsp;
        Built with Python, Streamlit & Plotly &nbsp;•&nbsp;
        Operating Systems Project
    </div>
    """,
    unsafe_allow_html=True,
)
