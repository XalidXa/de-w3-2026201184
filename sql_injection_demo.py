from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///kitabxana.duckdb")


def search_unsafe(branch):
    # ZEIF: istifadeci girisi birbasa SQL setrine yapisdirilir
    sql = f"SELECT person_id, name, branch FROM dim_person WHERE branch = '{branch}'"
    print("   icra olunan SQL:", sql)
    with engine.connect() as c:
        return c.exec_driver_sql(sql).fetchall()


def search_safe(branch):
    # DUZGUN: parametrli sorgu, giris ayrica gonderilir
    sql = "SELECT person_id, name, branch FROM dim_person WHERE branch = :b"
    print("   icra olunan SQL:", sql, "| b =", repr(branch))
    with engine.connect() as c:
        return c.execute(text(sql), {"b": branch}).fetchall()


with engine.connect() as c:
    total = c.execute(text("SELECT COUNT(*) FROM dim_person")).scalar()
    normal = c.execute(text("SELECT branch FROM dim_person LIMIT 1")).scalar()

attack = "' OR '1'='1"
print(f"dim_person-da cemi {total} setir var.\n")

print(f"1) Zeif funksiya, normal giris ({normal}):")
print("   netice:", len(search_unsafe(normal)), "setir\n")

print(f"2) Zeif funksiya, HUCUM ({attack}):")
print("   netice:", len(search_unsafe(attack)), "setir  <-- butun cedvel sizdi!\n")

print(f"3) Parametrli funksiya, eyni HUCUM ({attack}):")
print("   netice:", len(search_safe(attack)), "setir  <-- hucum islemir\n")

print(f"4) Parametrli funksiya, normal giris ({normal}):")
print("   netice:", len(search_safe(normal)), "setir")
