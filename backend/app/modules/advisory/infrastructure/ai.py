"""Gemini embeddings (gemini-embedding-2 at 768 dims, the food_knowledge_chunks column): FoodKeeper ingest and the
assistant's fallback search for a food that FoodKeeper does not name directly."""

from google.genai import types

from app.core import gemini
from app.core.config import settings
from app.modules.advisory.infrastructure.models import EMBEDDING_DIM


class GeminiEmbedder:
    def __init__(self, model: str) -> None:
        self._client = gemini.client()
        self._model = model
        self._config = types.EmbedContentConfig(output_dimensionality=EMBEDDING_DIM)

    async def _embed(self, texts: list[str]) -> list[list[float]]:
        # One Content per text: gemini-embedding-2 is multimodal and reads a list of plain strings as the parts of ONE
        # input, returning a single vector for the whole batch
        contents = [types.Content(parts=[types.Part(text=t)]) for t in texts]
        result = await self._client.aio.models.embed_content(model=self._model, contents=contents, config=self._config)  # type: ignore[arg-type]
        vectors = [list(e.values or []) for e in result.embeddings or []]
        if len(vectors) != len(texts):
            raise ValueError(f"Expected {len(texts)} embeddings, got {len(vectors)}")
        return vectors

    async def embed_query(self, text: str) -> list[float]:
        # gemini-embedding-2 takes the task as a text prefix instead of task_type
        return (await self._embed([f"task: search result | query: {text}"]))[0]

    async def embed_documents(self, docs: list[tuple[str, str]]) -> list[list[float]]:
        return await self._embed([f"title: {title} | text: {text}" for title, text in docs])


def get_embedder() -> GeminiEmbedder | None:
    return GeminiEmbedder(settings.gemini_embedding_model) if settings.gemini_api_key else None
