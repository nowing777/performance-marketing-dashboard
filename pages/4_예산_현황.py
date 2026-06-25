import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from theme import page_setup, bar_fig, line_fig, scatter_fig, pie_fig, PALETTE
from dashboard import load_data

page_setup("예산 현황", "💰")

df = load_data()
if df is None:
    st.error("데이터 없음"); st.stop()

st.markdown("## 예산 현황")

with st.sidebar:
    st.markdown("### 필터")
    d_min, d_max = df["날짜"].min().date(), df["날짜"].max().date()
    dr  = st.date_input("날짜 범위", [d_min, d_max], min_value=d_min, max_value=d_max)
    chs = st.multiselect("채널", df["채널"].unique().tolist(), default=df["채널"].unique().tolist())

s, e = dr[0], dr[-1]
fdf = df[(df["날짜"].dt.date >= s) & (df["날짜"].dt.date <= e) & (df["채널"].isin(chs))]
nan = float("nan")

# ── 채널별 소진 ──────────────────────────────────────────────
st.markdown("### 채널별 소진")

ch = fdf.groupby("채널").agg(
    비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
ch["ROAS"] = ch["매출"] / ch["비용"] * 100
ch["CPA"]  = ch["비용"] / ch["구매"].replace(0, nan)

total_cost = ch["비용"].sum()

# 채널 카드
cols = st.columns(len(ch))
for i, row in ch.iterrows():
    pct = row["비용"] / total_cost * 100 if total_cost else 0
    with cols[i]:
        st.markdown(f"""
        <div style="background:#FFF;border:1px solid #E5E5E2;border-radius:12px;padding:18px 20px">
            <div style="font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.08em;color:#6B6B6B;margin-bottom:8px">{row['채널']}</div>
            <div style="font-size:22px;font-weight:600;color:#111;font-family:'Geist Mono',monospace">₩{row['비용']/1_000_000:.2f}M</div>
            <div style="font-size:11px;color:#9CA3AF;margin-top:3px">전체의 {pct:.1f}%</div>
            <div style="margin-top:10px;height:4px;background:#F0F0EE;border-radius:2px;overflow:hidden">
                <div style="height:100%;width:{pct}%;background:#0066FF;border-radius:2px"></div>
            </div>
            <div style="margin-top:12px;padding-top:10px;border-top:1px solid #F0F0EE;display:flex;justify-content:space-between">
                <div style="font-size:11px;color:#9CA3AF">ROAS</div>
                <div style="font-size:12px;font-weight:500;color:#111;font-family:'Geist Mono',monospace">{row['ROAS']:.0f}%</div>
            </div>
            <div style="display:flex;justify-content:space-between;margin-top:4px">
                <div style="font-size:11px;color:#9CA3AF">CPA</div>
                <div style="font-size:12px;font-weight:500;color:#111;font-family:'Geist Mono',monospace">₩{row['CPA']:,.0f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 일별 트렌드
days = (e - s).days
if days >= 1:
    st.markdown("### 일별 소진 추이")
    daily = fdf.groupby(["날짜","채널"])["비용"].sum().reset_index()
    st.plotly_chart(line_fig(daily, "날짜", "비용", color="채널", title="", height=300), use_container_width=True)
    st.markdown("<br>", unsafe_allow_html=True)

# ── 캠페인별 소진율 ──────────────────────────────────────────
st.markdown("### 캠페인별 목표 예산 대비 소진율")
st.caption("목표 예산 입력 후 Enter. 세션 내 유지됩니다.")

camp = fdf.groupby(["채널","캠페인"]).agg(비용=("비용","sum")).reset_index().sort_values(["채널","비용"], ascending=[True, False])

for _, row in camp.iterrows():
    c1, c2, c3 = st.columns([3, 1.5, 4])
    with c1:
        st.markdown(f"""
        <div style="padding:8px 0">
            <div style="font-size:13px;font-weight:500;color:#111">{row['캠페인']}</div>
            <div style="font-size:11px;color:#9CA3AF;margin-top:2px">{row['채널']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        budget = st.number_input(
            "목표", min_value=0, value=0, step=100_000,
            label_visibility="collapsed", key=f"b_{row['캠페인']}"
        )
    with c3:
        spent = row["비용"]
        if budget > 0:
            pct = min(spent / budget * 100, 100)
            if pct >= 90:
                bar_c, txt_c, label = "#EF4444", "#991B1B", f"  ⚠ {pct:.0f}%"
            elif pct >= 70:
                bar_c, txt_c, label = "#F59E0B", "#92400E", f"  {pct:.0f}%"
            else:
                bar_c, txt_c, label = "#0066FF", "#1D4ED8", f"  {pct:.0f}%"
            st.markdown(f"""
            <div style="padding:8px 0">
                <div style="font-size:11px;color:#9CA3AF;margin-bottom:5px">
                    ₩{spent:,.0f} / ₩{budget:,.0f}
                </div>
                <div style="height:6px;background:#F0F0EE;border-radius:3px;overflow:hidden">
                    <div style="height:100%;width:{pct}%;background:{bar_c};border-radius:3px;transition:width 0.3s"></div>
                </div>
                <div style="font-size:11px;font-weight:600;color:{txt_c};margin-top:4px">{label}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="padding:12px 0;font-size:12px;color:#9CA3AF">
                ₩{spent:,.0f} 소진 &nbsp;·&nbsp; 목표 예산 미입력
            </div>
            """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── 효율 산포도 ──────────────────────────────────────────────
st.markdown("### CPA vs ROAS 효율 비교")
camp2 = fdf.groupby(["채널","캠페인","캠페인목적"]).agg(
    비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum")
).reset_index()
camp2["ROAS"] = camp2["매출"] / camp2["비용"] * 100
camp2["CPA"]  = camp2["비용"] / camp2["구매"].replace(0, nan)

st.plotly_chart(
    scatter_fig(camp2, x="CPA", y="ROAS", size="비용", color="채널",
                hover_data=["캠페인","캠페인목적"], title="CPA vs ROAS  (버블 크기 = 비용)", height=400),
    use_container_width=True
)
