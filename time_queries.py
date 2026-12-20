import time, glob
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///kitabxana.duckdb")
with engine.connect() as c:
    for f in sorted(glob.glob("queries/*.sql")):
        sql = open(f, encoding="utf-8").read()
        t = time.perf_counter()
        c.execute(text(sql)).fetchall()
        print(f, round((time.perf_counter() - t) * 1000, 1), "ms")
