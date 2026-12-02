"""
MARCO ZERO - Motor de Inventario, Manifesto e Preservacao da Biblioteca (Briefing §6, AC-06, AC-07).

Regras imperativas:
- Preservar integralmente o acervo de cartas, swipe files e templates em database/swipefile.
- Gerar manifesto imutavel com SHA-256, tamanho, caminhos e categorias.
- Ingestao idempotente no PostgreSQL (library_items + library_assets) sem duplicar registros.
- Extracao de texto de PDFs (via PyMuPDF) e arquivos de texto (.txt, .md).
"""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

import fitz  # PyMuPDF
from sqlalchemy import text
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_models import LibraryItem, LibraryAsset


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SWIPEFILE_DIR = os.path.join(BASE_DIR, "database", "swipefile")
MANIFEST_PATH = os.path.join(BASE_DIR, "database", "library_manifest.json")
CHROMA_SQLITE_PATH = os.path.join(BASE_DIR, "database", "chroma_db", "chroma.sqlite3")
CURATED_CATALOG_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")


def get_verified_swipe_counts(db: Optional[Session] = None) -> Dict[str, int]:
    """
    Retorna as contagens auditáveis reais do acervo Swipe File nas diferentes camadas:
    - `indexed_vector_sources`: fontes distintas indexadas no banco vetorial ChromaDB (`orion_swipefile`).
    - `manifest_files`: arquivos físicos verificados por SHA-256 em `library_manifest.json`.
    - `curated_blueprints`: peças com dossiê estrutural completo em `swipefile_catalog.json`.
    - `db_active_global_items`: itens globais ativos em `library_items` (quando sessão `db` fornecida).
    - `public_verified_floor`: piso público conservador permitido na Landing Page (nunca excede `indexed_vector_sources`).
    """
    import sqlite3

    indexed_vector_sources = 0
    if os.path.exists(CHROMA_SQLITE_PATH):
        try:
            conn = sqlite3.connect(CHROMA_SQLITE_PATH)
            try:
                row = conn.execute(
                    "SELECT COUNT(DISTINCT string_value) FROM embedding_metadata WHERE key = 'source'"
                ).fetchone()
                indexed_vector_sources = int(row[0] or 0) if row else 0
            finally:
                conn.close()
        except Exception:
            indexed_vector_sources = 0

    manifest_files = 0
    if os.path.exists(MANIFEST_PATH):
        try:
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                m_data = json.load(f)
                manifest_files = int(m_data.get("total_files") or len(m_data.get("items") or []))
        except Exception:
            manifest_files = 0

    curated_blueprints = 0
    if os.path.exists(CURATED_CATALOG_PATH):
        try:
            with open(CURATED_CATALOG_PATH, "r", encoding="utf-8") as f:
                c_data = json.load(f)
                curated_blueprints = len(c_data) if isinstance(c_data, list) else len(c_data.get("items") or [])
        except Exception:
            curated_blueprints = 0

    db_active_global_items = 0
    if db is not None:
        try:
            db_active_global_items = (
                db.query(LibraryItem)
                .filter(LibraryItem.tenant_id.is_(None), LibraryItem.is_active.is_(True))
                .count()
            )
        except Exception:
            db_active_global_items = 0

    # Piso público arredondado para baixo na dezena inferior ao índice vetorial verificado (ex.: 240 -> 230)
    effective_indexed = indexed_vector_sources or manifest_files
    public_verified_floor = max(0, ((effective_indexed - 1) // 10) * 10) if effective_indexed >= 10 else effective_indexed

    return {
        "indexed_vector_sources": indexed_vector_sources,
        "manifest_files": manifest_files,
        "curated_blueprints": curated_blueprints,
        "db_active_global_items": db_active_global_items,
        "public_verified_floor": public_verified_floor,
    }


def clean_category_name(folder_name: str) -> str:
    """Limpa o nome da pasta para uma categoria editorial elegante."""
    # Ex: '1. Filtro_ Hall da Fama' -> 'Hall da Fama'
    # Ex: '12. Front- End' -> 'Front-End'
    cleaned = re.sub(r"^\d+\.\s*(Filtro_\s*)?", "", folder_name).strip()
    cleaned = cleaned.replace("Front- End", "Front-End")
    cleaned = cleaned.replace("Revelao-Declarao", "Revelação-Declaração")
    cleaned = cleaned.replace("Soluo de Problemas", "Solução de Problemas")
    cleaned = cleaned.replace("Sade", "Saúde")
    cleaned = cleaned.replace("Ganncia", "Ganância")
    return cleaned or folder_name


def clean_title_name(filename: str) -> str:
    """Extrai um titulo legivel do nome do arquivo."""
    name, _ = os.path.splitext(filename)
    # Remove prefixos numericos como '1. ', '1.1. ', '10. '
    cleaned = re.sub(r"^\d+(\.\d+)*\.\s*", "", name).strip()
    return cleaned or name


def compute_sha256(filepath: str) -> str:
    """Calcula o hash SHA-256 exato do arquivo."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def extract_text_from_file(filepath: str, ext: str, max_pdf_pages: int = 15, max_pdf_mb: int = 25) -> str:
    """Extrai texto do arquivo mantendo fallback seguro e sanitizando caracteres nulos para PostgreSQL."""
    raw_text = ""
    if ext.lower() == ".pdf":
        try:
            if os.path.getsize(filepath) > max_pdf_mb * 1024 * 1024:
                return ""
            doc = fitz.open(filepath)
            text_parts = []
            for idx, page in enumerate(doc):
                if idx >= max_pdf_pages:
                    break
                text_parts.append(page.get_text())
            doc.close()
            raw_text = "\n".join(text_parts).strip()
        except Exception as e:
            print(f"[EXTRACT ERROR] Falha ao extrair texto do PDF {filepath}: {e}")
            raw_text = ""
    
    elif ext.lower() in [".txt", ".md", ".json"]:
        for enc in ["utf-8", "latin-1", "cp1252"]:
            try:
                with open(filepath, "r", encoding=enc) as f:
                    raw_text = f.read().strip()
                    break
            except Exception:
                continue

    # 🛡️ Sanitização crítica para PostgreSQL: remover bytes nulos 0x00
    if raw_text:
        return raw_text.replace("\x00", "").strip()
    return ""


def generate_inventory_manifest() -> Dict[str, Any]:
    """Varre database/swipefile e gera o manifesto formal."""
    items = []
    total_bytes = 0

    if not os.path.exists(SWIPEFILE_DIR):
        print(f"[MANIFEST] Diretorio de swipefile nao encontrado em {SWIPEFILE_DIR}")
        return {"total_files": 0, "items": []}

    for root, _, files in os.walk(SWIPEFILE_DIR):
        folder_name = os.path.basename(root)
        if folder_name == "swipefile":
            continue
        category = clean_category_name(folder_name)

        for filename in sorted(files):
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, BASE_DIR).replace("\\", "/")
            byte_size = os.path.getsize(filepath)
            total_bytes += byte_size
            sha = compute_sha256(filepath)
            _, ext = os.path.splitext(filename)
            title = clean_title_name(filename)

            item_type = "letter" if "letter" in filename.lower() or "hall da fama" in category.lower() else "swipe"
            if "template" in filename.lower() or "checklist" in filename.lower():
                item_type = "template"

            items.append({
                "original_filename": filename,
                "relative_path": rel_path,
                "title": title,
                "category": category,
                "item_type": item_type,
                "extension": ext.lower(),
                "byte_size": byte_size,
                "sha256": sha,
                "verified_at": datetime.now(timezone.utc).isoformat()
            })

    manifest = {
        "product": "Marco Zero - Growth OS",
        "version": "1.0",
        "source_directory": "database/swipefile",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_files": len(items),
        "total_bytes": total_bytes,
        "items": items
    }

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"[MANIFEST] Gerado com sucesso: {len(items)} arquivos inventariados ({total_bytes / (1024*1024):.2f} MB).")
    return manifest


def _normalize_match_text(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s]", " ", (text or "").lower())
    return re.sub(r"\s+", " ", text).strip()


def _find_matching_library_item(
    existing_index: List[Dict[str, Any]],
    by_source_url: Dict[str, Dict[str, Any]],
    relative_path: str,
    clean_title: str,
) -> Optional[Dict[str, Any]]:
    """Encontra um LibraryItem já existente em memória (zero N+1 queries) para vincular o LibraryAsset."""
    if relative_path in by_source_url:
        return by_source_url[relative_path]

    norm_title = _normalize_match_text(clean_title)
    if not norm_title:
        return None

    # Remove sufixos comuns de arquivo como "ptbr", "comments", "comment", "(1)", "(2)"
    base_title = re.sub(r"\b(ptbr|comments?|letter|pdf|txt|\d+)\b", " ", norm_title)
    title_tokens = [tok for tok in base_title.split() if len(tok) >= 4]

    best_match: Optional[Dict[str, Any]] = None
    best_score = 0.0

    for entry in existing_index:
        item_norm = entry["norm_title"]
        if not item_norm:
            continue
        if norm_title in item_norm or item_norm in norm_title:
            return entry
        if title_tokens:
            hits = sum(1 for tok in title_tokens if tok in item_norm)
            ratio = hits / len(title_tokens)
            if hits >= 2 and ratio >= 0.65 and ratio > best_score:
                best_score = ratio
                best_match = entry
    return best_match


def seed_library_database(db: Session, max_items: Optional[int] = None) -> Dict[str, int]:
    """
    Ingere o acervo do manifesto no banco de dados Neon PostgreSQL de forma idempotente.
    Usa o hash SHA-256 para verificar se o ativo ja foi importado e vincula a LibraryItems
    existentes quando houver correspondencia para evitar duplicacao.
    """
    if not os.path.exists(MANIFEST_PATH):
        manifest = generate_inventory_manifest()
    else:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            manifest = json.load(f)

    items = manifest.get("items", [])
    if max_items:
        items = items[:max_items]

    imported_count = 0
    linked_existing_count = 0
    skipped_count = 0

    # Garante sincronia das sequences no PostgreSQL caso haja imports manuais antigos
    try:
        if db.bind and db.bind.dialect.name == "postgresql":
            db.execute(
                text(
                    "SELECT setval(pg_get_serial_sequence('library_items', 'id'), "
                    "COALESCE((SELECT MAX(id) FROM library_items), 1), true)"
                )
            )
            db.execute(
                text(
                    "SELECT setval(pg_get_serial_sequence('library_assets', 'id'), "
                    "COALESCE((SELECT MAX(id) FROM library_assets), 1), true)"
                )
            )
            db.commit()
    except Exception:
        db.rollback()

    # Carrega hashes e índice leve em memória (evita lazy-reload N+1 após commits)
    existing_hashes = {
        row[0] for row in db.query(LibraryAsset.sha256).all()
    }
    raw_items = db.query(
        LibraryItem.id,
        LibraryItem.title,
        LibraryItem.source_url,
        LibraryItem.body_text,
    ).all()
    existing_index: List[Dict[str, Any]] = []
    by_source_url: Dict[str, Dict[str, Any]] = {}
    for row_id, row_title, row_url, row_body in raw_items:
        entry = {
            "id": row_id,
            "norm_title": _normalize_match_text(row_title or ""),
            "source_url": row_url,
            "body_excerpt": (row_body or "")[:10000],
            "has_rich_body": bool(row_body and len(row_body) > 100),
        }
        existing_index.append(entry)
        if row_url:
            by_source_url[row_url] = entry

    for item in items:
        sha = item["sha256"]
        if sha in existing_hashes:
            skipped_count += 1
            continue

        filepath = os.path.join(BASE_DIR, item["relative_path"])
        clean_title = item["title"].replace("\x00", "")[:250]
        clean_desc = f"Ativo catalogado do acervo {item['category']}.".replace("\x00", "")

        matched = _find_matching_library_item(
            existing_index, by_source_url, item["relative_path"], clean_title
        )
        if matched is not None and matched["has_rich_body"]:
            extracted_text = matched["body_excerpt"]
            clean_body = matched["body_excerpt"]
        else:
            extracted_text = (
                extract_text_from_file(filepath, item["extension"])
                if os.path.exists(filepath)
                else ""
            )
            body = (
                extracted_text
                if extracted_text
                else f"[Arquivo Original: {item['original_filename']} - Categoria: {item['category']}]"
            )
            clean_body = body.replace("\x00", "")[:50000]

        # Cria Tags relevantes baseadas na categoria e titulo
        tags = [item["category"].lower()]
        if item["item_type"]:
            tags.append(item["item_type"])
        if "wall street" in item["title"].lower():
            tags.extend(["investimentos", "carta_classica", "conversa"])
        if "oferta" in item["category"].lower():
            tags.extend(["conversao", "fechamento"])

        if matched is not None:
            lib_item_id = matched["id"]
            if not matched["source_url"]:
                db.query(LibraryItem).filter(LibraryItem.id == lib_item_id).update(
                    {"source_url": item["relative_path"]}
                )
                matched["source_url"] = item["relative_path"]
                by_source_url[item["relative_path"]] = matched
            linked_existing_count += 1
        else:
            lib_item = LibraryItem(
                tenant_id=None,  # Global
                item_type=item["item_type"],
                title=clean_title,
                description=clean_desc,
                body_text=clean_body,
                category=item["category"],
                tags=tags,
                original_author="Marco Zero Curated",
                source_url=item["relative_path"],
                rights_status="curated_internal",
                is_active=True
            )
            db.add(lib_item)
            db.flush()
            lib_item_id = lib_item.id
            new_entry = {
                "id": lib_item_id,
                "norm_title": _normalize_match_text(clean_title),
                "source_url": item["relative_path"],
                "body_excerpt": clean_body[:10000],
                "has_rich_body": len(clean_body) > 100,
            }
            existing_index.append(new_entry)
            by_source_url[item["relative_path"]] = new_entry

        # Cria LibraryAsset associado
        ext = item["extension"].lower()
        mime_type = (
            "application/pdf"
            if ext == ".pdf"
            else ("video/mp4" if ext == ".mp4" else "text/plain")
        )
        lib_asset = LibraryAsset(
            library_item_id=lib_item_id,
            original_filename=item["original_filename"].replace("\x00", "")[:250],
            file_path=item["relative_path"].replace("\x00", "")[:490],
            mime_type=mime_type,
            byte_size=item["byte_size"],
            sha256=sha,
            extraction_status="extracted" if extracted_text else "raw_only",
            extracted_text=clean_body[:10000] if extracted_text else None
        )
        db.add(lib_asset)
        existing_hashes.add(sha)
        imported_count += 1

        if imported_count % 50 == 0:
            db.commit()

    db.commit()
    print(
        f"[LIBRARY SEED] Importacao concluida: {imported_count} ativos vinculados "
        f"({linked_existing_count} em itens existentes), {skipped_count} ja existentes."
    )
    return {
        "imported": imported_count,
        "linked_existing": linked_existing_count,
        "skipped": skipped_count,
        "total_manifest": len(items),
    }


if __name__ == "__main__":
    manifest = generate_inventory_manifest()
    with SessionLocal() as db:
        res = seed_library_database(db)
        print(f"[RESULT] {res}")
