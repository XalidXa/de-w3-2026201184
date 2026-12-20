# run_query.py
import sys
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///kitabxana.duckdb")
sql = open(sys.argv[1], encoding="utf-8").read()
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 15

with engine.connect() as conn:
    res = conn.execute(text(sql))
    cols = list(res.keys())
    rows = res.fetchall()

print(" | ".join(cols))
for r in rows[:limit]:
    print(" | ".join(str(x) for x in r))
print(f"\n({len(rows)} sətir, ilk {min(limit, len(rows))} göstərildi)")