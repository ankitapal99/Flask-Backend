FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for building psycopg2 if needed (slim image might need them,
# but psycopg2-binary doesn't strictly need them, it's precompiled. Just in case, keeping it clean.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

ENV FLASK_APP=app.py

CMD ["python", "app.py"]
