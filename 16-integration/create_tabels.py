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

# -------Prepare tables in Postgres III-------

with engine.begin() as conn:
    conn.execute(text("create schema if not exists quotes"))
    conn.execute(text("""
        create table if not exists quotes.symbols (
            symbol_sk serial primary key,
            symbol varchar(50),
            name varchar(150),
            type varchar(50),
            region varchar(100),
            market_open_local_time varchar(20),
            market_close_local_time varchar(20),
            timezone varchar(50),
            currency varchar(20)
        )
    """))


# ------- Prepare tables in Postgres IV ------

# this is not data it is just opening hours
with engine.begin() as conn:
    conn.execute(text("""
        insert into quotes.symbols
        values (default, 'MSFT', 'Microsoft Corporation', 'Equity',
                'United States', '09:30', '16:00', 'UTC-04', 'USD'),
               (default, 'TSLA', 'Tesla Inc', 'Equity',
                'United States', '09:30', '16:00', 'UTC-04', 'USD')
    """))

symbols = pd.read_sql("select * from quotes.symbols", engine)
print(symbols)


# ----- Prepare tables in Postgres V ------
with engine.begin() as conn:
    conn.execute(text("""
        create table if not exists quotes.prices (
            price_sk serial primary key,
            symbol_fk integer,
            timestamp_utc timestamp(0) without time zone,
            open numeric(30,4),
            high numeric(30,4),
            low numeric(30,4),
            close numeric(30,4),
            volume numeric(30,4),
            constraint fk_symbol foreign key (symbol_fk)
                references quotes.symbols (symbol_sk)
        )
    """))

