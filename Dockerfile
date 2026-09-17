FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml ./
COPY src ./src

RUN python -m pip install --upgrade pip \
    && python -m pip install .

COPY . .

EXPOSE 8000
EXPOSE 8501

CMD ["python", "-m", "uvicorn", "quantportfolio.api.app:app", "--host", "0.0.0.0", "--port", "8000"]