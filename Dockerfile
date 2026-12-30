FROM python:3.14-slim

WORKDIR /srv
ENV PYTHONUNBUFFERED=1 \
    HF_HOME=/models \
    VECTOR_DB_PATH=/index

# The CPU build of torch avoids several GB of CUDA libraries.
RUN pip install --no-cache-dir torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN useradd --create-home app && mkdir -p /models /index && chown app /models /index
USER app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15m \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')"]

# One worker: conversations and rate limits live in process memory.
# Port 8000 is reachable only through Caddy, so its forwarded client address is trusted.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
