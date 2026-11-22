"""Load USDA FoodData Central (Foundation Foods + SR Legacy, public domain) into nutrition_foods for the kitchen
assistant's nutrition answers. Downloads the two zips (~14 MB) into backend/data/fooddata/ when they are missing.
Re-running replaces the table. No embeddings: the assistant searches names with pg_trgm.

Run from backend/:  uv run python -m scripts.ingest_fooddata
"""

import asyncio

import httpx
from sqlalchemy import delete, func, select

from app.core.db import SessionLocal, engine
from app.modules.advisory.infrastructure import fooddata
from app.modules.advisory.infrastructure.models import NutritionFood

BATCH = 1000


async def download() -> None:
    fooddata.DIR.mkdir(parents=True, exist_ok=True)
    async with httpx.AsyncClient(timeout=300, follow_redirects=True, headers={"User-Agent": "SmartFoodGuardian/0.1 (food inventory app)"}) as http:
        for name in fooddata.DATASETS:
            target = fooddata.DIR / name
            if target.exists():
                continue
            print(f"Downloading {name}")
            r = await http.get(fooddata.DOWNLOAD_BASE + name)
            r.raise_for_status()
            target.write_bytes(r.content)


async def main() -> None:
    await download()
    rows = [row for name, key in fooddata.DATASETS.items() for row in fooddata.read(fooddata.DIR / name, key)]
    print(f"Parsed {len(rows)} foods")
    async with SessionLocal() as session:
        await session.execute(delete(NutritionFood))
        for start in range(0, len(rows), BATCH):
            session.add_all(NutritionFood(**r) for r in rows[start : start + BATCH])
            await session.flush()
        await session.commit()
        print(f"Stored {await session.scalar(select(func.count()).select_from(NutritionFood))} foods")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
