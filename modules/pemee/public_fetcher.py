"""PEMEE — Fetcher HTTP publico etico (robots.txt, SSRF, anti-bot sem bypass) e extrator HTML."""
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

_HARD_BLOCK_MARKERS = (
    "cf-turnstile", "attention required! | cloudflare", "verify you are human",
    "just a moment...", "enable javascript and cookies to continue",
    "checking your browser before accessing", "please complete the security check",
)
_CAPTCHA_WIDGET_MARKERS = ("g-recaptcha", "hcaptcha")
_BLOCK_TITLE_TERMS = ("captcha", "access denied", "attention required", "just a moment", "security check", "blocked")
_PRICE_RE = re.compile(
    r"(?:\d+x\s+de\s+)?(?:R\$|US\$)\s?[\d.,]+(?:(?:\s+(?:milh[õo]es|milh[ãa]o|bilh[õo]es|bilh[ãa]o|trilh[õo]es|trilh[ãa]o|mil|bi|mi)\b)|(?:[kKmMbB]\b))?",
    re.IGNORECASE,
)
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
_UI_NOISE_CTAS = frozenset({
    "alto contraste", "aumentar fonte", "diminuir fonte", "acessibilidade", "enviar", "fechar",
    "menu", "buscar", "pesquisar", "aceitar", "aceitar cookies", "recusar",
    "política de privacidade", "politica de privacidade", "termos de uso",
    "pular para o conteúdo", "pular para o conteudo", "voltar ao topo", "ver todos",
    "carregar mais", "compartilhar",
})
_NOISE_EXCERPT_PREFIXES = (
    "conteúdos gratuitos", "conteudos gratuitos", "utilizamos cookies", "usamos cookies",
    "política de privacidade", "politica de privacidade", "aceitar cookies",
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
    try:
        resp = client.get(f"{parsed.scheme}://{parsed.netloc}/robots.txt", timeout=5.0, headers={"User-Agent": user_agent})
    except httpx.HTTPError:
        return True
    if resp.status_code in {404, 410} or resp.status_code >= 500 or resp.status_code != 200:
        return resp.status_code not in {401, 403}
    rp = RobotFileParser()
    rp.parse(resp.text.splitlines())
    return rp.can_fetch(user_agent, url)


def detect_access_block(status_code: int, body: str) -> Optional[str]:
    """Detecta bloqueios de acesso ou desafios anti-bot sem jamais tentar contorna-los."""
    if status_code in {401, 403, 429}:
        return f"HTTP {status_code} (acesso restrito ou rate limit)"
    lowered = (body or "").lower()
    for marker in _HARD_BLOCK_MARKERS:
        if marker in lowered:
            return f"Marcador de protecao anti-bot/CAPTCHA detectado: '{marker}'"
    for marker in _CAPTCHA_WIDGET_MARKERS:
        if marker not in lowered:
            continue
        soup = BeautifulSoup(body or "", "html.parser")
        title_l = soup.title.get_text(" ", strip=True).lower() if soup.title else ""
        if any(term in title_l for term in _BLOCK_TITLE_TERMS):
            return f"Challenge anti-bot/CAPTCHA detectado no titulo com '{marker}'"
        for tag in soup(["script", "style", "noscript", "form", "nav", "footer"]):
            tag.decompose()
        non_form_text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()
        has_editorial = any(len(el.get_text(" ", strip=True)) >= 40 for el in soup.find_all(["h1", "h2", "p", "article", "section"]))
        if len(non_form_text) < 400 or not has_editorial:
            return f"Interstitial/challenge anti-bot/CAPTCHA detectado: '{marker}'"
    return None


def _pack_units(units: List[str], max_chars: int, sep: str) -> List[str]:
    chunks: List[str] = []
    cur = ""
    for piece in units:
        if not piece:
            continue
        if len(piece) > max_chars:
            if cur:
                chunks.append(cur)
                cur = ""
            chunks.extend(_pack_units(piece.split(), max_chars, " "))
            continue
        cand = f"{cur}{sep}{piece}" if cur else piece
        if len(cand) <= max_chars:
            cur = cand
        else:
            chunks.append(cur)
            cur = piece
    if cur:
        chunks.append(cur)
    return chunks


def segment_raw_text(raw_text: str, *, max_chars: int = 800, max_blocks: int = 20) -> List[str]:
    """Segmenta texto bruto em blocos coerentes sem truncar abruptamente nem cortar palavras."""
    normalized = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return []
    blocks: List[str] = []
    for para in (p.strip() for p in re.split(r"\n\s*\n", normalized) if p.strip()):
        if len(para) <= max_chars:
            blocks.append(para)
        else:
            blocks.extend(_pack_units([u.strip() for u in re.split(r"\n+|(?<=[.!?])\s+", para)], max_chars, "\n"))
        if len(blocks) >= max_blocks:
            break
    return blocks[:max_blocks]


def _html_to_plain_text(raw_html: str) -> str:
    soup = BeautifulSoup(raw_html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return "\n".join(ln for ln in (re.sub(r"\s+", " ", line).strip() for line in soup.get_text("\n").splitlines()) if ln)


def _dedup_keep_order(items: List[str], limit: int) -> List[str]:
    seen: set[str] = set()
    out: List[str] = []
    for raw in items:
        clean = re.sub(r"\s+", " ", raw).strip()
        if not clean or clean.lower() in seen:
            continue
        seen.add(clean.lower())
        out.append(clean)
        if len(out) >= limit:
            break
    return out


def extract_funnel_signals(html: str, base_url: str = "") -> ExtractedFunnelSignals:
    """Extrai sinais deterministicos de oferta, headline, CTA, garantia e links de funil."""
    full_soup = BeautifulSoup(html or "", "html.parser")
    title = full_soup.title.get_text(" ", strip=True) if full_soup.title else ""
    meta_tag = full_soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
    meta_desc = str(meta_tag.get("content", "")).strip() if meta_tag else ""
    funnel_links_raw = [
        abs_url for el in full_soup.find_all("a", href=True)
        if any(t in (abs_url := (urljoin(base_url, str(el["href"]).strip()) if base_url else str(el["href"]).strip())).lower() for t in _FUNNEL_LINK_TERMS)
    ]

    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "footer", "aside"]):
        tag.decompose()
    for el in soup.find_all(attrs={"role": re.compile(r"^(navigation|contentinfo|complementary)$", re.I)}):
        el.decompose()

    h1s = _dedup_keep_order([h.get_text(" ", strip=True) for h in soup.find_all("h1")], 10)
    h2s = _dedup_keep_order([h.get_text(" ", strip=True) for h in soup.find_all("h2")], 10)
    cta_raw: List[str] = []
    for el in soup.find_all(["button", "a"]):
        text = re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()
        text_l = text.lower()
        classes = " ".join(el.get("class") or []).lower()
        if text_l in _UI_NOISE_CTAS:
            continue
        if (el.name == "button" or "btn" in classes or "cta" in classes or any(t in text_l for t in _CTA_TERMS)) and 2 <= len(text) <= 80:
            cta_raw.append(text)

    plain = _html_to_plain_text(str(soup))
    prices = _dedup_keep_order(_PRICE_RE.findall(plain), 15)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", plain) if s.strip()]
    guarantees = _dedup_keep_order([s for s in sentences if len(s) >= 15 and any(t in s.lower() for t in _GUARANTEE_TERMS)], 8)
    excerpts: List[str] = []
    for el in soup.find_all(["p", "blockquote", "li"]):
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()
        if any(txt.lower().startswith(p) for p in _NOISE_EXCERPT_PREFIXES):
            continue
        if (el.name == "li" and (len(txt) < 45 or (not any(c in txt for c in ".,;:!?") and len(txt.split()) < 7))) or (el.name != "li" and len(txt) < 35):
            continue
        excerpts.append(txt)

    return ExtractedFunnelSignals(
        title=title, meta_description=meta_desc, h1_headings=h1s, h2_headings=h2s,
        ctas=_dedup_keep_order(cta_raw, 10), price_mentions=prices, guarantee_mentions=guarantees,
        funnel_links=_dedup_keep_order(funnel_links_raw, 15), excerpt_candidates=_dedup_keep_order(excerpts, 12),
    )


def fetch_public_url(
    url: str, *, timeout_seconds: float = 15.0, user_agent: str = DEFAULT_USER_AGENT,
    client: Optional[httpx.Client] = None,
) -> PublicFetchResult:
    """Captura HTML publico respeitando anti-SSRF, robots.txt, limite de bytes e bloqueio anti-bot."""
    validated_url = validate_public_url(url)
    owns_client = client is None
    http_client = client or httpx.Client(follow_redirects=True, timeout=timeout_seconds)
    try:
        if not check_robots_allowed(validated_url, user_agent, http_client):
            raise PermissionError(f"robots.txt proibe coleta desta URL: {validated_url}")
        resp = http_client.get(validated_url, timeout=timeout_seconds, headers={"User-Agent": user_agent, "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9"})
        final_url = validate_public_url(str(resp.url))
        raw_html = resp.content[:MAX_RESPONSE_BYTES].decode(resp.encoding or "utf-8", errors="replace")
        block_reason = detect_access_block(resp.status_code, raw_html)
        if block_reason:
            raise BlockedCaptureError(f"Coleta interrompida sem bypass em {final_url}: {block_reason}")
        if resp.status_code >= 400:
            raise RuntimeError(f"Falha HTTP {resp.status_code} ao acessar {final_url}")
        plain_text = _html_to_plain_text(raw_html)
        return PublicFetchResult(
            url=validated_url, final_url=final_url, status_code=resp.status_code,
            content_type=resp.headers.get("content-type", "text/html").split(";")[0].strip(),
            raw_html=raw_html, plain_text=plain_text, content_hash=compute_content_sha256(plain_text or raw_html),
            robots_allowed=True,
        )
    finally:
        if owns_client:
            http_client.close()
