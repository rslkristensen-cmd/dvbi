import os

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html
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

query = """
    select s.symbol, s.name, p.timestamp_utc, p.close
    from quotes.prices p
    join quotes.symbols s on p.symbol_fk = s.symbol_sk
    order by p.timestamp_utc
"""
WINDOWS = {"1d": 1, "7d": 7, "all": None}


# The same look for every chart, as in Martin's apps
def style_chart(fig):
    fig.update_layout(
        height=350,
        margin={"l": 40, "r": 10, "t": 10, "b": 30},
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#eee", zeroline=False)
    return fig


app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H4("Stock prices", className="my-2"),
            html.P("The close price every 15 minutes, from quotes.prices",
                   className="small text-muted mb-0"),
        ], md=6),
        dbc.Col([
            html.Label("Stock", className="small text-muted mb-0"),
            dcc.Dropdown(id="stock-dd",
                         options=[{"label": "Microsoft (MSFT)", "value": "MSFT"},
                                  {"label": "Tesla (TSLA)", "value": "TSLA"}],
                         value="MSFT", clearable=False),
        ], md=3),
        dbc.Col([
            html.Label("Time window", className="small text-muted mb-0"),
            dcc.Dropdown(id="window-dd",
                         options=[{"label": "Last day", "value": "1d"},
                                  {"label": "Last week", "value": "7d"},
                                  {"label": "All prices", "value": "all"}],
                         value="7d", clearable=False),
        ], md=3),
    ], className="align-items-end g-3"),
    html.Hr(className="my-2"),
    dbc.Card(dbc.CardBody([
        html.Div(id="stock-name", className="small text-muted"),
        html.H3(id="stock-price", className="mb-0"),
        html.Div(id="stock-time", className="small text-muted"),
        dcc.Graph(id="stock-graph", config={"displayModeBar": False}),
    ])),
    dcc.Interval(id="timer", interval=60 * 1000),
], fluid=True)


# The card of the chosen stock: its name, its newest price and the chart
@callback(
    Output("stock-name", "children"),
    Output("stock-price", "children"),
    Output("stock-time", "children"),
    Output("stock-graph", "figure"),
    Input("timer", "n_intervals"),
    Input("stock-dd", "value"),
    Input("window-dd", "value"),
)
def update_card(n, symbol, window):
    prices = pd.read_sql(query, engine)
    d = prices[prices["symbol"] == symbol]
    if d.empty:
        return symbol, "–", "No prices yet", style_chart(px.line())
    days = WINDOWS[window]
    if days is not None:
        cutoff = d["timestamp_utc"].max() - pd.Timedelta(days=days)
        d = d[d["timestamp_utc"] > cutoff]
    newest = d.iloc[-1]
    name = f"{newest['name']} ({symbol})"
    price = f"{newest['close']:,.2f} USD"
    time = newest["timestamp_utc"].strftime("Newest price: %Y-%m-%d %H:%M UTC")
    fig = px.line(d, x="timestamp_utc", y="close",
                  labels={"timestamp_utc": "Time (UTC)", "close": "Close (USD)"},
                  color_discrete_sequence=["#2a78d6"])
    return name, price, time, style_chart(fig)


app.run()