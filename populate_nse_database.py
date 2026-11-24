import os
from urllib.parse import quote_plus
from dotenv import load_dotenv
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

# ==============================================================================
# 1. CONNECT TO MYSQL USING .ENV CREDENTIALS
# ==============================================================================
load_dotenv()

user = os.getenv("MYSQL_USER", "root")
password = quote_plus(os.getenv("MYSQL_PASSWORD", ""))
host = os.getenv("MYSQL_HOST", "localhost")
port = os.getenv("MYSQL_PORT", "3306")
database = os.getenv("MYSQL_DATABASE", "nse_capstone")

engine = create_engine(
    f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
)
print(f"Connected to MySQL database: `{database}`")

# ==============================================================================
# 2. LOAD & PREPARE CSV DATASETS
# ==============================================================================
playbook_df = pd.read_csv("nse_election_2027_playbook.csv")
playbook_df = (
    playbook_df.drop_duplicates(subset=["Name"])
    .replace([np.inf, -np.inf], np.nan)
    .copy()
)

master_df = pd.read_csv("Data/nse_master_cleaned_2019_2025.csv")

# Standardize column names to match MySQL schema
col_map = {
    "Day Price": "Day_Price",
    "Previous": "Previous_Price",
    "Previous Price": "Previous_Price",
    "Change": "Price_Change",
    "Price Change": "Price_Change",
    "% Change": "Pct_Change",
    "Pct Change": "Pct_Change",
}
master_df = master_df.rename(columns=col_map)
master_df["Date"] = pd.to_datetime(master_df["Date"])

if "Daily_Turnover" not in master_df.columns:
  master_df["Daily_Turnover"] = master_df["Day_Price"] * master_df["Volume"]
if "Daily_Return" not in master_df.columns:
  master_df = master_df.sort_values(["Name", "Date"])
  master_df["Daily_Return"] = master_df.groupby("Name")["Day_Price"].pct_change()

# Align columns with `nse_master_prices` and enforce referential integrity
target_cols = [
    "Stock_code",
    "Name",
    "Sector",
    "Date",
    "Day_Price",
    "Previous_Price",
    "Price_Change",
    "Pct_Change",
    "Volume",
    "Daily_Turnover",
    "Daily_Return",
]
available_cols = [c for c in target_cols if c in master_df.columns]
master_clean = master_df[available_cols].copy()
master_clean["Date"] = master_clean["Date"].dt.date
master_clean = master_clean.drop_duplicates(subset=["Name", "Date"])
master_clean = master_clean[
    master_clean["Name"].isin(set(playbook_df["Name"]))
]
master_clean = master_clean.replace([np.inf, -np.inf], np.nan)

# ==============================================================================
# 3. PUSH CORE TABLES (`nse_election_playbook` & `nse_master_prices`)
# ==============================================================================
with engine.begin() as conn:
  conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
  conn.execute(text("TRUNCATE TABLE nse_master_prices;"))
  conn.execute(text("TRUNCATE TABLE nse_election_playbook;"))
  conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))

# Insert parent table first, then 121k+ child records in batches
playbook_df.to_sql(
    name="nse_election_playbook", con=engine, if_exists="append", index=False
)
print(
    f"[1/5] Loaded {len(playbook_df):,} companies into `nse_election_playbook`."
)

master_clean.to_sql(
    name="nse_master_prices",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=5000,
    method="multi",
)
print(f"[2/5] Loaded {len(master_clean):,} rows into `nse_master_prices`.")

# ==============================================================================
# 4. BUILD & LOAD ANALYTICAL SUMMARY TABLES (CRISES, SECTORS, ANNUAL TRENDS)
# ==============================================================================
# A. Crisis Windows Metadata & Market-Wide Impact Table
crisis_specs = [
    (
        "Covid20",
        "2020 COVID-19 Market Shock",
        "2020-03-01",
        "2020-07-31",
        "Global pandemic onset, lockdowns, and foreign equity outflows",
    ),
    (
        "Elec22",
        "2022 General Election Cycle",
        "2022-06-01",
        "2022-10-31",
        "Pre-election caution followed by peaceful transition relief rally",
    ),
    (
        "Macro23",
        "2023 Macro Tightening & Tax Reforms",
        "2023-05-01",
        "2023-11-30",
        "CBK rate hikes, 15.5%+ T-bill crowding out, FX slide & Finance Act 2023",
    ),
    (
        "GenZ24",
        "2024 Finance Bill & Gen Z Protests",
        "2024-06-01",
        "2024-08-31",
        "Fiscal protests, Finance Bill withdrawal inflection, and credit rating watch",
    ),
]

crisis_rows = []
for code, title, s_dt, e_dt, desc in crisis_specs:
  sub_c = master_df[
      (master_df["Date"] >= s_dt) & (master_df["Date"] <= e_dt)
  ]
  turn_by_stock = (
      sub_c.groupby("Name")["Daily_Turnover"]
      .sum()
      .sort_values(ascending=False)
  )
  top5_share = (
      (turn_by_stock.head(5).sum() / turn_by_stock.sum()) * 100
      if turn_by_stock.sum() > 0
      else np.nan
  )
  crisis_rows.append({
      "Crisis_Code": code,
      "Crisis_Name": title,
      "Start_Date": s_dt,
      "End_Date": e_dt,
      "Avg_Stock_Return_Pct": round(playbook_df[f"{code}_Ret_Pct"].mean(), 2),
      "Median_Stock_Return_Pct": round(
          playbook_df[f"{code}_Ret_Pct"].median(), 2
      ),
      "Avg_Ulcer_Index": round(playbook_df[f"{code}_Ulcer"].mean(), 2),
      "Top5_Turnover_Share_Pct": round(top5_share, 2),
      "Macro_Driver_Summary": desc,
  })

crisis_summary_df = pd.DataFrame(crisis_rows)
crisis_summary_df.to_sql(
    "nse_crisis_periods", engine, if_exists="replace", index=False
)
print(
    f"[3/5] Created & loaded `nse_crisis_periods` ({len(crisis_summary_df)} crisis windows)."
)

# B. Sector Resilience Scorecard Table
sector_df = (
    playbook_df.groupby("Sector", dropna=False)
    .agg(
        Company_Count=("Name", "count"),
        Avg_Resilience_Score=("Resilience_Score", "mean"),
        Avg_Fragility_Score=("Fragility_Score", "mean"),
        Avg_Covid20_Ret_Pct=("Covid20_Ret_Pct", "mean"),
        Avg_Elec22_Ret_Pct=("Elec22_Ret_Pct", "mean"),
        Avg_Macro23_Ret_Pct=("Macro23_Ret_Pct", "mean"),
        Avg_GenZ24_Ret_Pct=("GenZ24_Ret_Pct", "mean"),
        Avg_Shock_CAR_Pct=("Avg_Shock_CAR_Pct", "mean"),
        Avg_Shock_Ulcer=("Avg_Shock_Ulcer", "mean"),
        Total_Avg_Daily_Turnover_KES=("Avg_Daily_Turnover", "sum"),
    )
    .reset_index()
    .round(3)
)
sector_df["Sector"] = sector_df["Sector"].fillna("Unclassified")
sector_df.to_sql(
    "nse_sector_resilience", engine, if_exists="replace", index=False
)
print(
    f"[4/5] Created & loaded `nse_sector_resilience` ({len(sector_df)} sectors)."
)

# C. Annual Market Activity & Liquidity Concentration (2019–2025)
master_df["Year"] = master_df["Date"].dt.year
annual_rows = []
for yr, grp in master_df.groupby("Year"):
  t_stock = (
      grp.groupby("Name")["Daily_Turnover"].sum().sort_values(ascending=False)
  )
  tot_t = t_stock.sum()
  annual_rows.append({
      "Year": int(yr),
      "Active_Companies": int(grp["Name"].nunique()),
      "Trading_Days": int(grp["Date"].nunique()),
      "Total_Turnover_KES": round(tot_t, 2),
      "Top5_BlueChip_Turnover_Share_Pct": round(
          (t_stock.head(5).sum() / tot_t) * 100, 2
      ),
      "Top10_Turnover_Share_Pct": round(
          (t_stock.head(10).sum() / tot_t) * 100, 2
      ),
      "Avg_Daily_Market_Return_Pct": round(
          grp["Daily_Return"].mean() * 100, 4
      ),
  })

annual_df = pd.DataFrame(annual_rows)
annual_df.to_sql(
    "nse_annual_market_trends", engine, if_exists="replace", index=False
)
print(
    f"[5/5] Created & loaded `nse_annual_market_trends` ({len(annual_df)} years)."
)

# ==============================================================================
# 5. CREATE TABLEAU-READY SQL VIEWS IN MYSQL
# ==============================================================================
views_sql = [
    """
    CREATE OR REPLACE VIEW vw_2027_investment_watchlist AS
    SELECT
        p.Name,
        COALESCE(p.Sector, 'Unclassified') AS Sector,
        p.Playbook_Bucket,
        ROUND(p.Resilience_Score, 3) AS Resilience_Score,
        ROUND(p.Fragility_Score, 3) AS Fragility_Score,
        ROUND(p.Latest_Price_KES, 2) AS Latest_Price_KES,
        ROUND(p.Avg_Daily_Turnover, 2) AS Avg_Daily_Turnover_KES,
        ROUND(p.Zero_Vol_Share_Pct, 2) AS Zero_Vol_Share_Pct,
        ROUND(p.Elec22_Ret_Pct, 2) AS Elec22_Ret_Pct,
        ROUND(p.Macro23_Ret_Pct, 2) AS Macro23_Ret_Pct,
        ROUND(p.GenZ24_Ret_Pct, 2) AS GenZ24_Ret_Pct,
        ROUND(p.Avg_Shock_CAR_Pct, 2) AS Avg_Shock_CAR_Pct,
        ROUND(p.Avg_Shock_Ulcer, 2) AS Avg_Shock_Ulcer
    FROM nse_election_playbook p
    ORDER BY p.Resilience_Score DESC;
    """,
    """
    CREATE OR REPLACE VIEW vw_sector_shock_scorecard AS
    SELECT
        s.*,
        RANK() OVER (ORDER BY s.Avg_Resilience_Score DESC) AS Resilience_Rank
    FROM nse_sector_resilience s;
    """,
    """
    CREATE OR REPLACE VIEW vw_monthly_sector_performance AS
    SELECT
        YEAR(m.Date) AS Year,
        MONTH(m.Date) AS Month,
        DATE_FORMAT(m.Date, '%Y-%m-01') AS Month_Start,
        COALESCE(m.Sector, 'Unclassified') AS Sector,
        COUNT(DISTINCT m.Name) AS Active_Stocks,
        ROUND(AVG(m.Day_Price), 2) AS Avg_Close_Price_KES,
        ROUND(SUM(m.Daily_Turnover), 2) AS Monthly_Turnover_KES,
        ROUND(AVG(m.Daily_Return) * 100, 4) AS Avg_Daily_Return_Pct
    FROM nse_master_prices m
    GROUP BY YEAR(m.Date), MONTH(m.Date), DATE_FORMAT(m.Date, '%Y-%m-01'), COALESCE(m.Sector, 'Unclassified');
    """,
]

with engine.begin() as conn:
  for v_sql in views_sql:
    conn.execute(text(v_sql))

print("\nAll 5 tables and 3 SQL views are live in `nse_capstone`!")