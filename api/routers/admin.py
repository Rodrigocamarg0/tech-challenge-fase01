from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status

from api.config import get_settings
from api.dependencies import get_current_admin

router = APIRouter(prefix="/api/v1/scraping", tags=["admin"])


@router.post("/trigger")
def trigger_scraping(_: str = Depends(get_current_admin)):
    settings = get_settings()
    output = settings.books_csv_path
    script_path = Path("scripts") / "scrape_books.py"
    if not script_path.exists():
        raise HTTPException(status_code=500, detail="Scraper script not found")

    cmd = [
        sys.executable,
        str(script_path),
        "--output",
        str(output),
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scraper failed: {exc.stderr.decode() if exc.stderr else exc}",
        )

    return {"message": "Scraper triggered", "output_path": str(output)}
