-- Compare equal investment durations across start years.
SELECT start_year, amount_invested, ending_value, gain,
       ROUND(xirr * 100, 2) AS xirr_pct,
       DENSE_RANK() OVER (ORDER BY gain DESC) AS gain_rank
FROM sip_results
WHERE comparison = 'First 12 months'
ORDER BY gain_rank, start_year;

-- Compare all six starts at the same valuation date.
SELECT m.start_year, ROUND(100 * s.xirr, 2) AS xirr_pct,
       ROUND(MAX(CASE WHEN month_end = '2026-10-30' THEN sip_minus_benchmark END)) AS oct_gap,
       ROUND(MAX(CASE WHEN month_end = '2026-11-30' THEN sip_minus_benchmark END)) AS nov_gap,
       SUM(sip_minus_benchmark < 0) AS months_behind, COUNT(*) AS months
FROM monthly m JOIN sip_results s ON m.start_year = s.start_year
WHERE s.comparison = 'Same end date'
GROUP BY m.start_year ORDER BY m.start_year;

-- Reproduce the eligibility rules in the Power BI report.
WITH eligible AS (
 SELECT * FROM stocks WHERE coverage = 'Complete'
 AND NOT (ticker = 'TMPV.NS' AND year = 2025)
)
SELECT period, sector, COUNT(DISTINCT ticker) AS stocks,
       ROUND(AVG("return") * 100, 1) AS average_return_pct
FROM eligible WHERE year >= 2025
GROUP BY period, sector ORDER BY period, average_return_pct DESC;

-- Worst month relative to cumulative contributions for the 2020 start.
SELECT month_end, ROUND(100.0 * (simulated_value / total_invested - 1), 1) AS gap_pct
FROM monthly WHERE start_year = 2020 ORDER BY gap_pct LIMIT 1;
