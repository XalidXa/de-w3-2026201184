import glob
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///kitabxana.duckdb")
out = []
with engine.connect() as c:
    out.append("=== SETIR SAYLARI ===")
    for t in ["dim_date", "dim_person", "dim_item", "fact_borrow"]:
        n = c.execute(text("SELECT COUNT(*) FROM " + t)).scalar()
        out.append(t + ": " + str(n))
    out.append("")
    for f in sorted(glob.glob("queries/*.sql")):
        res = c.execute(text(open(f, encoding="utf-8").read()))
        cols = list(res.keys())
        rows = res.fetchall()
        out.append("=== " + f + " (" + str(len(rows)) + " setir) ===")
        out.append(" | ".join(cols))
        for r in rows[:10]:
            out.append(" | ".join(str(x) for x in r))
        out.append("")

open("results.txt", "w", encoding="utf-8").write("\n".join(out))
print("results.txt yazildi")
