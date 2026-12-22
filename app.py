"""Q-SECURE: BB84 QKD Simulator — Research Lab UI (from Stitch design system)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.encryption import xor_otp
from src.experiments import sweep
from src.protocol import THRESHOLD, circuit, run_bb84

st.set_page_config(page_title="Q-SECURE | BB84 QKD Simulator", page_icon="🔐", layout="wide")

# --- Stitch Design System Tokens (Q-SECURE Research Lab) ---
BG = "#F7F7F5"
SURFACE = "#FFFFFF"
SIDEBAR = "#EFEFEB"
SUBTLE = "#F1F1ED"
BORDER = "#E5E5E0"
BORDER_STRONG = "#C6C7C3"
TEXT = "#1C1C1A"
MUTED = "#6B6B66"
PRIMARY = "#3B5B78"
PRIMARY_HOVER = "#294966"
SECURE = "#2E7C5B"
SECURE_TINT = "#ECF5F0"
WARNING = "#9A651B"
WARNING_TINT = "#FDF6E7"
ABORT = "#B43C3C"
ABORT_TINT = "#FAEEEE"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, .stApp {{
        background-color: {BG};
        color: {TEXT};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    /* Warm gray fixed-style sidebar */
    section[data-testid="stSidebar"] {{
        background-color: {SIDEBAR};
        border-right: 1px solid {BORDER};
    }}
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] label {{
        color: {TEXT};
    }}

    /* Clean headings */
    h1, h2, h3 {{
        color: {TEXT} !important;
        font-family: 'Inter', sans-serif !important;
        letter-spacing: -0.02em;
    }}

    /* Primary button */
    .stButton > button[kind="primary"] {{
        background-color: {PRIMARY};
        color: #FFFFFF;
        border: 1px solid {PRIMARY};
        border-radius: 10px;
        font-weight: 500;
        padding: 0.5rem 1rem;
        transition: background-color 120ms ease-out;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: {PRIMARY_HOVER};
        border-color: {PRIMARY_HOVER};
    }}
    .stButton > button:not([kind="primary"]),
    .stDownloadButton > button {{
        background-color: {SURFACE};
        color: {TEXT};
        border: 1px solid {BORDER};
        border-radius: 10px;
        font-weight: 500;
    }}
    .stButton > button:not([kind="primary"]):hover,
    .stDownloadButton > button:hover {{
        background-color: {SUBTLE};
        border-color: {BORDER_STRONG};
    }}

    /* Brand header in sidebar */
    .qs-brand {{
        display: flex;
        align-items: center;
        gap: 12px;
        padding-bottom: 16px;
        margin-bottom: 12px;
        border-bottom: 1px solid {BORDER};
    }}
    .qs-logo {{
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: {SURFACE};
        border: 1px solid {BORDER};
        display: flex;
        align-items: center;
        justify-content: center;
        color: {PRIMARY};
        flex-shrink: 0;
    }}
    .qs-brand-title {{
        font-size: 14px;
        font-weight: 600;
        color: {TEXT};
        line-height: 1.2;
    }}
    .qs-brand-sub {{
        font-size: 12px;
        color: {MUTED};
    }}

    /* Sidebar note */
    .qs-sidebar-note {{
        margin-top: 24px;
        padding-top: 14px;
        border-top: 1px solid {BORDER};
        font-size: 12px;
        color: {MUTED};
        line-height: 1.5;
    }}

    /* Status pills */
    .qs-pill {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 500;
        letter-spacing: 0.01em;
    }}
    .qs-pill-dot {{
        width: 6px;
        height: 6px;
        border-radius: 9999px;
        display: inline-block;
    }}
    .qs-pill-secure {{
        background: {SECURE_TINT};
        color: {SECURE};
        border: 1px solid rgba(46, 124, 91, 0.22);
    }}
    .qs-pill-secure .qs-pill-dot {{ background: {SECURE}; }}
    .qs-pill-abort {{
        background: {ABORT_TINT};
        color: {ABORT};
        border: 1px solid rgba(180, 60, 60, 0.22);
    }}
    .qs-pill-abort .qs-pill-dot {{ background: {ABORT}; }}
    .qs-pill-warn {{
        background: {WARNING_TINT};
        color: {WARNING};
        border: 1px solid rgba(154, 101, 27, 0.22);
    }}
    .qs-pill-warn .qs-pill-dot {{ background: {WARNING}; }}

    /* White elevated cards */
    .qs-card {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 1px 2px rgba(28, 28, 26, 0.04);
        height: 100%;
    }}
    .qs-card-title {{
        font-size: 14px;
        font-weight: 600;
        color: {TEXT};
        margin: 0 0 2px 0;
    }}
    .qs-card-sub {{
        font-size: 12px;
        color: {MUTED};
        margin: 0;
    }}

    /* KPI cards */
    .qs-kpi {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 2px rgba(28, 28, 26, 0.04);
    }}
    .qs-kpi-label {{
        font-size: 12px;
        font-weight: 500;
        color: {MUTED};
        margin-bottom: 10px;
    }}
    .qs-kpi-value {{
        font-size: 24px;
        font-weight: 600;
        color: {TEXT};
        letter-spacing: -0.02em;
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
    }}
    .qs-kpi-value-secure {{ color: {SECURE}; }}
    .qs-kpi-value-abort {{ color: {ABORT}; }}
    .qs-kpi-value-primary {{ color: {PRIMARY}; }}
    .qs-kpi-foot {{
        font-size: 12px;
        color: {MUTED};
        margin-top: 4px;
        font-variant-numeric: tabular-nums;
    }}

    /* Protocol pipeline steps */
    .qs-pipeline {{
        display: grid;
        grid-template-columns: repeat(8, minmax(0, 1fr));
        gap: 8px;
        margin-top: 14px;
    }}
    .qs-step {{
        background: {BG};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 10px;
    }}
    .qs-step-done {{
        background: {SECURE_TINT};
        border-color: rgba(46, 124, 91, 0.25);
    }}
    .qs-step-abort {{
        background: {ABORT_TINT};
        border-color: rgba(180, 60, 60, 0.25);
    }}
    .qs-step-num {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
        color: {PRIMARY};
        font-variant-numeric: tabular-nums;
    }}
    .qs-step-done .qs-step-num, .qs-step-done .qs-step-name {{ color: {SECURE}; }}
    .qs-step-abort .qs-step-num, .qs-step-abort .qs-step-name {{ color: {ABORT}; }}
    .qs-step-name {{
        font-size: 12px;
        font-weight: 500;
        color: {TEXT};
        margin-top: 4px;
        line-height: 1.3;
    }}

    /* Monospace circuit / ciphertext box */
    .qs-mono-box {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        line-height: 1.6;
        background: {BG};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 12px 16px;
        color: {TEXT};
        white-space: pre;
        overflow-x: auto;
    }}

    /* Dataframe border polish */
    div[data-testid="stDataFrame"] {{
        border: 1px solid {BORDER};
        border-radius: 10px;
        overflow: hidden;
        background: {SURFACE};
    }}

    /* Clean top section header spacing */
    .qs-header-row {{
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        margin-bottom: 4px;
    }}
    .qs-page-title {{
        font-size: 24px;
        font-weight: 600;
        color: {TEXT};
        letter-spacing: -0.02em;
        margin: 0;
    }}
    .qs-page-sub {{
        font-size: 14px;
        color: {MUTED};
        margin: 0 0 18px 0;
    }}

    /* Responsive pipeline wrap */
    @media (max-width: 1100px) {{
        .qs-pipeline {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def _status_pill(status: str) -> str:
    if status.startswith("SECURE"):
        cls = "qs-pill-secure"
    elif status.startswith("ABORT"):
        cls = "qs-pill-abort"
    else:
        cls = "qs-pill-warn"
    return f'<span class="qs-pill {cls}"><span class="qs-pill-dot"></span>{status}</span>'


def _kpi(label: str, value: str, foot: str, tone: str = "") -> str:
    val_cls = f"qs-kpi-value {f'qs-kpi-value-{tone}' if tone else ''}"
    return (
        f'<div class="qs-kpi">'
        f'<div class="qs-kpi-label">{label}</div>'
        f'<div class="{val_cls}">{value}</div>'
        f'<div class="qs-kpi-foot">{foot}</div>'
        f'</div>'
    )


def _style_fig(fig: go.Figure, height: int = 270) -> go.Figure:
    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family="Inter, sans-serif", color=TEXT, size=12),
        margin=dict(l=40, r=20, t=24, b=36),
        height=height,
        xaxis=dict(gridcolor=BORDER, linecolor=BORDER_STRONG, tickfont=dict(color=MUTED)),
        yaxis=dict(gridcolor=BORDER, linecolor=BORDER_STRONG, tickfont=dict(color=MUTED)),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            font=dict(size=12, color=MUTED),
        ),
    )
    return fig


def show(fig: go.Figure) -> None:
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


# --- Sidebar (Matches Stitch 260px warm gray control rail) ---
S = st.session_state
with st.sidebar:
    st.markdown(
        """
        <div class="qs-brand">
            <div class="qs-logo">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                     stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="5" y="11" width="14" height="10" rx="2"></rect>
                    <path d="M8 11V7a4 4 0 0 1 8 0v4"></path>
                    <circle cx="12" cy="16" r="1.25" fill="currentColor"></circle>
                </svg>
            </div>
            <div>
                <div class="qs-brand-title">Q-SECURE</div>
                <div class="qs-brand-sub">BB84 QKD Simulator</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("SIMULATION CONTROLS")
    n = st.select_slider("Qubits", [32, 128, 256, 512, 1024, 2048, 4096], value=2048)
    eve = st.select_slider("Eve interception (%)", [0, 25, 50, 75, 100], value=0) / 100.0
    dep = st.slider("Depolarizing noise (%)", 0.0, 10.0, 0.0, 0.5) / 100.0
    ro = st.slider("Readout error (%)", 0.0, 10.0, 0.0, 0.5) / 100.0
    seed = int(st.number_input("Random seed", min_value=0, value=42, step=1))

    if st.button("Run BB84", type="primary", width="stretch") or "r" not in S:
        S.r = run_bb84(n, eve, dep, ro, seed=seed)
        S.used = False
        S.msg = None
        S.cfg = dict(eve=eve, dep=dep, ro=ro, seed=seed)

    st.markdown(
        '<div class="qs-sidebar-note">BB84 QKD Simulator · Qiskit Aer</div>',
        unsafe_allow_html=True,
    )

r = S.r
cfg = S.get("cfg", dict(eve=0.0, dep=0.0, ro=0.0, seed=42))
names = np.array(["Z", "X"])
is_secure = r["status"].startswith("SECURE")
channel_desc = (
    "Ideal channel"
    if (cfg["eve"] == 0 and cfg["dep"] == 0 and cfg["ro"] == 0)
    else f"Eve {int(cfg['eve']*100)}% · Depol {cfg['dep']*100:.1f}% · Readout {cfg['ro']*100:.1f}%"
)


# --- Page 1: Dashboard ---
def dashboard() -> None:
    st.markdown(
        f'<div class="qs-header-row">'
        f'<h1 class="qs-page-title">Protocol Overview</h1>'
        f'{_status_pill(r["status"])}'
        f'</div>'
        f'<p class="qs-page-sub">Qiskit Aer local simulation · Seed {cfg["seed"]} · {channel_desc}</p>',
        unsafe_allow_html=True,
    )

    # 5-column KPI row
    sift_pct = (r["sifted"] / r["n"]) * 100.0
    qber_pct = r["qber"] * 100.0
    mismatches = int(round((1.0 - r["agreement"]) * r["sifted"]))
    c = st.columns(5)
    c[0].markdown(_kpi("Transmitted Qubits", f'{r["n"]:,}', "Z / X random states"), unsafe_allow_html=True)
    c[1].markdown(_kpi("Sifted Bits", f'{r["sifted"]:,}', f"{sift_pct:.1f}% retained"), unsafe_allow_html=True)
    c[2].markdown(
        _kpi("Measured QBER", f"{qber_pct:.2f}%", f"Threshold < {THRESHOLD*100:.1f}%",
             "secure" if qber_pct < THRESHOLD * 100 else "abort"),
        unsafe_allow_html=True,
    )
    c[3].markdown(_kpi("Basis Agreement", f'{r["agreement"]*100:.1f}%', f"{mismatches} bit flips observed"), unsafe_allow_html=True)
    c[4].markdown(
        _kpi("Final Secret Key", f'{len(r["key"]):,} bits', "after Cascade + Toeplitz", "primary"),
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # Two-column Analytics Row
    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True):
            st.markdown(
                f'<p class="qs-card-title">Basis Sifting Ratio</p>'
                f'<p class="qs-card-sub">Matching Alice &amp; Bob bases vs. discarded qubits (n = {r["n"]:,})</p>',
                unsafe_allow_html=True,
            )
            discarded = r["n"] - r["sifted"]
            donut = go.Figure(
                go.Pie(
                    labels=["Sifted (Matched)", "Discarded (Mismatch)"],
                    values=[r["sifted"], discarded],
                    hole=0.68,
                    marker=dict(colors=[PRIMARY, BORDER], line=dict(color=SURFACE, width=2)),
                    textinfo="none",
                    hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>",
                )
            )
            donut.add_annotation(
                text=f"<b>{sift_pct:.1f}%</b><br><span style='font-size:11px;color:{MUTED}'>Sifted</span>",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=18, color=TEXT, family="Inter, sans-serif"),
            )
            donut.update_layout(
                paper_bgcolor=SURFACE,
                margin=dict(l=12, r=12, t=12, b=12),
                height=250,
                legend=dict(orientation="h", yanchor="top", y=-0.04, xanchor="center", x=0.5, font=dict(size=12, color=MUTED)),
            )
            show(donut)

    with right:
        with st.container(border=True):
            st.markdown(
                '<p class="qs-card-title">Security Check: QBER vs. 11% Shor-Preskill Threshold</p>'
                '<p class="qs-card-sub">Measured channel error relative to theoretical abort limit</p>',
                unsafe_allow_html=True,
            )
            bar_color = SECURE if qber_pct < THRESHOLD * 100 else ABORT
            bar = go.Figure(
                go.Bar(
                    x=["Measured", "Threshold", "Eve 100% Ref"],
                    y=[qber_pct, 11.0, 25.0],
                    marker_color=[bar_color, "rgba(154,101,27,0.32)", "rgba(180,60,60,0.28)"],
                    text=[f"{qber_pct:.2f}%", "11.0%", "25.0%"],
                    textposition="outside",
                    textfont=dict(family="JetBrains Mono, monospace", size=11, color=TEXT),
                    width=0.45,
                )
            )
            bar.add_hline(
                y=11.0, line_dash="dash", line_color=WARNING, line_width=1.5,
                annotation_text="11% Shor-Preskill Limit", annotation_position="top right",
                annotation_font=dict(color=WARNING, size=10),
            )
            bar.update_yaxes(range=[0, max(32, qber_pct + 6)], ticksuffix="%")
            _style_fig(bar, height=250)
            bar.update_layout(showlegend=False)
            show(bar)

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # Protocol Pipeline Card (8 horizontal stages)
    steps = [
        ("01", "State Prep (Alice)"),
        ("02", "Quantum Channel"),
        ("03", "Measurement (Bob)"),
        ("04", "Basis Sifting"),
        ("05", "QBER Check"),
        ("06", "Cascade Correction"),
        ("07", "Privacy Amplification"),
        ("08", "Final Key"),
    ]
    step_html = []
    for idx, (num, label) in enumerate(steps):
        cls = "qs-step"
        if idx == 7:
            cls += " qs-step-done" if is_secure else " qs-step-abort"
        elif not is_secure and idx >= 5:
            cls += " qs-step-abort"
        step_html.append(
            f'<div class="{cls}"><div class="qs-step-num">{num}</div><div class="qs-step-name">{label}</div></div>'
        )
    summary_label = "8 / 8 stages completed" if is_secure else "Aborted at stage 05+"
    summary_color = SECURE if is_secure else ABORT
    st.markdown(
        f'<div class="qs-card">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;">'
        f'<span class="qs-card-title">Protocol Pipeline</span>'
        f'<span style="font-size:12px;font-weight:500;color:{summary_color};">{summary_label}</span>'
        f'</div>'
        f'<div class="qs-pipeline">{"".join(step_html)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # Bottom Compact Card: Qiskit Circuit Preview + Key Efficiency Note
    b0, p0, m0 = int(r["a_bits"][0]), int(r["a_bases"][0]), int(r["b_bases"][0])
    kets = np.array([["|0⟩", "|+⟩"], ["|1⟩", "|−⟩"]])
    diag = str(circuit(b0, p0, m0).draw(output="text"))
    eff_pct = (len(r["key"]) / r["n"]) * 100.0
    st.markdown(
        f'<div class="qs-card" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:16px;">'
        f'<div>'
        f'<div class="qs-kpi-label" style="margin-bottom:8px;">'
        f'Single-Qubit Qiskit Circuit Preview (Qubit #0 · Bit {b0} · Basis {names[p0]} → {kets[b0, p0]})'
        f'</div>'
        f'<div class="qs-mono-box">{diag}</div>'
        f'</div>'
        f'<div style="text-align:right;">'
        f'<div class="qs-kpi-label" style="margin-bottom:4px;">Key Efficiency</div>'
        f'<div style="font-size:14px;color:{TEXT};font-variant-numeric:tabular-nums;">'
        f'<b>{eff_pct:.1f}%</b> of transmitted qubits retained as final secret key'
        f'</div>'
        f'<div class="qs-card-sub">Leaked in reconciliation &amp; tag: {r["leaked"]} bits</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# --- Page 2: Alice & Bob ---
def simulator() -> None:
    st.markdown(
        '<h1 class="qs-page-title">Alice &amp; Bob</h1>'
        '<p class="qs-page-sub">First 64 transmitted qubits. In a real exchange only bases are announced publicly, never key bits.</p>',
        unsafe_allow_html=True,
    )
    kets = np.array([["|0⟩", "|+⟩"], ["|1⟩", "|−⟩"]])
    k = slice(0, min(64, r["n"]))
    df = pd.DataFrame(
        {
            "Qubit #": [f"{i:02d}" for i in range(k.stop)],
            "Alice Bit": r["a_bits"][k],
            "Alice Basis": names[r["a_bases"][k]],
            "State": kets[r["a_bits"][k], r["a_bases"][k]],
            "Bob Basis": names[r["b_bases"][k]],
            "Bob Result": r["b_bits"][k],
            "Kept": ["Yes" if m else "No" for m in r["match"][k]],
        }
    )
    st.dataframe(df, width="stretch", hide_index=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<p class="qs-card-title">Basis Choice Distribution</p>', unsafe_allow_html=True)
        a_z, a_x = int((r["a_bases"] == 0).sum()), int((r["a_bases"] == 1).sum())
        b_z, b_x = int((r["b_bases"] == 0).sum()), int((r["b_bases"] == 1).sum())
        fig = go.Figure(
            data=[
                go.Bar(name="Alice", x=["Z Basis", "X Basis"], y=[a_z, a_x], marker_color=PRIMARY),
                go.Bar(name="Bob", x=["Z Basis", "X Basis"], y=[b_z, b_x], marker_color=BORDER_STRONG),
            ]
        )
        fig.update_layout(barmode="group")
        _style_fig(fig, height=260)
        show(fig)


# --- Page 3: Eve & Noise ---
def attack() -> None:
    st.markdown(
        '<h1 class="qs-page-title">Eve Attack &amp; Noise Laboratory</h1>'
        '<p class="qs-page-sub">Compares intercept-resend QBER with and without channel noise (uses 2% depol + 2% readout if sidebar noise is 0%).</p>',
        unsafe_allow_html=True,
    )
    if st.button("Run Comparison (n = 2,048)", type="primary"):
        d, o = (dep, ro) if (dep or ro) else (0.02, 0.02)
        with st.spinner("Running Qiskit Aer sweep..."):
            rows = [
                dict(
                    eve=e,
                    noise=lab,
                    qber=100 * run_bb84(2048, e / 100.0, x, y, seed=seed)["qber"],
                )
                for e in (0, 25, 50, 75, 100)
                for lab, x, y in [("Ideal channel", 0.0, 0.0), (f"Noisy ({d*100:.1f}% / {o*100:.1f}%)", d, o)]
            ]
        S.cmp_df = pd.DataFrame(rows)

    if "cmp_df" in S:
        cdf = S.cmp_df
        with st.container(border=True):
            st.markdown('<p class="qs-card-title">QBER (%) vs. Eve Interception Rate</p>', unsafe_allow_html=True)
            fig = go.Figure()
            for label, color in zip(cdf["noise"].unique(), [PRIMARY, ABORT]):
                sub = cdf[cdf["noise"] == label]
                fig.add_trace(
                    go.Scatter(
                        x=sub["eve"], y=sub["qber"], mode="lines+markers",
                        name=label, line=dict(color=color, width=2.5), marker=dict(size=7),
                    )
                )
            fig.add_hline(
                y=11.0, line_dash="dash", line_color=WARNING, line_width=1.5,
                annotation_text="11% Threshold", annotation_font=dict(color=WARNING, size=11),
            )
            fig.update_xaxes(title="Eve Interception (%)", tickvals=[0, 25, 50, 75, 100], ticksuffix="%")
            fig.update_yaxes(title="QBER (%)", ticksuffix="%")
            _style_fig(fig, height=320)
            show(fig)
        st.dataframe(cdf.rename(columns={"eve": "Eve %", "noise": "Channel", "qber": "QBER %"}), width="stretch", hide_index=True)
    else:
        st.info("Click **Run Comparison (n = 2,048)** to compare ideal and noisy channels across Eve interception rates.")


# --- Page 4: Encryption ---
def encrypt() -> None:
    st.markdown(
        '<h1 class="qs-page-title">One-Time Pad Encryption</h1>'
        '<p class="qs-page-sub">XOR plaintext with the distilled BB84 final key. Each key may be used strictly once.</p>',
        unsafe_allow_html=True,
    )
    if not len(r["key"]):
        st.error("No key available: the exchange aborted or too few bits remain after privacy amplification.")
        return

    with st.container(border=True):
        st.markdown(
            f'<p class="qs-card-title">Single-Use Message Encryption</p>'
            f'<p class="qs-card-sub">{len(r["key"]):,} key bits available ({len(r["key"])//8} bytes max)</p>',
            unsafe_allow_html=True,
        )
        m = st.text_input("Message", "Hello Bob")
        if st.button("Encrypt", type="primary", disabled=S.used) and m:
            try:
                data = m.encode("utf-8")
                ct = xor_otp(data, r["key"])
                S.msg = (ct.hex(), xor_otp(ct, r["key"]).decode("utf-8"))
                S.used = True
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

    if S.msg:
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown(
            f'<div class="qs-card">'
            f'<div class="qs-kpi-label">Ciphertext (Hex)</div>'
            f'<div class="qs-mono-box" style="margin:6px 0 14px 0;">{S.msg[0]}</div>'
            f'<div class="qs-kpi-label">Decrypted Verification</div>'
            f'<div style="margin-top:6px;">{_status_pill("MATCH: " + S.msg[1])}</div>'
            f'<p class="qs-card-sub" style="margin-top:12px;">Key consumed — click <b>Run BB84</b> in the sidebar with a new seed for another message.</p>'
            f'</div>',
            unsafe_allow_html=True,
        )


# --- Page 5: Results ---
def results() -> None:
    st.markdown(
        '<h1 class="qs-page-title">Experimental Results</h1>'
        '<p class="qs-page-sub">Multi-trial sweep across 5 channel scenarios and qubit counts (32 to 1,024).</p>',
        unsafe_allow_html=True,
    )
    if st.button("Run 250 Trials", type="primary"):
        with st.spinner("Running 250 Qiskit Aer trials..."):
            S.df = sweep()

    if "df" in S:
        df = S.df
        m = df.groupby(["scenario", "qubits"], as_index=False)["qber"].mean()
        palette = [SECURE, WARNING, ABORT, PRIMARY, "#5E6B78"]
        with st.container(border=True):
            st.markdown('<p class="qs-card-title">Mean QBER (%) vs. Transmitted Qubits</p>', unsafe_allow_html=True)
            fig = go.Figure()
            for idx, sc in enumerate(m["scenario"].unique()):
                sub = m[m["scenario"] == sc]
                fig.add_trace(
                    go.Scatter(
                        x=sub["qubits"], y=sub["qber"], mode="lines+markers",
                        name=sc, line=dict(color=palette[idx % len(palette)], width=2.2), marker=dict(size=6),
                    )
                )
            fig.add_hline(y=11.0, line_dash="dash", line_color=WARNING, line_width=1.2)
            fig.update_xaxes(title="Transmitted Qubits")
            fig.update_yaxes(title="Mean QBER (%)", ticksuffix="%")
            _style_fig(fig, height=320)
            show(fig)

        st.dataframe(df, width="stretch", hide_index=True)
        st.download_button("Download CSV", df.to_csv(index=False), "experiments.csv", "text/csv")
    else:
        st.info("Click **Run 250 Trials** to execute the full benchmark sweep and export CSV results.")


st.navigation(
    [
        st.Page(f, title=t, url_path=f.__name__)
        for f, t in [
            (dashboard, "Dashboard"),
            (simulator, "Alice & Bob"),
            (attack, "Eve & Noise"),
            (encrypt, "Encryption"),
            (results, "Results"),
        ]
    ]
).run()
