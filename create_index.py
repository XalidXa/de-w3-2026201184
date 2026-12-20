from sqlalchemy import create_engine

engine = create_engine("duckdb:///kitabxana.duckdb")
with engine.begin() as c:
    c.exec_driver_sql("CREATE INDEX IF NOT EXISTS idx_fact_person ON fact_borrow(person_key)")
print("indeks yaradildi: idx_fact_person")
