"""
stats_view.py — KPI Metrics, Reference String Display, Frame Grid
"""
import streamlit as st


def render_overview(config):
    """Render the Simulation Overview tab."""
    st.markdown(
        '<div style="background:linear-gradient(135deg,#EFF6FF,#ECFDF5);border-radius:12px;'
        'padding:20px 25px;margin-bottom:20px;border:1px solid #BFDBFE;">'
        '<h3 style="margin:0;color:#1E40AF;">🏠 Simulation Overview</h3>'
        '<p style="color:#475569;margin:5px 0 0 0;">Real-time view of the simulation state — '
        'metrics, memory grid, reference string, and step log.</p></div>',
        unsafe_allow_html=True,
    )

    if "sim_result" not in st.session_state or not st.session_state["sim_result"]:
        st.info("▶️ Configure your parameters in the sidebar and click **Run Full** to start the simulation.")
        _show_placeholder_metrics()
        return

    sim = st.session_state["sim_result"]
    step_idx = st.session_state.get("step_index", len(sim["faults"]) - 1)
    step_idx = max(0, min(step_idx, len(sim["faults"]) - 1))

    # Compute metrics up to current step
    faults_so_far = sum(sim["faults"][:step_idx + 1])
    hits_so_far = (step_idx + 1) - faults_so_far
    total = step_idx + 1
    fault_rate = (faults_so_far / total * 100) if total > 0 else 0
    hit_rate = 100 - fault_rate

    # ── KPI Cards ──────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(_metric_card("Total Accesses", str(total), "📊", "#EFF6FF", "#2563EB"), unsafe_allow_html=True)
    with c2:
        st.markdown(_metric_card("Page Faults", str(faults_so_far), "🔴", "#FEF2F2", "#EF4444"), unsafe_allow_html=True)
    with c3:
        st.markdown(_metric_card("Fault Rate", f"{fault_rate:.1f}%", "📉", "#FFF7ED", "#F59E0B"), unsafe_allow_html=True)
    with c4:
        st.markdown(_metric_card("Hit Rate", f"{hit_rate:.1f}%", "✅", "#F0FDF4", "#10B981"), unsafe_allow_html=True)

    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)

    # ── Reference String Chips ─────────────────────────────────────────
    st.markdown("#### 📝 Reference String")
    ref_string = sim["ref_string"]
    chips_html = ""
    for i, page in enumerate(ref_string):
        if i > step_idx:
            bg = "#F1F5F9"; border = "#CBD5E1"; color = "#94A3B8"
            label = ""
        elif sim["faults"][i]:
            bg = "#FEE2E2"; border = "#FCA5A5"; color = "#991B1B"
            label = "F"
        else:
            bg = "#DCFCE7"; border = "#86EFAC"; color = "#166534"
            label = "H"

        highlight = "box-shadow:0 0 0 3px #2563EB;" if i == step_idx else ""
        chips_html += (
            f'<div style="display:inline-flex;flex-direction:column;align-items:center;margin:3px;">'
            f'<div style="width:40px;height:40px;line-height:40px;text-align:center;'
            f'background:{bg};border:2px solid {border};border-radius:8px;'
            f'font-weight:700;color:{color};font-size:15px;{highlight}">{page}</div>'
            f'<span style="font-size:9px;color:#94A3B8;margin-top:2px;">{label}</span></div>'
        )

    st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:2px;padding:10px 0;">{chips_html}</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div style="display:flex;gap:15px;font-size:12px;color:#64748B;margin-top:5px;">'
        '<span>🟢 Hit</span><span>🔴 Fault</span><span>⬜ Pending</span>'
        '<span>🔵 Current Step</span></div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)

    # ── Physical Memory Frame Grid ─────────────────────────────────────
    st.markdown("#### 🧱 Physical Memory Frames")
    current_frames = sim["frames_over_time"][step_idx]
    num_frames = sim["num_frames"]

    grid_html = '<div style="display:flex;gap:10px;flex-wrap:wrap;">'
    page_colors = [
        "#DBEAFE", "#DCFCE7", "#FEF3C7", "#FEE2E2", "#EDE9FE",
        "#FCE7F3", "#CFFAFE", "#D9F99D", "#FED7AA", "#E0E7FF",
        "#99F6E4", "#FECDD3", "#D8B4FE", "#BAE6FD", "#BBF7D0",
    ]
    for i in range(num_frames):
        page = current_frames[i] if i < len(current_frames) else None
        if page is not None:
            bg = page_colors[page % len(page_colors)]
            content = f"<b>P{page}</b>"
            text_color = "#1E293B"
        else:
            bg = "#F8FAFC"
            content = "—"
            text_color = "#CBD5E1"

        grid_html += (
            f'<div style="width:70px;height:70px;border-radius:10px;background:{bg};'
            f'border:2px solid #E2E8F0;display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;">'
            f'<div style="font-size:11px;color:#94A3B8;">F{i}</div>'
            f'<div style="font-size:18px;color:{text_color};">{content}</div></div>'
        )
    grid_html += '</div>'
    st.markdown(grid_html, unsafe_allow_html=True)

    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)

    # ── Step Log Table ─────────────────────────────────────────────────
    st.markdown("#### 📋 Step Log")
    log_data = []
    for i in range(min(step_idx + 1, len(ref_string))):
        log_data.append({
            "Step": i,
            "Page": ref_string[i],
            "Result": "🔴 FAULT" if sim["faults"][i] else "🟢 HIT",
            "Action": sim["actions"][i],
            "Frames": str(sim["frames_over_time"][i][:num_frames]),
            "Cum. Faults": sim["cumulative_faults"][i],
        })

    if log_data:
        import pandas as pd
        st.dataframe(pd.DataFrame(log_data), use_container_width=True, hide_index=True,
                     height=min(350, len(log_data) * 38 + 50))


def _metric_card(title, value, icon, bg_color, text_color):
    return (
        f'<div style="background:{bg_color};border-radius:12px;padding:18px 15px;text-align:center;'
        f'border:1px solid {text_color}22;">'
        f'<div style="font-size:24px;">{icon}</div>'
        f'<div style="font-size:28px;font-weight:800;color:{text_color};margin:5px 0;">{value}</div>'
        f'<div style="font-size:12px;color:#64748B;font-weight:500;">{title}</div></div>'
    )


def _show_placeholder_metrics():
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(_metric_card("Total Accesses", "—", "📊", "#EFF6FF", "#2563EB"), unsafe_allow_html=True)
    with c2:
        st.markdown(_metric_card("Page Faults", "—", "🔴", "#FEF2F2", "#EF4444"), unsafe_allow_html=True)
    with c3:
        st.markdown(_metric_card("Fault Rate", "—", "📉", "#FFF7ED", "#F59E0B"), unsafe_allow_html=True)
    with c4:
        st.markdown(_metric_card("Hit Rate", "—", "✅", "#F0FDF4", "#10B981"), unsafe_allow_html=True)
