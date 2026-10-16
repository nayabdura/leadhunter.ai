import os
from typing import Dict, List
from fastapi import APIRouter, HTTPException, Query
from app.core.logger import LOGS_DIR

router = APIRouter()

LOG_FILES = ["browser.log", "backend.log", "scraper.log", "errors.log"]


@router.get("/")
async def list_available_logs():
    """List available log files and their sizes."""
    info = []
    for log_name in LOG_FILES:
        filepath = os.path.join(LOGS_DIR, log_name)
        size_bytes = os.path.getsize(filepath) if os.path.exists(filepath) else 0
        info.append({"filename": log_name, "size_bytes": size_bytes})
    return {"logs": info}


@router.get("/{filename}")
async def read_log_file(
    filename: str,
    lines: int = Query(100, ge=1, le=1000, description="Number of recent log lines to tail"),
):
    """Read recent tail lines from a target log file."""
    if filename not in LOG_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid log filename. Allowed log files: {LOG_FILES}",
        )

    filepath = os.path.join(LOGS_DIR, filename)
    if not os.path.exists(filepath):
        return {"filename": filename, "lines": []}

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
            tail_lines = [line.strip() for line in all_lines[-lines:]]
            return {"filename": filename, "total_lines": len(all_lines), "lines": tail_lines}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read log file: {str(e)}")
