import plotly.graph_objects as go
import plotly.express as px

# ── 색상 시스템 ───────────────────────────────────────────────
C_BG        = "#F5F5F3"
C_SURFACE   = "#FFFFFF"
C_BORDER    = "#E5E5E2"
C_TEXT      = "#111111"
C_MUTED     = "#6B6B6B"
C_ACCENT    = "#0066FF"

PALETTE = ["#0066FF", "#00B386", "#FF6340", "#F5A623", "#8B5CF6", "#EC4899"]

# ── Plotly 기본 레이아웃 ──────────────────────────────────────
def chart_layout(title="", height=320):
    return dict(
        title=dict(text=title, font=dict(size=13, color=C_MUTED, family="system-ui"), x=0, xanchor="left"),
        height=height,
        margin=dict(t=36, b=20, l=0, r=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="system-ui, -apple-system, sans-serif", color=C_MUTED, size=12),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(size=11, color=C_MUTED),
            orientation="h",
            yanchor="bottom", y=1.02, xanchor="left", x=0,
        ),
        xaxis=dict(
            showgrid=False, zeroline=False,
            tickfont=dict(size=11, color=C_MUTED),
            linecolor=C_BORDER, linewidth=1,
        ),
        yaxis=dict(
            showgrid=True, gridcolor=C_BORDER, gridwidth=1,
            zeroline=False, tickfont=dict(size=11, color=C_MUTED),
            linecolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=C_TEXT, font=dict(color="#FFFFFF", size=12),
            bordercolor=C_TEXT,
        ),
        colorway=PALETTE,
    )

def bar_fig(df, x, y, color=None, title="", height=320, text=True, horizontal=False):
    kwargs = dict(
        data_frame=df,
        x=x if not horizontal else y,
        y=y if not horizontal else x,
        color=color,
        color_discrete_sequence=PALETTE,
        orientation="h" if horizontal else "v",
    )
    if text:
        kwargs["text_auto"] = ".2s" if not horizontal else ".1f"
    fig = px.bar(**kwargs)
    fig.update_traces(
        marker_line_width=0,
        textposition="outside" if not horizontal else "outside",
        textfont=dict(size=11, color=C_MUTED),
        cliponaxis=False,
    )
    fig.update_layout(**chart_layout(title, height))
    return fig

def line_fig(df, x, y, color=None, title="", height=320):
    fig = px.line(df, x=x, y=y, color=color, markers=True,
                  color_discrete_sequence=PALETTE)
    fig.update_traces(line_width=2, marker_size=5)
    fig.update_layout(**chart_layout(title, height))
    return fig

def scatter_fig(df, x, y, size=None, color=None, hover_data=None, title="", height=380):
    fig = px.scatter(df, x=x, y=y, size=size, color=color,
                     hover_data=hover_data,
                     color_discrete_sequence=PALETTE)
    fig.update_traces(marker=dict(line=dict(width=0), opacity=0.85))
    fig.update_layout(**chart_layout(title, height))
    return fig

def pie_fig(df, names, values, title="", height=300):
    fig = px.pie(df, names=names, values=values,
                 color_discrete_sequence=PALETTE, hole=0.55)
    fig.update_traces(
        textinfo="percent",
        textfont=dict(size=12),
        marker=dict(line=dict(color=C_SURFACE, width=2)),
    )
    fig.update_layout(**chart_layout(title, height))
    return fig

# ── 공통 CSS ─────────────────────────────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Geist', system-ui, -apple-system, sans-serif !important;
}

/* 배경 */
.stApp { background: #F5F5F3; }

/* 사이드바 */
[data-testid="stSidebar"] {
    background: #111111 !important;
    border-right: none !important;
}
[data-testid="stSidebar"] * { color: #E5E5E5 !important; }
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #6B6B6B !important;
    font-size: 10px !important;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 4px !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] > div,
[data-testid="stSidebar"] [data-testid="stDateInput"] > div { background: #222 !important; border-color: #333 !important; }

/* 메트릭 카드 */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5E5E2;
    border-radius: 12px;
    padding: 18px 20px !important;
}
[data-testid="stMetricLabel"] { font-size: 11px !important; font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; color: #6B6B6B !important; }
[data-testid="stMetricValue"] { font-size: 22px !important; font-weight: 600 !important; color: #111111 !important; font-family: 'Geist Mono', monospace !important; }
[data-testid="stMetricDelta"] { font-size: 11px !important; }
[data-testid="stMetricDeltaIcon-Up"] { color: #00B386 !important; }
[data-testid="stMetricDeltaIcon-Down"] { color: #FF6340 !important; }

/* 탭 */
[data-testid="stTabs"] [role="tablist"] {
    background: #FFFFFF;
    border: 1px solid #E5E5E2;
    border-radius: 10px;
    padding: 4px;
    gap: 2px;
}
[data-testid="stTabs"] [role="tab"] {
    border-radius: 8px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #6B6B6B !important;
    border: none !important;
    padding: 6px 16px !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: #111111 !important;
    color: #FFFFFF !important;
}

/* 데이터프레임 */
[data-testid="stDataFrame"] { border: 1px solid #E5E5E2 !important; border-radius: 12px !important; overflow: hidden; }
[data-testid="stDataFrame"] th { background: #F5F5F3 !important; font-size: 11px !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: 0.06em; color: #6B6B6B !important; }
[data-testid="stDataFrame"] td { font-size: 13px !important; font-family: 'Geist Mono', monospace !important; }

/* 헤더 스타일 */
h1 { font-size: 26px !important; font-weight: 600 !important; color: #111111 !important; letter-spacing: -0.5px; margin-bottom: 4px !important; }
h2 { font-size: 16px !important; font-weight: 600 !important; color: #111111 !important; margin-top: 2rem !important; }
h3 { font-size: 13px !important; font-weight: 500 !important; color: #6B6B6B !important; }

/* divider */
hr { border: none; border-top: 1px solid #E5E5E2 !important; margin: 1.5rem 0 !important; }

/* 셀렉트박스, 인풋 */
[data-testid="stSelectbox"] > div, [data-testid="stNumberInput"] > div { border-radius: 8px !important; }

/* info/success/error 박스 */
[data-testid="stInfo"], [data-testid="stSuccess"], [data-testid="stError"], [data-testid="stWarning"] {
    border-radius: 10px !important;
    border-width: 1px !important;
    font-size: 13px !important;
}

/* 버튼 */
[data-testid="stDownloadButton"] button, [data-testid="stButton"] button {
    background: #111111 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 8px 18px !important;
}

/* 상단 여백 제거 */
.block-container { padding-top: 2rem !important; padding-bottom: 2rem !important; }

/* caption */
[data-testid="stCaptionContainer"] { font-size: 12px !important; color: #9CA3AF !important; }

/* 숨기기 */
#MainMenu, footer, [data-testid="stToolbar"] { display: none !important; }
</style>
"""

def page_setup(title: str, icon: str = "📊"):
    import streamlit as st
    st.set_page_config(page_title=title, layout="wide", page_icon=icon)
    st.markdown(CSS, unsafe_allow_html=True)
