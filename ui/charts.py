"""
charts.py — All Plotly Chart Builders

Builds interactive Plotly visualizations for the VMM Simulator.
All charts use a consistent light theme with white backgrounds.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from core.replacement import run_simulation

# ─── Theme Constants ──────────────────────────────────────────────────────────

CHART_BG = "#FFFFFF"
PLOT_BG = "#F8FAFC"
GRID_COLOR = "#E2E8F0"
FONT_FAMILY = "Arial, sans-serif"
FONT_SIZE = 13
PRIMARY = "#2563EB"
FAULT_COLOR = "#EF4444"
HIT_COLOR = "#10B981"
WARN_COLOR = "#F59E0B"

# Color palette for pages
PAGE_COLORS = [
    "#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6",
    "#EC4899", "#06B6D4", "#84CC16", "#F97316", "#6366F1",
    "#14B8A6", "#E11D48", "#A855F7", "#0EA5E9", "#22C55E",
    "#D946EF", "#FB923C", "#4ADE80", "#38BDF8", "#C084FC",
]


def _apply_light_theme(fig, title=""):
    """Apply consistent light theme to a Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#1E293B", family=FONT_FAMILY)),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=CHART_BG,
        font=dict(family=FONT_FAMILY, size=FONT_SIZE, color="#334155"),
        margin=dict(l=50, r=30, t=50, b=40),
        legend=dict(
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor="#E2E8F0",
            borderwidth=1,
            font=dict(size=12),
        ),
    )
    fig.update_xaxes(
        gridcolor=GRID_COLOR, zeroline=False,
        title_font=dict(size=13, color="#475569"),
    )
    fig.update_yaxes(
        gridcolor=GRID_COLOR, zeroline=False,
        title_font=dict(size=13, color="#475569"),
    )
    return fig


def plot_frame_timeline(frames_over_time, num_frames, max_step=None):
    """
    Build a frame timeline (heatmap-style) chart.
    X = time step, Y = frame number, Color = page number.
    """
    if not frames_over_time:
        return go.Figure()

    if max_step is not None:
        frames_over_time = frames_over_time[:max_step + 1]

    rows = []
    for step, snapshot in enumerate(frames_over_time):
        for frame_idx in range(num_frames):
            page = snapshot[frame_idx] if frame_idx < len(snapshot) else None
            rows.append({
                "Step": step,
                "Frame": f"Frame {frame_idx}",
                "Page": f"Page {page}" if page is not None else "Empty",
                "PageNum": page if page is not None else -1,
            })

    df = pd.DataFrame(rows)

    fig = go.Figure()

    # Get unique pages
    unique_pages = sorted(set(r["PageNum"] for r in rows if r["PageNum"] >= 0))

    for i, page_num in enumerate(unique_pages):
        page_df = df[df["PageNum"] == page_num]
        color = PAGE_COLORS[page_num % len(PAGE_COLORS)]
        fig.add_trace(go.Scatter(
            x=page_df["Step"],
            y=page_df["Frame"],
            mode="markers",
            marker=dict(
                size=28, color=color, symbol="square",
                line=dict(width=1.5, color="#FFFFFF"),
                opacity=0.9,
            ),
            name=f"Page {page_num}",
            text=[f"Step {s}: Page {page_num}" for s in page_df["Step"]],
            hoverinfo="text",
        ))

    # Empty frames
    empty_df = df[df["PageNum"] == -1]
    if not empty_df.empty:
        fig.add_trace(go.Scatter(
            x=empty_df["Step"],
            y=empty_df["Frame"],
            mode="markers",
            marker=dict(
                size=28, color="#F1F5F9", symbol="square",
                line=dict(width=1, color="#CBD5E1"),
                opacity=0.5,
            ),
            name="Empty",
            hoverinfo="skip",
            showlegend=True,
        ))

    fig = _apply_light_theme(fig, "📊 Frame Timeline — Pages in Memory Over Time")
    fig.update_layout(
        xaxis_title="Time Step",
        yaxis_title="Frame",
        height=max(300, num_frames * 60 + 100),
        yaxis=dict(categoryorder="array", categoryarray=[f"Frame {i}" for i in range(num_frames - 1, -1, -1)]),
    )
    return fig


def plot_cumulative_faults(cumulative_faults, algorithm="", max_step=None):
    """Line chart of cumulative page faults over steps."""
    if not cumulative_faults:
        return go.Figure()

    if max_step is not None:
        cumulative_faults = cumulative_faults[:max_step + 1]

    steps = list(range(len(cumulative_faults)))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=steps, y=cumulative_faults,
        mode="lines+markers",
        line=dict(color=FAULT_COLOR, width=3),
        marker=dict(size=7, color=FAULT_COLOR, line=dict(width=1, color="#FFFFFF")),
        name=algorithm,
        fill="tozeroy",
        fillcolor="rgba(239, 68, 68, 0.08)",
        hovertemplate="Step %{x}<br>Total Faults: %{y}<extra></extra>",
    ))

    fig = _apply_light_theme(fig, "📈 Cumulative Page Faults")
    fig.update_layout(
        xaxis_title="Step",
        yaxis_title="Cumulative Faults",
        height=350,
    )
    return fig


def plot_cumulative_faults_comparison(ref_string, num_frames):
    """Line chart comparing cumulative faults across all algorithms."""
    algorithms = ["FIFO", "LRU", "Optimal", "LFU"]
    colors = [PRIMARY, HIT_COLOR, "#8B5CF6", "#EC4899"]

    fig = go.Figure()
    for algo, color in zip(algorithms, colors):
        result = run_simulation(ref_string, num_frames, algo)
        fig.add_trace(go.Scatter(
            x=list(range(len(result["cumulative_faults"]))),
            y=result["cumulative_faults"],
            mode="lines+markers",
            name=algo,
            line=dict(color=color, width=2.5),
            marker=dict(size=5),
            hovertemplate=f"{algo}<br>Step %{{x}}<br>Faults: %{{y}}<extra></extra>",
        ))

    fig = _apply_light_theme(fig, "📈 Cumulative Faults — All Algorithms")
    fig.update_layout(xaxis_title="Step", yaxis_title="Cumulative Faults", height=400)
    return fig


def plot_hit_fault_donut(hits, faults):
    """Donut (pie with hole) chart for hit vs fault distribution."""
    fig = go.Figure(go.Pie(
        labels=["Hits", "Faults"],
        values=[hits, faults],
        hole=0.55,
        marker=dict(colors=[HIT_COLOR, FAULT_COLOR], line=dict(color="#FFFFFF", width=3)),
        textinfo="label+percent",
        textfont=dict(size=14, family=FONT_FAMILY),
        hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
    ))

    total = hits + faults
    fig.add_annotation(
        text=f"<b>{total}</b><br><span style='font-size:11px;color:#64748B'>Total</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=22, color="#1E293B", family=FONT_FAMILY),
    )

    fig = _apply_light_theme(fig, "🎯 Hit / Fault Distribution")
    fig.update_layout(height=350, showlegend=True)
    return fig


def plot_tlb_gauge(hit_rate):
    """Gauge chart for TLB hit rate."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=hit_rate,
        number=dict(suffix="%", font=dict(size=36, color="#1E293B")),
        title=dict(text="TLB Hit Rate", font=dict(size=16, color="#475569")),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor="#CBD5E1", dtick=20),
            bar=dict(color=PRIMARY, thickness=0.75),
            bgcolor="#F1F5F9",
            borderwidth=2,
            bordercolor="#E2E8F0",
            steps=[
                dict(range=[0, 40], color="rgba(239, 68, 68, 0.15)"),
                dict(range=[40, 70], color="rgba(245, 158, 11, 0.15)"),
                dict(range=[70, 100], color="rgba(16, 185, 129, 0.15)"),
            ],
            threshold=dict(
                line=dict(color=FAULT_COLOR, width=3),
                thickness=0.8,
                value=hit_rate,
            ),
        ),
    ))

    fig = _apply_light_theme(fig, "")
    fig.update_layout(height=300)
    return fig


def plot_frame_utilization(frame_utilization, max_step=None):
    """Area chart of frame utilization over time."""
    if not frame_utilization:
        return go.Figure()

    if max_step is not None:
        frame_utilization = frame_utilization[:max_step + 1]

    steps = list(range(len(frame_utilization)))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=steps, y=frame_utilization,
        mode="lines",
        line=dict(color=PRIMARY, width=2.5),
        fill="tozeroy",
        fillcolor="rgba(37, 99, 235, 0.1)",
        name="Utilization",
        hovertemplate="Step %{x}<br>Utilization: %{y:.1f}%<extra></extra>",
    ))

    fig = _apply_light_theme(fig, "📊 Frame Utilization Over Time")
    fig.update_layout(
        xaxis_title="Step",
        yaxis_title="Utilization (%)",
        yaxis=dict(range=[0, 105]),
        height=300,
    )
    return fig


def plot_algorithm_comparison(ref_string, num_frames, current_algorithm="FIFO"):
    """Horizontal bar chart comparing all 4 algorithms on the same reference string."""
    algorithms = ["FIFO", "LRU", "Optimal", "LFU"]
    fault_counts = []

    for algo in algorithms:
        result = run_simulation(ref_string, num_frames, algo)
        fault_counts.append(result["fault_count"])

    # Sort by fault count ascending
    sorted_data = sorted(zip(algorithms, fault_counts), key=lambda x: x[1])
    sorted_algos = [d[0] for d in sorted_data]
    sorted_faults = [d[1] for d in sorted_data]
    min_faults = min(sorted_faults)

    colors = []
    for algo, faults in zip(sorted_algos, sorted_faults):
        if faults == min_faults:
            colors.append(HIT_COLOR)
        elif algo == current_algorithm:
            colors.append(PRIMARY)
        else:
            colors.append("#94A3B8")

    fig = go.Figure(go.Bar(
        x=sorted_faults,
        y=sorted_algos,
        orientation="h",
        marker=dict(
            color=colors,
            line=dict(color="#FFFFFF", width=2),
            cornerradius=6,
        ),
        text=[f"  {f} faults" for f in sorted_faults],
        textposition="outside",
        textfont=dict(size=13, color="#334155", family=FONT_FAMILY),
        hovertemplate="%{y}: %{x} page faults<extra></extra>",
    ))

    fig = _apply_light_theme(fig, "🏆 Algorithm Comparison — Page Faults")
    fig.update_layout(
        xaxis_title="Total Page Faults",
        yaxis_title="",
        height=350,
        xaxis=dict(range=[0, max(sorted_faults) * 1.3 + 1]),
    )
    return fig


def plot_reference_heatmap(frames_over_time, ref_string, num_frames, faults, max_step=None):
    """Heatmap showing which pages are in memory at each step."""
    if not frames_over_time or not ref_string:
        return go.Figure()

    if max_step is not None:
        frames_over_time = frames_over_time[:max_step + 1]
        ref_string = ref_string[:max_step + 1]
        faults = faults[:max_step + 1]

    unique_pages = sorted(set(ref_string))
    num_steps = len(frames_over_time)

    # Build matrix: rows = pages, cols = steps
    z = []
    for page in unique_pages:
        row = []
        for step in range(num_steps):
            if page in frames_over_time[step]:
                if ref_string[step] == page and faults[step]:
                    row.append(2)  # Accessed + Fault (just loaded)
                elif ref_string[step] == page:
                    row.append(3)  # Accessed + Hit
                else:
                    row.append(1)  # In memory but not accessed this step
            else:
                row.append(0)  # Not in memory
        z.append(row)

    # Custom colorscale
    colorscale = [
        [0, "#F1F5F9"],      # Not in memory — light gray
        [0.33, "#BFDBFE"],   # In memory — light blue
        [0.66, "#FCA5A5"],   # Fault — light red
        [1.0, "#86EFAC"],    # Hit — light green
    ]

    fig = go.Figure(go.Heatmap(
        z=z,
        x=[f"Step {i}" for i in range(num_steps)],
        y=[f"Page {p}" for p in unique_pages],
        colorscale=colorscale,
        showscale=False,
        xgap=2, ygap=2,
        hovertemplate="Page %{y} at %{x}<extra></extra>",
    ))

    fig = _apply_light_theme(fig, "🗺️ Memory State Heatmap")
    fig.update_layout(height=max(250, len(unique_pages) * 35 + 100))
    return fig
