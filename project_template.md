1. What is the problem you are solving?
   The Problem: Analyzing and investing in the Nairobi Securities Exchange (NSE) between 2019 and 2025 has been uniquely challenging due to severe macroeconomic volatility and structural market constraints. Investors and analysts have had to navigate major historical disruptions—including the economic fallout of the COVID-19 pandemic, aggressive monetary tightening, historic inflation spikes, and high-stakes political uncertainty surrounding the 2022 general elections. Chronic liquidity disparities where a handful of blue-chip counters dominate daily turnover while dozens of other stocks suffer from thin trading, sudden regulatory reforms, and shifting interest rate regimes following the repeal of the interest rate cap.
   The Impact: Without a rigorous, multi-year analytical framework, everyday investors, fund managers and retail traders struggle to separate true structural growth from false price movements caused by low liquidity. This leads to poor capital allocation, unexpected capital drawdowns during market crashes, and an inability to accurately measure how Kenyan equities withstand systemic political and economic shocks.

2. What tools did you use?
   Python & Pandas: Cleaned, structured, and merged over 121,000 daily trading records across 7 years of market data and official sector mapping files into unified datasets.
   Jupyter Notebooks: Used as the core interactive environment for running exploratory data analysis, writing calculation scripts, and computing financial KPIs.
   VS Code & Git: Used as the development environment for writing code, managing local folder paths, and running version control for your GitHub repository.
   Tableau / Data Visualization Libraries: Prepared for developing visual dashboards to display sector returns, price crashes, and trading volume trends.

3. What insights did you or do you want to discover? / What Solutions do you want to offer?

## Kenya Stock Market Dashboard
4 research questions on NSE market perfomance

1. **Risk-Adjusted Returns – Which sectors delivered the strongest and steadiest returns relative to their risk from 2019 to 2025?**
- What is Measured: Resilience score, fragility score, shock cumulative abnormal return (Avg_Shock_CAR_Pct), drawdown pain (Avg_Shock_Ulcer) and monthly/annual sector returns.
- Columns Used: Sector, Company_Count, Avg_Resilience_Score, Avg_Fragility_Score, Avg_Shock_CAR_Pct, Avg_Shock_Ulcer, Resilience_Rank, Year, Month_Start, Avg_Daily_Return_Pct.
- Data Link: [https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/nse_election_2027_playbook.csv][https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/nse_election_2027_playbook.csv] (and nse_capstone.vw_sector_shock_scorecard in MySQL).
- Visualization: Sector comparison chart (resilience vs. drawdown/risk) + ranked sector bar chart; filter by Sector, Playbook_Bucket, and Year.

2. **Market Shocks – How severely did major events affect stock prices, and how long did recovery take?**
- Events Covered: 2020 COVID-19 shock, 2022 general election, 2023 economic squeeze and tax reforms (Macro23) and 2024 Finance Bill / Gen Z protests.
- What is Measured: Returns during each shock (Covid20_Ret_Pct, Elec22_Ret_Pct, Macro23_Ret_Pct, GenZ24_Ret_Pct), drawdown depth (Ulcer Index), Avg_Shock_CAR_Pct and daily prices around shock dates.
- MySQL Tables & Views: nse_crisis_periods (4 rows), nse_election_playbook (82 rows), and nse_master_prices (121,098 rows).
- Columns Used: Crisis_Code, Crisis_Name, Start_Date, End_Date, Avg_Stock_Return_Pct, Median_Stock_Return_Pct, Avg_Ulcer_Index, Macro_Driver_Summary, Name, Sector, Date, Day_Price, Daily_Return, and the shock return columns.
- Data Link: [https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/Data/nse_master_cleaned_2019_2025.csv][https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/Data/nse_master_cleaned_2019_2025.csv] (and nse_capstone.nse_crisis_periods + nse_capstone.nse_master_prices in MySQL).
- Visualization: Timeline line chart of prices/returns across shock dates + shock heatmap; filter by Crisis_Name (event), Name (company), and Sector.

3. **Trading Liquidity – Which counters face thin-trading risks that can create misleading price movements?**
- What is Measured: Share of zero-volume days (Zero_Vol_Share_Pct), average daily money traded (Avg_Daily_Turnover), daily Volume, Daily_Turnover and Top-5 / Top-10 big-stock trading share.
- MySQL Tables & Views: vw_2027_investment_watchlist (82 rows), nse_annual_market_trends (7 rows), and nse_master_prices (121,098 rows).
- Columns Used: Name, Sector, Playbook_Bucket, Zero_Vol_Share_Pct, Avg_Daily_Turnover_KES, Avg_Shock_Ulcer, Date, Day_Price, Volume, Daily_Turnover, Year, Top5_BlueChip_Turnover_Share_Pct, Top10_Turnover_Share_Pct.
- Data Link: [https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/nse_election_2027_playbook.csv][https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/nse_election_2027_playbook.csv] (and nse_capstone.vw_2027_investment_watchlist + nse_capstone.nse_annual_market_trends in MySQL).
- Visualization: Volume/turnover vs. price chart + liquidity-vs-drawdown scatter plot (flagging Zero_Vol_Share_Pct >= 40% traps); filter by Name (stock), Sector, and Date range.

4. **Stock Performance – How do individual big-name stocks perform compared with the overall market?**
 **NSE All-Share Index (^NASI) / overall NSE market average (Avg_Daily_Market_Return_Pct).**
 - What is Measured: Indexed cumulative return (Base = 100), Daily_Return, Latest_Price_KES, Resilience_Score, and Playbook_Bucket vs. the market benchmark.
 - MySQL Tables & Views: nse_master_prices (121,098 rows), vw_2027_investment_watchlist (82 rows), and nse_annual_market_trends (7 rows).
- Columns Used: Stock_code, Name, Sector, Date, Day_Price, Pct_Change, Daily_Return, Daily_Turnover, Playbook_Bucket, Resilience_Score, Latest_Price_KES, Avg_Daily_Market_Return_Pct.
- Data Link: [https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/Data/nse_master_cleaned_2019_2025.csv][https://github.com/Nyamwala/NSE-Market-Analysis-2019-2025/blob/main/Data/nse_master_cleaned_2019_2025.csv] (and nse_capstone.nse_master_prices joined with nse_capstone.vw_2027_investment_watchlist in MySQL).
- Visualization: Line chart comparing selected stocks against the overall market line over time; filter by Name (stock), Playbook_Bucket, and Date range.

**The Solutions I Offer:**
Multi-Year Market Intelligence: Provided a clean, automated Python pipeline and structured datasets that track 7 years of daily NSE activity without manual spreadsheet errors.
Risk & Liquidity Guidance: Enabled everyday investors to distinguish safe, reliable dividend-paying blue-chip counters from risky, thinly-traded stocks before putting their capital at risk.

4. How would a business or a community benefit from your work?
   For Everyday Investors & Retail Traders: Replaces guesswork with clear, data-backed insights, helping individuals protect their savings, understand volatility and pick stronger long-term stocks.
   For Financial Analysts & the Local Investment Community: Brings absolute transparency to the Kenyan capital markets, offering a reusable, open-source analytical framework that anyone can use to study stock resilience and market trends.