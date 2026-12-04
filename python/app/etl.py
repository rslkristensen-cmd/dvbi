import os

import pandas as pd
import requests
from sqlalchemy import URL, create_engine

# Extract: the newest Microsoft prices from Alpha Vantage
url = "https://alpha-vantage.p.rapidapi.com/query"
params = {
    "function": "TIME_SERIES_INTRADAY",
    "symbol": "MSFT",
    "interval": "1min",
    "outputsize": "compact",
}
headers = {
    "x-rapidapi-key": os.environ["RAPIDAPI_KEY"],
    "x-rapidapi-host": "alpha-vantage.p.rapidapi.com",
}
response = requests.get(url, params=params, headers=headers)
data = response.json()

# Transform: a data frame with the times in UTC
prices = data["Time Series (1min)"]
df = pd.DataFrame.from_dict(prices, orient="index", dtype=float)
df.columns = ["open", "high", "low", "close", "volume"]
df.index = (
    pd.to_datetime(df.index)
    .tz_localize("America/New_York")
    .tz_convert("UTC")
    .tz_localize(None)
)
df.index.name = "timestamp"
df = df.reset_index()

# Load: add the rows to the table intg2.prices
db_url = URL.create(
    "postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host="postgres",
    port=5432,
    database="postgres",
)
engine = create_engine(db_url)
df.to_sql("prices", engine, schema="intg2",
          if_exists="append", index=False)
print(f"Loaded {len(df)} prices into intg2.prices")