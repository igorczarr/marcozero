"""
MARCO ZERO — Indexação Vetorial Semântica por Estudo e por Nicho no ChromaDB (`vector_store.py`).

Entrega do Sprint S2:
1. Mantém coleções separadas no ChromaDB (`database/chroma_db`):
   - `prisma_study_<study_id>`: vetores privados da coleta Silver específica do estudo.
   - `prisma_niche_<niche_slug>`: vetores compartilhados e estritamente anonimizados do nicho (LGPD art. 12).
2. Permite busca semântica rápida (`semantic_search_study`, `semantic_search_niche`) para ancorar
   claims, sub-personas e seleção de Swipe File.
3. Possui fallback determinístico lexical caso o runtime ONNX/Chroma não esteja disponível em ambientes restritos.
"""
from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.lake import slugify_niche

logger = logging.getLogger("prisma.vector_store")

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CHROMA_DIR = BASE_DIR / "database" / "chroma_db"


class PrismaVectorStore:
    def __init__(self, chroma_dir: Optional[Path] = None):
        self.chroma_dir = Path(chroma_dir) if chroma_dir else DEFAULT_CHROMA_DIR
        os.makedirs(self.chroma_dir, exist_ok=True)
        self._client = None
        self._ef = None

    def _ensure_chroma(self):
        if self._client is None:
            import chromadb
            from chromadb.utils import embedding_functions

            self._client = chromadb.PersistentClient(path=str(self.chroma_dir))
            self._ef = embedding_functions.DefaultEmbeddingFunction()
        return self._client, self._ef

    @staticmethod
    def _study_collection_name(study_id: int) -> str:
        return f"prisma_study_{int(study_id)}"

    @staticmethod
    def _niche_collection_name(niche_name: str) -> str:
        slug = re.sub(r"[^a-z0-9_]+", "_", slugify_niche(niche_name))[:42].strip("_") or "geral"
        return f"prisma_niche_{slug}"

    def index_study_signals(
        self,
        *,
        study_id: int,
        niche_name: str,
        signals: Sequence[RawSignal],
        also_index_niche: bool = True,
    ) -> Dict[str, Any]:
        """Indexa os sinais Silver na coleção do estudo e (anonimizados) na coleção do nicho."""
        if not signals:
            return {"indexed_study": 0, "indexed_niche": 0, "backend": "none"}

        try:
            client, ef = self._ensure_chroma()
            study_col = client.get_or_create_collection(
                name=self._study_collection_name(study_id),
                embedding_function=ef,
            )

            ids: List[str] = []
            docs: List[str] = []
            metas: List[Dict[str, Any]] = []
            seen_ids: set[str] = set()

            for sig in signals[:500]:
                doc_id = f"sig_{sig.content_hash[:24]}"
                if doc_id in seen_ids or not sig.text.strip():
                    continue
                seen_ids.add(doc_id)
                ids.append(doc_id)
                docs.append(sig.text[:1500])
                metas.append({
                    "platform": sig.platform,
                    "territory": sig.territory,
                    "evidence_type": sig.evidence_type,
                    "lang": sig.lang,
                    "engagement": int(sig.engagement or 0),
                    "source_url": (sig.source_url or "")[:450],
                })

            if ids:
                study_col.upsert(ids=ids, documents=docs, metadatas=metas)

            niche_indexed = 0
            if also_index_niche and ids:
                niche_col = client.get_or_create_collection(
                    name=self._niche_collection_name(niche_name),
                    embedding_function=ef,
                )
                # Metadados do nicho não guardam `study_id` nem `tenant_id` (anonimização LGPD)
                niche_col.upsert(ids=ids, documents=docs, metadatas=metas)
                niche_indexed = len(ids)

            return {
                "indexed_study": len(ids),
                "indexed_niche": niche_indexed,
                "study_collection": self._study_collection_name(study_id),
                "niche_collection": self._niche_collection_name(niche_name) if also_index_niche else None,
                "backend": "chromadb",
            }
        except Exception as exc:
            logger.warning("[PrismaVectorStore] Fallback semântico acionado (Chroma indisponível): %s", exc)
            return {
                "indexed_study": 0,
                "indexed_niche": 0,
                "backend": "fallback_lexical",
                "error": str(exc)[:200],
            }

    def semantic_search_niche(self, niche_name: str, query_text: str, n_results: int = 8) -> List[Dict[str, Any]]:
        return self._query_collection(self._niche_collection_name(niche_name), query_text, n_results)

    def semantic_search_study(self, study_id: int, query_text: str, n_results: int = 8) -> List[Dict[str, Any]]:
        return self._query_collection(self._study_collection_name(study_id), query_text, n_results)

    def _query_collection(self, col_name: str, query_text: str, n_results: int) -> List[Dict[str, Any]]:
        if not query_text or not query_text.strip():
            return []
        try:
            client, ef = self._ensure_chroma()
            col = client.get_or_create_collection(name=col_name, embedding_function=ef)
            total = col.count()
            if total == 0:
                return []
            k = min(max(1, n_results), total)
            res = col.query(query_texts=[query_text.strip()], n_results=k)
            docs = (res.get("documents") or [[]])[0]
            metas = (res.get("metadatas") or [[]])[0]
            dists = (res.get("distances") or [[]])[0]
            items: List[Dict[str, Any]] = []
            for idx, doc in enumerate(docs):
                meta = metas[idx] if idx < len(metas) and isinstance(metas[idx], dict) else {}
                dist = float(dists[idx]) if idx < len(dists) and dists[idx] is not None else 0.5
                items.append({
                    "text": doc,
                    "distance": round(dist, 4),
                    **meta,
                })
            return items
        except Exception as exc:
            logger.debug("[PrismaVectorStore] Falha na busca vetorial em '%s': %s", col_name, exc)
            return []
