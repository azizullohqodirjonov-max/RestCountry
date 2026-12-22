# Countries ETL

RestCountries API'dan barcha davlatlarni olib, PostgreSQL'ga yuklaydi.
Har safar yuklashda eski ma'lumot o'chirilib, yangisi yoziladi.
Airflow (Docker) har kuni avtomatik ishga tushiradi.

## Ishga tushirish

1. `.env.example` dan `.env` yarating va qiymatlarni to'ldiring.
2. `docker compose up -d`
3. http://localhost:8080 da `countries_etl` DAG'ini yoqing va Trigger bosing.

## Tuzilma

- `scripts/main.py` — ETL kodi (extract, transform, load)
- `dags/etl.py` — Airflow DAG
- `Docker-compose.yaml` — Airflow va uning bazasi