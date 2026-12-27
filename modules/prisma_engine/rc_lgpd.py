"""Validacao por medium, extracao (Docling/PyMuPDF/JSON/Markdown) e redacao PII LGPD (Etapa 3)."""
from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence, Tuple

_SUPPORTED_LANGS = {"pt", "en", "es"}
_LANG_STOPWORDS = {
    "pt": {"que", "para", "com", "uma", "nao", "por", "mais", "como", "sobre", "entre", "empresa", "processo", "cliente", "equipe", "hoje", "aqui", "voce", "nosso"},
    "en": {"the", "and", "that", "with", "for", "from", "which", "between", "their", "this", "team", "company", "process", "because", "when", "have", "would"},
    "es": {"que", "para", "con", "una", "por", "mas", "como", "sobre", "entre", "empresa", "proceso", "cliente", "equipo", "hoy", "nosotros", "pero", "cuando"},
}

_TURN_LINE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*[^*\n]{1,40}\*\*|(?:entrevistador|entrevistado|participante|interviewer|participant|respondent|speaker|p|e|q|a|r)\s*\d{0,2})\s*[:\-]\s*\S+",
    re.IGNORECASE | re.MULTILINE,
)

_CNPJ_RE = re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b|\b\d{14}\b")
_CPF_RE = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PROFILE_URL_RE = re.compile(
    r"https?://(?:www\.)?(?:linkedin\.com/in|instagram\.com|x\.com|twitter\.com|facebook\.com|wa\.me)/[^\s)>\]]+",
    re.IGNORECASE,
)
_PHONE_RE = re.compile(r"(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)?(?:9\d{4}|\d{4})[-\s.]\d{4}\b|\+55\d{10,11}\b")
_HANDLE_RE = re.compile(r"(?<![\w.])@[A-Za-z0-9_.]{3,40}\b")


def detect_supported_language(text: str) -> str:
    norm = "".join(
        ch for ch in unicodedata.normalize("NFKD", str(text or "")) if not unicodedata.combining(ch)
    ).lower()
    tokens = re.findall(r"[a-z]{2,}", norm)
    if len(tokens) < 4:
        return "unknown"
    scores = {lang: sum(1 for tok in tokens if tok in words) for lang, words in _LANG_STOPWORDS.items()}
    best_lang = max(scores, key=lambda k: scores[k])
    return best_lang if scores[best_lang] >= 2 else "unknown"


def _extract_pdf_text(pdf_bytes: bytes) -> Tuple[str, str]:
    try:
        from docling.document_converter import DocumentConverter  # type: ignore
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=True) as tmp:
            tmp.write(pdf_bytes)
            tmp.flush()
            res = DocumentConverter().convert(tmp.name)
            return res.document.export_to_markdown(), "docling"
    except ImportError:
        pass
    import fitz  # PyMuPDF
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        text = "\n\n".join(page.get_text("text") or "" for page in doc).strip()
    finally:
        doc.close()
    return text, "markdown_direct"


def _parse_crm_tabular(raw_text: Optional[str], raw_records: Optional[List[Dict[str, Any]]]) -> Tuple[List[Dict[str, Any]], str]:
    if raw_records is not None:
        if not isinstance(raw_records, list) or not raw_records or not all(isinstance(r, dict) and r for r in raw_records):
            raise ValueError("INVALID_CRM_EXPORT: raw_records deve ser lista nao-vazia de objetos.")
        return raw_records, json.dumps(raw_records, ensure_ascii=False, sort_keys=True)
    txt = str(raw_text or "").strip()
    if not txt:
        raise ValueError("INVALID_CRM_EXPORT: export CRM vazio.")
    if txt.startswith("["):
        parsed = json.loads(txt)
        return _parse_crm_tabular(None, parsed)
    delim = "\t" if "\t" in txt.splitlines()[0] else (";" if ";" in txt.splitlines()[0] else ",")
    reader = csv.DictReader(io.StringIO(txt), delimiter=delim)
    rows = [dict(r) for r in reader if any(str(v or "").strip() for v in r.values())]
    if not reader.fieldnames or not rows:
        raise ValueError("INVALID_CRM_EXPORT: CSV/TSV exige cabecalho e ao menos 1 linha de dados.")
    return rows, json.dumps(rows, ensure_ascii=False, sort_keys=True)


def extract_and_validate_medium(
    *,
    medium: str,
    raw_text: Optional[str] = None,
    raw_records: Optional[List[Dict[str, Any]]] = None,
    pdf_bytes: Optional[bytes] = None,
    extractor_hint: Optional[str] = None,
) -> Dict[str, Any]:
    """Extrai texto bruto e valida estrutura minima conforme Spec §7."""
    m = str(medium or "").strip().lower()
    if pdf_bytes:
        extracted_text, engine = _extract_pdf_text(pdf_bytes)
        mime_type = "application/pdf"
        raw_bytes = pdf_bytes
    elif m == "crm_export":
        rows, canonical_json = _parse_crm_tabular(raw_text, raw_records)
        extracted_text = "\n".join(" | ".join(f"{k}: {v}" for k, v in r.items()) for r in rows)
        engine = "json_direct"
        mime_type = "application/json"
        raw_bytes = canonical_json.encode("utf-8")
    else:
        extracted_text = str(raw_text or "").strip()
        engine = extractor_hint if extractor_hint in {"docling", "json_direct", "markdown_direct", "collector"} else "markdown_direct"
        mime_type = "application/json" if engine == "json_direct" else "text/markdown"
        raw_bytes = extracted_text.encode("utf-8")

    useful_chars = len(re.sub(r"\s+", "", extracted_text))
    lang = detect_supported_language(extracted_text)
    turn_count = len(_TURN_LINE_RE.findall(extracted_text))

    if m == "interview_transcript":
        if turn_count == 0 and extracted_text.lstrip().startswith("["):
            try:
                turns = json.loads(extracted_text)
                if isinstance(turns, list) and all(isinstance(t, dict) and t.get("speaker") and t.get("text") for t in turns):
                    turn_count = len(turns)
                    extracted_text = "\n".join(f"{t['speaker']}: {t['text']}" for t in turns)
                    useful_chars = len(re.sub(r"\s+", "", extracted_text))
                    lang = detect_supported_language(extracted_text)
                    engine = "json_direct"
                    mime_type = "application/json"
            except json.JSONDecodeError:
                pass
        if useful_chars < 150:
            raise ValueError(f"INVALID_INTERVIEW_TRANSCRIPT: minimo 150 caracteres uteis (recebido {useful_chars}).")
        if turn_count < 2:
            raise ValueError(f"INVALID_INTERVIEW_TRANSCRIPT: estrutura exige >= 2 turnos/falas (detectado {turn_count}).")
        if lang not in _SUPPORTED_LANGS:
            raise ValueError(f"UNSUPPORTED_LANGUAGE: idioma detectado '{lang}' fora de pt/en/es.")
    elif m != "crm_export":
        if useful_chars < 40:
            raise ValueError(f"INVALID_MEDIUM_CONTENT: conteudo insuficiente ({useful_chars} chars uteis).")
        if lang not in _SUPPORTED_LANGS:
            raise ValueError(f"UNSUPPORTED_LANGUAGE: idioma detectado '{lang}' fora de pt/en/es.")

    return {
        "raw_text": extracted_text,
        "raw_bytes": raw_bytes,
        "extractor_engine": engine,
        "mime_type": mime_type,
        "language": lang,
        "turn_count": turn_count,
    }


def redact_pii(text: str, *, extra_identifiers: Optional[Sequence[str]] = None) -> Tuple[str, Dict[str, Any]]:
    """Redige identificadores diretos/indiretos antes de enviar trechos para analise ou LLM."""
    counts: Dict[str, int] = {}
    out = str(text or "")

    def _sub(pattern: re.Pattern[str], token: str, key: str) -> None:
        nonlocal out
        out, n = pattern.subn(token, out)
        if n:
            counts[key] = counts.get(key, 0) + n

    _sub(_PROFILE_URL_RE, "[PROFILE_URL_REDACTED]", "profile_url")
    _sub(_EMAIL_RE, "[EMAIL_REDACTED]", "email")
    _sub(_CNPJ_RE, "[CNPJ_REDACTED]", "cnpj")
    _sub(_CPF_RE, "[CPF_REDACTED]", "cpf")
    _sub(_PHONE_RE, "[PHONE_REDACTED]", "phone")
    _sub(_HANDLE_RE, "[HANDLE_REDACTED]", "handle")

    for raw_id in extra_identifiers or ():
        ident = str(raw_id or "").strip()
        if len(ident) >= 3:
            pat = re.compile(re.escape(ident), re.IGNORECASE)
            _sub(pat, "[ENTITY_REDACTED]", "named_identifier")

    leak = any(p.search(out) for p in (_EMAIL_RE, _CNPJ_RE, _CPF_RE, _PHONE_RE))
    return out, {
        "counts": counts,
        "total_redactions": sum(counts.values()),
        "pii_leak_check_passed": not leak,
    }
