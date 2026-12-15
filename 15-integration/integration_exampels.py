import os
 
import pandas as pd
import requests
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

print(pd.read_sql("select current_user, current_database()", engine))


# Insert four departments
with engine.begin() as conn:
    conn.execute(text("""
        insert into intg1.department
        values (default, 'Computer Science', 'Aarhus C'),
               (default, 'Economics and Business Economics', 'Aarhus V'),
               (default, 'Law', 'Aarhus C'),
               (default, 'Medicine', 'Aarhus C')
    """))

df = pd.DataFrame({
    "department_name": ["Education", "Chemistry"],
    "department_location": ["Aarhus N", "Aarhus C"],
})
# adds the data frame's rows to the table intg1.department, matching the columns by name, without the row numbers.
df.to_sql(
    "department",
    engine,
    schema="intg1",
    if_exists="append",
    index=False,
)

# ------Excercise--------
#From Python on the droplet, do the following in your Postgres server (i.e. the Postgres server running in your postgres container):
# In the intg1 schema, create a table called students with the following columns:
# student_id: an autoincrementing integer column holding the primary key
# student_name: a varchar column where each entry can hold a maximum of 255 characters
# department_code: an integer column
# Insert two students into the students table with an insert statement (conn.execute)
# Insert two students into the students table from a data frame (df.to_sql)
# Use pd.read_sql to fetch the students data from Postgres and confirm that your inserts were successful

with engine.begin() as conn:
    conn.execute(text("create schema if not exists intg1"))
    conn.execute(text("""
        create table if not exists intg1.student (
            student_id serial primary key,
            student_name varchar(255),
            department_code integer
        )
    """))

# -------- ALTERNATIVE WAY TO ADD 1: conn.execute ---------- # 
with engine.begin() as conn:
    conn.execute(text("""
        insert into intg1.student
        values (default, 'Mark', 1),
               (default, 'Emil', 2)
    """))
# -------- ALTERNATIVE WAY TO ADD 2: df.to_sql ---------- # 
df = pd.DataFrame({
    "student_name": ["Sofia", "Kristina"],
    "department_code": [3, 4],
})
df.to_sql(
    "student",
    engine,
    schema="intg1",
    if_exists="append",
    index=False,
)

df.to_sql("students", engine, schema="intg1", if_exists="append", index=False)

# PRINT THE WHOLE TABLE
student = pd.read_sql("select * from intg1.student", engine)
print(student)

# THE SOLUTION TO THE EXERCISE ABOVE
with engine.begin() as conn:
    conn.execute(text("""
        create table if not exists intg1.students (
            student_id serial primary key,
            student_name varchar(255),
            department_code integer
        )
    """))
    conn.execute(text("""
        insert into intg1.students
        values (default, 'Anna Jensen', 1),
               (default, 'Mads Nielsen', 2)
    """))

df = pd.DataFrame({
    "student_name": ["Sofie Hansen", "Emil Larsen"],
    "department_code": [3, 4],
})
df.to_sql("students", engine, schema="intg1", if_exists="append", index=False)

students = pd.read_sql("select * from intg1.students", engine)
print(students)
# -----------------------------------------

# ETL with Python

load_dotenv(override=True)
rapidapi_key = os.environ["RAPIDAPI_KEY"]

url = "https://alpha-vantage.p.rapidapi.com/query"
params = {"function": "SYMBOL_SEARCH", "keywords": "Microsoft"}
headers = {
    "x-rapidapi-key": rapidapi_key,
    "x-rapidapi-host": "alpha-vantage.p.rapidapi.com",
}

response = requests.get(url, params=params, headers=headers)
symbols = response.json()

matches = pd.DataFrame(symbols["bestMatches"])
print(matches[["1. symbol", "2. name", "4. region"]])

# -----------------------------------------

# Extract with Python

params = {
    "function": "TIME_SERIES_INTRADAY",
    "symbol": "MSFT",
    "interval": "1min",
    "outputsize": "compact",
}

response = requests.get(url, params=params, headers=headers)
data = response.json()

print(data.keys())
for key, value in data["Meta Data"].items():
    print(f"{key}: {value}")



# --------Excercise -------------
# Using the “Alpha Vantage” API: Search for another stock (preferably given in the “UTC-04” timezone – which corresponds 
# to the “US/Eastern” timezone) and find its symbol. Then request its intraday data with an interval of 60 minutes, 
# and print the keys and values of "Meta Data" in a loop, as on slide 17 Hide answer

# An example: Tesla, symbol TSLA (United States, UTC-04). In Positron on the droplet, after the code of slide 16:

params = {"function": "SYMBOL_SEARCH", "keywords": "Tesla"}
response = requests.get(url, params=params, headers=headers)
symbols = response.json()
matches = pd.DataFrame(symbols["bestMatches"])
print(matches[["1. symbol", "2. name", "4. region", "7. timezone"]])

params = {
    "function": "TIME_SERIES_INTRADAY",
    "symbol": "TSLA",
    "interval": "60min",
    "outputsize": "compact",
}
response = requests.get(url, params=params, headers=headers)
data = response.json()
for key, value in data["Meta Data"].items():
    print(f"{key}: {value}")






# -----Transform with Python I - from JSON to a data frame-------

prices = data["Time Series (1min)"]
df = pd.DataFrame.from_dict(prices, orient="index", dtype=float)
df.columns = ["open", "high", "low", "close", "volume"]

# ----- Transform with Python II - from New York time to UTC-----

df.index = (
    pd.to_datetime(df.index)
    .tz_localize("America/New_York")
    .tz_convert("UTC")
    .tz_localize(None)
)
df.index.name = "timestamp"
df = df.reset_index()

print(df.head())




# ------ Creating the Postgres table ---------

with engine.begin() as conn:
    conn.execute(text("create schema if not exists intg2"))
    conn.execute(text("""
        create table if not exists intg2.prices (
            id serial primary key,
            timestamp timestamp(0) without time zone,
            open numeric(30,4),
            high numeric(30,4),
            low numeric(30,4),
            close numeric(30,4),
            volume numeric(30,4)
        )
    """))