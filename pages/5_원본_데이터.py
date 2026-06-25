import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from theme import page_setup
from dashboard import load_data

page_setup("원본 데이터", "📁")

df = load_data()
if df is None:
    st.error("데이터 없음"); st.stop()

st.markdown("## 원본 데이터")

with st.sidebar:
    st.markdown("### 필터")
    d_min, d_max = df["날짜"].min().date(), df["날짜"].max().date()
    dr  = st.date_input("날짜 범위", [d_min, d_max], min_value=d_min, max_value=d_max)
    chs = st.multiselect("채널", df["채널"].unique().tolist(), default=df["채널"].unique().tolist())

s, e = dr[0], dr[-1]
fdf = df[(df["날짜"].dt.date >= s) & (df["날짜"].dt.date <= e) & (df["채널"].isin(chs))]

# 컬럼 선택
all_cols = fdf.columns.tolist()
priority = ["날짜","채널","캠페인","캠페인목적","그룹","소재","소재유형","노출","클릭","비용","구매_af","구매매출_af","ROAS","CPA","CTR"]
default_cols = [c for c in priority if c in all_cols]
selected_cols = st.multiselect("표시할 컬럼", all_cols, default=default_cols)

st.caption(f"{len(fdf):,}행 · {s} – {e} · 채널 {', '.join(chs)}")
st.markdown("<br>", unsafe_allow_html=True)

if selected_cols:
    fmt_map = {
        "비용":"₩{:,.0f}","구매매출_af":"₩{:,.0f}","구매매출_ch":"₩{:,.0f}",
        "ROAS":"{:.1f}%","CTR":"{:.2f}%","CVR_가입":"{:.2f}%","CVR_구매":"{:.2f}%",
        "CPA":"₩{:,.0f}","CPM":"₩{:,.0f}","CPC":"₩{:,.0f}",
    }
    active_fmt = {k: v for k, v in fmt_map.items() if k in selected_cols}
    st.dataframe(
        fdf[selected_cols].style.format(active_fmt),
        use_container_width=True, hide_index=True
    )

st.markdown("<br>", unsafe_allow_html=True)
csv = fdf[selected_cols].to_csv(index=False).encode("utf-8-sig") if selected_cols else b""
st.download_button(
    "CSV 다운로드",
    csv,
    f"merged_{s}_{e}.csv",
    "text/csv",
    disabled=not selected_cols
)
