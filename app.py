import time
import uuid
import logging
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

EMAIL = "22f3002821@ds.study.iitm.ac.in"

app = FastAPI()

# -----------------------------
# Startup Time
# -----------------------------
START_TIME = time.time()

# -----------------------------
# Prometheus Counter
# -----------------------------
HTTP_REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

# -----------------------------
# Log Storage
# -----------------------------
LOGS = deque(maxlen=1000)

logger = logging.getLogger("app")
logger.setLevel(logging.INFO)

# -----------------------------
# Middleware
# -----------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):

    request_id = str(uuid.uuid4())

    HTTP_REQUESTS.inc()

    response = await call_next(request)

    entry = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    }

    LOGS.append(entry)

    logger.info(entry)

    response.headers["X-Request-ID"] = request_id

    return response


# -----------------------------
# Work Endpoint
# -----------------------------
@app.get("/work")
def work(n: int = 1):

    # simulate work
    total = 0
    for i in range(n):
        total += i

    return {
        "email": EMAIL,
        "done": n
    }


# -----------------------------
# Metrics Endpoint
# -----------------------------
@app.get("/metrics")
def metrics():

    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


# -----------------------------
# Health Check
# -----------------------------
@app.get("/healthz")
def health():

    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


# -----------------------------
# Tail Logs
# -----------------------------
@app.get("/logs/tail")
def tail(limit: int = 10):

    limit = max(0, min(limit, len(LOGS)))

    return list(LOGS)[-limit:]