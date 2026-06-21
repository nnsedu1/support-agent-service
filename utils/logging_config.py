from fastapi import concurrency
import logging
import json
from datetime import datetime
from sys import stdout

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
        }

        if hasattr(record, "request_id"):
            log_entry["request_id"] = record.request_id
        if hasattr(record, "method"):
            log_entry["method"] = record.method
        if hasattr(record, "path"):
            log_entry["path"] = record.path
        if hasattr(record, "status_code"):
            log_entry["status_code"] = record.status_code
        if hasattr(record, "duration"):
            log_entry["duration"] = record.duration
        
        return json.dumps(log_entry)

def setup_logging():
    logger = logging.getLogger("app")
    logger.setLevel(logging.INFO)

    # Create a StreamHandler that writes log messages to standard output (stdout)
    handler = logging.StreamHandler(stdout)
    # Set the custom JSONFormatter to output logs in structured JSON format
    handler.setFormatter(JSONFormatter())

    # Add the configured handler to the logger
    logger.addHandler(handler)
    return logger

app_logger = setup_logging()