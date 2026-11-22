"""Write the FastAPI OpenAPI schema to frontend/openapi.json, the input of `pnpm gen:api` (CLAUDE.md rule 2).

Run from backend/:  uv run python -m scripts.export_openapi
"""

import json
from pathlib import Path

from app.main import app

TARGET = Path(__file__).resolve().parents[2] / "frontend" / "openapi.json"


def main() -> None:
    TARGET.write_text(json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET} ({len(app.openapi()['paths'])} paths)")


if __name__ == "__main__":
    main()
