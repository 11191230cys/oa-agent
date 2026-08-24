import os
from typing import List, Dict, Optional
from infrastructure.config import settings


class VectorMemory:
    """基于Chroma的本地向量记忆"""

    def __init__(self):
        self._client = None
        self._collection = None
        self._embedder = None

    def _lazy_init(self):
        if self._collection is not None:
            return
        os.makedirs(settings.chroma_persist_dir, exist_ok=True)
        import chromadb
        from chromadb.config import Settings as ChromaSettings
        from infrastructure.llm.factory import get_embed_llm

        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        self._embedder = get_embed_llm()

    def add_documents(self, docs: List[Dict], user_id: str):
        """docs: [{"id":..., "content":..., "metadata":{...}}]"""
        self._lazy_init()
        ids = [d["id"] for d in docs]
        contents = [d["content"] for d in docs]
        embeddings = self._embedder.embed_documents(contents)
        metadatas = [{**d.get("metadata", {}), "user_id": str(user_id)} for d in docs]
        self._collection.upsert(
            ids=ids, embeddings=embeddings, documents=contents, metadatas=metadatas
        )

    def search(self, query: str, user_id: str, top_k: int = 5) -> List[Dict]:
        self._lazy_init()
        query_embedding = self._embedder.embed_query(query)
        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"user_id": str(user_id)},
        )
        if not results["ids"] or not results["ids"][0]:
            return []
        return [
            {"id": id_, "content": doc, "metadata": meta, "distance": dist}
            for id_, doc, meta, dist in zip(
                results["ids"][0], results["documents"][0],
                results["metadatas"][0], results["distances"][0],
            )
        ]

    def delete(self, doc_id: str):
        self._lazy_init()
        self._collection.delete(ids=[doc_id])


vector_memory = VectorMemory()
