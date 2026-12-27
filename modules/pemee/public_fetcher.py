"""PEMEE — Fetcher HTTP publico etico (robots.txt, SSRF, deteccao anti-bot sem bypass) e extrator HTML."""
from __future__ import annotations

import hashlib
import ipaddress
import re
from datetime import datetime, timezone
from typing import List, Optional
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field

DEFAULT_USER_AGENT = "MarcoZero-PEMEE-AuditBot/1.0 (+ethical-public-research)"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024

_BLOCK_MARKERS = (
    "cf-turnstile",
    "g-recaptcha",
    "hcaptcha",
    "attention required! | cloudflare",
    "verify you are human",
    "just a moment...",
    "enable javascript and cookies to continue",
)
_PRICE_RE = re.compile(r"(?:\d+x\s+de\s+R\$\s?[\d.,]+|R\$\s?[\d.,]+|US\$\s?[\d.,]+)", re.IGNORECASE)
_GUARANTEE_TERMS = ("garantia", "reembolso", "incondicional", "dias de teste", "devolucao", "devolução")
_FUNNEL_LINK_TERMS = (
    "checkout", "hotmart", "kiwify", "stripe", "eduzz", "wa.me", "whatsapp",
    "calendly", "agend", "obrigado", "vsl", "cadastro", "aplicacao",
)
_CTA_TERMS = (
    "quero", "agendar", "diagnostico", "diagnóstico", "comecar", "começar",
    "falar", "garantir", "inscrever", "aplicar", "solicitar", "saiba mais",
    "baixar", "acessar", "contratar", "ver plano", "comprar", "marcar",
)


class BlockedCaptureError(RuntimeError):
    """Levantada quando uma pagina apresenta CAPTCHA, challenge anti-bot, login ou paywall."""


class PublicFetchResult(BaseModel):
    url: str
    final_url: str
    status_code: int
    content_type: str
    raw_html: str
    plain_text: str
    content_hash: str
    robots_allowed: bool
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ExtractedFunnelSignals(BaseModel):
    title: str = ""
    meta_description: str = ""
    h1_headings: List[str] = Field(default_factory=list)
    h2_headings: List[str] = Field(default_factory=list)
    ctas: List[str] = Field(default_factory=list)
    price_mentions: List[str] = Field(default_factory=list)
    guarantee_mentions: List[str] = Field(default_factory=list)
    funnel_links: List[str] = Field(default_factory=list)
    excerpt_candidates: List[str] = Field(default_factory=list)


def compute_content_sha256(content: str) -> str:
    """Normaliza quebras de linha e bordas antes de calcular SHA-256 deterministico."""
    normalized = content.replace("\r\n", "\n").replace("\r", "\n").strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def validate_public_url(url: str) -> str:
    """Valida URL HTTP(S) publica bloqueando destinos locais, privados ou reservados (anti-SSRF)."""
    cleaned = (url or "").strip()
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Esquema de URL invalido para coleta publica: '{parsed.scheme}'.")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError("URL sem hostname valido.")
    if host == "localhost" or host.endswith(".local") or host.endswith(".internal"):
        raise ValueError(f"Host local/interno bloqueado por seguranca (SSRF): '{host}'.")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return cleaned
    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
        raise ValueError(f"Endereco IP nao publico bloqueado por seguranca (SSRF): '{host}'.")
    return cleaned


def check_robots_allowed(url: str, user_agent: str, client: httpx.Client) -> bool:
    """Consulta robots.txt com timeout curto e retorna se o user-agent pode acessar a URL."""
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        resp = client.get(robots_url, timeout=5.0, headers={"User-Agent": user_agent})
    except httpx.HTTPError:
        return True
    if resp.status_code in {404, 410}:
        return True
    if resp.status_code in {401, 403}:
        return False
    if resp.status_code >= 500 or resp.status_code != 200:
        return True
    rp = RobotFileParser()
    rp.parse(resp.text.splitlines())
    return rp.can_fetch(user_agent, url)


def detect_access_block(status_code: int, body: str) -> Optional[str]:
    """Detecta bloqueios de acesso ou desafios anti-bot sem jamais tentar contorna-los."""
    if status_code in {401, 403, 429}:
        return f"HTTP {status_code} (acesso restrito ou rate limit)"
    lowered = (body or "").lower()
    for marker in _BLOCK_MARKERS:
        if marker in lowered:
            return f"Marcador de protecao anti-bot/CAPTCHA detectado: '{marker}'"
    return None


def _html_to_plain_text(raw_html: str) -> str:
    soup = BeautifulSoup(raw_html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    lines = [re.sub(r"\s+", " ", line).strip() for line in soup.get_text("\n").splitlines()]
    return "\n".join(line for line in lines if line)


def _dedup_keep_order(items: List[str], limit: int) -> List[str]:
    seen: set[str] = set()
    out: List[str] = []
    for raw in items:
        clean = re.sub(r"\s+", " ", raw).strip()
        if not clean:
            continue
        key = clean.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(clean)
        if len(out) >= limit:
            break
    return out


def extract_funnel_signals(html: str, base_url: str = "") -> ExtractedFunnelSignals:
    """Extrai sinais deterministicos de oferta, headline, CTA, garantia e links de funil."""
    soup = BeautifulSoup(html or "", "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    meta_tag = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
    meta_desc = str(meta_tag.get("content", "")).strip() if meta_tag else ""
    h1s = _dedup_keep_order([h.get_text(" ", strip=True) for h in soup.find_all("h1")], 10)
    h2s = _dedup_keep_order([h.get_text(" ", strip=True) for h in soup.find_all("h2")], 10)

    cta_raw: List[str] = []
    funnel_links_raw: List[str] = []
    for el in soup.find_all(["button", "a"]):
        text = el.get_text(" ", strip=True)
        classes = " ".join(el.get("class") or []).lower()
        text_l = text.lower()
        is_cta = (
            el.name == "button"
            or "btn" in classes
            or "cta" in classes
            or any(term in text_l for term in _CTA_TERMS)
        )
        if is_cta and 2 <= len(text) <= 80:
            cta_raw.append(text)
        if el.name == "a" and el.get("href"):
            href = str(el["href"]).strip()
            abs_url = urljoin(base_url, href) if base_url else href
            if any(term in abs_url.lower() for term in _FUNNEL_LINK_TERMS):
                funnel_links_raw.append(abs_url)

    plain = _html_to_plain_text(html or "")
    prices = _dedup_keep_order(_PRICE_RE.findall(plain), 15)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", plain) if s.strip()]
    guarantees = _dedup_keep_order(
        [s for s in sentences if any(term in s.lower() for term in _GUARANTEE_TERMS) and len(s) >= 15],
        8,
    )
    excerpt_blocks = [
        p.get_text(" ", strip=True)
        for p in soup.find_all(["p", "li", "blockquote"])
        if len(p.get_text(" ", strip=True)) >= 35
    ]

    return ExtractedFunnelSignals(
        title=title,
        meta_description=meta_desc,
        h1_headings=h1s,
        h2_headings=h2s,
        ctas=_dedup_keep_order(cta_raw, 10),
        price_mentions=prices,
        guarantee_mentions=guarantees,
        funnel_links=_dedup_keep_order(funnel_links_raw, 15),
        excerpt_candidates=_dedup_keep_order(excerpt_blocks, 12),
    )


def fetch_public_url(
    url: str,
    *,
    timeout_seconds: float = 15.0,
    user_agent: str = DEFAULT_USER_AGENT,
    client: Optional[httpx.Client] = None,
) -> PublicFetchResult:
    """Captura HTML publico respeitando anti-SSRF, robots.txt, limite de bytes e bloqueio anti-bot."""
    validated_url = validate_public_url(url)
    owns_client = client is None
    http_client = client or httpx.Client(follow_redirects=True, timeout=timeout_seconds)
    try:
        if not check_robots_allowed(validated_url, user_agent, http_client):
            raise PermissionError(f"robots.txt proibe coleta desta URL: {validated_url}")

        resp = http_client.get(
            validated_url,
            timeout=timeout_seconds,
            headers={"User-Agent": user_agent, "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9"},
        )
        final_url = validate_public_url(str(resp.url))
        raw_bytes = resp.content[:MAX_RESPONSE_BYTES]
        raw_html = raw_bytes.decode(resp.encoding or "utf-8", errors="replace")
        block_reason = detect_access_block(resp.status_code, raw_html)
        if block_reason:
            raise BlockedCaptureError(f"Coleta interrompida sem bypass em {final_url}: {block_reason}")
        if resp.status_code >= 400:
            raise RuntimeError(f"Falha HTTP {resp.status_code} ao acessar {final_url}")

        plain_text = _html_to_plain_text(raw_html)
        return PublicFetchResult(
            url=validated_url,
            final_url=final_url,
            status_code=resp.status_code,
            content_type=resp.headers.get("content-type", "text/html").split(";")[0].strip(),
            raw_html=raw_html,
            plain_text=plain_text,
            content_hash=compute_content_sha256(plain_text or raw_html),
            robots_allowed=True,
        )
    finally:
        if owns_client:
            http_client.close()
