import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from theme import page_setup, bar_fig, PALETTE
from dashboard import load_data

page_setup("소재 AB 분석", "🎨")

df = load_data()
if df is None:
    st.error("데이터 없음"); st.stop()

st.markdown("## 소재 AB 분석")

with st.sidebar:
    st.markdown("### 필터")
    d_min, d_max = df["날짜"].min().date(), df["날짜"].max().date()
    dr  = st.date_input("날짜 범위", [d_min, d_max], min_value=d_min, max_value=d_max)
    chs = st.multiselect("채널", df["채널"].unique().tolist(), default=df["채널"].unique().tolist())

s, e = dr[0], dr[-1]
fdf = df[(df["날짜"].dt.date >= s) & (df["날짜"].dt.date <= e) & (df["채널"].isin(chs))].copy()
nan = float("nan")

# ── 포맷별 ───────────────────────────────────────────────────
st.markdown("### 포맷별 성과")

fmt = fdf.groupby("소재유형").agg(
    비용=("비용","sum"), 노출=("노출","sum"), 클릭=("클릭","sum"),
    구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
fmt["ROAS"] = fmt["매출"] / fmt["비용"] * 100
fmt["CTR"]  = fmt["클릭"] / fmt["노출"] * 100
fmt["CVR"]  = fmt["구매"] / fmt["클릭"] * 100
fmt["CPA"]  = fmt["비용"] / fmt["구매"].replace(0, nan)

c1, c2, c3 = st.columns(3)
with c1:
    st.plotly_chart(bar_fig(fmt.sort_values("ROAS",ascending=False), "소재유형","ROAS", title="포맷별 ROAS (%)"), use_container_width=True)
with c2:
    st.plotly_chart(bar_fig(fmt.sort_values("CTR",ascending=False),  "소재유형","CTR",  title="포맷별 CTR (%)"),  use_container_width=True)
with c3:
    st.plotly_chart(bar_fig(fmt.sort_values("CVR",ascending=False),  "소재유형","CVR",  title="포맷별 CVR (%)"),  use_container_width=True)

st.dataframe(
    fmt[["소재유형","비용","노출","클릭","구매","매출","ROAS","CTR","CVR","CPA"]]
    .sort_values("ROAS", ascending=False)
    .style.format({"비용":"₩{:,.0f}","매출":"₩{:,.0f}","ROAS":"{:.1f}%","CTR":"{:.2f}%","CVR":"{:.2f}%","CPA":"₩{:,.0f}"}),
    use_container_width=True, hide_index=True
)

st.markdown("<br>", unsafe_allow_html=True)

# ── AB 비교 ──────────────────────────────────────────────────
st.markdown("### AB 소재 비교")

ab_raw = fdf[fdf["AB"].notna()].groupby(["AB그룹키","AB","소재유형","채널"]).agg(
    비용=("비용","sum"), 클릭=("클릭","sum"), 노출=("노출","sum"),
    구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
ab_raw["ROAS"] = ab_raw["매출"] / ab_raw["비용"] * 100
ab_raw["CTR"]  = ab_raw["클릭"] / ab_raw["노출"] * 100
ab_raw["CVR"]  = ab_raw["구매"] / ab_raw["클릭"] * 100
ab_raw["CPA"]  = ab_raw["비용"] / ab_raw["구매"].replace(0, nan)

groups = sorted(ab_raw["AB그룹키"].unique())

if not groups:
    st.info("AB 소재 페어가 없습니다.")
else:
    sel = st.selectbox("AB 그룹 선택", groups)
    pair = ab_raw[ab_raw["AB그룹키"] == sel].sort_values("AB")
    best_roas = pair["ROAS"].max()

    cols = st.columns(len(pair))
    for i, (_, row) in enumerate(pair.iterrows()):
        is_best = row["ROAS"] == best_roas and len(pair) > 1
        border_color = "#0066FF" if is_best else "#E5E5E2"
        badge = '<span style="background:#EFF6FF;color:#1D4ED8;font-size:10px;font-weight:600;padding:2px 8px;border-radius:20px;margin-left:6px">우세</span>' if is_best else ""
        with cols[i]:
            st.markdown(f"""
            <div style="background:#FFF;border:1.5px solid {border_color};border-radius:12px;padding:18px 20px">
                <div style="font-size:12px;font-weight:600;color:#6B6B6B;margin-bottom:12px">
                    소재 {row['AB']} · {row['소재유형']} · {row['채널']}{badge}
                </div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
                    <div>
                        <div style="font-size:10px;color:#9CA3AF;margin-bottom:2px">ROAS</div>
                        <div style="font-size:20px;font-weight:600;color:#111;font-family:'Geist Mono',monospace">{row['ROAS']:.0f}%</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#9CA3AF;margin-bottom:2px">CPA</div>
                        <div style="font-size:20px;font-weight:600;color:#111;font-family:'Geist Mono',monospace">₩{row['CPA']:,.0f}</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#9CA3AF;margin-bottom:2px">CTR</div>
                        <div style="font-size:16px;font-weight:500;color:#374151;font-family:'Geist Mono',monospace">{row['CTR']:.2f}%</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#9CA3AF;margin-bottom:2px">CVR</div>
                        <div style="font-size:16px;font-weight:500;color:#374151;font-family:'Geist Mono',monospace">{row['CVR']:.2f}%</div>
                    </div>
                </div>
                <div style="margin-top:12px;padding-top:10px;border-top:1px solid #F0F0EE;font-size:11px;color:#9CA3AF">
                    구매 {row['구매']:.0f}건 &nbsp;·&nbsp; 비용 ₩{row['비용']:,.0f}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(
        pair[["AB","소재유형","채널","비용","구매","매출","ROAS","CTR","CVR","CPA"]]
        .style.format({"비용":"₩{:,.0f}","매출":"₩{:,.0f}","ROAS":"{:.1f}%","CTR":"{:.2f}%","CVR":"{:.2f}%","CPA":"₩{:,.0f}"}),
        use_container_width=True, hide_index=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# ── ROAS Top 20 ──────────────────────────────────────────────
st.markdown("### ROAS Top 20 소재")

top = fdf.groupby(["소재","소재유형","채널"]).agg(
    비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
top["ROAS"] = top["매출"] / top["비용"] * 100
top["CPA"]  = top["비용"] / top["구매"].replace(0, nan)
top = top.sort_values("ROAS", ascending=True).tail(20)

st.plotly_chart(
    bar_fig(top, "ROAS", "소재", color="소재유형", title="", height=500, horizontal=True),
    use_container_width=True
)

st.dataframe(
    top.sort_values("ROAS", ascending=False)[["소재","소재유형","채널","비용","구매","매출","ROAS","CPA"]]
    .style.format({"비용":"₩{:,.0f}","매출":"₩{:,.0f}","ROAS":"{:.1f}%","CPA":"₩{:,.0f}"}),
    use_container_width=True, hide_index=True
)
