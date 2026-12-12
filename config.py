from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
FILE_ROOT = "demo-store/index.html"

BASE_URL = (PROJECT_ROOT / FILE_ROOT).resolve().as_uri()
print(BASE_URL)