"""MARCO ZERO — Fetch publico etico para enriquecer sinais (X, Reddit, Reclame Aqui, Amazon, Google Maps).

Regras (alinhadas ao contrato de `collectors/base.py`: zero burla de login/paywall/CAPTCHA):
1. Respeita `robots.txt` do host (urllib.robotparser); se proibido, NAO busca.
2. User-Agent honesto e fixo (sem rotacao/disfarce de navegador).
3. Ritmo educado por host (`MIN_DELAY_S`) e limite de tamanho/tempo.
4. Ao encontrar 401/403/429, tela de login ou CAPTCHA: PARA aquele host (sem retry, sem proxy, sem bypass)
   e registra `blocked` com o motivo para a telemetria de fontes.
5. So paginas publicas retornadas pelo indice de busca (Serper) ou URLs publicas conhecidas.
"""
from __future__ import annotations

import logging
import os
import re
import time
from dataclasses import dataclass
from html import unescape
from typing import Any, Dict, List, Optional, Sequence
from urllib import robotparser
from urllib.parse import urlparse

import requests

logger = logging.getLogger("prisma.collectors.public_fetch")

USER_AGENT = os.getenv(
    "MZ_FETCH_USER_AGENT",
    "MarcoZeroResearchBot/1.0 (+https://marcozero.app/bot; pesquisa de mercado publica, LGPD)",
)
MIN_DELAY_S = float(os.getenv("MZ_FETCH_MIN_DELAY_S", "2.0"))
TIMEOUT_S = float(os.getenv("MZ_FETCH_TIMEOUT_S", "8"))
MAX_BYTES = 600_000

_BLOCK_MARKERS = (
    "captcha", "are you a robot", "não sou um robô", "nao sou um robo", "verify you are human",
    "unusual traffic", "acesse sua conta", "faça login", "faca login", "log in to", "sign in to",
    "cf-challenge", "attention required",
)


@dataclass
class FetchResult:
    url: str
    status: str  # ok | blocked | robots_disallowed | error | skipped
    text: str = ""
    title: str = ""
    reason: str = ""
    http_status: int = 0
    h1: str = ""
    h2s: List[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.h2s is None:
            self.h2s = []


def _decode_html_bytes(body: bytes, header_encoding: Optional[str]) -> str:
    """Decodifica HTML priorizando UTF-8 estrito antes de cair para latin-1."""
    if not body:
        return ""
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError:
        fallback = header_encoding if header_encoding and header_encoding.lower() != "utf-8" else "latin-1"
        return body.decode(fallback, errors="replace")


class PublicFetcher:
    def __init__(self) -> None:
        self._robots: Dict[str, Optional[robotparser.RobotFileParser]] = {}
        self._last_hit: Dict[str, float] = {}
        self._blocked_hosts: Dict[str, str] = {}

    def _allowed_by_robots(self, url: str) -> bool:
        host = urlparse(url).netloc
        if host not in self._robots:
            rp = robotparser.RobotFileParser()
            try:
                resp = requests.get(
                    f"{urlparse(url).scheme}://{host}/robots.txt",
                    headers={"User-Agent": USER_AGENT},
                    timeout=TIMEOUT_S,
                )
                if resp.status_code == 200:
                    rp.parse(resp.text.splitlines())
                    self._robots[host] = rp
                elif resp.status_code in (401, 403):
                    self._robots[host] = None  # bloqueio explicito -> tratar como proibido
                else:
                    rp.parse([])  # sem robots.txt => permitido
                    self._robots[host] = rp
            except Exception:
                self._robots[host] = None
        rp = self._robots[host]
        return bool(rp and rp.can_fetch(USER_AGENT, url))

    def fetch(self, url: str) -> FetchResult:
        host = urlparse(url).netloc
        if host in self._blocked_hosts:
            return FetchResult(url, "blocked", reason=f"host_bloqueado:{self._blocked_hosts[host]}")
        if not self._allowed_by_robots(url):
            return FetchResult(url, "robots_disallowed", reason="robots.txt nao permite o acesso automatizado")

        wait = MIN_DELAY_S - (time.monotonic() - self._last_hit.get(host, 0.0))
        if wait > 0:
            time.sleep(wait)
        self._last_hit[host] = time.monotonic()

        try:
            resp = requests.get(
                url,
                headers={"User-Agent": USER_AGENT, "Accept-Language": "pt-BR,pt;q=0.9"},
                timeout=TIMEOUT_S,
                stream=True,
            )
            body = resp.raw.read(MAX_BYTES, decode_content=True) if resp.raw else b""
            html = _decode_html_bytes(body, resp.encoding)
        except Exception as exc:
            return FetchResult(url, "error", reason=str(exc)[:160])

        if resp.status_code in (401, 403, 429):
            self._blocked_hosts[host] = f"http_{resp.status_code}"
            return FetchResult(url, "blocked", reason=f"http_{resp.status_code}", http_status=resp.status_code)
        if resp.status_code != 200:
            return FetchResult(url, "error", reason=f"http_{resp.status_code}", http_status=resp.status_code)

        low = html[:6000].lower()
        if any(m in low for m in _BLOCK_MARKERS):
            self._blocked_hosts[host] = "challenge_ou_login"
            return FetchResult(url, "blocked", reason="challenge_ou_login", http_status=200)

        title, text = extract_main_text(html)
        if len(text) < 60:
            return FetchResult(url, "skipped", title=title, reason="sem_texto_publico_relevante", http_status=200)
        h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)
        h1 = unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h1_m.group(1)))).strip()[:180] if h1_m else ""
        h2s: List[str] = []
        for hm in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, re.I | re.S):
            ht = unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", hm.group(1)))).strip()
            if 4 <= len(ht) <= 140 and ht not in h2s:
                h2s.append(ht)
            if len(h2s) >= 8:
                break
        return FetchResult(url, "ok", text=text, title=title, http_status=200, h1=h1, h2s=h2s)


def extract_main_text(html: str) -> tuple[str, str]:
    """Extrai titulo, meta description e paragrafos relevantes (sem dependencia obrigatoria de bs4)."""
    t = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    title = unescape(re.sub(r"\s+", " ", t.group(1))).strip() if t else ""
    parts: List[str] = []
    for m in re.finditer(
        r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]+content=["\'](.*?)["\']', html, re.I | re.S
    ):
        parts.append(unescape(m.group(1)))
    cleaned = re.sub(r"<(script|style|nav|footer|header|noscript)[^>]*>.*?</\1>", " ", html, flags=re.I | re.S)
    for m in re.finditer(r"<(?:p|li|blockquote)[^>]*>(.*?)</(?:p|li|blockquote)>", cleaned, re.I | re.S):
        txt = unescape(re.sub(r"<[^>]+>", " ", m.group(1)))
        txt = re.sub(r"\s+", " ", txt).strip()
        if len(txt) >= 60:
            parts.append(txt)
        if len(parts) >= 12:
            break
    seen: set[str] = set()
    uniq = [p for p in parts if not (p in seen or seen.add(p))]
    return title, " ".join(uniq)[:1800]


def enrich_signals_with_pages(signals: Sequence, fetcher: Optional[PublicFetcher] = None, max_pages: int = 6) -> Dict[str, Dict[str, int]]:
    """Para sinais vindos do indice publico, busca a pagina e anexa o texto extraido em `signal.meta['page_excerpt']`.

    Retorna telemetria por plataforma: {plataforma: {ok, blocked, robots, error}}.
    """
    f = fetcher or PublicFetcher()
    telemetry: Dict[str, Dict[str, int]] = {}
    fetched = 0
    for sig in signals:
        if fetched >= max_pages:
            break
        url = str(getattr(sig, "source_url", "") or "")
        if not url.startswith("http") or "google.com/maps" in url or "suggestqueries" in url:
            continue
        plat = str(getattr(sig, "platform", "web"))
        bucket = telemetry.setdefault(plat, {"ok": 0, "blocked": 0, "robots": 0, "error": 0})
        res = f.fetch(url)
        fetched += 1
        if res.status == "ok":
            sig.meta["page_excerpt"] = res.text
            sig.meta["page_title"] = res.title
            bucket["ok"] += 1
        elif res.status == "blocked":
            bucket["blocked"] += 1
        elif res.status == "robots_disallowed":
            bucket["robots"] += 1
        else:
            bucket["error"] += 1
    return telemetry


def fetch_competitor_home_promises(
    competitors: Sequence[Dict[str, Any]],
    fetcher: Optional[PublicFetcher] = None,
    max_sites: int = 4,
) -> Dict[str, int]:
    """Lê páginas públicas (home) dos concorrentes do Google Maps respeitando robots.txt/anti-bot.

    Preenche `observed_title`, `observed_promise` e `scrape_status` em cada concorrente elegível.
    """
    f = fetcher or PublicFetcher()
    stats = {"ok": 0, "blocked": 0, "robots": 0, "error": 0, "skipped": 0}
    attempts = 0
    for comp in competitors:
        if attempts >= max_sites:
            break
        url = str(comp.get("website") or "").strip()
        if not url.startswith("http"):
            continue
        low_u = url.lower()
        if any(s in low_u for s in ("instagram.com", "facebook.com", "whatsapp.com", "wa.me", "linktr.ee")):
            comp["scrape_status"] = "skipped_social_wall"
            stats["skipped"] += 1
            continue
        attempts += 1
        res = f.fetch(url)
        comp["scrape_status"] = res.status
        if res.status == "ok":
            comp["observed_title"] = res.title[:140]
            comp["observed_promise"] = res.text[:280]
            stats["ok"] += 1
        elif res.status == "blocked":
            stats["blocked"] += 1
        elif res.status == "robots_disallowed":
            stats["robots"] += 1
        elif res.status == "skipped":
            stats["skipped"] += 1
        else:
            stats["error"] += 1
    return stats

