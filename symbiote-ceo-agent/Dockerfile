FROM python:3.11-slim-bullseye

WORKDIR /app

# Install system dependencies for Ollama (if any specific ones are needed for its client)
# and other potential tools. For now, assuming basic Python environment is enough.
RUN apt-get update && apt-get install -y \
    git \
    curl \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Upgrade sqlite3 to >= 3.35.0 for Chroma compatibility
RUN apt-get update && apt-get install -y \
    build-essential \
    wget \
    --no-install-recommends && \
    wget https://www.sqlite.org/2023/sqlite-autoconf-3420000.tar.gz && \
    tar xzf sqlite-autoconf-3420000.tar.gz && \
    cd sqlite-autoconf-3420000 && \
    ./configure --prefix=/usr/local && \
    make && \
    make install && \
    cd .. && \
    rm -rf sqlite-autoconf-3420000* && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose a port if you plan to add a web dashboard later
# EXPOSE 8000

CMD ["python", "main.py"]
