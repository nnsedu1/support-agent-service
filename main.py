from fastapi import FastAPI, Request, Depends
import time
import uuid
from utils.logging_config import app_logger
# pyrefly: ignore [missing-import]
from exceptions.handlers import register_exception_handlers
from exceptions.errors import NotFoundError, ValidationError, ServiceUnavailableError

from routers import root, status

app = FastAPI(title="Support Agent Service")
register_exception_handlers(app)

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

# Demo routes — test each error type
@app.get("/demo/not-found/{item_id}")
def demo_not_found(item_id: int):
    raise NotFoundError(resource="Item", identifier=item_id)


@app.get("/demo/validation-error")
def demo_validation_error():
    raise ValidationError("Field 'priority' must be between 1 and 5.")


@app.get("/demo/service-unavailable")
def demo_service_unavailable():
    raise ServiceUnavailableError("ticket-store")


@app.get("/demo/unhandled")
def demo_unhandled():
    raise RuntimeError("Something broke internally.")
