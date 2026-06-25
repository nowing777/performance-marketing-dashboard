import streamlit as st
import pandas as pd
from pathlib import Path
import glob
import sys

sys.path.insert(0, str(Path(__file__).parent))
from theme import page_setup, CSS

page_setup("퍼마 대시보드", "📊")

DATA_DIR = Path(__file__).parent

@st.cache_data
def load_data():
    af_files = sorted(glob.glob(str(DATA_DIR / "data/appsflyer/*.csv")))
    ch_files = sorted(glob.glob(str(DATA_DIR / "data/channel/*.csv")))
    if not af_files or not ch_files:
        return None

    af = pd.concat([pd.read_csv(f) for f in af_files], ignore_index=True)
    ch = pd.concat([pd.read_csv(f) for f in ch_files], ignore_index=True)

    af.rename(columns={"일": "날짜"}, inplace=True)
    ch.rename(columns={"일": "날짜"}, inplace=True)
    af["날짜"] = pd.to_datetime(af["날짜"])
    ch["날짜"] = pd.to_datetime(ch["날짜"])

    df = ch.merge(
        af[["날짜", "캠페인", "그룹", "소재", "회원가입", "구매", "구매매출"]],
        on=["날짜", "캠페인", "그룹", "소재"],
        suffixes=("_ch", "_af"),
        how="left",
    )

    nan = float("nan")
    df["CTR"]     = df["클릭"] / df["노출"].replace(0, nan) * 100
    df["CVR_가입"] = df["회원가입_af"] / df["클릭"].replace(0, nan) * 100
    df["CVR_구매"] = df["구매_af"] / df["클릭"].replace(0, nan) * 100
    df["CPA"]     = df["비용"] / df["구매_af"].replace(0, nan)
    df["ROAS"]    = df["구매매출_af"] / df["비용"].replace(0, nan) * 100
    df["CPM"]     = df["비용"] / df["노출"].replace(0, nan) * 1000
    df["CPC"]     = df["비용"] / df["클릭"].replace(0, nan)
    df["소재유형"] = df["소재"].str.split("_").str[0]

    def parse_ab(name):
        for p in name.split("_"):
            if p in ("A", "B", "C"):
                return p
        return None

    def parse_ab_group(name):
        parts = [p for p in name.split("_") if p not in ("A","B","C") and not p.startswith("v")]
        return "_".join(parts)

    df["AB"]      = df["소재"].apply(parse_ab)
    df["AB그룹키"] = df["소재"].apply(parse_ab_group)
    return df


df = load_data()

# ── 홈 ──────────────────────────────────────────────────────
st.markdown("## 퍼포먼스 마케팅 대시보드")

if df is None:
    st.error("데이터가 없습니다. `data/channel/` 및 `data/appsflyer/` 폴더에 CSV를 추가해주세요.")
    st.stop()

date_min = df["날짜"].min().date()
date_max = df["날짜"].max().date()

st.caption(f"데이터 기간  {date_min} – {date_max}  ·  {df['채널'].nunique()}개 채널  ·  {len(df):,}행")

st.markdown("<br>", unsafe_allow_html=True)

# 전체 요약 KPI
total = df
t_cost = total["비용"].sum()
t_buy  = total["구매_af"].sum()
t_rev  = total["구매매출_af"].sum()
t_roas = t_rev / t_cost * 100 if t_cost else 0
t_cpa  = t_cost / t_buy if t_buy else 0
t_ctr  = total["클릭"].sum() / total["노출"].sum() * 100 if total["노출"].sum() else 0

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("총 비용",   f"₩{t_cost/1_000_000:.1f}M")
k2.metric("총 노출",   f"{total['노출'].sum()/1_000:.0f}K")
k3.metric("총 클릭",   f"{total['클릭'].sum():,.0f}")
k4.metric("총 구매",   f"{t_buy:,.0f}건")
k5.metric("총 매출",   f"₩{t_rev/1_000_000:.1f}M")
k6.metric("전체 ROAS", f"{t_roas:.0f}%")

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style="background:#FFFFFF;border:1px solid #E5E5E2;border-radius:12px;padding:20px 24px;font-size:13px;color:#6B6B6B;line-height:2">
왼쪽 사이드바에서 페이지를 선택하세요.<br>
<span style="color:#111;font-weight:500">오늘의 요약</span> — 전날 성과 및 이상 감지 &nbsp;|&nbsp;
<span style="color:#111;font-weight:500">채널·캠페인</span> — 채널별 효율 비교 &nbsp;|&nbsp;
<span style="color:#111;font-weight:500">소재 AB</span> — AB 테스트 결과 &nbsp;|&nbsp;
<span style="color:#111;font-weight:500">예산 현황</span> — 소진율 추적
</div>
""", unsafe_allow_html=True)
