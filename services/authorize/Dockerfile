FROM python:3.14-slim

RUN pip install uv

WORKDIR /app

COPY pyproject.toml ./

RUN uv sync

COPY . .

CMD ["uv", "run", "main.py"]
