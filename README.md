# India Equity & SIP Analysis

**Himanshu Gondaliya · Business Analytics · Power BI, Python and SQLite**

How much did the valuation date matter for a ₹5,000 monthly NIFTY 50 TRI SIP? I compared six January starts, 2020 through 2025, against an illustrative 7% p.a. benchmark. Five scenarios trailed at the October 2026 close. All six led by 30 November. The January 2024 case led by only ₹391, with a 7.14% XIRR.

## Dashboard preview

![India Equity and SIP dashboard overview](screenshots/01_Overview.png)

[Download the interactive Power BI dashboard (.pbix)](dashboard/India_Equity_Portfolio.pbix?raw=true)

Open the downloaded file in Power BI Desktop on Windows to use the slicers.

## How to read the project

The Power BI dashboard presents the scenarios, sector returns and industry SIP trends. This repository shares the calculation scripts and SQLite queries. The report and source datasets stay local. The Python scripts calculate the scenarios. SQL checks the results separately from Power BI.

### Rebuild from daily market data

Daily vendor price files stay local. For an optional rebuild, obtain the seven annual TRI CSVs from NSE Indices with Date and Total Returns Index columns. Save them as local/data/nifty_tri_2020.csv through nifty_tri_2026.csv, ending 30 November 2026. Create local/data/ under the repository root first. For stocks, obtain the matching NIFTY 50 constituent snapshot from [NSE Indices](https://www.niftyindices.com/indices/equity/broad-based-indices/NIFTY-50) and save it as local/data/nifty50_constituents.csv with Symbol and Industry columns. A newer list may yield different stocks. The stock script requests adjusted prices through yfinance. Use sources you have permission to access. Run these commands from the repository root in PowerShell.

```powershell
python -m pip install -r requirements.txt

Set-Location local
python ../python/combine_nifty.py
python ../python/sip_compare.py
python ../python/sip_monthly.py
python ../python/benchmark_sip_exact.py --input-dir . --output-dir .
python ../python/download_stocks.py
python ../python/analyze_stocks.py
Set-Location ..
```

The stock download requires internet access. Compare new results with the frozen inputs before refreshing. Vendor revisions can change adjusted historical prices. 

## Check the results locally

After the rebuild, run these commands from the project root. The first script checks the benchmark and annualized returns. The second runs four SQL queries in memory.

```powershell
New-Item -ItemType Directory -Force inputs,analysis
Copy-Item local/sip_monthly_benchmark.csv,local/sip_comparison.csv,local/stock_yearly_metrics.csv inputs/
Copy-Item local/sip_benchmark_summary.csv analysis/
python python/verify.py
python python/run_sql.py
```

## Method and limitations

- **Cash flows.** Buy ₹5,000 of TRI units on the first trading day of each month, including special sessions. Use actual dates for XIRR. Each benchmark instalment grows by 1.07 raised to elapsed days divided by 365.
- **Comparability.** All starts are in January. Other start months could give different results. January starts have different holding periods. The six scenarios overlap. The common-end-date XIRR and first-12-month gain answer different questions.
- **Stock selection.** A fixed snapshot of current constituents introduces survivorship bias. Adjusted prices reflect splits and dividends. Annualized volatility uses the sample standard deviation of daily returns multiplied by √252. Sector returns equally weight stocks with complete coverage. The index uses free-float market-cap weights.
- **Corporate action.** The report and SQL exclude TMPV.NS in 2025 because of the Tata Motors demerger, record date 14 October 2025. The source CSV retains that observation.
- **Index history.** The 2020 calendar-year TRI return uses a rounded published figure. Subsequent periods use TRI closes. The 2026 period runs through 30 November.

## Sources

[NSE Indices](https://www.niftyindices.com/reports/historical-data) · [AMFI](https://www.amfiindia.com/) · [Yahoo Finance](https://finance.yahoo.com/) via [yfinance](https://github.com/ranaroussi/yfinance)

Historical simulation. Fees and taxes excluded. The illustrative 7% p.a. benchmark is hypothetical. Not investment advice.
