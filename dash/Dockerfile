# Start from the same image as the dash container in Docker I
FROM astral/uv:python3.14-trixie-slim

# Install the Python packages of the Dash app
RUN uv pip install --system \
    dash \
    dash-bootstrap-components \
    pandas \
    sqlalchemy \
    "psycopg[binary]"