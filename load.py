# load.py
import sys
import pandas as pd
from sqlalchemy import create_engine, text

SID = int(sys.argv[1])
DOM = "kitabxana"
engine = create_engine("duckdb:///kitabxana.duckdb")

def read(name):
    return pd.read_csv(f"{DOM}_{name}_{SID}.csv")

START, END = "2026-01-01", "9999-12-31"

with engine.begin() as conn:
    # 1) cədvəlləri yarat (schema.sql)
    for stmt in open("schema.sql", encoding="utf-8").read().split(";"):
        if stmt.strip():
            conn.exec_driver_sql(stmt)

    # 2) CSV-ləri müvəqqəti cədvəllərə yüklə
    for name in ["people", "items", "events", "changes"]:
        read(name).to_sql(f"stg_{name}", conn, if_exists="replace",
                          index=False, chunksize=1000, method="multi")

    # 3) dim_date (bir sorğu ilə)
    conn.execute(text("""
        INSERT INTO dim_date
        SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d,
               year(d), month(d), day(d), strftime(d, '%Y-%m')
        FROM (SELECT CAST(r AS DATE) AS d
              FROM range(DATE '2026-01-01', DATE '2027-01-01', INTERVAL 1 DAY) AS t(r))
    """))

    # 4) dim_item
    conn.execute(text("""
        INSERT INTO dim_item
        SELECT row_number() OVER (ORDER BY item_id), item_id, title, category,
               CAST(price AS DECIMAL(8,2))
        FROM stg_items
    """))

    # 5) dim_person: SCD tip 2
    people = read("people")
    changes = read("changes").sort_values(["person_id", "changed_at"])
    versions = {}
    for r in people.itertuples():
        versions[int(r.person_id)] = [dict(
            person_id=int(r.person_id), name=r.name, branch=r.branch,
            plan=r.plan, valid_from=START, valid_to=END)]
    for c in changes.itertuples():
        pid = int(c.person_id)
        cur = versions[pid][-1]
        if (cur["branch"], cur["plan"]) == (c.new_branch, c.new_plan):
            continue                      # əslində dəyişiklik yoxdur
        if cur["valid_from"] == c.changed_at:
            cur["branch"], cur["plan"] = c.new_branch, c.new_plan
            continue                      # eyni gün ikinci dəyişiklik
        cur["valid_to"] = c.changed_at    # köhnə versiyanı bağla
        versions[pid].append(dict(
            person_id=pid, name=cur["name"], branch=c.new_branch,
            plan=c.new_plan, valid_from=c.changed_at, valid_to=END))
    rows, key = [], 1
    for pid in sorted(versions):
        vs = versions[pid]
        for i, v in enumerate(vs):
            v["person_key"] = key
            v["is_current"] = (i == len(vs) - 1)
            rows.append(v)
            key += 1
    conn.execute(text("""
        INSERT INTO dim_person (person_key, person_id, name, branch, plan,
                                valid_from, valid_to, is_current)
        VALUES (:person_key, :person_id, :name, :branch, :plan,
                :valid_from, :valid_to, :is_current)
    """), rows)

    # 6) fakt cədvəli
    conn.execute(text("""
        INSERT INTO fact_borrow
        SELECT e.event_id,
               CAST(strftime(CAST(e.event_date AS DATE), '%Y%m%d') AS INTEGER),
               p.person_key, i.item_key, e.branch, e.quantity,
               ROUND(e.quantity * i.price, 2)
        FROM stg_events e
        JOIN dim_person p ON p.person_id = e.person_id
             AND CAST(e.event_date AS DATE) >= p.valid_from
             AND CAST(e.event_date AS DATE) <  p.valid_to
        JOIN dim_item i ON i.item_id = e.item_id
    """))

    # 7) sətir sayları
    for t in ["dim_date", "dim_person", "dim_item", "fact_borrow"]:
        n = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
        print(t, n)