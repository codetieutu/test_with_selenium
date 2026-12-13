import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
FILE_ROOT = "demo-store/index.html"
TEST_DATA_CSV = PROJECT_ROOT / "checkout_test_data.csv"
REPORT_DIR = PROJECT_ROOT / "reports"
SCREENSHOT_DIR = REPORT_DIR / "screenshots"

BASE_URL = (PROJECT_ROOT / FILE_ROOT).resolve().as_uri()


def is_headless():
    return (
        os.getenv("HEADLESS", "").strip().lower() in ("1", "true", "yes")
        or os.getenv("CI", "").strip().lower() == "true"
    )
