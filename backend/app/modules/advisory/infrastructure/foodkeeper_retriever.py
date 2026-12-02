"""USDA FoodKeeper as a LangChain retriever (2026-12-01): the pgvector search over the FoodKeeper chunks
(food_knowledge_chunks, multilingual Gemini embeddings), for a food the name tables do not know ("mướp đắng"). It
implements the application's Retriever port, so the assistant cites what it returns like any other source."""

from typing import Any

from langchain_core.callbacks import (
    AsyncCallbackManagerForRetrieverRun,
    CallbackManagerForRetrieverRun,
)
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from pydantic import ConfigDict

from app.modules.advisory.domain.assistant import Cited
from app.modules.advisory.domain.rag import MIN_SIMILARITY


class FoodKeeperRetriever(BaseRetriever):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    advisory: Any  # AdvisoryRepository: search(vector, k) over the FoodKeeper chunks
    embedder: Any  # Embedder: embed_query(text)
    k: int = 2
    min_similarity: float = MIN_SIMILARITY  # below it a chunk is not about this food

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> list[Document]:
        raise NotImplementedError("async only: the database session is async")

    async def _aget_relevant_documents(self, query: str, *, run_manager: AsyncCallbackManagerForRetrieverRun) -> list[Document]:
        hits = await self.advisory.search(await self.embedder.embed_query(query), self.k)
        return [
            Document(
                page_content=s.content,
                metadata={
                    "ref": s.chunk_id,
                    "title": s.title,
                    "similarity": s.similarity,
                },
            )
            for s in hits
            if s.similarity >= self.min_similarity and s.chunk_id.startswith("foodkeeper")
        ]

    async def search(self, query: str) -> list[Cited]:
        docs = await self.ainvoke(query)
        return [Cited("foodkeeper", d.metadata["ref"], d.metadata["title"], d.page_content) for d in docs]
