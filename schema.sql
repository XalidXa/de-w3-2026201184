DROP TABLE IF EXISTS fact_borrow;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_person;
DROP TABLE IF EXISTS dim_item;

CREATE TABLE dim_date (
    date_key   INTEGER PRIMARY KEY,
    full_date  DATE NOT NULL UNIQUE,
    year_no    SMALLINT NOT NULL,
    month_no   SMALLINT NOT NULL CHECK (month_no BETWEEN 1 AND 12),
    day_no     SMALLINT NOT NULL,
    year_month VARCHAR NOT NULL
);

CREATE TABLE dim_person (
    person_key INTEGER PRIMARY KEY,
    person_id  INTEGER NOT NULL,
    name       VARCHAR NOT NULL,
    branch     VARCHAR NOT NULL,
    plan       VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to   DATE NOT NULL,
    is_current BOOLEAN NOT NULL,
    CHECK (valid_from < valid_to)
);

CREATE TABLE dim_item (
    item_key INTEGER PRIMARY KEY,
    item_id  INTEGER NOT NULL UNIQUE,
    title    VARCHAR NOT NULL,
    category VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price    DECIMAL(8,2) NOT NULL CHECK (price > 0)
);

CREATE TABLE fact_borrow (
    event_id   INTEGER PRIMARY KEY,
    date_key   INTEGER NOT NULL REFERENCES dim_date(date_key),
    person_key INTEGER NOT NULL REFERENCES dim_person(person_key),
    item_key   INTEGER NOT NULL REFERENCES dim_item(item_key),
    branch     VARCHAR NOT NULL,
    quantity   SMALLINT NOT NULL CHECK (quantity BETWEEN 1 AND 4),
    amount     DECIMAL(10,2) NOT NULL CHECK (amount > 0)
);