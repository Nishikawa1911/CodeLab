FROM python:3.12-slim-bookworm

WORKDIR /app

# Жүйелік тәуелділіктер: psycopg2 үшін libpq, ал студент кодын тексеру үшін
# (CODE_EXECUTION_BACKEND=subprocess) компиляторлар: C++ (g++), Java (JDK),
# C# (Mono: mcs + mono) және JavaScript (Node.js).
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libpq-dev \
    default-jdk-headless \
    mono-mcs \
    nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
