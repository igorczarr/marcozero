"""
MARCO ZERO - Cache de Inteligência de Nicho para o Estudo de Persona (Fase 0).

Objetivos:
1. Reduzir latência e custo de APIs/scraping quando múltiplos clientes atuam no mesmo nicho.
2. Proteger a margem no onboarding (modo `express` vs `deep`).
3. Garantir conformidade LGPD: nenhum identificador pessoal (author, username, reviewer)
   é persistido no cache compartilhado por nicho — apenas texto de opinião/dor/dúvida,
   plataforma, métricas agregadas e metadados públicos do tópico.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_CACHE_DIR = os.path.join(BASE_DIR, "data", "persona_niche_cache")
DEFAULT_TTL_HOURS = int(os.getenv("MARCO_ZERO_NICHE_CACHE_TTL_HOURS", "168"))  # 7 dias

_PII_KEYS = {
    "author",
    "author_name",
    "username",
    "user_handle",
    "reviewer",
    "reviewer_name",
    "email",
    "phone",
}


def _slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", (text or "").strip().lower())
    ascii_only = norm.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
    return slug[:48] or "geral"


def normalize_keywords(keywords: Optional[List[str]]) -> List[str]:
    if not keywords:
        return []
    cleaned = sorted({_slugify(k).replace("-", " ") for k in keywords if (k or "").strip()})
    return [c for c in cleaned if c and c != "geral"]


def build_niche_cache_key(niche_name: str, keywords: Optional[List[str]] = None, mode: str = "deep") -> str:
    niche_slug = _slugify(niche_name)
    norm_kws = normalize_keywords(keywords)
    sig_source = f"{niche_slug}|{mode.lower()}|{'|'.join(norm_kws)}"
    digest = hashlib.sha256(sig_source.encode("utf-8")).hexdigest()[:12]
    return f"{niche_slug}_{mode.lower()}_{digest}"


def anonymize_voc_payload(obj: Any) -> Any:
    """Remove recursivamente identificadores pessoais antes de salvar no cache de nicho (LGPD)."""
    if isinstance(obj, dict):
        sanitized: Dict[str, Any] = {}
        for k, v in obj.items():
            if k.lower() in _PII_KEYS:
                sanitized[k] = "anonimizado"
            else:
                sanitized[k] = anonymize_voc_payload(v)
        return sanitized
    if isinstance(obj, list):
        return [anonymize_voc_payload(item) for item in obj]
    return obj


class NicheIntelligenceCache:
    """Cache em disco com TTL e anonimização LGPD para dados brutos de Estudo de Persona."""

    def __init__(self, cache_dir: Optional[str] = None, default_ttl_hours: int = DEFAULT_TTL_HOURS):
        self.cache_dir = cache_dir or DEFAULT_CACHE_DIR
        self.default_ttl_hours = default_ttl_hours
        os.makedirs(self.cache_dir, exist_ok=True)

    def _path_for(self, key: str) -> str:
        return os.path.join(self.cache_dir, f"{key}.json")

    def get(
        self,
        niche_name: str,
        keywords: Optional[List[str]] = None,
        mode: str = "deep",
        ttl_hours: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Retorna payload em cache se válido dentro do TTL.
        No modo `express`, também aproveita um cache `deep` fresco do mesmo nicho/keywords.
        """
        candidate_modes = ["express", "deep"] if mode == "express" else [mode]
        effective_ttl = self.default_ttl_hours if ttl_hours is None else ttl_hours
        now = datetime.now(timezone.utc)

        for candidate_mode in candidate_modes:
            key = build_niche_cache_key(niche_name, keywords, candidate_mode)
            path = self._path_for(key)
            if not os.path.exists(path):
                continue
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    envelope = json.load(fh)
                cached_at_str = envelope.get("cached_at")
                if not cached_at_str:
                    continue
                cached_at = datetime.fromisoformat(cached_at_str)
                if cached_at.tzinfo is None:
                    cached_at = cached_at.replace(tzinfo=timezone.utc)
                if now - cached_at > timedelta(hours=effective_ttl):
                    continue
                payload = copy.deepcopy(envelope.get("payload") or {})
                meta = payload.setdefault("metadata", {})
                meta["cache_hit"] = True
                meta["cache_key"] = key
                meta["cached_at"] = cached_at_str
                meta["cache_source_mode"] = candidate_mode
                return payload
            except Exception:
                continue

        return None

    def put(
        self,
        niche_name: str,
        keywords: Optional[List[str]],
        payload: Dict[str, Any],
        mode: str = "deep",
        ttl_hours: Optional[int] = None,
    ) -> str:
        """Persiste payload VoC anonimizado (LGPD) no cache de nicho."""
        key = build_niche_cache_key(niche_name, keywords, mode)
        path = self._path_for(key)
        sanitized_payload = anonymize_voc_payload(copy.deepcopy(payload))
        envelope = {
            "cache_key": key,
            "niche": niche_name,
            "keywords": normalize_keywords(keywords),
            "mode": mode,
            "ttl_hours": self.default_ttl_hours if ttl_hours is None else ttl_hours,
            "cached_at": datetime.now(timezone.utc).isoformat(),
            "lgpd_anonymized": True,
            "payload": sanitized_payload,
        }
        tmp_path = f"{path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(envelope, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
        return key

    def sync_signals_to_lake(self, niche_name: str, signals: List[Any]) -> Dict[str, Any]:
        """
        Integra o Cache de Inteligência de Nicho (S2) ao Data Lake Parquet Silver (`storage/lake/silver/niche=...`)
        e ao banco vetorial ChromaDB (`prisma_niche_...`), preservando anonimização estrita LGPD.
        """
        from modules.prisma_engine.collectors.base import RawSignal
        from modules.prisma_engine.lake import PrismaDataLake
        from modules.prisma_engine.vector_store import PrismaVectorStore

        typed_signals: List[RawSignal] = []
        for s in signals or []:
            if isinstance(s, RawSignal):
                typed_signals.append(s)
            elif isinstance(s, dict) and s.get("text"):
                typed_signals.append(RawSignal.from_dict(s))

        if not typed_signals:
            return {"niche_parquet": None, "silver_merged": 0, "vector_indexed": 0}

        lake = PrismaDataLake()
        npath = lake._merge_into_niche_silver(niche_name, typed_signals)
        vs = PrismaVectorStore()
        vec_res = vs.index_study_signals(
            study_id=0,
            niche_name=niche_name,
            signals=typed_signals,
            also_index_niche=True,
        )
        return {
            "niche_parquet": str(npath),
            "silver_merged": len(typed_signals),
            "vector_indexed": int(vec_res.get("indexed_niche") or 0),
        }

    def get_lake_signals(self, niche_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Recupera sinais Silver anonimizados diretamente da partição Parquet do nicho via DuckDB."""
        from modules.prisma_engine.lake import PrismaDataLake

        lake = PrismaDataLake()
        return [s.to_dict() for s in lake.read_niche_silver(niche_name, limit=limit)]

    def invalidate(self, niche_name: str, keywords: Optional[List[str]] = None, mode: str = "deep") -> bool:
        key = build_niche_cache_key(niche_name, keywords, mode)
        path = self._path_for(key)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    def stats(self) -> Dict[str, Any]:
        entries = []
        if os.path.isdir(self.cache_dir):
            for fname in sorted(os.listdir(self.cache_dir)):
                if not fname.endswith(".json"):
                    continue
                fpath = os.path.join(self.cache_dir, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as fh:
                        data = json.load(fh)
                    entries.append({
                        "cache_key": data.get("cache_key"),
                        "niche": data.get("niche"),
                        "mode": data.get("mode"),
                        "cached_at": data.get("cached_at"),
                        "lgpd_anonymized": bool(data.get("lgpd_anonymized")),
                    })
                except Exception:
                    continue
        return {
            "cache_dir": self.cache_dir,
            "default_ttl_hours": self.default_ttl_hours,
            "entries_count": len(entries),
            "entries": entries,
        }
