FROM python:3.12-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml ./
COPY pipeline/pyproject.toml pipeline/
COPY pipeline/src pipeline/src
COPY backend/pyproject.toml backend/
COPY backend/src backend/src

RUN uv sync --no-dev

CMD ["uv", "run", "--package", "speech-translator-api", "uvicorn", "speech_translator_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
