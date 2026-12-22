import os

import psycopg2
import requests
from psycopg2.extras import execute_values

try:
    from dotenv import load_dotenv

    load_dotenv()  # lokal ishga tushirganda .env ni o'qiydi
except ImportError:
    pass  # Docker ichida o'zgaruvchilar env_file orqali keladi

URL = "https://api.restcountries.com/countries/v5"
LIMIT = 100

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS countries (
    id         SERIAL PRIMARY KEY,
    code       VARCHAR(10),
    name       TEXT NOT NULL,
    region     TEXT,
    subregion  TEXT,
    population BIGINT,
    area_km2   NUMERIC,
    loaded_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

INSERT_SQL = """
INSERT INTO countries (code, name, region, subregion, population, area_km2)
VALUES %s
"""


def extract():
    headers = {"Authorization": f"Bearer {os.environ['API_KEY']}"}
    countries, offset = [], 0
    while True:
        response = requests.get(
            URL, headers=headers, params={"limit": LIMIT, "offset": offset}, timeout=30
        )
        response.raise_for_status()
        data = response.json()["data"]
        countries.extend(data["objects"])
        if not data["meta"]["more"] or not data["objects"]:
            return countries
        offset += len(data["objects"])


def transform(countries):
    return [
        (
            (c.get("codes") or {}).get("alpha_2"),
            c["names"]["common"],
            c.get("region"),
            c.get("subregion"),
            c.get("population"),
            (c.get("area") or {}).get("kilometers"),
        )
        for c in countries
    ]


def load(rows):
    # API bo'sh javob bersa, eski ma'lumot o'chib ketmasin
    if not rows:
        raise ValueError("API ma'lumot qaytarmadi")

    conn = psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    try:
        # bitta tranzaksiya: xato bo'lsa, eski ma'lumot saqlanib qoladi
        with conn, conn.cursor() as cur:
            cur.execute(CREATE_SQL)
            cur.execute("TRUNCATE TABLE countries RESTART IDENTITY")
            execute_values(cur, INSERT_SQL, rows)
    finally:
        conn.close()


if __name__ == "__main__":
    rows = transform(extract())
    load(rows)
    print(f"Yuklandi: {len(rows)} ta davlat")