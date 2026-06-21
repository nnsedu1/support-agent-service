from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import time
import uuid
from utils.logging_config import app_logger

app = FastAPI(title="Support Agent Service")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.time()

    # Attach request_id for logging
    request.state.request_id = request_id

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
            "duration": duration,
        }
    )

    return response


@app.get("/")
def root():
    return {"message": "Support Agent Service"}

@app.get("/status")
def status():
    return {"status": "ok"}