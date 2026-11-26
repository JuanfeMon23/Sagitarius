"""Write the OpenAPI contract to backend/openapi.json.

Run from backend/: PYTHONPATH=. uv run python scripts/export_openapi.py
"""

import json
from pathlib import Path

from app.main import app

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "openapi.json"


def main() -> None:
    OUTPUT_PATH.write_text(
        json.dumps(app.openapi(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"OpenAPI exportado a {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
