import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from theme import page_setup, bar_fig, PALETTE
from dashboard import load_data

page_setup("오늘의 요약", "🏠")

df = load_data()
if df is None:
    st.error("데이터 없음")
    st.stop()

st.markdown("## 오늘의 요약")

dates = sorted(df["날짜"].dt.date.unique(), reverse=True)
selected = st.selectbox("날짜 선택", dates, index=0, label_visibility="collapsed")

today = df[df["날짜"].dt.date == selected]
prev_dates = [d for d in dates if d < selected]
has_prev = len(prev_dates) > 0
yesterday = df[df["날짜"].dt.date == prev_dates[0]] if has_prev else None

def pct_delta(a, b):
    if b and b != 0:
        return f"{(a - b) / b * 100:+.1f}%"
    return None

nan = float("nan")
t_cost  = today["비용"].sum()
t_imp   = today["노출"].sum()
t_click = today["클릭"].sum()
t_buy   = today["구매_af"].sum()
t_rev   = today["구매매출_af"].sum()
t_roas  = t_rev / t_cost * 100 if t_cost else 0
t_cpa   = t_cost / t_buy if t_buy else 0

if has_prev:
    p_cost  = yesterday["비용"].sum()
    p_imp   = yesterday["노출"].sum()
    p_click = yesterday["클릭"].sum()
    p_buy   = yesterday["구매_af"].sum()
    p_rev   = yesterday["구매매출_af"].sum()
    p_roas  = p_rev / p_cost * 100 if p_cost else 0
    p_cpa   = p_cost / p_buy if p_buy else 0

# ── KPI ──────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("비용",  f"₩{t_cost/1_000_000:.2f}M",  pct_delta(t_cost,  p_cost)  if has_prev else None)
k2.metric("노출",  f"{t_imp/1000:.1f}K",          pct_delta(t_imp,   p_imp)   if has_prev else None)
k3.metric("클릭",  f"{t_click:,.0f}",             pct_delta(t_click, p_click) if has_prev else None)
k4.metric("구매",  f"{t_buy:,.0f}건",             pct_delta(t_buy,   p_buy)   if has_prev else None)
k5.metric("매출",  f"₩{t_rev/1_000_000:.2f}M",   pct_delta(t_rev,   p_rev)   if has_prev else None)
k6.metric("ROAS",  f"{t_roas:.0f}%",              f"{t_roas - p_roas:+.1f}%p" if has_prev else None)

st.markdown("<br>", unsafe_allow_html=True)

# ── 채널 요약 ────────────────────────────────────────────────
st.markdown("### 채널별 요약")
ch = today.groupby("채널").agg(
    비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum"), 클릭=("클릭","sum")
).reset_index()
ch["ROAS"] = ch["매출"] / ch["비용"] * 100
ch["CPA"]  = ch["비용"] / ch["구매"].replace(0, nan)
ch["CTR"]  = ch["클릭"] / today["노출"].sum() * 100

cols = st.columns(len(ch))
for i, row in ch.iterrows():
    with cols[i]:
        st.markdown(f"""
        <div style="background:#FFFFFF;border:1px solid #E5E5E2;border-radius:12px;padding:18px 20px">
            <div style="font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.08em;color:#6B6B6B;margin-bottom:10px">{row['채널']}</div>
            <div style="font-size:24px;font-weight:600;color:#111;font-family:'Geist Mono',monospace">{row['ROAS']:.0f}%</div>
            <div style="font-size:11px;color:#9CA3AF;margin-top:4px">ROAS</div>
            <div style="margin-top:14px;padding-top:12px;border-top:1px solid #F0F0EE;display:flex;gap:16px">
                <div>
                    <div style="font-size:10px;color:#9CA3AF">비용</div>
                    <div style="font-size:13px;font-weight:500;color:#111;font-family:'Geist Mono',monospace">₩{row['비용']/1_000_000:.2f}M</div>
                </div>
                <div>
                    <div style="font-size:10px;color:#9CA3AF">구매</div>
                    <div style="font-size:13px;font-weight:500;color:#111;font-family:'Geist Mono',monospace">{row['구매']:.0f}건</div>
                </div>
                <div>
                    <div style="font-size:10px;color:#9CA3AF">CPA</div>
                    <div style="font-size:13px;font-weight:500;color:#111;font-family:'Geist Mono',monospace">₩{row['CPA']:,.0f}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── 이상 감지 ────────────────────────────────────────────────
st.markdown("### 이상 감지")

if not has_prev:
    st.info("전일 데이터가 없어 이상 감지를 수행할 수 없습니다.")
else:
    def group_roas_cpa(frame):
        g = frame.groupby(["소재","채널"]).agg(
            비용=("비용","sum"), 구매=("구매_af","sum"), 매출=("구매매출_af","sum")
        ).reset_index()
        g["ROAS"] = g["매출"] / g["비용"] * 100
        g["CPA"]  = g["비용"] / g["구매"].replace(0, nan)
        return g

    tg = group_roas_cpa(today)
    pg = group_roas_cpa(yesterday)
    m  = tg.merge(pg, on=["소재","채널"], suffixes=("_오늘","_전일"))
    m["ROAS_변화"] = (m["ROAS_오늘"] - m["ROAS_전일"]) / m["ROAS_전일"].replace(0, nan) * 100
    m["CPA_변화"]  = (m["CPA_오늘"]  - m["CPA_전일"])  / m["CPA_전일"].replace(0, nan) * 100

    roas_drop = m[m["ROAS_변화"] <= -20].sort_values("ROAS_변화")
    cpa_spike = m[m["CPA_변화"]  >= 30].sort_values("CPA_변화", ascending=False)

    if roas_drop.empty and cpa_spike.empty:
        st.markdown("""
        <div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:10px;padding:14px 18px;font-size:13px;color:#166534;display:flex;align-items:center;gap:10px">
            <span style="font-size:16px">✓</span> 전일 대비 이상 소재 없음 — 모든 소재 정상 범위
        </div>
        """, unsafe_allow_html=True)
    else:
        if not roas_drop.empty:
            st.markdown(f"""
            <div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:10px;padding:12px 16px;font-size:12px;font-weight:600;color:#9A3412;margin-bottom:8px">
                ROAS 급락 {len(roas_drop)}건 &nbsp;·&nbsp; 전일 대비 -20% 이하
            </div>
            """, unsafe_allow_html=True)
            disp = roas_drop[["소재","채널","ROAS_전일","ROAS_오늘","ROAS_변화"]].copy()
            disp.columns = ["소재","채널","전일 ROAS(%)","오늘 ROAS(%)","변화율(%)"]
            st.dataframe(disp.round(1), use_container_width=True, hide_index=True)

        if not cpa_spike.empty:
            st.markdown(f"""
            <div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:10px;padding:12px 16px;font-size:12px;font-weight:600;color:#991B1B;margin-bottom:8px">
                CPA 급등 {len(cpa_spike)}건 &nbsp;·&nbsp; 전일 대비 +30% 이상
            </div>
            """, unsafe_allow_html=True)
            disp = cpa_spike[["소재","채널","CPA_전일","CPA_오늘","CPA_변화"]].copy()
            disp.columns = ["소재","채널","전일 CPA(₩)","오늘 CPA(₩)","변화율(%)"]
            st.dataframe(disp.round(1), use_container_width=True, hide_index=True)
