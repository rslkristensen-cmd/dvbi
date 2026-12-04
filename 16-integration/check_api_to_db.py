import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

load_dotenv("/root/dvbi/postgres/.env", override=True)

db_url = URL.create(
    "postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host="localhost",
    port=5432,
    database="postgres",
)
engine = create_engine(db_url)

with engine.begin() as conn:
    conn.execute(text("""
        delete from quotes.prices
        where price_sk = (select price_sk
                          from quotes.prices
                          where symbol_fk = 1
                          order by timestamp_utc desc
                          limit 1)
    """))

newest = """
    select price_sk, timestamp_utc, close
    from quotes.prices
    where symbol_fk = 1
    order by timestamp_utc desc
    limit 5
"""
print(pd.read_sql(newest, engine))


# ---- Deleting 10 rows: Test the Dash app ------
with engine.begin() as conn:
    conn.execute(text("""
        delete from quotes.prices
        where price_sk in (select price_sk
                           from quotes.prices
                           where symbol_fk = 1
                           order by timestamp_utc desc
                           limit 10)
    """))