import os
from datetime import datetime

import pandas as pd
import requests
from sqlalchemy import URL, create_engine

db_url = URL.create(
    "postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host="postgres",
    port=5432,
    database="postgres",
)
engine = create_engine(db_url)

url = "https://alpha-vantage.p.rapidapi.com/query"
headers = {
    "x-rapidapi-key": os.environ["RAPIDAPI_KEY"],
    "x-rapidapi-host": "alpha-vantage.p.rapidapi.com",
}

symbols = pd.read_sql("select symbol_sk, symbol from quotes.symbols", engine)

for symbol_sk, symbol in symbols.itertuples(index=False):
    # Extract: the newest prices of the symbol
    params = {
        "function": "TIME_SERIES_INTRADAY",
        "symbol": symbol,
        "interval": "15min",
        "outputsize": "compact",
    }
    response = requests.get(url, params=params, headers=headers)
    data = response.json()
    # Transform: a data frame with the times in UTC
    prices = data["Time Series (15min)"]
    df = pd.DataFrame.from_dict(prices, orient="index", dtype=float)
    df.columns = ["open", "high", "low", "close", "volume"]
    df.index = (
        pd.to_datetime(df.index)
        .tz_localize("America/New_York")
        .tz_convert("UTC")
        .tz_localize(None)
    )
    df.index.name = "timestamp_utc"
    df = df.reset_index()
    df["symbol_fk"] = symbol_sk
    # Keep only the prices that are not in the table yet
    sql = f"select timestamp_utc from quotes.prices where symbol_fk = {symbol_sk}"
    in_table = pd.read_sql(sql, engine)
    df = df[~df["timestamp_utc"].isin(in_table["timestamp_utc"])]
    # Load: add the new prices to quotes.prices
    df.to_sql("prices", engine, schema="quotes", if_exists="append", index=False)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"{now}: {symbol}, new prices: {len(df)}")
