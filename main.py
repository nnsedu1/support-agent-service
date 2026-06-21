from fastapi import requests
from anyio import from_thread
from fastapi import FastAPI, Request
from fastapi import Depends
import time
import uuid
from utils.logging_config import app_logger

from routers import root, status

app = FastAPI(title="Support Agent Service")

request_count = 0

def get_request_id(request: Request) -> str:
    return request.state.request_id

@app.middleware("http")
async def log_requests(request: Request, call_next):
    global request_count
    request_id = str(uuid.uuid4())
    start_time = time.time()

    # Attach request_id for logging
    request.state.request_id = request_id
    request_count +=1

    response = await call_next(request)

    duration = time.time() - start_time

    # Log each request
    app_logger.info(
        f"Request processed: {request.method} {request.url.path}",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration": round(duration, 4),
        }
    )

    return response

def add_request_id_header(request_id: str):
    app_logger.info(f"Request ID from dependency: {request_id}")
    return request_id

@app.get("/debug-request-id")
def debug_request_id(request_id: str = Depends(get_request_id)):
    return {"request_id": request_id}

# Include Routers
app.include_router(root.router)
app.include_router(status.router)

@app.get("/health")
def health():
    return {
        "health": "ok",
        "version": "0.1.0",
        "request_count": request_count,
    }