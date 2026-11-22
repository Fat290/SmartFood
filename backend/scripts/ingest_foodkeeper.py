"""Load USDA FoodKeeper (backend/data/foodkeeper.json, CC0) into food_knowledge_chunks for RAG, with gemini-embedding-2
vectors (768 dims). Re-running replaces the previous FoodKeeper chunks. Also prints which catalogue food maps to
which FoodKeeper record, so the shelf-life mapping can be checked by eye.

Run from backend/:  uv run python -m scripts.ingest_foodkeeper
Needs GEMINI_API_KEY in .env. Every record is one embed request; the free tier allows 100 a minute, so batches
of 90 are spaced a minute apart (about 8 minutes for the 661 records of data v128), and a 429 is retried.
"""

import asyncio

from google.genai.errors import ClientError
from sqlalchemy import select

from app.core.db import SessionLocal, engine
from app.modules.advisory.domain.shelf_life import describe, match_record
from app.modules.advisory.infrastructure import ai, foodkeeper
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.models import FoodItem

BATCH = 90  # under the free tier's 100 embed requests per minute
PAUSE_SECONDS = 62


async def embed_with_retry(embedder: ai.GeminiEmbedder, texts: list[tuple[str, str]]) -> list[list[float]]:
    for attempt in range(4):
        try:
            return await embedder.embed_documents(texts)
        except ClientError as exc:
            if exc.code != 429 or attempt == 3:
                raise
            print("Rate limited, waiting a minute")
            await asyncio.sleep(PAUSE_SECONDS)
    raise AssertionError("unreachable")


async def main() -> None:
    records = list(foodkeeper.records())
    if not records:
        raise SystemExit(f"No FoodKeeper data at {foodkeeper.PATH}: download it from catalog.data.gov/dataset/fsis-foodkeeper-data")
    embedder = ai.get_embedder()
    if embedder is None:
        raise SystemExit("GEMINI_API_KEY is empty in backend/.env")
    async with SessionLocal() as session:
        foods = (await session.scalars(select(FoodItem))).all()
        owner = {}
        print("Catalogue food -> FoodKeeper record (zones with data):")
        for f in foods:
            r = match_record(f.name, records)
            print(f"  {f.name:<14} -> {f'{r.name} ({r.subtitle})' if r and r.subtitle else (r.name if r else 'NO MATCH')}"
                  f"{'  ' + ', '.join(f'{z} {w.label}' for z, w in r.windows.items()) if r else ''}")
            if r:
                owner[r.id] = f.id
        chunks = []
        for start in range(0, len(records), BATCH):
            part = records[start : start + BATCH]
            texts = [(r.name, describe(r)) for r in part]
            if start:
                await asyncio.sleep(PAUSE_SECONDS)
            vectors = await embed_with_retry(embedder, texts)
            chunks += [
                {"food_item_id": owner.get(r.id), "title": r.name + (f" ({r.subtitle})" if r.subtitle else ""),
                 "source_ref": f"foodkeeper:{r.id}", "content": text, "embedding": vec}
                for r, (_, text), vec in zip(part, texts, vectors, strict=True)
            ]
            print(f"Embedded {len(chunks)}/{len(records)}")
        repo = SqlAdvisoryRepository(session)
        await repo.replace_chunks("foodkeeper:", chunks)
        await repo.commit()
    await engine.dispose()
    print(f"Stored {len(chunks)} FoodKeeper chunks")


if __name__ == "__main__":
    asyncio.run(main())
