import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from theme import page_setup, bar_fig, scatter_fig, PALETTE
from dashboard import load_data

page_setup("채널·캠페인 성과", "📊")

df = load_data()
if df is None:
    st.error("데이터 없음"); st.stop()

st.markdown("## 채널·캠페인 성과")

with st.sidebar:
    st.markdown("### 필터")
    d_min, d_max = df["날짜"].min().date(), df["날짜"].max().date()
    dr = st.date_input("날짜 범위", [d_min, d_max], min_value=d_min, max_value=d_max)
    chs = st.multiselect("채널", df["채널"].unique().tolist(), default=df["채널"].unique().tolist())

s, e = dr[0], dr[-1]
fdf = df[(df["날짜"].dt.date >= s) & (df["날짜"].dt.date <= e) & (df["채널"].isin(chs))]

nan = float("nan")

# ── 채널별 ──────────────────────────────────────────────────
st.markdown("### 채널별")

ch = fdf.groupby("채널").agg(
    노출=("노출","sum"), 클릭=("클릭","sum"), 비용=("비용","sum"),
    구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
ch["ROAS"] = ch["매출"] / ch["비용"] * 100
ch["CPA"]  = ch["비용"] / ch["구매"].replace(0, nan)
ch["CTR"]  = ch["클릭"] / ch["노출"] * 100

c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(bar_fig(ch, "채널", "비용", title="채널별 비용 (₩)"), use_container_width=True)
with c2:
    st.plotly_chart(bar_fig(ch, "채널", "ROAS", title="채널별 ROAS (%)"), use_container_width=True)

c3, c4 = st.columns(2)
with c3:
    st.plotly_chart(bar_fig(ch, "채널", "CPA", title="채널별 CPA (₩)"), use_container_width=True)
with c4:
    st.plotly_chart(bar_fig(ch, "채널", "구매", title="채널별 구매 수"), use_container_width=True)

st.dataframe(
    ch[["채널","비용","노출","클릭","구매","매출","ROAS","CPA","CTR"]]
    .sort_values("ROAS", ascending=False)
    .style.format({"비용":"₩{:,.0f}","매출":"₩{:,.0f}","ROAS":"{:.1f}%","CPA":"₩{:,.0f}","CTR":"{:.2f}%"}),
    use_container_width=True, hide_index=True
)

st.markdown("<br>", unsafe_allow_html=True)

# ── 퍼널 ────────────────────────────────────────────────────
FUNNEL_MAP = {
    "플러스가입":"상단","신규유저":"상단","룩얼라이크":"상단",
    "첫구매":"중단","리타겟팅":"중단","브랜드KW":"중단","일반KW":"중단",
    "재구매":"하단",
}
fdf = fdf.copy()
fdf["퍼널"] = fdf["캠페인목적"].map(FUNNEL_MAP).fillna("기타")

st.markdown("### 퍼널 단계별")
funnel = fdf.groupby("퍼널").agg(
    비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
funnel["ROAS"] = funnel["매출"] / funnel["비용"] * 100
funnel["CPA"]  = funnel["비용"] / funnel["구매"].replace(0, nan)
order = {"상단":0,"중단":1,"하단":2,"기타":3}
funnel["_ord"] = funnel["퍼널"].map(order)
funnel = funnel.sort_values("_ord").drop(columns="_ord")

f1, f2 = st.columns(2)
with f1:
    st.plotly_chart(bar_fig(funnel, "퍼널", "ROAS", title="퍼널별 ROAS (%)"), use_container_width=True)
with f2:
    st.plotly_chart(bar_fig(funnel, "퍼널", "CPA",  title="퍼널별 CPA (₩)"),  use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── 캠페인별 ────────────────────────────────────────────────
st.markdown("### 캠페인별")
camp = fdf.groupby(["채널","캠페인","캠페인목적","퍼널"]).agg(
    비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
camp["ROAS"] = camp["매출"] / camp["비용"] * 100
camp["CPA"]  = camp["비용"] / camp["구매"].replace(0, nan)

c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        scatter_fig(camp, x="비용", y="ROAS", size="구매", color="채널",
                    hover_data=["캠페인","캠페인목적","CPA"],
                    title="비용 vs ROAS  (버블 크기 = 구매 수)", height=380),
        use_container_width=True
    )
with c2:
    top_camp = camp.sort_values("ROAS", ascending=True).tail(12)
    st.plotly_chart(
        bar_fig(top_camp, "ROAS", "캠페인", color="채널",
                title="캠페인별 ROAS 순위", height=380, horizontal=True),
        use_container_width=True
    )

st.dataframe(
    camp[["채널","캠페인","캠페인목적","퍼널","비용","구매","매출","ROAS","CPA"]]
    .sort_values("ROAS", ascending=False)
    .style.format({"비용":"₩{:,.0f}","매출":"₩{:,.0f}","ROAS":"{:.1f}%","CPA":"₩{:,.0f}"}),
    use_container_width=True, hide_index=True
)
