"""Run the portfolio queries offline against the published CSV snapshot."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
db = sqlite3.connect(":memory:")
for table, file in {"monthly":"sip_monthly_benchmark", "sip_results":"sip_comparison",
                    "stocks":"stock_yearly_metrics"}.items():
    with (ROOT / "inputs" / (file + ".csv")).open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source)
        columns = next(rows)
        schema = ", ".join('"' + c.replace('"', '""') + '" NUMERIC' for c in columns)
        db.execute(f"CREATE TABLE {table} ({schema})")
        placeholders = ", ".join("?" for _ in columns)
        db.executemany(f"INSERT INTO {table} VALUES ({placeholders})",
                       ([v or None for v in row] for row in rows))

queries = (ROOT / "sql/analysis_queries.sql").read_text(encoding="utf-8-sig")
for query in queries.split(";"):
    if query.strip():
        cursor = db.execute(query)
        print(" | ".join(c[0] for c in cursor.description))
        for row in cursor:
            print(" | ".join(map(str, row)))
        print()
db.close()
