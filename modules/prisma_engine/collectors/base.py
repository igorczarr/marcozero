"""
MARCO ZERO — Contrato Único `Collector`, `RawSignal`, `CollectorResult` e `CircuitBreaker` (S2).

Princípios inegociáveis:
1. Coleta exclusiva de sinais públicos (`licence_basis="public_osint_lgpd_anonymized"`):
   zero contas falsas/burner, zero burla de login/paywall/CAPTCHA.
2. Isolamento estrito de falhas: retry com backoff, circuit breaker por fonte e cache por consulta.
3. Rastreabilidade e transparência: toda execução retorna `CollectorResult` com `coverage`, `latency_ms`
   e `degradation_reason` explícito quando operando em modo degradado.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

logger = logging.getLogger("prisma.collectors")

BASE_DIR = Path(__file__).resolve().parents[3]
DEFAULT_COLLECTOR_CACHE_DIR = BASE_DIR / "storage" / "lake" / "_collector_cache"

RE_EMAIL = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
RE_PHONE = re.compile(r"(\+?\d{1,3}[\s-]?)?\(?\d{2,3}\)?[\s-]?\d{4,5}[\s-]?\d{4}")
RE_HANDLE = re.compile(r"@[\w\._]+")


def sanitize_public_text(text: str) -> str:
    """Anonimiza PII residual (e-mail, telefone, @handle) preservando o conteúdo semântico (LGPD art. 12)."""
    if not text:
        return ""
    clean = RE_EMAIL.sub("[e-mail protegido]", str(text))
    clean = RE_PHONE.sub("[telefone protegido]", clean)
    clean = RE_HANDLE.sub("[usuário]", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def hash_author(raw_author: Optional[str]) -> str:
    """Gera hash irreversível truncado do autor público sem armazenar handle/nome pessoal."""
    if not raw_author or not str(raw_author).strip():
        return "anon"
    digest = hashlib.sha256(f"mz-lgpd:{str(raw_author).strip().lower()}".encode("utf-8")).hexdigest()
    return f"au_{digest[:12]}"


def infer_evidence_type(text: str, default: str = "dor") -> str:
    low = (text or "").lower()
    if any(w in low for w in ("caro", "preço", "golpe", "engana", "reclama", "arrepend", "péssimo", "pessimo", "atraso", "suporte")):
        return "objecao"
    if any(w in low for w in ("difícil", "dificil", "não consigo", "nao consigo", "medo", "travado", "cansado", "frustra", "problema", "erro")):
        return "dor"
    if any(w in low for w in ("quero", "como fazer", "melhor forma", "sonho", "preciso", "resultado", "vale a pena", "recomenda")):
        return "desejo"
    return default


def infer_evidence_class(platform: str, licence_basis: str = "") -> str:
    """Classifica o sinal em uma das 4 classes funcionais de evidência (A/B/C/D)."""
    plat = (platform or "").strip().lower()
    basis = (licence_basis or "").strip().lower()
    if plat in {"interview", "focus_group", "survey", "conjoint", "maxdiff", "primary_field"} or "primary" in basis:
        return "A_primary"
    if plat in {"crm", "sales_tx", "support_ticket", "analytics_internal", "internal_data"} or "internal" in basis:
        return "B_internal"
    if plat in {"academic_paper", "openalex", "ibge", "sebrae", "official_report", "industry_report"} or "secondary" in basis:
        return "C_secondary"
    return "D_digital"


def infer_signal_class(platform: str, territory: str = "") -> str:
    """Classifica o canal epistemológico do sinal coletado."""
    plat = (platform or "").strip().lower()
    if plat in {"google_autocomplete", "google_busca"}:
        return "search_intent"
    if plat in {
        "reclame_aqui",
        "google_business",
        "google_maps",
        "amazon",
        "mercado_livre",
        "app_store",
        "google_play",
    }:
        return "buyer_review"
    if plat in {"meta_ads_library", "seo_page", "landing_page"}:
        return "competitor_offer"
    if (territory or "").strip().lower() == "demanda":
        return "search_intent"
    return "spontaneous_voice"


@dataclass
class RawSignal:
    platform: str
    territory: str
    source_url: str
    source_title: str
    query: str
    text: str
    author_hash: str = "anon"
    lang: str = "pt"
    published_at: Optional[str] = None
    collected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    engagement: int = 0
    evidence_type: str = "dor"
    context: str = ""
    content_hash: str = ""
    licence_basis: str = "public_osint_lgpd_anonymized"
    signal_class: str = ""
    vertical_id: str = ""
    evidence_class: str = ""
    epistemic_level: str = ""
    meta: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.text = sanitize_public_text(self.text)
        if not self.published_at:
            self.published_at = datetime.now(timezone.utc).strftime("%Y-%m")
        if not self.signal_class:
            self.signal_class = infer_signal_class(self.platform, self.territory)
        if not self.evidence_class:
            self.evidence_class = infer_evidence_class(self.platform, self.licence_basis)
        if not self.epistemic_level:
            self.epistemic_level = (
                "E4_hypothesis"
                if self.licence_basis == "contextual_market_baseline"
                else "E1_observed"
            )
        if not self.content_hash:
            base = f"{self.platform}:{self.query}:{self.text[:160].lower()}"
            self.content_hash = hashlib.sha1(base.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RawSignal":
        allowed = {f.name for f in cls.__dataclass_fields__.values()}  # type: ignore[attr-defined]
        filtered = {k: v for k, v in data.items() if k in allowed}
        return cls(**filtered)


@dataclass
class CollectorResult:
    source: str
    status: str  # ok | partial | skipped | degraded | error
    signals: List[RawSignal] = field(default_factory=list)
    queries_attempted: int = 0
    queries_succeeded: int = 0
    coverage: float = 0.0
    latency_ms: int = 0
    cache_hit: bool = False
    degradation_reason: Optional[str] = None
    error: Optional[str] = None
    meta: Dict[str, Any] = field(default_factory=dict)


class CircuitBreaker:
    """Circuit breaker leve em memória por fonte para impedir cascatas de timeout."""

    def __init__(self, failure_threshold: int = 3, recovery_timeout_s: int = 300):
        self.failure_threshold = failure_threshold
        self.recovery_timeout_s = recovery_timeout_s
        self._failures: Dict[str, int] = {}
        self._opened_at: Dict[str, float] = {}

    def is_open(self, source: str) -> bool:
        opened = self._opened_at.get(source)
        if opened is None:
            return False
        if (time.monotonic() - opened) >= self.recovery_timeout_s:
            # Meio-aberto: permite nova tentativa
            self._opened_at.pop(source, None)
            self._failures[source] = 0
            return False
        return True

    def record_success(self, source: str) -> None:
        self._failures[source] = 0
        self._opened_at.pop(source, None)

    def record_failure(self, source: str) -> None:
        cnt = self._failures.get(source, 0) + 1
        self._failures[source] = cnt
        if cnt >= self.failure_threshold:
            self._opened_at[source] = time.monotonic()

    def reset(self, source: Optional[str] = None) -> None:
        if source is None:
            self._failures.clear()
            self._opened_at.clear()
        else:
            self._failures.pop(source, None)
            self._opened_at.pop(source, None)


GLOBAL_CIRCUIT_BREAKER = CircuitBreaker(failure_threshold=3, recovery_timeout_s=300)


class Collector(ABC):
    """Contrato único para todos os coletores de sinais públicos do PRISMA v3."""

    source: str = "generic"
    territory: str = "voz_consumidor"

    def __init__(
        self,
        *,
        max_retries: int = 2,
        retry_backoff_s: float = 0.6,
        cache_ttl_hours: int = 24,
        cache_dir: Optional[Path] = None,
        circuit_breaker: Optional[CircuitBreaker] = None,
    ):
        self.max_retries = max_retries
        self.retry_backoff_s = retry_backoff_s
        self.cache_ttl_hours = cache_ttl_hours
        self.cache_dir = Path(cache_dir) if cache_dir else DEFAULT_COLLECTOR_CACHE_DIR
        self.circuit_breaker = circuit_breaker or GLOBAL_CIRCUIT_BREAKER
        os.makedirs(self.cache_dir, exist_ok=True)

    def _cache_file(self, query: str, limit: int) -> Path:
        key_raw = f"{self.source}|{query.strip().lower()}|{limit}"
        digest = hashlib.sha256(key_raw.encode("utf-8")).hexdigest()[:16]
        return self.cache_dir / f"{self.source}_{digest}.json"

    def _read_cache(self, query: str, limit: int) -> Optional[List[RawSignal]]:
        if self.cache_ttl_hours <= 0:
            return None
        cfile = self._cache_file(query, limit)
        if not cfile.exists():
            return None
        try:
            payload = json.loads(cfile.read_text(encoding="utf-8"))
            ts = datetime.fromisoformat(payload["cached_at"])
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - ts > timedelta(hours=self.cache_ttl_hours):
                return None
            return [RawSignal.from_dict(it) for it in payload.get("signals", [])]
        except Exception:
            return None

    def _write_cache(self, query: str, limit: int, signals: List[RawSignal]) -> None:
        if self.cache_ttl_hours <= 0 or not signals:
            return
        cfile = self._cache_file(query, limit)
        try:
            envelope = {
                "source": self.source,
                "query": query,
                "cached_at": datetime.now(timezone.utc).isoformat(),
                "signals": [s.to_dict() for s in signals],
            }
            tmp = cfile.with_suffix(".tmp")
            tmp.write_text(json.dumps(envelope, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, cfile)
        except Exception:
            pass

    def _call_with_retry(self, fn: Callable[[], List[RawSignal]]) -> List[RawSignal]:
        last_exc: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                return fn()
            except Exception as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    time.sleep(self.retry_backoff_s * (2 ** attempt))
        if last_exc:
            raise last_exc
        return []

    @abstractmethod
    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        """
        Executa a coleta pública para uma única query/alvo.
        Retorna `(signals, degradation_reason_opcional)`.
        """
        raise NotImplementedError

    def collect(
        self,
        queries: List[str],
        *,
        limit_per_query: int = 10,
        use_cache: bool = True,
        context: Optional[Dict[str, Any]] = None,
    ) -> CollectorResult:
        """Executa a coleta resiliente em lote para `queries` respeitando cache e circuit breaker."""
        t0 = time.perf_counter()
        clean_queries = [q.strip() for q in queries if q and str(q).strip()]
        if not clean_queries:
            return CollectorResult(source=self.source, status="skipped", degradation_reason="empty_queries")

        if self.circuit_breaker.is_open(self.source):
            return CollectorResult(
                source=self.source,
                status="degraded",
                queries_attempted=len(clean_queries),
                queries_succeeded=0,
                coverage=0.0,
                latency_ms=int((time.perf_counter() - t0) * 1000),
                degradation_reason="circuit_breaker_open",
                error=f"Circuit breaker aberto para '{self.source}' após falhas consecutivas.",
            )

        all_signals: List[RawSignal] = []
        succeeded = 0
        any_cache_hit = False
        degradations: List[str] = []
        errors: List[str] = []

        for q in clean_queries:
            if use_cache:
                cached = self._read_cache(q, limit_per_query)
                if cached is not None:
                    all_signals.extend(cached)
                    succeeded += 1
                    any_cache_hit = True
                    continue

            try:
                sigs, deg_reason = self._call_with_retry(
                    lambda query_val=q: self._collect_single_query(query_val, limit_per_query, context)
                )
                succeeded += 1
                self.circuit_breaker.record_success(self.source)
                if deg_reason and deg_reason not in degradations:
                    degradations.append(deg_reason)
                if sigs:
                    all_signals.extend(sigs[:limit_per_query])
                    if use_cache:
                        self._write_cache(q, limit_per_query, sigs[:limit_per_query])
            except Exception as exc:
                self.circuit_breaker.record_failure(self.source)
                errors.append(f"{q}: {exc}")
                logger.warning("[Collector:%s] Falha em '%s': %s", self.source, q, exc)

        coverage = round(succeeded / len(clean_queries), 3)
        deg_joined = "; ".join(degradations) if degradations else None
        err_joined = "; ".join(errors) if errors else None

        if succeeded == len(clean_queries):
            status = "degraded" if (deg_joined and not all_signals) else "ok"
        elif succeeded > 0:
            status = "partial"
        else:
            status = "error"

        return CollectorResult(
            source=self.source,
            status=status,
            signals=all_signals,
            queries_attempted=len(clean_queries),
            queries_succeeded=succeeded,
            coverage=coverage,
            latency_ms=int((time.perf_counter() - t0) * 1000),
            cache_hit=any_cache_hit,
            degradation_reason=deg_joined,
            error=err_joined,
        )
