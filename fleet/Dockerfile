FROM python:3.14-slim

RUN pip install uv

WORKDIR /app

COPY fleet/pyproject.toml fleet/uv.lock ./

RUN uv sync --frozen

COPY fleet/ ./

CMD ["uv", "run", "main.py"]
