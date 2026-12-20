import sys
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///kitabxana.duckdb")
sql = open(sys.argv[1], encoding="utf-8").read()
with engine.connect() as c:
    for row in c.execute(text("EXPLAIN ANALYZE " + sql)):
        print(row[-1])
