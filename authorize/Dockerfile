FROM python:3.14-slim

RUN pip install uv

WORKDIR /app

COPY authorize/ ./

RUN uv sync

CMD ["uv", "run", "main.py"]
