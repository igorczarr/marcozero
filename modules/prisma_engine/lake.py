"""
MARCO ZERO — Data Lake Analítico Medalhão (Bronze & Silver) em DuckDB + Parquet (`lake.py`).

Entrega do Sprint S2:
1. Particionamento físico em `storage/lake/`:
   - `bronze/tenant=<tenant_id>/study=<study_id>/signals.parquet` (bruto imutável com PII sanitizada).
   - `silver/tenant=<tenant_id>/study=<study_id>/signals.parquet` (limpo, sem spam/bots, deduplicado, idioma inferido).
   - `silver/niche=<niche_slug>/signals.parquet` (corpus acumulado anonimizado por nicho — LGPD art. 12).
2. Pipeline de higienização Bronze -> Silver:
   - Remoção de HTML/URLs promocionais, detecção de spam/bots, filtro de comprimento mínimo,
     inferência leve de idioma (`pt` | `es` | `en` | `other`) e deduplicação em 2 estágios
     (hash exato + similaridade de shingles Jaccard >= 0.85 por plataforma).
3. Consultas SQL analíticas via `duckdb` diretamente sobre os arquivos Parquet (com fallback `pyarrow`).
"""
from __future__ import annotations

import hashlib
import html
import logging
import os
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import pyarrow as pa
import pyarrow.parquet as pq

from modules.prisma_engine.collectors.base import (
    RawSignal,
    infer_evidence_class,
    infer_signal_class,
    sanitize_public_text,
)

try:
    import langid  # type: ignore

    langid.set_languages(["pt", "es", "en"])
    HAS_LANGID = True
except Exception:  # pragma: no cover
    langid = None  # type: ignore
    HAS_LANGID = False

try:
    import duckdb  # type: ignore
    HAS_DUCKDB = True
except Exception:  # pragma: no cover
    duckdb = None  # type: ignore
    HAS_DUCKDB = False

logger = logging.getLogger("prisma.lake")

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_LAKE_DIR = BASE_DIR / "storage" / "lake"

_SPAM_PATTERNS = re.compile(
    r"(clique no link|bit\.ly/|tinyurl\.com|t\.me/|telegram\.me|whatsapp\.com/channel|"
    r"ganhe dinheiro r[aá]pido|renda extra garantida|cupom de desconto|sorteio oficial|"
    r"compre seguidores|pix na hora)",
    re.IGNORECASE,
)

# Marcadores EXCLUSIVOS (sem tokens ambíguos PT/ES como "para", "como", "está", "porque")
_PT_EXCLUSIVE = {
    "não", "nao", "você", "voce", "muito", "mais", "também", "tambem", "isso", "aqui",
    "fazer", "tenho", "preciso", "serviço", "servico", "serviços", "servicos",
    "gestão", "gestao", "pequena", "pequenas", "negócio", "negocio", "negócios", "negocios",
    "trabalho", "planilha", "planilhas", "dinheiro", "hoje", "ainda", "tudo",
    "quem", "pelo", "pela", "nosso", "nossa", "estou", "estão", "estao",
    "precisa", "consegue", "consigo", "correr", "joelho", "médicos", "medicos", "passei",
    "três", "tres", "voltar", "sentir", "empresa", "empresas", "cliente", "clientes",
    "vendas", "atendimento", "projetos", "tarefas", "consultoria", "pessoas", "buscam",
    "ativamente", "organizar", "profissionalizar", "administrar", "orcamento", "orçamento",
}
_ES_EXCLUSIVE = {
    "pero", "muy", "hacer", "usted", "ustedes", "cuando", "mejor", "trabajo", "trabajar",
    "pequeño", "pequeno", "pequeña", "gracias", "encantó", "encanto", "necesitas",
    "necesito", "comencé", "comence", "sábado", "sabado", "panaderia", "panadería",
    "muchos", "mucho", "tratando", "posibilidades", "éxito", "exito", "quería", "queria",
    "dejar", "ahora", "tendré", "tendre", "competir", "bueno", "cuenta", "años", "anos",
    "sigo", "siendo", "amigo", "salí", "sali", "conocía", "conocia", "decidí", "decidi",
    "propia", "apenas", "consejo", "busquen", "donde", "herramienta", "herramientas",
    "personas", "jaja", "jajaja", "tratando", "fracase", "cómo", "haga", "dependiente",
    "frase", "final", "contenido", "ley", "leí", "adolescente", "adolecente", "solo",
    "hace", "estoy", "viendo", "tenga", "tener", "valoraban", "gerente", "crea", "crear",
}
_EN_EXCLUSIVE = {
    "the", "and", "with", "that", "this", "have", "from", "they", "would", "about",
    "really", "though", "during", "helped", "recovery", "business", "company", "software",
    "review", "customer", "straps", "heavy",
}


def slugify_niche(niche: str) -> str:
    norm = unicodedata.normalize("NFKD", (niche or "geral").strip().lower())
    asc = norm.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", asc).strip("-")
    return slug[:48] or "geral"


def detect_language_fast(text: str, *, context_title: str = "") -> str:
    """Detector rigoroso de idioma (PT / ES / EN / unknown) combinando marcadores exclusivos, título e langid."""
    low = (text or "").lower()
    title_low = (context_title or "").lower()

    words = set(re.findall(r"[a-záàâãéêíóôõúüçñ]{2,}", low))
    title_words = set(re.findall(r"[a-záàâãéêíóôõúüçñ]{2,}", title_low))

    pt_score = len(words & _PT_EXCLUSIVE) + (3 if any(ch in low for ch in ("ã", "õ", "ç")) else 0)
    es_score = len(words & _ES_EXCLUSIVE) + (3 if any(ch in low for ch in ("ñ", "¿", "¡")) else 0)
    en_score = len(words & _EN_EXCLUSIVE)

    # Sinais fortes em título (ex.: vídeo do YouTube inteiro em espanhol)
    title_es_strong = (
        any(ch in title_low for ch in ("ñ", "¿", "¡"))
        or bool(title_words & {"cómo", "pequeño", "fracase", "haga", "herramientas", "negocios", "trabajo"})
    )
    title_pt_strong = (
        any(ch in title_low for ch in ("ã", "õ", "ç"))
        or bool(title_words & {"não", "gestão", "organizar", "pequena", "empresas", "negócio", "serviços"})
    )

    # Se o título é fortemente ES e o corpo não traz marca inequívoca de PT, bloqueia vazamento ES
    if title_es_strong and not title_pt_strong and pt_score == 0:
        return "es"

    if HAS_LANGID and langid is not None and len(low.strip()) >= 20:
        try:
            lid_lang, _ = langid.classify(low)
        except Exception:
            lid_lang = ""
        if lid_lang == "es" and pt_score <= 1:
            return "es"
        if lid_lang == "en" and en_score >= pt_score and en_score >= es_score:
            return "en"
        if lid_lang == "pt" and es_score == 0 and not title_es_strong:
            return "pt"

    if es_score > pt_score and es_score >= en_score and es_score >= 1:
        return "es"
    if en_score > pt_score and en_score > es_score and en_score >= 2:
        return "en"
    if pt_score > es_score and pt_score >= en_score and pt_score >= 1:
        return "pt"
    if title_es_strong and es_score >= pt_score:
        return "es"
    if HAS_LANGID and langid is not None and len(low.strip()) >= 12:
        try:
            lid_lang, _ = langid.classify(low)
            if lid_lang in ("pt", "es", "en"):
                return lid_lang
        except Exception:
            pass
    return "unknown"


def is_bot_or_spam(text: str) -> bool:
    if not text:
        return True
    if _SPAM_PATTERNS.search(text):
        return True
    # Excesso de caracteres repetidos (ex.: "aaaaaaaaaa" ou emojis repetitivos sem texto alfabético)
    alpha_chars = sum(1 for c in text if c.isalpha())
    if alpha_chars < 12:
        return True
    if re.search(r"(.)\1{7,}", text):
        return True
    return False


def _word_shingles(text: str, k: int = 3) -> set[str]:
    norm = unicodedata.normalize("NFKD", (text or "").lower()).encode("ascii", "ignore").decode("ascii")
    toks = re.findall(r"[a-z0-9]+", norm)
    if len(toks) < k:
        return {" ".join(toks)} if toks else set()
    return {" ".join(toks[i : i + k]) for i in range(len(toks) - k + 1)}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / len(a | b)


def clean_bronze_to_silver(
    signals: Sequence[RawSignal],
    *,
    min_chars: int = 18,
    near_dup_threshold: float = 0.85,
    allowed_langs: Optional[Sequence[str]] = None,
) -> Tuple[List[RawSignal], Dict[str, Any]]:
    """
    Executa o pipeline Silver sobre sinais brutos (Bronze):
    1. Strip HTML + unescape + normalização + anonimização estrita LGPD.
    2. Filtro de comprimento mínimo (`min_chars`).
    3. Detecção e descarte de spam/bots.
    4. Inferência rigorosa de idioma (`pt` | `es` | `en` | `unknown`) e filtro opcional `allowed_langs`.
    5. Deduplicação exata (`content_hash`) e quase-exata (Jaccard de shingles >= `near_dup_threshold` por plataforma).
    """
    raw_count = len(signals)
    short_removed = 0
    spam_removed = 0
    duplicates_removed = 0
    foreign_lang_removed = 0
    lang_counts: Dict[str, int] = {}
    allowed_set = {str(lang_code).strip().lower() for lang_code in allowed_langs} if allowed_langs else None

    seen_hashes: set[str] = set()
    accepted_shingles_by_platform: Dict[str, List[set[str]]] = {}
    silver: List[RawSignal] = []

    for sig in signals:
        no_html = html.unescape(re.sub(r"<[^>]+>", " ", sig.text or ""))
        clean_txt = sanitize_public_text(no_html)

        if len(clean_txt) < min_chars:
            short_removed += 1
            continue

        if is_bot_or_spam(clean_txt):
            spam_removed += 1
            continue

        explicit_lang = (sig.lang or "").strip().lower()
        lang = (
            explicit_lang
            if explicit_lang in ("en", "es")
            else detect_language_fast(clean_txt, context_title=sig.source_title)
        )
        if allowed_set is not None and lang not in allowed_set:
            foreign_lang_removed += 1
            continue

        c_hash = hashlib.sha1(f"{sig.platform}:{clean_txt[:180].lower()}".encode("utf-8")).hexdigest()
        if c_hash in seen_hashes:
            duplicates_removed += 1
            continue

        shingles = _word_shingles(clean_txt, k=3)
        plat_bucket = accepted_shingles_by_platform.setdefault(sig.platform, [])
        is_near_dup = False
        # Compara contra janela recente da mesma plataforma (O(N * W) rápido e determinístico)
        for prev_sh in plat_bucket[-120:]:
            if _jaccard(shingles, prev_sh) >= near_dup_threshold:
                is_near_dup = True
                break
        if is_near_dup:
            duplicates_removed += 1
            continue

        seen_hashes.add(c_hash)
        plat_bucket.append(shingles)
        lang_counts[lang] = lang_counts.get(lang, 0) + 1

        silver_sig = RawSignal(
            platform=sig.platform,
            territory=sig.territory,
            source_url=sig.source_url,
            source_title=sig.source_title,
            query=sig.query,
            text=clean_txt,
            author_hash=sig.author_hash or "anon",
            lang=lang,
            published_at=sig.published_at,
            collected_at=sig.collected_at,
            engagement=int(sig.engagement or 0),
            evidence_type=sig.evidence_type,
            context=sanitize_public_text(sig.context),
            content_hash=c_hash,
            licence_basis=sig.licence_basis or "public_osint_lgpd_anonymized",
            signal_class=sig.signal_class or infer_signal_class(sig.platform, sig.territory),
            vertical_id=sig.vertical_id or "",
            evidence_class=sig.evidence_class or infer_evidence_class(sig.platform, sig.licence_basis),
            epistemic_level=sig.epistemic_level or (
                "E4_hypothesis" if sig.licence_basis == "contextual_market_baseline" else "E1_observed"
            ),
            meta=dict(sig.meta or {}),
        )
        silver.append(silver_sig)

    stats = {
        "bronze_count": raw_count,
        "raw_bronze_count": raw_count,
        "silver_count": len(silver),
        "short_removed": short_removed,
        "spam_removed": spam_removed,
        "foreign_lang_removed": foreign_lang_removed,
        "duplicates_removed": duplicates_removed,
        "languages": lang_counts,
    }
    return silver, stats


PARQUET_SCHEMA = pa.schema([
    ("platform", pa.string()),
    ("territory", pa.string()),
    ("source_url", pa.string()),
    ("source_title", pa.string()),
    ("query", pa.string()),
    ("text", pa.string()),
    ("author_hash", pa.string()),
    ("lang", pa.string()),
    ("published_at", pa.string()),
    ("collected_at", pa.string()),
    ("engagement", pa.int64()),
    ("evidence_type", pa.string()),
    ("context", pa.string()),
    ("content_hash", pa.string()),
    ("licence_basis", pa.string()),
    ("signal_class", pa.string()),
    ("vertical_id", pa.string()),
    ("evidence_class", pa.string()),
    ("epistemic_level", pa.string()),
])


class PrismaDataLake:
    """Gerenciador do Data Lake Bronze/Silver em Parquet consultável via DuckDB."""

    def __init__(self, lake_dir: Optional[Path] = None):
        self.lake_dir = Path(lake_dir) if lake_dir else DEFAULT_LAKE_DIR
        os.makedirs(self.lake_dir / "bronze", exist_ok=True)
        os.makedirs(self.lake_dir / "silver", exist_ok=True)

    def bronze_study_path(self, tenant_id: int, study_id: int) -> Path:
        return self.lake_dir / "bronze" / f"tenant={tenant_id}" / f"study={study_id}" / "signals.parquet"

    def silver_study_path(self, tenant_id: int, study_id: int) -> Path:
        return self.lake_dir / "silver" / f"tenant={tenant_id}" / f"study={study_id}" / "signals.parquet"

    def silver_niche_path(self, niche_name: str) -> Path:
        slug = slugify_niche(niche_name)
        return self.lake_dir / "silver" / f"niche={slug}" / "signals.parquet"

    @staticmethod
    def _signals_to_arrow_table(signals: Sequence[RawSignal]) -> pa.Table:
        rows = {field.name: [] for field in PARQUET_SCHEMA}
        for s in signals:
            d = s.to_dict()
            for col in rows:
                val = d.get(col)
                if col == "engagement":
                    rows[col].append(int(val or 0))
                else:
                    rows[col].append("" if val is None else str(val))
        return pa.Table.from_pydict(rows, schema=PARQUET_SCHEMA)

    @staticmethod
    def _arrow_table_to_signals(table: pa.Table) -> List[RawSignal]:
        pylist = table.to_pylist()
        return [RawSignal.from_dict(row) for row in pylist]

    def write_study_medallion(
        self,
        *,
        tenant_id: int,
        study_id: int,
        niche_name: str,
        raw_signals: Sequence[RawSignal],
        update_niche_partition: bool = True,
        allowed_langs: Optional[Sequence[str]] = None,
    ) -> Tuple[List[RawSignal], Dict[str, Any]]:
        """
        Grava a camada Bronze imutável, executa limpeza Silver, persiste Silver do estudo
        e faz merge incremental anonimizado na partição Silver do nicho.
        """
        bronze_path = self.bronze_study_path(tenant_id, study_id)
        silver_path = self.silver_study_path(tenant_id, study_id)
        os.makedirs(bronze_path.parent, exist_ok=True)
        os.makedirs(silver_path.parent, exist_ok=True)

        pq.write_table(self._signals_to_arrow_table(raw_signals), bronze_path)

        silver_signals, clean_stats = clean_bronze_to_silver(
            raw_signals,
            allowed_langs=allowed_langs,
        )
        pq.write_table(self._signals_to_arrow_table(silver_signals), silver_path)

        niche_path: Optional[Path] = None
        if update_niche_partition and silver_signals:
            niche_path = self._merge_into_niche_silver(niche_name, silver_signals)

        summary = {
            **clean_stats,
            "bronze_parquet": str(bronze_path),
            "silver_parquet": str(silver_path),
            "niche_silver_parquet": str(niche_path) if niche_path else None,
            "duckdb_enabled": HAS_DUCKDB,
        }
        return silver_signals, summary

    def _merge_into_niche_silver(self, niche_name: str, new_signals: Sequence[RawSignal]) -> Path:
        """Acumula sinais Silver anonimizados (sem vínculo a `tenant_id`) na partição compartilhada do nicho."""
        npath = self.silver_niche_path(niche_name)
        os.makedirs(npath.parent, exist_ok=True)

        merged_by_hash: Dict[str, RawSignal] = {}
        if npath.exists():
            try:
                existing_tbl = pq.read_table(npath)
                for es in self._arrow_table_to_signals(existing_tbl):
                    merged_by_hash[es.content_hash] = es
            except Exception:
                pass

        for ns in new_signals:
            # Garante anonimização estrita no cache de nicho (author_hash -> 'anon')
            anon_sig = RawSignal(
                platform=ns.platform,
                territory=ns.territory,
                source_url=ns.source_url,
                source_title=ns.source_title,
                query=ns.query,
                text=ns.text,
                author_hash="anon",
                lang=ns.lang,
                published_at=ns.published_at,
                collected_at=ns.collected_at,
                engagement=ns.engagement,
                evidence_type=ns.evidence_type,
                context=ns.context,
                content_hash=ns.content_hash,
                licence_basis="public_osint_lgpd_anonymized",
                signal_class=ns.signal_class or infer_signal_class(ns.platform, ns.territory),
                vertical_id=ns.vertical_id or slugify_niche(niche_name),
                evidence_class=ns.evidence_class or infer_evidence_class(ns.platform, ns.licence_basis),
                epistemic_level=ns.epistemic_level or "E1_observed",
            )
            merged_by_hash[anon_sig.content_hash] = anon_sig

        # Mantém até os 25.000 sinais mais relevantes/engajados por vertical
        ordered = sorted(
            merged_by_hash.values(),
            key=lambda s: (s.engagement, s.collected_at),
            reverse=True,
        )[:25000]
        pq.write_table(self._signals_to_arrow_table(ordered), npath)
        return npath

    def query_niche_silver_summary(self, niche_name: str) -> Dict[str, Any]:
        """Retorna estatísticas agregadas via DuckDB do Corpus Vertical acumulado."""
        npath = self.silver_niche_path(niche_name)
        if not npath.exists():
            return {"total": 0, "by_platform": {}, "by_evidence_class": {}, "by_signal_class": {}, "by_lang": {}}
        if HAS_DUCKDB and duckdb is not None:
            con = duckdb.connect(":memory:")
            try:
                p_str = str(npath).replace("\\", "/")
                total = int(con.execute("SELECT COUNT(*) FROM read_parquet(?)", [p_str]).fetchone()[0])
                cols = {r[0] for r in con.execute("DESCRIBE SELECT * FROM read_parquet(?)", [p_str]).fetchall()}

                def _grp(col: str) -> Dict[str, int]:
                    if col not in cols:
                        return {}
                    rows = con.execute(
                        f"SELECT {col}, COUNT(*) AS cnt FROM read_parquet(?) GROUP BY {col} ORDER BY cnt DESC",
                        [p_str],
                    ).fetchall()
                    return {str(r[0]): int(r[1]) for r in rows}

                return {
                    "total": total,
                    "by_platform": _grp("platform"),
                    "by_evidence_class": _grp("evidence_class"),
                    "by_signal_class": _grp("signal_class"),
                    "by_lang": _grp("lang"),
                }
            finally:
                con.close()
        tbl = pq.read_table(npath)
        sigs = self._arrow_table_to_signals(tbl)
        by_p: Dict[str, int] = {}
        by_ec: Dict[str, int] = {}
        by_sc: Dict[str, int] = {}
        by_l: Dict[str, int] = {}
        for s in sigs:
            by_p[s.platform] = by_p.get(s.platform, 0) + 1
            by_ec[s.evidence_class] = by_ec.get(s.evidence_class, 0) + 1
            by_sc[s.signal_class] = by_sc.get(s.signal_class, 0) + 1
            by_l[s.lang] = by_l.get(s.lang, 0) + 1
        return {
            "total": len(sigs),
            "by_platform": by_p,
            "by_evidence_class": by_ec,
            "by_signal_class": by_sc,
            "by_lang": by_l,
        }

    def read_niche_silver(
        self,
        niche_name: str,
        limit: int = 200,
        *,
        lang: Optional[str] = None,
    ) -> List[RawSignal]:
        npath = self.silver_niche_path(niche_name)
        if not npath.exists():
            return []
        target_lang = (lang or "").strip().lower() or None
        raw_limit = int(limit) * (3 if target_lang else 1)
        if HAS_DUCKDB and duckdb is not None:
            con = duckdb.connect(":memory:")
            try:
                parquet_str = str(npath).replace("\\", "/")
                if target_lang:
                    rel = con.sql(
                        "SELECT * FROM read_parquet($1) WHERE lower(lang) = $2 ORDER BY engagement DESC LIMIT $3",
                        params=[parquet_str, target_lang, raw_limit],
                    ).to_arrow_table()
                else:
                    rel = con.sql(
                        "SELECT * FROM read_parquet($1) ORDER BY engagement DESC LIMIT $2",
                        params=[parquet_str, raw_limit],
                    ).to_arrow_table()
                rows = self._arrow_table_to_signals(rel)
            finally:
                con.close()
        else:
            tbl = pq.read_table(npath)
            rows = self._arrow_table_to_signals(tbl)
            if target_lang:
                rows = [r for r in rows if (r.lang or "").strip().lower() == target_lang]

        if target_lang:
            verified = [
                r
                for r in rows
                if detect_language_fast(r.text, context_title=r.source_title) == target_lang
            ]
            return verified[:limit]
        return rows[:limit]

    def query_study_silver_summary(self, tenant_id: int, study_id: int) -> Dict[str, Any]:
        """Executa agregação analítica via DuckDB sobre o Parquet Silver do estudo."""
        spath = self.silver_study_path(tenant_id, study_id)
        if not spath.exists():
            return {"total": 0, "by_platform": {}, "by_evidence_type": {}}

        if HAS_DUCKDB and duckdb is not None:
            con = duckdb.connect(":memory:")
            try:
                p_str = str(spath).replace("\\", "/")
                total = int(con.execute("SELECT COUNT(*) FROM read_parquet(?)", [p_str]).fetchone()[0])
                plat_rows = con.execute(
                    "SELECT platform, COUNT(*) AS cnt FROM read_parquet(?) GROUP BY platform ORDER BY cnt DESC",
                    [p_str],
                ).fetchall()
                type_rows = con.execute(
                    "SELECT evidence_type, COUNT(*) AS cnt FROM read_parquet(?) GROUP BY evidence_type ORDER BY cnt DESC",
                    [p_str],
                ).fetchall()
                return {
                    "total": total,
                    "by_platform": {r[0]: int(r[1]) for r in plat_rows},
                    "by_evidence_type": {r[0]: int(r[1]) for r in type_rows},
                }
            finally:
                con.close()

        tbl = pq.read_table(spath)
        sigs = self._arrow_table_to_signals(tbl)
        by_p: Dict[str, int] = {}
        by_t: Dict[str, int] = {}
        for s in sigs:
            by_p[s.platform] = by_p.get(s.platform, 0) + 1
            by_t[s.evidence_type] = by_t.get(s.evidence_type, 0) + 1
        return {"total": len(sigs), "by_platform": by_p, "by_evidence_type": by_t}
