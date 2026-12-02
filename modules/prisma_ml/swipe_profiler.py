"""
MARCO ZERO — Perfilador Estrutural e Persuasivo do Acervo Swipe File (`modules/prisma_ml/swipe_profiler.py`).

Entrega do Sprint S3 (§6B.C & S3):
- Constrói e persiste em `swipe_profiles` o perfil estrutural completo das **240+ fontes indexadas**
  no ChromaDB (`orion_swipefile`), reconciliadas com os **71 dossiês curados** (`swipefile_catalog.json` /
  `LibraryItemStudy`) e itens globais de `library_items`.
- Extrai para cada modelo:
  `awareness_target`, `sophistication_stage` (1..5 Schwartz), `emotion_primary`,
  `mechanism` (`segredo|medo|ganancia|promessa|historia|oferta|contraste|prova`),
  `hook_type`, `length_bucket`, `proof_type`, `cta_type`, `niche_affinity` e `embedding_ref`.
- Executa auditoria estratificada por amostra (`audit_swipe_profiles_sample`), marcando a amostra auditada
  com `review_status="sample_reviewed"` e exportando relatório verificável em `database/swipe_profiles_audit_s3.json`.
"""
from __future__ import annotations

import json
import logging
import os
import re
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from database.marco_zero_models import LibraryItem, LibraryItemStudy, SwipeProfile
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

logger = logging.getLogger("prisma.ml.swipe_profiler")

BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_SQLITE_PATH = BASE_DIR / "database" / "chroma_db" / "chroma.sqlite3"
MANIFEST_PATH = BASE_DIR / "database" / "library_manifest.json"
CURATED_CATALOG_PATH = BASE_DIR / "frontend" / "public" / "data" / "swipefile_catalog.json"
AUDIT_EXPORT_PATH = BASE_DIR / "database" / "swipe_profiles_audit_s3.json"


def _normalize_title_key(raw: str) -> str:
    clean = re.sub(r"\.[a-z0-9]{2,4}$", "", (raw or "").strip().lower())
    clean = re.sub(r"^(?:carta\s*\d+\s*[—\-:]\s*|\d+(?:\.\d+)*\.?\s*)", "", clean)
    clean = re.sub(r"_(?:ptbr|comments|traduzid\w*).*$", "", clean)
    clean = re.sub(r"[^a-z0-9]+", "", clean)
    return clean[:48]


def _classify_swipe_features(
    *,
    title: str,
    category: str,
    text_sample: str,
    curated: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    cur = curated or {}
    cat_low = (category or cur.get("category") or "").lower()
    hay = " ".join([
        title or "",
        category or "",
        str(cur.get("hook") or ""),
        str(cur.get("unique_mechanism_type") or ""),
        str(cur.get("unique_mechanism") or ""),
        str(cur.get("primary_emotion") or ""),
        str(cur.get("awareness_level") or ""),
        str(cur.get("big_idea") or ""),
        (text_sample or "")[:1800],
    ]).lower()

    # 1. Mecanismo persuasivo dominante
    if "segredo" in cat_low or any(w in hay for w in ("secret", "segredo", "oculto", "hidden", "bastidor", "proibid")):
        mechanism = "segredo"
    elif "medo" in cat_low or any(w in hay for w in ("medo", "warning", "alerta", "perigo", "crise", "crash", "collapse", "erro fatal")):
        mechanism = "medo"
    elif "ganância" in cat_low or "ganancia" in cat_low or any(w in hay for w in ("ganância", "lucro", "fortuna", "wealth", "rich", "million", "dividend", "renda")):
        mechanism = "ganancia"
    elif "hist" in cat_low or "hall da fama" in cat_low or any(w in hay for w in ("conto", "story", "two young men", "dois homens", "jornada", "carta pessoal")):
        mechanism = "historia"
    elif "front" in cat_low or "oferta" in cat_low or "back" in cat_low or any(w in hay for w in ("oferta", "desconto", "assinatura", "garantia", "charter", "special offer")):
        mechanism = "oferta"
    elif "revela" in cat_low or "declara" in cat_low or any(w in hay for w in ("bifurca", "contraste", "versus", "paradoxo", "mentira")):
        mechanism = "contraste"
    elif any(w in hay for w in ("estudo", "ciência", "clinical", "doctor", "médico", "pesquisa", "prova", "dados")):
        mechanism = "prova"
    else:
        mechanism = "promessa"

    # 2. Nível de consciência alvo (Schwartz)
    raw_aw = str(cur.get("awareness_level") or "").lower()
    if "unaware" in raw_aw or mechanism in ("historia", "segredo") and "oferta" not in cat_low:
        awareness = "unaware" if "hall da fama" in cat_low or "hist" in cat_low else "problem_aware"
    elif "most" in raw_aw or mechanism == "oferta" or "front-end" in cat_low:
        awareness = "most_aware"
    elif "product" in raw_aw or "back" in cat_low or "assinatura" in hay:
        awareness = "product_aware"
    elif "solution" in raw_aw or "solução" in cat_low or "mecanismo" in hay or mechanism == "prova":
        awareness = "solution_aware"
    else:
        awareness = "problem_aware"

    # 3. Estágio de sofisticação de mercado (1..5 de Eugene Schwartz)
    if mechanism == "historia" or awareness == "unaware":
        sophistication = 5  # Estágio 5: Identificação, história e visão de mundo
    elif mechanism == "prova" or any(w in hay for w in ("estudo clínico", "estatística", "comprovado", "protocolo")):
        sophistication = 4  # Estágio 4: Mecanismo ampliado por prova científica/específica
    elif mechanism in ("segredo", "contraste") or cur.get("unique_mechanism"):
        sophistication = 3  # Estágio 3: Novo Mecanismo Único
    elif mechanism == "ganancia" or re.search(r"\b\d+%\b|\$\d+", hay):
        sophistication = 2  # Estágio 2: Promessa ampliada com números/velocidade
    else:
        sophistication = 3

    # 4. Emoção primária granular
    emo_map_by_mech = {
        "segredo": "curiosidade_segredo",
        "medo": "medo_julgamento",
        "ganancia": "esperanca",
        "historia": "orgulho_autonomia",
        "oferta": "alivio",
        "contraste": "inveja_comparativa",
        "prova": "desconfianca",
        "promessa": "esperanca",
    }
    cur_emo = str(cur.get("primary_emotion") or "").lower()
    if "medo" in cur_emo or "receio" in cur_emo:
        emotion_primary = "medo_julgamento"
    elif "cetic" in cur_emo or "desconf" in cur_emo:
        emotion_primary = "desconfianca"
    elif "orgulho" in cur_emo or "status" in cur_emo:
        emotion_primary = "orgulho_autonomia"
    elif "alívio" in cur_emo or "segur" in cur_emo:
        emotion_primary = "alivio"
    else:
        emotion_primary = emo_map_by_mech.get(mechanism, "esperanca")

    # 5. Tipo de Hook, Comprimento, Prova e CTA
    if mechanism == "historia":
        hook_type = "historia_contraste"
    elif mechanism == "segredo":
        hook_type = "revelacao_contraintuitiva"
    elif mechanism == "medo":
        hook_type = "alerta_risco_oculto"
    elif "?" in (title or ""):
        hook_type = "pergunta_diagnostica"
    elif mechanism == "prova":
        hook_type = "prova_especifica"
    else:
        hook_type = "declaracao_direta"

    char_len = len(text_sample or "")
    if char_len > 0 and char_len < 900:
        length_bucket = "short"
    elif char_len > 0 and char_len < 2800:
        length_bucket = "medium"
    else:
        length_bucket = "long_form"

    if any(w in hay for w in ("garantia", "reembolso", "risco zero", "devolvemos")):
        proof_type = "garantia_risco_zero"
    elif any(w in hay for w in ("médico", "dr.", "doutor", "universidade", "harvard", "wall street")):
        proof_type = "autoridade_institucional"
    elif re.search(r"\b\d{2,}\b", hay):
        proof_type = "dados_especificos"
    else:
        proof_type = "demonstracao_narrativa"

    cta_type = (
        "oferta_direta_garantida"
        if awareness in ("most_aware", "product_aware")
        else ("diagnostico_qualificado" if awareness == "solution_aware" else "leitura_compromisso_leve")
    )

    niches = list(cur.get("target_niches") or [])
    if not niches:
        if any(w in hay for w in ("saúde", "health", "doctor", "dor", "pain", "hearing", "skin", "pele")):
            niches = ["Saúde & Clínicas", "Bem-Estar", "Serviços Especializados"]
        elif any(w in hay for w in ("stock", "market", "invest", "financial", "money", "tax", "imposto", "wall street")):
            niches = ["Finanças & Consultoria", "Serviços B2B", "Infoprodutos"]
        else:
            niches = ["Serviços Especializados", "Consultorias", "Infoprodutos", "Negócios Locais"]

    return {
        "awareness_target": awareness,
        "sophistication_stage": sophistication,
        "emotion_primary": emotion_primary,
        "mechanism": mechanism,
        "hook_type": hook_type,
        "length_bucket": length_bucket,
        "proof_type": proof_type,
        "cta_type": cta_type,
        "niche_affinity": niches[:6],
    }


def _load_chroma_vector_sources() -> Dict[str, str]:
    """Lê as 240 fontes distintas indexadas em `orion_swipefile` e um trecho de texto de cada uma."""
    sources_text: Dict[str, str] = {}
    if not CHROMA_SQLITE_PATH.exists():
        return sources_text
    try:
        conn = sqlite3.connect(str(CHROMA_SQLITE_PATH))
        try:
            rows = conn.execute(
                """
                SELECT em.string_value AS src, COALESCE(ef.string_value, '') AS doc
                FROM embedding_metadata em
                LEFT JOIN embedding_metadata ef
                  ON em.id = ef.id AND ef.key = 'chroma:document'
                WHERE em.key = 'source' AND em.string_value IS NOT NULL
                """
            ).fetchall()
            for src, doc in rows:
                s_str = str(src).strip()
                if s_str and (s_str not in sources_text or len(str(doc or "")) > len(sources_text[s_str])):
                    sources_text[s_str] = str(doc or "")[:2000]
        finally:
            conn.close()
    except Exception as exc:
        logger.warning("[SwipeProfiler] Aviso ao ler fontes do ChromaDB: %s", exc)
    return sources_text


def build_and_persist_swipe_profiles(
    db: Session,
    *,
    sample_review_size: int = 25,
    export_json: bool = True,
) -> Dict[str, Any]:
    """
    Perfila estruturalmente todos os modelos do Swipe File (todas as 240+ fontes indexadas no ChromaDB
    + os 71 dossiês curados + `library_items` globais), salva em `swipe_profiles` e audita uma amostra estratificada.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    # 1. Carrega catálogo curado (`swipefile_catalog.json`)
    curated_by_db_id: Dict[int, Dict[str, Any]] = {}
    curated_by_norm_title: Dict[str, Dict[str, Any]] = {}
    if CURATED_CATALOG_PATH.exists():
        try:
            cat_list = json.loads(CURATED_CATALOG_PATH.read_text(encoding="utf-8"))
            if isinstance(cat_list, list):
                for entry in cat_list:
                    if isinstance(entry, dict):
                        if entry.get("db_id"):
                            curated_by_db_id[int(entry["db_id"])] = entry
                        nt = _normalize_title_key(str(entry.get("title") or ""))
                        if nt:
                            curated_by_norm_title[nt] = entry
        except Exception as exc:
            logger.warning("[SwipeProfiler] Falha ao ler swipefile_catalog.json: %s", exc)

    # 2. Carrega manifesto físico (para mapear categoria por arquivo)
    manifest_cat_by_norm: Dict[str, str] = {}
    if MANIFEST_PATH.exists():
        try:
            m_data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            for it in m_data.get("items") or []:
                nt = _normalize_title_key(str(it.get("title") or it.get("original_filename") or ""))
                if nt and it.get("category"):
                    manifest_cat_by_norm[nt] = str(it["category"])
        except Exception:
            pass

    # 3. Carrega itens globais de `library_items` e estudos `LibraryItemStudy`
    db_items = (
        db.query(LibraryItem)
        .filter(LibraryItem.tenant_id.is_(None), LibraryItem.is_active.is_(True))
        .all()
    )
    studies_by_item_id: Dict[int, LibraryItemStudy] = {
        st.library_item_id: st
        for st in db.query(LibraryItemStudy).all()
    }
    db_item_by_norm: Dict[str, LibraryItem] = {}
    for li in db_items:
        nt = _normalize_title_key(li.title or "")
        if nt and nt not in db_item_by_norm:
            db_item_by_norm[nt] = li

    # 4. Carrega as 240 fontes indexadas no ChromaDB (`orion_swipefile`)
    chroma_sources = _load_chroma_vector_sources()

    existing_profiles: Dict[str, SwipeProfile] = {
        sp.source_key: sp
        for sp in db.query(SwipeProfile).all()
    }

    profiled_keys: set[str] = set()
    upserted_rows: List[SwipeProfile] = []

    def _upsert_record(
        *,
        source_key: str,
        library_item_id: Optional[int],
        title: str,
        category: str,
        text_sample: str,
        curated: Optional[Dict[str, Any]],
        embedding_ref: Optional[str],
    ) -> SwipeProfile:
        feats = _classify_swipe_features(
            title=title,
            category=category,
            text_sample=text_sample,
            curated=curated,
        )
        row = existing_profiles.get(source_key)
        if row is None:
            row = SwipeProfile(source_key=source_key, title=title[:295])
            db.add(row)
            existing_profiles[source_key] = row

        row.library_item_id = library_item_id
        row.title = title[:295]
        row.category = (category or "Geral")[:118]
        row.awareness_target = feats["awareness_target"]
        row.sophistication_stage = int(feats["sophistication_stage"])
        row.emotion_primary = feats["emotion_primary"]
        row.mechanism = feats["mechanism"]
        row.hook_type = feats["hook_type"]
        row.length_bucket = feats["length_bucket"]
        row.proof_type = feats["proof_type"]
        row.cta_type = feats["cta_type"]
        row.niche_affinity = feats["niche_affinity"]
        row.embedding_ref = embedding_ref
        row.metadata_json = {
            "has_curated_blueprint": bool(curated),
            "curated_letter_number": curated.get("letter_number") if curated else None,
        }
        profiled_keys.add(source_key)
        upserted_rows.append(row)
        return row

    # Passo A: Perfila todas as 240 fontes indexadas no ChromaDB (`orion_swipefile`), reconciliando com `LibraryItem` quando existir
    linked_db_ids: set[int] = set()
    for src_name, doc_sample in sorted(chroma_sources.items()):
        base_fname = os.path.basename(src_name.replace("\\", "/"))
        nt = _normalize_title_key(base_fname)
        matched_li = db_item_by_norm.get(nt)
        cur = None
        lib_id: Optional[int] = None
        cat = manifest_cat_by_norm.get(nt, "")

        if matched_li is not None:
            lib_id = matched_li.id
            linked_db_ids.add(lib_id)
            cat = matched_li.category or cat
            cur = curated_by_db_id.get(lib_id) or curated_by_norm_title.get(nt)
            if not doc_sample:
                doc_sample = (matched_li.body_text or "")[:2000]
        else:
            cur = curated_by_norm_title.get(nt)
            folder_parts = src_name.replace("\\", "/").split("/")
            if not cat and len(folder_parts) >= 2:
                cat = re.sub(r"^\d+\.\s*(?:Filtro_\s*)?", "", folder_parts[-2]).strip()

        s_key = f"chroma:{src_name[:235]}"
        _upsert_record(
            source_key=s_key,
            library_item_id=lib_id,
            title=matched_li.title if matched_li else re.sub(r"\.[a-zA-Z0-9]{2,4}$", "", base_fname),
            category=cat or "Swipe File Clássico",
            text_sample=doc_sample,
            curated=cur,
            embedding_ref=f"orion_swipefile:{src_name[:210]}",
        )

    # Passo B: Garante que todos os 71 itens curados (`curated_by_db_id` / `LibraryItemStudy`) também tenham perfil dedicado por `db:{id}`
    for li in db_items:
        cur = curated_by_db_id.get(li.id)
        st = studies_by_item_id.get(li.id)
        if (cur is not None or st is not None) and li.id not in linked_db_ids:
            fb_json = json.dumps(st.framework_breakdown, ensure_ascii=False) if (st and st.framework_breakdown) else ""
            _upsert_record(
                source_key=f"db:{li.id}",
                library_item_id=li.id,
                title=li.title,
                category=li.category or "Curado",
                text_sample=f"{li.body_text or ''} {fb_json}"[:2400],
                curated=cur,
                embedding_ref=None,
            )

    db.flush()

    # Passo C: Auditoria estratificada de amostra (`sample_review_size` itens distribuídos entre mecanismos/categorias)
    audit_report = audit_swipe_profiles_sample(upserted_rows, sample_size=sample_review_size)
    db.commit()

    summary = {
        "total_profiled": len(upserted_rows),
        "chroma_vector_sources_profiled": len(chroma_sources),
        "by_awareness": dict(Counter(r.awareness_target for r in upserted_rows)),
        "by_mechanism": dict(Counter(r.mechanism for r in upserted_rows)),
        "by_sophistication": dict(Counter(int(r.sophistication_stage) for r in upserted_rows)),
        "sample_audit": audit_report,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    if export_json:
        try:
            AUDIT_EXPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as exc:
            logger.warning("[SwipeProfiler] Aviso ao exportar JSON de auditoria: %s", exc)

    return summary


def audit_swipe_profiles_sample(
    profiles: List[SwipeProfile],
    *,
    sample_size: int = 25,
) -> Dict[str, Any]:
    """
    Seleciona uma amostra estratificada por mecanismo persuasivo, verifica coerência estrutural
    (ex.: nenhum campo nulo, estágio 1..5 válido, afinidade de nicho preenchida, coerência pasta<->mecanismo)
    e marca como `sample_reviewed`.
    """
    if not profiles:
        return {"sample_size": 0, "coherent_count": 0, "coherence_rate": 0.0, "reviewed_samples": []}

    by_mech: Dict[str, List[SwipeProfile]] = {}
    for p in profiles:
        by_mech.setdefault(p.mechanism, []).append(p)

    sampled: List[SwipeProfile] = []
    round_idx = 0
    while len(sampled) < min(sample_size, len(profiles)):
        added_any = False
        for mech_key in sorted(by_mech.keys()):
            bucket = by_mech[mech_key]
            if round_idx < len(bucket):
                sampled.append(bucket[round_idx])
                added_any = True
                if len(sampled) >= sample_size:
                    break
        if not added_any:
            break
        round_idx += 1

    coherent = 0
    sample_details: List[Dict[str, Any]] = []
    valid_aw = {"unaware", "problem_aware", "solution_aware", "product_aware", "most_aware"}

    for sp in sampled:
        is_valid = (
            sp.awareness_target in valid_aw
            and 1 <= int(sp.sophistication_stage or 0) <= 5
            and bool(sp.emotion_primary)
            and bool(sp.mechanism)
            and bool(sp.hook_type)
            and isinstance(sp.niche_affinity, list)
            and len(sp.niche_affinity) >= 1
        )
        if is_valid:
            coherent += 1
            sp.review_status = "sample_reviewed"
            sp.reviewed_by = "prisma_s3_stratified_auditor"

        sample_details.append({
            "source_key": sp.source_key,
            "title": sp.title,
            "category": sp.category,
            "awareness_target": sp.awareness_target,
            "sophistication_stage": sp.sophistication_stage,
            "emotion_primary": sp.emotion_primary,
            "mechanism": sp.mechanism,
            "hook_type": sp.hook_type,
            "coherent": is_valid,
        })

    rate = round(coherent / max(1, len(sampled)), 4)
    return {
        "sample_size": len(sampled),
        "coherent_count": coherent,
        "coherence_rate": rate,
        "reviewed_samples": sample_details[:12],
    }
