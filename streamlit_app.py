from __future__ import annotations

import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
import streamlit as st

# =============================================================================
# 1. APP CONFIG & HIGH-CONTRAST DARK + SIGNATURE ORANGE / BLUE THEME
# =============================================================================
st.set_page_config(
    page_title="NSE Market Pulse • Quant & Shock Suite (2019–2025)",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

BG_CANVAS = "#0B1120"
BG_SIDEBAR = "#111827"
BG_CARD = "#1E293B"
BG_PLOT = "#0F172A"
BORDER_SLATE = "#334155"
INK_PRIMARY = "#F8FAFC"
INK_SECONDARY = "#CBD5E1"

# Signature Palette: Blue = Outperformer / Resilient / Gain | Orange = Laggard / Fragile / Drawdown
BLUE_BRIGHT = "#38BDF8"
BLUE_MID = "#2563EB"
ORANGE_BRIGHT = "#FB923C"
ORANGE_DEEP = "#EA580C"

ORANGE_BLUE_DIVERGING = [
    [0.00, ORANGE_DEEP],
    [0.25, ORANGE_BRIGHT],
    [0.50, "#334155"],
    [0.75, BLUE_BRIGHT],
    [1.00, BLUE_MID],
]

PLAYBOOK_COLORS = {
    "Favor / Shock-Resilient Candidate": BLUE_BRIGHT,
    "Liquid Core / Watch": BLUE_MID,
    "Selective / Neutral": ORANGE_BRIGHT,
    "Avoid / High Fragility Risk": ORANGE_DEEP,
}

SHOCK_META = {
    "covid": {
        "key": "covid",
        "title": "COVID-19 Pandemic (2020)",
        "short": "COVID-19 (2020)",
        "window": "Mar–Jun 2020",
        "summary": "Pandemic lockdowns, foreign equity outflows, and tourism/banking pressure.",
        "co_tokens": ["covid20", "covid_2020", "covid19", "covid_19", "covid"],
        "sec_tokens": ["covid20", "covid_2020", "covid19", "covid_19", "covid"],
    },
    "elec": {
        "key": "elec",
        "title": "2022 General Election",
        "short": "2022 Election",
        "window": "Jul–Sep 2022",
        "summary": "Election cycle uncertainty, post-poll transition, and cautious institutional positioning.",
        "co_tokens": ["elec22", "elec_2022", "election22", "election_2022", "elec"],
        "sec_tokens": ["elec22", "elec_2022", "election22", "election_2022", "elec"],
    },
    "macro": {
        "key": "macro",
        "title": "2023 Macro Tightening",
        "short": "2023 Macro",
        "window": "Full Year 2023",
        "summary": "KES currency pressure, interest rate tightening, and broad equity valuation compression.",
        "co_tokens": ["macro23", "macro_2023", "macro"],
        "sec_tokens": ["macro23", "macro_2023", "macro"],
    },
    "genz": {
        "key": "genz",
        "title": "2024 Gen Z Protests",
        "short": "2024 Gen Z",
        "window": "Jun–Jul 2024",
        "summary": "Finance Bill protests, fiscal policy shifts, and short-term risk repricing.",
        "co_tokens": ["genz24", "genz_2024", "gen_z24", "gen_z", "genz"],
        "sec_tokens": ["genz24", "genz_2024", "gen_z24", "gen_z", "genz"],
    },
}

NON_NUMERIC_FIELDS = {
    "Name",
    "Ticker",
    "Stock",
    "Company",
    "Instrument",
    "Sector",
    "Playbook_Bucket",
    "Alpha_Status",
    "Date",
    "Month_Start",
    "Month",
    "Year",
}


def apply_theme_styles() -> None:
    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: {BG_CANVAS};
                color: {INK_PRIMARY};
            }}
            .block-container {{
                padding-top: 1.25rem;
                padding-bottom: 2.5rem;
            }}
            [data-testid="stSidebar"] {{
                background-color: {BG_SIDEBAR};
                border-right: 1px solid {BORDER_SLATE};
            }}
            [data-testid="stSidebar"] * {{
                color: {INK_PRIMARY};
            }}
            /* Style multiselect tags in Signature Blue instead of default red */
            [data-testid="stSidebar"] span[data-baseweb="tag"] {{
                background-color: {BLUE_MID} !important;
                color: {INK_PRIMARY} !important;
                border: 1px solid {BLUE_BRIGHT} !important;
            }}
            [data-testid="stMetric"] {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER_SLATE};
                border-top: 4px solid {BLUE_BRIGHT};
                border-radius: 10px;
                padding: 12px 14px;
            }}
            [data-testid="stMetricLabel"] > div {{
                color: {INK_SECONDARY} !important;
                font-size: 0.76rem !important;
                font-weight: 600 !important;
            }}
            [data-testid="stMetricValue"] > div {{
                color: {INK_PRIMARY} !important;
                font-size: 1.18rem !important;
                font-weight: 700 !important;
            }}
            .step-banner {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER_SLATE};
                border-left: 4px solid {BLUE_BRIGHT};
                border-radius: 8px;
                padding: 11px 15px;
                margin-bottom: 12px;
                color: {INK_SECONDARY};
                font-size: 0.9rem;
            }}
            .regime-box-blue {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER_SLATE};
                border-top: 3px solid {BLUE_BRIGHT};
                border-radius: 8px;
                padding: 12px 14px;
                height: 100%;
            }}
            .regime-box-orange {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER_SLATE};
                border-top: 3px solid {ORANGE_BRIGHT};
                border-radius: 8px;
                padding: 12px 14px;
                height: 100%;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# =============================================================================
# 2. DATA LOADING, CLEANING & FLEXIBLE COLUMN MATCHING
# =============================================================================
def _clean_csv(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [str(c).strip().replace(" ", "_").replace("-", "_") for c in out.columns]
    for col in out.columns:
        if col not in NON_NUMERIC_FIELDS and out[col].dtype == "object":
            non_null = out[col].dropna().astype(str)
            if non_null.empty:
                continue
            cleaned = (
                out[col]
                .astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("%", "", regex=False)
                .str.replace("KES", "", regex=False)
                .str.strip()
            )
            numeric = pd.to_numeric(cleaned, errors="coerce")
            if numeric.notna().sum() >= max(1, int(0.35 * len(non_null))):
                out[col] = numeric
    return out


@st.cache_data(show_spinner="Loading NSE datasets...")
def load_nse_views(data_dir: str = "data") -> dict[str, pd.DataFrame]:
    view_map = {
        "nasi": "vw_stock_vs_nasi_benchmark.csv",
        "shock": "vw_sector_shock_scorecard.csv",
        "monthly": "vw_monthly_sector_performance.csv",
        "watchlist": "vw_2027_investment_watchlist.csv",
    }
    loaded: dict[str, pd.DataFrame] = {}
    for key, fname in view_map.items():
        path = os.path.join(data_dir, fname)
        loaded[key] = _clean_csv(pd.read_csv(path)) if os.path.exists(path) else pd.DataFrame()
    return loaded


def find_company_col(df: pd.DataFrame) -> str | None:
    for col in ["Name", "Ticker", "Stock", "Company", "Instrument"]:
        if col in df.columns:
            return col
    return None


def find_date_col(df: pd.DataFrame) -> str | None:
    for col in ["Date", "Month_Start", "Month", "Year"]:
        if col in df.columns:
            return col
    for col in df.columns:
        if "date" in col.lower() or "month" in col.lower():
            return col
    return None


def resolve_shock_col(df: pd.DataFrame, tokens: list[str]) -> str | None:
    if df.empty:
        return None
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    # Exact or prefix/token match on numeric columns first
    for tok in tokens:
        t_low = tok.lower()
        for col in num_cols:
            c_low = col.lower()
            if c_low == t_low or c_low.startswith(t_low + "_") or ("_" + t_low) in c_low or t_low in c_low:
                return col
    return None


def get_available_shocks(df_w: pd.DataFrame, df_s: pd.DataFrame) -> dict[str, dict]:
    found: dict[str, dict] = {}
    for skey, meta in SHOCK_META.items():
        co_col = resolve_shock_col(df_w, meta["co_tokens"])
        sec_col = resolve_shock_col(df_s, meta["sec_tokens"])
        if co_col or sec_col:
            found[skey] = {
                **meta,
                "co_col": co_col,
                "sec_col": sec_col,
            }
    return found


def fmt_metric(val: float, prefix: str = "", suffix: str = "", decimals: int = 2) -> str:
    if val is None or not np.isfinite(val):
        return "N/A"
    mag = abs(val)
    neg = "-" if val < 0 else ""
    if mag >= 1_000_000_000:
        return f"{neg}{prefix}{mag / 1_000_000_000:.{decimals}f}B{suffix}"
    if mag >= 1_000_000:
        return f"{neg}{prefix}{mag / 1_000_000:.{decimals}f}M{suffix}"
    if mag >= 10_000:
        return f"{neg}{prefix}{mag / 1_000:.{decimals}f}K{suffix}"
    if prefix == "+":
        return f"{val:+,.{decimals}f}{suffix}"
    return f"{prefix}{val:,.{decimals}f}{suffix}"


def style_chart(fig: go.Figure, title: str, height: int = 470) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=INK_PRIMARY), x=0.01),
        height=height,
        template="plotly_dark",
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_PLOT,
        margin=dict(l=24, r=24, t=58, b=40),
        hovermode="closest",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(11, 17, 32, 0.78)",
            font=dict(color=INK_PRIMARY),
        ),
        font=dict(family="sans-serif", size=12, color=INK_PRIMARY),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#243044", zeroline=True, zerolinecolor="#64748B", tickfont=dict(color=INK_SECONDARY))
    fig.update_yaxes(showgrid=True, gridcolor="#243044", zeroline=True, zerolinecolor="#64748B", tickfont=dict(color=INK_SECONDARY))
    return fig


def calc_stat(series: pd.Series, stat_name: str) -> float:
    s = pd.to_numeric(series, errors="coerce").dropna()
    if s.empty:
        return float("nan")
    if stat_name == "Mean":
        return float(s.mean())
    if stat_name == "Median":
        return float(s.median())
    if stat_name == "Sum":
        return float(s.sum())
    if stat_name == "Std Dev (Volatility)":
        return float(s.std())
    if stat_name == "Min":
        return float(s.min())
    if stat_name == "Max":
        return float(s.max())
    if stat_name == "Return / Volatility Ratio":
        sd = float(s.std())
        return float(s.mean() / sd) if sd and not np.isclose(sd, 0.0) else float("nan")
    return float(s.mean())


def setup_sidebar_and_state() -> dict:
    apply_theme_styles()
    raw = load_nse_views("data")

    sectors_set: set[str] = set()
    companies_set: set[str] = set()
    for df in raw.values():
        if not df.empty:
            if "Sector" in df.columns:
                sectors_set.update(df["Sector"].dropna().astype(str).unique())
            c_col = find_company_col(df)
            if c_col:
                companies_set.update(df[c_col].dropna().astype(str).unique())

    all_sectors = sorted(sectors_set)
    all_companies = sorted(companies_set)

    if "sb_sectors" not in st.session_state:
        st.session_state["sb_sectors"] = all_sectors
    if "sb_companies" not in st.session_state:
        st.session_state["sb_companies"] = all_companies

    with st.sidebar:
        st.markdown("## NSE Market Pulse")
        st.caption("2019–2025 Quant & Shock Suite")
        st.divider()

        s_btn1, s_btn2 = st.columns(2)
        if s_btn1.button("All Sectors", use_container_width=True, key="btn_all_sec"):
            st.session_state["sb_sectors"] = all_sectors
        if s_btn2.button("Clear Sectors", use_container_width=True, key="btn_clr_sec"):
            st.session_state["sb_sectors"] = []

        valid_sb_sectors = [s for s in st.session_state["sb_sectors"] if s in all_sectors]
        picked_sectors = st.multiselect(
            "Sectors",
            options=all_sectors,
            default=valid_sb_sectors,
            key="ms_sectors",
        )
        st.session_state["sb_sectors"] = picked_sectors
        active_sectors = picked_sectors if picked_sectors else all_sectors

        scoped_cos: set[str] = set()
        for df in raw.values():
            if not df.empty and "Sector" in df.columns:
                sub = df[df["Sector"].isin(active_sectors)]
                c_col = find_company_col(sub)
                if c_col:
                    scoped_cos.update(sub[c_col].dropna().astype(str).unique())
        company_pool = sorted(scoped_cos) if scoped_cos else all_companies

        c_btn1, c_btn2 = st.columns(2)
        if c_btn1.button("All Companies", use_container_width=True, key="btn_all_co"):
            st.session_state["sb_companies"] = company_pool
        if c_btn2.button("Top 10 Liquid", use_container_width=True, key="btn_top10_co"):
            w_df = raw.get("watchlist", pd.DataFrame())
            w_col = find_company_col(w_df)
            if not w_df.empty and w_col and "Avg_Daily_Turnover_KES" in w_df.columns:
                top_liq = w_df[w_df[w_col].isin(company_pool)].sort_values("Avg_Daily_Turnover_KES", ascending=False)[w_col].head(10).tolist()
                st.session_state["sb_companies"] = top_liq if top_liq else company_pool[:10]
            else:
                st.session_state["sb_companies"] = company_pool[:10]

        valid_sb_cos = [c for c in st.session_state["sb_companies"] if c in all_companies]
        if not valid_sb_cos:
            valid_sb_cos = company_pool
        sel_cos = st.multiselect(
            f"Companies / Tickers ({len(valid_sb_cos)} selected)",
            options=all_companies,
            default=valid_sb_cos,
            key="ms_companies",
        )
        st.session_state["sb_companies"] = sel_cos
        active_companies = sel_cos if sel_cos else all_companies

        st.divider()
        st.markdown(
            f"""
            <div class="step-banner">
                <span style="color:{BLUE_BRIGHT};font-weight:700;">■ Blue</span> = Outperformer / Resilient / Gain<br>
                <span style="color:{ORANGE_BRIGHT};font-weight:700;">■ Orange</span> = Laggard / Fragile / Drawdown
            </div>
            """,
            unsafe_allow_html=True,
        )

    filtered: dict[str, pd.DataFrame] = {}
    for k, df in raw.items():
        if df.empty:
            filtered[k] = df
            continue
        sub = df.copy()
        if "Sector" in sub.columns and active_sectors:
            sub = sub[sub["Sector"].isin(active_sectors)]
        c_col = find_company_col(sub)
        if c_col and active_companies and k in {"nasi", "watchlist"}:
            sub = sub[sub[c_col].isin(active_companies)]
        filtered[k] = sub

    return {
        "data": filtered,
        "raw": raw,
        "sectors": active_sectors,
        "companies": active_companies,
        "all_companies": all_companies,
    }


def render_kpi_bar(ctx: dict) -> None:
    df_w = ctx["data"]["watchlist"]
    df_s = ctx["data"]["shock"]
    df_n = ctx["data"]["nasi"]

    w_col = find_company_col(df_w)
    co_cnt = df_w[w_col].nunique() if (not df_w.empty and w_col) else len(ctx["companies"])

    covid_c = resolve_shock_col(df_w, SHOCK_META["covid"]["co_tokens"]) or resolve_shock_col(df_s, SHOCK_META["covid"]["sec_tokens"])
    elec_c = resolve_shock_col(df_w, SHOCK_META["elec"]["co_tokens"]) or resolve_shock_col(df_s, SHOCK_META["elec"]["sec_tokens"])
    macro_c = resolve_shock_col(df_w, SHOCK_META["macro"]["co_tokens"]) or resolve_shock_col(df_s, SHOCK_META["macro"]["sec_tokens"])
    genz_c = resolve_shock_col(df_w, SHOCK_META["genz"]["co_tokens"]) or resolve_shock_col(df_s, SHOCK_META["genz"]["sec_tokens"])

    def _avg_col(col_name: str | None) -> float:
        if not col_name:
            return float("nan")
        if not df_w.empty and col_name in df_w.columns:
            return float(pd.to_numeric(df_w[col_name], errors="coerce").mean())
        if not df_s.empty and col_name in df_s.columns:
            return float(pd.to_numeric(df_s[col_name], errors="coerce").mean())
        if not df_n.empty and col_name in df_n.columns:
            return float(pd.to_numeric(df_n[col_name], errors="coerce").mean())
        return float("nan")

    car_c = next((c for c in df_w.columns if "CAR" in c and pd.api.types.is_numeric_dtype(df_w[c])), None)
    ulcer_c = next((c for c in df_w.columns if "Ulcer" in c and pd.api.types.is_numeric_dtype(df_w[c])), None)
    res_c = "Resilience_Score" if "Resilience_Score" in df_w.columns else ("Avg_Resilience_Score" if "Avg_Resilience_Score" in df_s.columns else None)

    k1, k2, k3, k4, k5, k6, k7, k8 = st.columns(8)
    k1.metric("Companies", f"{co_cnt}")
    k2.metric("COVID-19", fmt_metric(_avg_col(covid_c), prefix="+", suffix="%"))
    k3.metric("2022 Election", fmt_metric(_avg_col(elec_c), prefix="+", suffix="%"))
    k4.metric("2023 Macro", fmt_metric(_avg_col(macro_c), prefix="+", suffix="%"))
    k5.metric("2024 Gen Z", fmt_metric(_avg_col(genz_c), prefix="+", suffix="%"))
    k6.metric("Shock CAR", fmt_metric(_avg_col(car_c), prefix="+", suffix="%"))
    k7.metric("Ulcer Index", fmt_metric(_avg_col(ulcer_c), decimals=3))
    k8.metric("Resilience", fmt_metric(_avg_col(res_c), prefix="+", decimals=3))


# =============================================================================
# 3. SIX SYSTEMATIC PAGES (IN ORDER)
# =============================================================================
def p1_kpis_and_calculator() -> None:
    ctx = st.session_state["ctx"]
    st.title("1. KPIs & Custom Formula Lab")
    st.markdown(
        '<div class="step-banner"><strong>Step 1 — Overview & Metric Engineering:</strong> Review core shock/risk KPIs, build custom spreads/ratios/Z-scores, and export ranked results.</div>',
        unsafe_allow_html=True,
    )
    render_kpi_bar(ctx)

    data = ctx["data"]
    frames = {
        name: frame
        for name, frame in [
            ("2027 Watchlist & Shock KPIs", data["watchlist"]),
            ("Sector Shock Scorecard", data["shock"]),
            ("NASI Benchmark & Alpha", data["nasi"]),
            ("Monthly Sector Performance", data["monthly"]),
        ]
        if not frame.empty
    }

    if not frames:
        st.warning("Place your `vw_*.csv` extracts inside the `data/` folder.")
        return

    st.subheader("Interactive Metric & Formula Calculator")
    c1, c2, c3, c4, c5 = st.columns([1.2, 1.4, 1.2, 1.4, 1.3])
    ds_name = c1.selectbox("Dataset", list(frames.keys()), key="p1_ds")
    cur_df = frames[ds_name]
    num_cols = list(cur_df.select_dtypes(include=[np.number]).columns)

    if num_cols:
        m_a = c2.selectbox("Metric A", num_cols, index=0, key="p1_ma")
        stat_op = c3.selectbox(
            "Statistic",
            ["Mean", "Median", "Sum", "Std Dev (Volatility)", "Min", "Max", "Return / Volatility Ratio"],
            key="p1_stat",
        )
        m_b = c4.selectbox("Metric B (Optional)", ["None"] + num_cols, index=0, key="p1_mb")
        formula = c5.selectbox(
            "Formula (A vs B)",
            ["None", "A - B (Spread)", "A / B (Ratio)", "A + B (Combined)", "(A - B) / |B| (% Diff)", "Z-Score of A"],
            key="p1_form",
        )

        grp = find_company_col(cur_df) or ("Sector" if "Sector" in cur_df.columns else None)
        val_a = calc_stat(cur_df[m_a], stat_op)
        o1, o2, o3 = st.columns(3)
        o1.metric(f"{stat_op}: {m_a}", f"{val_a:,.4f}" if np.isfinite(val_a) else "N/A")

        if formula == "Z-Score of A":
            sa = pd.to_numeric(cur_df[m_a], errors="coerce")
            sd = float(sa.std())
            z_ser = pd.Series((sa - sa.mean()) / sd if sd and not np.isclose(sd, 0.0) else np.nan, index=cur_df.index)
            o2.metric("Z-Score Std Dev", "1.0000")
            if grp:
                rk = cur_df.assign(Z_Score=z_ser).groupby(grp, as_index=False)["Z_Score"].mean().dropna().sort_values("Z_Score", ascending=False)
                o3.metric("Top Z-Score", f"{rk.iloc[0][grp]} ({rk.iloc[0]['Z_Score']:+.2f}σ)" if not rk.empty else "N/A")
                fig = px.bar(rk.head(25), x=grp, y="Z_Score", color="Z_Score", color_continuous_scale=ORANGE_BLUE_DIVERGING, text=rk.head(25)["Z_Score"].round(2))
                fig.update_traces(textposition="outside")
                fig.update_xaxes(tickangle=-45)
                st.plotly_chart(style_chart(fig, f"Z-Score Ranking: {m_a}", height=420), use_container_width=True)
        elif m_b != "None" and formula != "None":
            sa = pd.to_numeric(cur_df[m_a], errors="coerce")
            sb = pd.to_numeric(cur_df[m_b], errors="coerce")
            if formula == "A - B (Spread)":
                arr = sa - sb
            elif formula == "A / B (Ratio)":
                arr = np.where(np.isclose(sb, 0.0), np.nan, sa / sb)
            elif formula == "A + B (Combined)":
                arr = sa + sb
            else:
                arr = np.where(np.isclose(sb, 0.0), np.nan, ((sa - sb) / sb.abs()) * 100.0)
            res_ser = pd.Series(arr, index=cur_df.index)
            val_res = calc_stat(res_ser, stat_op)
            o2.metric(f"{formula} ({stat_op})", f"{val_res:,.4f}" if np.isfinite(val_res) else "N/A")
            if grp:
                rk = cur_df.assign(Calculated_Metric=res_ser).groupby(grp, as_index=False)["Calculated_Metric"].mean().dropna().sort_values("Calculated_Metric", ascending=False)
                o3.metric("Top Ranked", f"{rk.iloc[0][grp]} ({rk.iloc[0]['Calculated_Metric']:+.2f})" if not rk.empty else "N/A")
                fig = px.bar(rk.head(25), x=grp, y="Calculated_Metric", color="Calculated_Metric", color_continuous_scale=ORANGE_BLUE_DIVERGING, text=rk.head(25)["Calculated_Metric"].round(2))
                fig.update_traces(textposition="outside")
                fig.update_xaxes(tickangle=-45)
                st.plotly_chart(style_chart(fig, f"{formula}: {m_a} vs {m_b}", height=420), use_container_width=True)
                st.download_button(
                    label="Download Calculated Metric CSV",
                    data=rk.to_csv(index=False).encode("utf-8"),
                    file_name="nse_custom_metric.csv",
                    mime="text/csv",
                )
        elif grp:
            p_agg = {"Mean": "mean", "Median": "median", "Sum": "sum", "Std Dev (Volatility)": "std", "Min": "min", "Max": "max", "Return / Volatility Ratio": "mean"}[stat_op]
            gk = cur_df.groupby(grp, as_index=False)[m_a].agg(p_agg).dropna().sort_values(m_a, ascending=False)
            o2.metric("Entities", f"{len(gk)}")
            o3.metric("Leader", f"{gk.iloc[0][grp]}" if not gk.empty else "N/A")
            fig = px.bar(gk.head(25), x=grp, y=m_a, color=m_a, color_continuous_scale=ORANGE_BLUE_DIVERGING, text=gk.head(25)[m_a].round(2))
            fig.update_traces(textposition="outside")
            fig.update_xaxes(tickangle=-45)
            st.plotly_chart(style_chart(fig, f"{stat_op} of {m_a} by {grp}", height=420), use_container_width=True)

    st.subheader("Full Numeric KPI Table")
    rows = []
    for label, df_item in frames.items():
        for col in df_item.select_dtypes(include=[np.number]).columns:
            s = pd.to_numeric(df_item[col], errors="coerce").dropna()
            if not s.empty:
                rows.append(
                    {
                        "Dataset": label,
                        "Metric": col,
                        "Count": int(s.count()),
                        "Mean": round(float(s.mean()), 4),
                        "Median": round(float(s.median()), 4),
                        "Std_Dev": round(float(s.std()), 4),
                        "Min": round(float(s.min()), 4),
                        "Max": round(float(s.max()), 4),
                        "Sum": round(float(s.sum()), 2),
                    }
                )
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def p2_shock_event_study() -> None:
    ctx = st.session_state["ctx"]
    st.title("2. 4-Shock Event Study (COVID-19, 2022 Election, 2023 Macro, 2024 Gen Z)")
    st.markdown(
        '<div class="step-banner"><strong>Step 2 — Crisis Attribution:</strong> Click any shock button below to inspect company and sector performance across Kenya\'s four major shock regimes.</div>',
        unsafe_allow_html=True,
    )
    render_kpi_bar(ctx)

    df_w = ctx["data"]["watchlist"]
    df_s = ctx["data"]["shock"]

    b1, b2, b3, b4 = st.columns(4)
    for idx, (skey, meta) in enumerate(SHOCK_META.items()):
        box_cls = "regime-box-blue" if idx % 2 == 0 else "regime-box-orange"
        [b1, b2, b3, b4][idx].markdown(
            f"""
            <div class="{box_cls}">
                <strong>{meta['title']}</strong><br>
                <span style="color:{BLUE_BRIGHT};font-size:0.82rem;">{meta['window']}</span><br>
                <span style="color:{INK_SECONDARY};font-size:0.83rem;">{meta['summary']}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()
    avail_shocks = get_available_shocks(df_w, df_s)

    if "active_shock_key" not in st.session_state or st.session_state["active_shock_key"] not in avail_shocks:
        st.session_state["active_shock_key"] = next(iter(avail_shocks.keys()), "covid")

    st.markdown("**Select a Shock Regime (Click a Button):**")
    btn_cols = st.columns(max(len(avail_shocks), 1))
    for i, (skey, sinfo) in enumerate(avail_shocks.items()):
        is_selected = st.session_state["active_shock_key"] == skey
        if btn_cols[i].button(
            f"{'▶ ' if is_selected else ''}{sinfo['short']}",
            type="primary" if is_selected else "secondary",
            use_container_width=True,
            key=f"shock_btn_{skey}",
        ):
            st.session_state["active_shock_key"] = skey
            st.rerun()

    cur_skey = st.session_state["active_shock_key"]
    cur_meta = avail_shocks.get(cur_skey, {})
    co_col = cur_meta.get("co_col")
    sec_col = cur_meta.get("sec_col")

    if co_col and not df_w.empty:
        w_col = find_company_col(df_w) or df_w.columns[0]
        ranked = df_w.dropna(subset=[co_col]).sort_values(co_col, ascending=False)

        col_l, col_r = st.columns(2, gap="large")
        with col_l:
            top15 = ranked.head(15)
            fig_t = px.bar(
                top15,
                x=co_col,
                y=w_col,
                orientation="h",
                color=co_col,
                color_continuous_scale=ORANGE_BLUE_DIVERGING,
                text=top15[co_col].round(2),
            )
            fig_t.update_traces(textposition="outside")
            fig_t.update_yaxes(autorange="reversed")
            fig_t.add_vline(x=0, line_color=INK_PRIMARY, line_width=1.5)
            st.plotly_chart(
                style_chart(fig_t, f"Top 15 Resilient Stocks — {cur_meta.get('short', '')}", height=490),
                use_container_width=True,
            )

        with col_r:
            bot15 = ranked.tail(15).sort_values(co_col, ascending=True)
            fig_b = px.bar(
                bot15,
                x=co_col,
                y=w_col,
                orientation="h",
                color=co_col,
                color_continuous_scale=ORANGE_BLUE_DIVERGING,
                text=bot15[co_col].round(2),
            )
            fig_b.update_traces(textposition="outside")
            fig_b.update_yaxes(autorange="reversed")
            fig_b.add_vline(x=0, line_color=INK_PRIMARY, line_width=1.5)
            st.plotly_chart(
                style_chart(fig_b, f"Bottom 15 Fragile Stocks — {cur_meta.get('short', '')}", height=490),
                use_container_width=True,
            )

        # Multi-Shock Survival Matrix using all detected company shock columns
        all_co_shock_cols = [v["co_col"] for v in avail_shocks.values() if v.get("co_col")]
        if all_co_shock_cols:
            st.subheader("4-Crisis Survival Scorecard (All Detected Shock Regimes)")
            surv = df_w[[w_col, "Sector"] + all_co_shock_cols].dropna(subset=all_co_shock_cols).copy()
            surv["Positive_Shocks"] = (surv[all_co_shock_cols] > 0).sum(axis=1)
            surv["Avg_Shock_Ret_Pct"] = surv[all_co_shock_cols].mean(axis=1)
            surv = surv.sort_values(["Positive_Shocks", "Avg_Shock_Ret_Pct"], ascending=[False, False])

            s1, s2, s3 = st.columns(3)
            max_n = len(all_co_shock_cols)
            s1.metric(f"{max_n}/{max_n} Shocks Positive", f"{int((surv['Positive_Shocks'] == max_n).sum())}")
            s2.metric("3+ Shocks Positive", f"{int((surv['Positive_Shocks'] >= 3).sum())}")
            s3.metric(f"0/{max_n} Shocks Positive", f"{int((surv['Positive_Shocks'] == 0).sum())}")

            rename_map = {v["co_col"]: v["short"] for v in avail_shocks.values() if v.get("co_col")}
            st.dataframe(surv.rename(columns=rename_map), use_container_width=True, hide_index=True)

    elif sec_col and not df_s.empty:
        st.info("Showing sector-level shock return for this regime.")
        sec_ranked = df_s.dropna(subset=[sec_col]).sort_values(sec_col, ascending=False)
        fig_sec = px.bar(
            sec_ranked,
            x=sec_col,
            y="Sector",
            orientation="h",
            color=sec_col,
            color_continuous_scale=ORANGE_BLUE_DIVERGING,
            text=sec_ranked[sec_col].round(2),
        )
        fig_sec.update_traces(textposition="outside")
        fig_sec.update_yaxes(autorange="reversed")
        fig_sec.add_vline(x=0, line_color=INK_PRIMARY, line_width=1.5)
        st.plotly_chart(style_chart(fig_sec, f"Sector Returns — {cur_meta.get('short', '')}", height=490), use_container_width=True)


def p3_company_comparator() -> None:
    ctx = st.session_state["ctx"]
    st.title("3. Company Head-to-Head Comparator")
    st.markdown(
        '<div class="step-banner"><strong>Step 3 — Peer Comparison:</strong> Compare up to 6 NSE stocks side-by-side across all four crisis regimes and risk/liquidity KPIs.</div>',
        unsafe_allow_html=True,
    )

    df_w = ctx["data"]["watchlist"]
    df_s = ctx["data"]["shock"]
    if df_w.empty:
        st.info("No watchlist data available for the selected filters.")
        return

    w_col = find_company_col(df_w) or df_w.columns[0]
    companies = sorted(df_w[w_col].dropna().astype(str).unique())
    defaults = [c for c in ["Safaricom Plc", "ABSA NewGold ETF", "Equity Group Holdings", "KCB Group Plc"] if c in companies] or companies[:4]

    picked = st.multiselect("Select 1 to 6 Companies:", options=companies, default=defaults[:4], max_selections=6, key="p3_picks")
    if not picked:
        st.warning("Pick at least one company.")
        return

    comp = df_w[df_w[w_col].isin(picked)].copy()
    avail_shocks = get_available_shocks(comp, df_s)
    shock_cols = [v["co_col"] for v in avail_shocks.values() if v.get("co_col")]
    col_to_short = {v["co_col"]: v["short"] for v in avail_shocks.values() if v.get("co_col")}

    if shock_cols:
        melted = comp.melt(id_vars=[w_col], value_vars=shock_cols, var_name="Regime_Col", value_name="Return_Pct")
        melted["Regime_Short"] = melted["Regime_Col"].map(col_to_short)
        fig = px.bar(
            melted,
            x="Regime_Short",
            y="Return_Pct",
            color=w_col,
            barmode="group",
            color_discrete_sequence=[BLUE_BRIGHT, ORANGE_BRIGHT, BLUE_MID, ORANGE_DEEP, "#A78BFA", "#34D399"],
            text=melted["Return_Pct"].round(1),
        )
        fig.update_traces(textposition="outside")
        fig.add_hline(y=0, line_color=INK_PRIMARY, line_width=1.5)
        st.plotly_chart(style_chart(fig, "Shock Return Comparison by Company (%)", height=460), use_container_width=True)

    st.subheader("Full Side-by-Side Metric Matrix")
    st.dataframe(comp.set_index(w_col).T, use_container_width=True)


def p4_tail_risk_and_volatility() -> None:
    ctx = st.session_state["ctx"]
    st.title("4. Tail Risk, CAR vs. Ulcer Index & Volatility Audit")
    st.markdown(
        '<div class="step-banner"><strong>Step 4 — Statistical & Liquidity Diagnostics:</strong> Stress-test abnormal returns against drawdown pain, inspect return distributions/rolling volatility, and audit zero-volume sessions.</div>',
        unsafe_allow_html=True,
    )
    render_kpi_bar(ctx)

    df_w = ctx["data"]["watchlist"]
    df_m = ctx["data"]["monthly"]

    car_c = next((c for c in df_w.columns if "CAR" in c and pd.api.types.is_numeric_dtype(df_w[c])), None)
    ulcer_c = next((c for c in df_w.columns if "Ulcer" in c and pd.api.types.is_numeric_dtype(df_w[c])), None)
    res_c = "Resilience_Score" if "Resilience_Score" in df_w.columns else None
    zvol_c = next((c for c in df_w.columns if "Zero_Vol" in c and pd.api.types.is_numeric_dtype(df_w[c])), None)

    if not df_w.empty and car_c and ulcer_c:
        w_col = find_company_col(df_w) or df_w.columns[0]
        fig_cu = px.scatter(df_w, x=ulcer_c, y=car_c, color=res_c, color_continuous_scale=ORANGE_BLUE_DIVERGING, hover_name=w_col, trendline="ols")
        fig_cu.add_hline(y=0, line_dash="dash", line_color="#94A3B8")
        st.plotly_chart(style_chart(fig_cu, "Shock CAR (%) vs. Ulcer Index (OLS Trendline)", height=450), use_container_width=True)

    if not df_m.empty and "Avg_Daily_Return_Pct" in df_m.columns and "Sector" in df_m.columns:
        d_col = find_date_col(df_m) or "Month_Start"
        secs = sorted(df_m["Sector"].dropna().unique())
        if secs:
            t_sec = st.selectbox("Select Sector for Return Distribution & Rolling Volatility:", secs, key="p4_sec")
            sm = df_m[df_m["Sector"] == t_sec].sort_values(d_col).copy()
            sr = pd.to_numeric(sm["Avg_Daily_Return_Pct"], errors="coerce").dropna()

            if len(sr) > 4:
                _, jb_p = stats.jarque_bera(sr)
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Mean Return", f"{sr.mean():.3f}%")
                m2.metric("Skewness", f"{float(stats.skew(sr)):.3f}")
                m3.metric("Excess Kurtosis", f"{float(stats.kurtosis(sr)):.3f}")
                m4.metric("Jarque-Bera p-val", f"{float(jb_p):.4f}")

                c1, c2 = st.columns(2)
                with c1:
                    fig_h = px.histogram(sm, x="Avg_Daily_Return_Pct", nbins=22, marginal="box", color_discrete_sequence=[BLUE_BRIGHT])
                    fig_h.add_vline(x=0, line_color=ORANGE_BRIGHT, line_width=2)
                    st.plotly_chart(style_chart(fig_h, f"{t_sec}: Return Distribution", height=390), use_container_width=True)
                with c2:
                    sm["Rolling_6M_Vol"] = pd.to_numeric(sm["Avg_Daily_Return_Pct"], errors="coerce").rolling(6).std()
                    fig_v = go.Figure(
                        go.Scatter(
                            x=sm[d_col],
                            y=sm["Rolling_6M_Vol"],
                            mode="lines",
                            fill="tozeroy",
                            line=dict(color=ORANGE_BRIGHT, width=2.5),
                            fillcolor="rgba(251, 146, 60, 0.18)",
                            name="6M Rolling Volatility",
                        )
                    )
                    st.plotly_chart(style_chart(fig_v, f"{t_sec}: 6-Month Rolling Volatility", height=390), use_container_width=True)

    if not df_w.empty and zvol_c:
        w_col = find_company_col(df_w) or df_w.columns[0]
        top_zv = df_w.sort_values(zvol_c, ascending=False).head(25)
        fig_z = px.bar(top_zv, x=zvol_c, y=w_col, orientation="h", color=zvol_c, color_continuous_scale=[[0.0, BLUE_BRIGHT], [0.5, ORANGE_BRIGHT], [1.0, ORANGE_DEEP]])
        fig_z.update_yaxes(autorange="reversed")
        st.plotly_chart(style_chart(fig_z, "Top 25 Instruments by Zero-Volume Session Share (%)", height=520), use_container_width=True)


def p5_portfolio_stress_test() -> None:
    ctx = st.session_state["ctx"]
    st.title("5. 2027 Portfolio Stress Simulator")
    st.markdown(
        '<div class="step-banner"><strong>Step 5 — Basket Backtest:</strong> Weight a custom NSE stock basket and simulate its return across COVID-19, 2022 Elections, 2023 Macro, and 2024 Gen Z shocks.</div>',
        unsafe_allow_html=True,
    )

    df_w = ctx["data"]["watchlist"]
    df_s = ctx["data"]["shock"]
    if df_w.empty:
        st.info("No watchlist data available for portfolio simulation.")
        return

    w_col = find_company_col(df_w) or df_w.columns[0]
    avail_shocks = get_available_shocks(df_w, df_s)
    shock_cols = [v["co_col"] for v in avail_shocks.values() if v.get("co_col")]
    col_to_short = {v["co_col"]: v["short"] for v in avail_shocks.values() if v.get("co_col")}

    f1, f2 = st.columns(2)
    max_zv = f1.slider("Max Zero-Volume Share (%):", 0.0, 100.0, 50.0, step=5.0, key="p5_zv") if "Zero_Vol_Share_Pct" in df_w.columns else 100.0
    only_favor = f2.checkbox("Only 'Favor / Shock-Resilient' Candidates", value=False, key="p5_favor")

    pool = df_w.copy()
    if "Zero_Vol_Share_Pct" in pool.columns:
        pool = pool[pool["Zero_Vol_Share_Pct"] <= max_zv]
    if only_favor and "Playbook_Bucket" in pool.columns:
        pool = pool[pool["Playbook_Bucket"].str.contains("Favor", case=False, na=False)]

    avail = sorted(pool[w_col].dropna().astype(str).unique())
    defaults = avail[:5] if len(avail) >= 5 else avail
    basket = st.multiselect("Select Basket Constituents:", options=avail, default=defaults, key="p5_basket")

    if not basket:
        st.warning("Select at least one stock.")
        return

    sub_p = pool[pool[w_col].isin(basket)].copy()
    w_cols = st.columns(min(len(basket), 5))
    raw_w = {}
    for idx, tkr in enumerate(basket):
        raw_w[tkr] = w_cols[idx % len(w_cols)].number_input(
            f"{tkr} Weight",
            min_value=0.0,
            max_value=100.0,
            value=round(100.0 / len(basket), 1),
            step=5.0,
            key=f"w_{tkr}",
        )

    tot_w = sum(raw_w.values())
    if tot_w <= 0:
        st.error("Total weight must exceed zero.")
        return

    sub_p["Normalized_Weight"] = sub_p[w_col].map(lambda x: raw_w.get(x, 0.0) / tot_w)

    if shock_cols:
        sim_rows = []
        for sc in shock_cols:
            vals = pd.to_numeric(sub_p[sc], errors="coerce").fillna(0.0)
            sim_rows.append(
                {
                    "Shock_Regime": col_to_short.get(sc, sc),
                    "Weighted_Return_Pct": round(float((vals * sub_p["Normalized_Weight"]).sum()), 2),
                }
            )
        sim_df = pd.DataFrame(sim_rows)

        m1, m2, m3 = st.columns(3)
        m1.metric("Avg Shock Return", f"{sim_df['Weighted_Return_Pct'].mean():+.2f}%")
        m2.metric("Worst Shock Drawdown", f"{sim_df['Weighted_Return_Pct'].min():+.2f}%")
        if "Resilience_Score" in sub_p.columns:
            w_res = float((pd.to_numeric(sub_p["Resilience_Score"], errors="coerce").fillna(0.0) * sub_p["Normalized_Weight"]).sum())
            m3.metric("Weighted Resilience", f"{w_res:+.3f}")

        lim = max(abs(float(sim_df["Weighted_Return_Pct"].min())), abs(float(sim_df["Weighted_Return_Pct"].max())), 1.0)
        fig_s = px.bar(sim_df, x="Shock_Regime", y="Weighted_Return_Pct", color="Weighted_Return_Pct", color_continuous_scale=ORANGE_BLUE_DIVERGING, range_color=[-lim, lim], text=sim_df["Weighted_Return_Pct"].round(2))
        fig_s.update_traces(textposition="outside")
        fig_s.add_hline(y=0, line_color=INK_PRIMARY, line_width=1.5)
        st.plotly_chart(style_chart(fig_s, "Simulated Basket Return Across Historical Shocks (%)", height=430), use_container_width=True)

    show_cols = [c for c in [w_col, "Sector", "Normalized_Weight", "Playbook_Bucket", "Resilience_Score", "Fragility_Score"] + shock_cols if c in sub_p.columns]
    st.dataframe(sub_p[show_cols], use_container_width=True, hide_index=True)


def p6_data_and_methodology() -> None:
    ctx = st.session_state["ctx"]
    st.title("6. Data Inspector & Methodology")
    st.markdown(
        '<div class="step-banner"><strong>Step 6 — Data Governance & Raw Views:</strong> Inspect loaded CSV shapes, column schemas, missing values, and filtered tables across all four capstone extracts.</div>',
        unsafe_allow_html=True,
    )

    raw = ctx["raw"]
    filtered = ctx["data"]

    inv_rows = []
    for k, r_df in raw.items():
        f_df = filtered[k]
        inv_rows.append(
            {
                "View_Key": k,
                "Raw_Rows": int(len(r_df)),
                "Filtered_Rows": int(len(f_df)),
                "Columns": int(len(r_df.columns)),
                "Null_Cells": int(r_df.isna().sum().sum()) if not r_df.empty else 0,
            }
        )
    st.dataframe(pd.DataFrame(inv_rows), use_container_width=True, hide_index=True)

    active_views = {k: v for k, v in filtered.items() if not v.empty}
    if active_views:
        chosen_v = st.selectbox("Inspect Filtered Dataset:", list(active_views.keys()), key="p6_view")
        v_df = active_views[chosen_v]
        st.caption(f"Showing {len(v_df)} rows × {len(v_df.columns)} columns for `{chosen_v}`")
        st.dataframe(v_df, use_container_width=True, hide_index=True)


# =============================================================================
# 4. SYSTEMATIC MULTI-PAGE NAVIGATION ROUTER
# =============================================================================
def main() -> None:
    st.session_state["ctx"] = setup_sidebar_and_state()

    pages = [
        st.Page(p1_kpis_and_calculator, title="1. KPIs & Formula Lab", icon="🧮", url_path="kpis-and-calculator", default=True),
        st.Page(p2_shock_event_study, title="2. Shock Event Study", icon="⚡", url_path="shock-event-study"),
        st.Page(p3_company_comparator, title="3. Company Comparator", icon="⚖️", url_path="company-comparator"),
        st.Page(p4_tail_risk_and_volatility, title="4. Tail Risk & Volatility", icon="🧪", url_path="tail-risk-and-volatility"),
        st.Page(p5_portfolio_stress_test, title="5. Portfolio Stress Test", icon="🎯", url_path="portfolio-stress-test"),
        st.Page(p6_data_and_methodology, title="6. Data & Methodology", icon="🗄️", url_path="data-and-methodology"),
    ]

    nav = st.navigation(pages, position="sidebar")
    nav.run()


if __name__ == "__main__":
    main()