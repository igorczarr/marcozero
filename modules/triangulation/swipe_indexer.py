"""
MARCO ZERO - Indexador Estruturado do Swipe File (Fase 2).

Carrega o catálogo estruturado de 526+ peças clássicas (`swipefile_catalog.json`)
enriquecido com as peças canônicas (`curated_elite_data.py`), mapeando cada
blueprint para:
- Alavanca de Cialdini (Autoridade, Prova Social, Reciprocidade, Unidade, Compromisso, Escassez Real, Afinidade)
- Nível de Consciência de Eugene Schwartz (1 a 5)
- Ranking explicável por nicho, objetivo editorial, formato e tema.
"""
from __future__ import annotations

import json
import logging
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("marco_zero.triangulation.swipe_indexer")

ROOT_DIR = Path(__file__).resolve().parents[2]
SWIPE_CATALOG_PATH = ROOT_DIR / "frontend" / "public" / "data" / "swipefile_catalog.json"

_CACHE: Optional[List[Dict[str, Any]]] = None

_CIALDINI_RULES = [
    ("Autoridade", ("autoridade", "ciencia", "estudo", "especialista", "metodo", "mecanismo", "wsj", "wall street", "tecnico")),
    ("Prova Social", ("prova", "depoimento", "caso", "resultado", "milhares", "clientes", "sucesso", "historia")),
    ("Reciprocidade", ("gratis", "guia", "manual", "passo a passo", "solucao", "valor", "checklist", "diagnostico")),
    ("Unidade", ("tribo", "movimento", "identidade", "como nos", "exclusivo", "pertencimento", "clube", "elite")),
    ("Compromisso e Coerência", ("decisao", "escolha", "bifurcacao", "compromisso", "promessa", "desafio")),
    ("Escassez Real", ("agora", "urgencia", "vaga", "limite", "ultimo", "janela", "prazo")),
    ("Afinidade", ("historia", "bastidor", "confidencia", "empatia", "jornada", "erro", "honestidade")),
]

_SCHWARTZ_MAP = {
    "unaware": "Nível 1 · Inconsciente do Problema",
    "inconsciente": "Nível 1 · Inconsciente do Problema",
    "problem aware": "Nível 2 · Consciente do Problema",
    "problem_aware": "Nível 2 · Consciente do Problema",
    "problema": "Nível 2 · Consciente do Problema",
    "solution aware": "Nível 3 · Consciente da Solução (Mecanismo Único)",
    "solution_aware": "Nível 3 · Consciente da Solução (Mecanismo Único)",
    "solucao": "Nível 3 · Consciente da Solução (Mecanismo Único)",
    "product aware": "Nível 4 · Consciente do Produto",
    "product_aware": "Nível 4 · Consciente do Produto",
    "produto": "Nível 4 · Consciente do Produto",
    "most aware": "Nível 5 · Pronto para Decisão / Oferta",
    "most_aware": "Nível 5 · Pronto para Decisão / Oferta",
}

_OBJECTIVE_AFFINITY = {
    "gerar_conversas": ("oferta", "promessa", "solucao", "segredo", "front", "conversao", "pergunta"),
    "quebrar_objecao": ("medo", "inimigo", "mito", "contrarian", "bifurcacao", "problema", "erro"),
    "provar_metodo": ("mecanismo", "sistema", "autoridade", "hall da fama", "estudo", "prova"),
    "educar": ("solucao", "historia", "segredo", "guia", "passo", "framework"),
    "atrair_seguidores": ("hall da fama", "curiosidade", "segredo", "contrarian", "gancho"),
    "construir_movimento": ("hall da fama", "historia", "identidade", "manifesto", "bifurcacao"),
}


def _norm(text: str) -> str:
    s = unicodedata.normalize("NFKD", (text or "").lower())
    s = s.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9\s]+", " ", s).strip()


def _tokens(text: str) -> set[str]:
    return {t for t in _norm(text).split() if len(t) >= 3}


def infer_cialdini_lever(item: Dict[str, Any]) -> str:
    hay = _norm(
        " ".join(
            [
                str(item.get("title") or ""),
                str(item.get("category") or ""),
                str(item.get("framework") or ""),
                str(item.get("primary_emotion") or ""),
                str(item.get("unique_mechanism") or ""),
                str(item.get("big_idea") or ""),
                " ".join(str(t) for t in (item.get("tags") or [])),
            ]
        )
    )
    matched: List[str] = []
    for lever, kws in _CIALDINI_RULES:
        if any(k in hay for k in kws):
            matched.append(lever)
        if len(matched) == 2:
            break
    return " + ".join(matched) if matched else "Autoridade + Prova Social"


def normalize_schwartz_stage(raw_level: Optional[str], objective: str = "") -> str:
    norm_lvl = _norm(raw_level or "")
    for key, label in _SCHWARTZ_MAP.items():
        if key in norm_lvl:
            return label
    obj = _norm(objective)
    if "convers" in obj or "venda" in obj or "oferta" in obj:
        return "Nível 4 · Consciente do Produto"
    if "metodo" in obj or "diferenc" in obj:
        return "Nível 3 · Consciente da Solução (Mecanismo Único)"
    if "objec" in obj or "dor" in obj:
        return "Nível 2 · Consciente do Problema"
    return "Nível 2 → 3 · Problema para Mecanismo Único"


def _enrich_item(raw: Dict[str, Any], idx: int) -> Dict[str, Any]:
    item_id = str(raw.get("id") or f"swipe-{idx:04d}")
    title = str(raw.get("title") or f"Estrutura Clássica #{idx + 1}").strip()
    lessons = raw.get("key_lessons") or raw.get("key_takeaways") or []
    if isinstance(lessons, str):
        lessons = [lessons]
    steps = raw.get("actionable_steps") or []
    if isinstance(steps, str):
        steps = [steps]

    full_text = re.sub(r"\s+", " ", str(raw.get("full_text") or "")).strip()
    excerpt = full_text[:520] if full_text else str(raw.get("hook") or raw.get("big_idea") or "")[:520]

    return {
        "id": item_id,
        "db_id": raw.get("db_id") or raw.get("id"),
        "study_id": raw.get("study_id"),
        "study_number": raw.get("study_number"),
        "letter_number": raw.get("letter_number"),
        "title": title,
        "author": str(raw.get("author") or raw.get("original_author") or "Acervo Hall da Fama Marco Zero"),
        "category": str(raw.get("category") or raw.get("source_category") or "Resposta Direta"),
        "niche": str(raw.get("niche") or "Negócios & Serviços"),
        "framework": str(raw.get("framework") or "Gancho → Quebra de Mito → Mecanismo → CTA"),
        "big_idea": str(raw.get("big_idea") or ""),
        "reusable_big_idea": str(raw.get("reusable_big_idea") or raw.get("big_idea") or ""),
        "hook": str(raw.get("hook") or raw.get("hook_summary") or ""),
        "hook_variations": raw.get("hook_variations") or [],
        "unique_mechanism": str(raw.get("unique_mechanism") or raw.get("unique_mechanism_type") or ""),
        "unique_mechanism_type": str(raw.get("unique_mechanism_type") or "Desmistificação Tática"),
        "primary_emotion": str(raw.get("primary_emotion") or "Clareza & Ambição"),
        "cialdini_lever": infer_cialdini_lever(raw),
        "schwartz_stage": normalize_schwartz_stage(raw.get("awareness_level")),
        "key_lessons": [str(x) for x in lessons[:6]],
        "actionable_steps": [str(x) for x in steps[:8]],
        "target_niches": [str(x) for x in (raw.get("target_niches") or [])[:6]],
        "framework_stages": raw.get("framework_stages") or [],
        "module_3_deliverables": raw.get("module_3_deliverables") or {},
        "tags": [str(t) for t in (raw.get("tags") or [])[:10]],
        "excerpt": excerpt,
        "has_curated_study": bool(raw.get("has_curated_study")),
    }


class SwipeBlueprintIndexer:
    """Carrega e ranqueia blueprints reais das Cartas Curadas em 3 Módulos do Swipe File Marco Zero."""

    def __init__(self, catalog_path: Optional[Path] = None):
        self.catalog_path = catalog_path or SWIPE_CATALOG_PATH

    def load_all(self, force_reload: bool = False) -> List[Dict[str, Any]]:
        global _CACHE
        if _CACHE is not None and not force_reload and self.catalog_path == SWIPE_CATALOG_PATH:
            return _CACHE

        items: List[Dict[str, Any]] = []
        seen_ids: set[str] = set()

        # 1. Prioridade Máxima: As 71+ Cartas Curadas em 3 Módulos no banco PostgreSQL (library_item_studies)
        try:
            from database.connection import SessionLocal
            from modules.swipefile.curated_reader import fetch_curated_letters_from_db

            db = SessionLocal()
            try:
                curated_db_items = fetch_curated_letters_from_db(db, limit=300)
                for idx, c_item in enumerate(curated_db_items):
                    enriched = _enrich_item(
                        {
                            **c_item,
                            "id": f"db-{c_item['id']}",
                            "db_id": c_item["id"],
                        },
                        idx,
                    )
                    if enriched["id"] not in seen_ids:
                        items.append(enriched)
                        seen_ids.add(enriched["id"])
            finally:
                db.close()
        except Exception as exc:
            logger.debug("[SwipeIndexer] Banco PostgreSQL indisponível no load_all: %s", exc)

        # 2. Fallback para o catálogo JSON sincronizado se o banco não estiver acessível
        if not items and self.catalog_path.exists():
            try:
                raw_list = json.loads(self.catalog_path.read_text(encoding="utf-8"))
                if isinstance(raw_list, list):
                    for idx, entry in enumerate(raw_list):
                        if not isinstance(entry, dict):
                            continue
                        enriched = _enrich_item(entry, idx + len(items))
                        if enriched["id"] not in seen_ids:
                            items.append(enriched)
                            seen_ids.add(enriched["id"])
            except Exception as exc:
                logger.warning("[SwipeIndexer] Falha ao ler %s: %s", self.catalog_path, exc)

        if self.catalog_path == SWIPE_CATALOG_PATH:
            _CACHE = items
        return items

    def get_by_id(self, reference_id: str) -> Optional[Dict[str, Any]]:
        if not reference_id:
            return None
        ref_norm = str(reference_id).strip().lower()
        for item in self.load_all():
            if item["id"].lower() == ref_norm or ref_norm in item["title"].lower():
                return item
        return None

    def select_best(
        self,
        niche: str,
        topic: str = "",
        objective: str = "gerar_conversas",
        preferred_id: Optional[str] = None,
        k: int = 3,
    ) -> List[Dict[str, Any]]:
        """Seleciona os k blueprints mais aderentes com score explicável."""
        catalog = self.load_all()
        if not catalog:
            return []

        if preferred_id:
            exact = self.get_by_id(preferred_id)
            if exact:
                others = [it for it in self.select_best(niche, topic, objective, preferred_id=None, k=k) if it["id"] != exact["id"]]
                return [exact] + others[: max(0, k - 1)]

        query_tokens = _tokens(f"{niche} {topic}")
        niche_norm = _norm(niche)
        obj_hints = _OBJECTIVE_AFFINITY.get(_norm(objective).replace(" ", "_"), ())

        scored: List[tuple[float, Dict[str, Any]]] = []
        for item in catalog:
            hay = " ".join(
                [
                    item["title"],
                    item["category"],
                    item["niche"],
                    item["framework"],
                    item["big_idea"],
                    item["unique_mechanism"],
                    " ".join(item["tags"]),
                ]
            )
            hay_norm = _norm(hay)
            overlap = len(query_tokens & _tokens(hay))
            score = float(overlap * 3.0)

            # Afinidade de nicho
            item_niche = _norm(item["niche"])
            if niche_norm and item_niche and (niche_norm[:5] in item_niche or item_niche[:5] in niche_norm):
                score += 4.5

            # Afinidade de objetivo editorial
            for hint in obj_hints:
                if hint in hay_norm:
                    score += 2.0

            # Bônus máximo para cartas do Swipe File com Módulo 3 completo extraído (5 Ganchos + Anúncio + Carrossel 12 Slides + 24 Pautas)
            if item.get("has_curated_study"):
                score += 6.0
            m3 = item.get("module_3_deliverables") or {}
            if (m3.get("ad_template") or {}).get("extracted") and (m3.get("carousel_template") or {}).get("extracted"):
                score += 18.0
            if (m3.get("topic_bank_24") or {}).get("extracted"):
                score += 12.0
            if "hall da fama" in _norm(item["category"]):
                score += 2.5
            if item.get("big_idea"):
                score += 1.5
            if item.get("unique_mechanism"):
                score += 1.0

            scored.append((score, item))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        selected = []
        for sc, item in scored[:k]:
            enriched = dict(item)
            enriched["match_score"] = round(sc, 1)
            enriched["schwartz_stage"] = normalize_schwartz_stage(item.get("schwartz_stage"), objective)
            selected.append(enriched)
        return selected

    def rank(
        self,
        topic: str = "",
        niche: str = "",
        objective: str = "gerar_conversas",
        limit: int = 12,
    ) -> List[Dict[str, Any]]:
        """Atalho para ranquear as cartas curadas mais aderentes ao nicho e tema."""
        return self.select_best(niche=niche, topic=topic, objective=objective, k=limit)
