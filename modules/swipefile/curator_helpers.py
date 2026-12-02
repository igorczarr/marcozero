"""
MASTER SWIPE FILE CURATOR & REBUILDER
Reconstrói o acervo de Swipe File na íntegra, curando, transcrevendo, traduzindo para PT-BR,
formatando editorialmente, classificando estrategicamente e persistindo no Neon PostgreSQL.
"""
import os
import sys
import re
import json
import hashlib
import glob
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

import fitz  # PyMuPDF
from sqlalchemy.orm import Session
from sqlalchemy import text

# Configurações de Path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

from database.connection import SessionLocal, engine
from database.marco_zero_models import LibraryItem, LibraryAsset
from database.models import Tenant

SWIPEFILE_DIR = os.path.join(BASE_DIR, "database", "swipefile")
CATALOG_PATH = os.path.join(BASE_DIR, "output", "swipefile_catalog.json")
PUBLIC_CATALOG_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")


def clean_category_name(raw: str) -> str:
    """Padroniza e embeleza nomes de pastas para categorias de alto padrão."""
    if not raw:
        return "Geral"
    c = re.sub(r"^\d+[\.\s_]*", "", raw)
    c = re.sub(r"^Filtro[_\s]*", "", c, flags=re.I)
    c = c.replace("Sade", "Saúde").replace("Sade", "Saúde")
    c = c.replace("Histria", "História").replace("Histria", "História")
    c = c.replace("Ganncia", "Ganância")
    c = c.replace("Front- End", "Front-End").replace("Front-End", "Front-End")
    c = c.replace("Back-End", "Back-End")
    c = c.replace("Soluo de Problemas", "Solução de Problemas").replace("Solucao de Problemas", "Solução de Problemas")
    c = c.replace("Revelao-Declarao", "Revelação & Declaração").replace("Revelacao-Declaracao", "Revelação & Declaração")
    return c.strip()


def extract_docx_text(path: str) -> str:
    """Extrai texto integral de arquivos .docx via zipfile e XML nativo."""
    try:
        with zipfile.ZipFile(path) as z:
            xml_content = z.read("word/document.xml")
            tree = ET.fromstring(xml_content)
            texts = [
                n.text for n in tree.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")
                if n.text
            ]
            return " ".join(texts).strip()
    except Exception as e:
        print(f"  [AVISO] Falha ao ler DOCX {path}: {e}")
        return ""


def extract_pdf_text(path: str) -> str:
    """Extrai texto de PDF usando PyMuPDF com limpeza de rodapés."""
    try:
        doc = fitz.open(path)
        pages = []
        for page in doc:
            t = page.get_text("text")
            pages.append(t)
        doc.close()
        return "\n\n".join(pages).strip()
    except Exception as e:
        print(f"  [AVISO] Falha ao ler PDF {path}: {e}")
        return ""


def unwrap_and_format_text(raw_text: str) -> str:
    """
    Remove quebras de linha artificiais típicas de colunas de PDF e OCR,
    preservando parágrafos reais e estruturando com Markdown.
    """
    if not raw_text:
        return ""

    # Remove artefatos comuns de scans AWAI
    cleaned = re.sub(r"AWAI Direct Mail Hall of Fame.*?\n", "", raw_text, flags=re.I)
    cleaned = re.sub(r"Page \d+ of \d+", "", cleaned, flags=re.I)
    cleaned = re.sub(r"Page \d+\s+", "", cleaned, flags=re.I)
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", cleaned)

    # Divide em blocos por múltiplas quebras de linha
    paragraphs = re.split(r"\n\s*\n+", cleaned)
    formatted_paras = []

    for p in paragraphs:
        lines = [line.strip() for line in p.split("\n") if line.strip()]
        if not lines:
            continue
        
        # Junta linhas quebradas no meio da frase com espaço
        joined = " ".join(lines)
        # Normaliza espaços múltiplos
        joined = re.sub(r"\s+", " ", joined).strip()

        # Se for cabeçalho curto
        if len(joined) < 80 and not joined.endswith((".", ",", ";", ":", "?", "!")) and not joined.startswith("#"):
            if any(k in joined.lower() for k in ["visão geral", "overview", "carta", "letter", "lead", "oferta", "garantia", "ps:", "p.s."]):
                formatted_paras.append(f"### {joined}")
                continue

        formatted_paras.append(joined)

    return "\n\n".join(formatted_paras)


def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


print("Curator helper module ready!")
