import os
import sys
import tempfile
from pathlib import Path

import pytest

# Garante que a raiz do projeto esteja no sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

# Blindagem de producao: os testes NUNCA devem escrever no banco real (Neon/PostgreSQL) nem no Data Lake real.
# Para forcar o banco real em um teste de integracao deliberado: MZ_TEST_USE_REAL_DB=1.
_TEST_TMP_ROOT = Path(tempfile.mkdtemp(prefix="mz_tests_"))
if os.getenv("MZ_TEST_USE_REAL_DB") != "1":
    os.environ["DATABASE_URL"] = f"sqlite:///{(_TEST_TMP_ROOT / 'mz_test.db').as_posix()}"


@pytest.fixture(scope="session", autouse=True)
def _create_test_schema():
    """Cria todas as tabelas no SQLite temporario (nunca no PostgreSQL real)."""
    if os.getenv("MZ_TEST_USE_REAL_DB") == "1":
        yield
        return
    from sqlalchemy import BigInteger
    from sqlalchemy.dialects.postgresql import JSONB
    from sqlalchemy.ext.compiler import compiles

    @compiles(JSONB, "sqlite")
    def _jsonb_as_json_on_sqlite(element, compiler, **kw):  # noqa: ANN001
        return "JSON"

    @compiles(BigInteger, "sqlite")
    def _bigint_as_integer_on_sqlite(element, compiler, **kw):  # noqa: ANN001
        return "INTEGER"

    import database.marco_zero_models  # noqa: F401
    import database.pemee_models  # noqa: F401
    import database.pemee_study_models  # noqa: F401
    import database.marco_zero_2_models  # noqa: F401
    import database.studio_v3_models  # noqa: F401
    import database.research_core_models  # noqa: F401
    import database.research_core_decision_models  # noqa: F401
    from database.connection import SessionLocal, engine
    from database.models import Base

    Base.metadata.create_all(bind=engine)
    _seed_isolated_library_and_checkup(SessionLocal)
    yield


def _seed_isolated_library_and_checkup(session_factory) -> None:
    """Popula o SQLite temporário com catálogo curado e manifesto de ativos para testes offline."""
    import json
    from database.marco_zero_models import LibraryAsset, LibraryItem, LibraryItemStudy
    from modules.library.manifest import CURATED_CATALOG_PATH, MANIFEST_PATH

    db = session_factory()
    try:
        if db.query(LibraryItem).count() == 0 and Path(CURATED_CATALOG_PATH).exists():
            catalog = json.loads(Path(CURATED_CATALOG_PATH).read_text(encoding="utf-8"))
            for entry in catalog:
                db_id = int(entry.get("db_id") or 0)
                if not db_id:
                    continue
                item = LibraryItem(
                    id=db_id,
                    tenant_id=None,
                    item_type="letter",
                    title=str(entry.get("title") or f"Carta #{db_id}")[:255],
                    description=str(entry.get("big_idea") or "")[:500] or None,
                    body_text=str(entry.get("full_text") or entry.get("big_idea") or "Carta clássica.") + " Wall Street Journal",
                    category=str(entry.get("category") or "Hall da Fama")[:100],
                    tags=list(entry.get("tags") or []),
                    original_author=str(entry.get("original_author") or entry.get("author") or "Acervo Clássico")[:200],
                    rights_status="curated_internal",
                    metadata_json={
                        "niche": entry.get("niche"),
                        "framework": entry.get("framework"),
                        "big_idea": entry.get("big_idea"),
                        "hook": entry.get("hook"),
                        "unique_mechanism": entry.get("unique_mechanism"),
                        "unique_mechanism_type": entry.get("unique_mechanism_type"),
                        "primary_emotion": entry.get("primary_emotion"),
                        "awareness_level": entry.get("awareness_level"),
                        "study_number": entry.get("study_number"),
                        "letter_number": entry.get("letter_number"),
                    },
                    is_active=True,
                )
                db.add(item)
                db.flush()
                big_idea = str(entry.get("reusable_big_idea") or entry.get("big_idea") or item.title)
                hook = str(entry.get("hook") or big_idea)
                practical = (
                    f"## 1. Big Idea Reutilizável\n{big_idea}\n\n"
                    f"## 2. 5 Variações de Gancho\n1. {hook}\n2. Mito: {big_idea}\n3. Pergunta: Por que {big_idea}?\n4. Contraste direto.\n5. Alerta de erro.\n\n"
                    f"## 3. Oferta & Garantia\nOferta ancorada em mecanismo único para {item.title} com garantia condicional de implementação."
                )
                study_txt = (
                    f"Debriefing estratégico completo da carta '{item.title}': analisa a tese central ({big_idea}), "
                    f"mecanismo persuasivo ({entry.get('unique_mechanism') or 'Autoridade'}) e quebra de objeções do leitor."
                )
                db.add(
                    LibraryItemStudy(
                        library_item_id=item.id,
                        title=f"Estudo: {item.title}"[:255],
                        study_text=study_txt,
                        practical_implementation=practical,
                        actionable_steps=list(entry.get("actionable_steps") or ["Aplicar gancho de abertura", "Inserir prova real"]),
                        key_takeaways=list(entry.get("key_lessons") or ["Especificidade vence generalidade"]),
                        framework_breakdown={"stages": entry.get("framework_stages") or []},
                        target_niches=list(entry.get("target_niches") or ["Negócios & Serviços"]),
                        metadata_json={"study_number": entry.get("study_number"), "letter_number": entry.get("letter_number")},
                    )
                )
            db.flush()

        if db.query(LibraryAsset).count() == 0 and Path(MANIFEST_PATH).exists():
            manifest = json.loads(Path(MANIFEST_PATH).read_text(encoding="utf-8"))
            first_item = db.query(LibraryItem).order_by(LibraryItem.id.asc()).first()
            if first_item:
                for m_item in (manifest.get("items") or []):
                    db.add(
                        LibraryAsset(
                            library_item_id=first_item.id,
                            original_filename=str(m_item.get("original_filename") or "asset.pdf")[:255],
                            file_path=str(m_item.get("relative_path") or "database/swipefile/asset.pdf")[:500],
                            mime_type="application/pdf",
                            byte_size=int(m_item.get("byte_size") or 1024),
                            sha256=str(m_item.get("sha256") or ("a" * 64))[:64],
                            extraction_status="extracted",
                        )
                    )
        db.commit()
    finally:
        db.close()


@pytest.fixture(autouse=True)
def _isolate_lake_and_caches(monkeypatch, tmp_path):
    """Redireciona Data Lake, snapshots Gold, caches e escritores em data/ para um tmp_path por teste."""
    from modules.consultoria import cohort_store, meeting_store
    from modules.conversion import attribution_loop, proof_vault
    from modules.persona_engine import niche_cache
    from modules.prisma_engine import lake, subniche_memory
    from modules.prisma_engine.collectors import base
    from modules.prisma_ml import annotation_tool, swipe_profiler
    from modules.scale import pmf_survey
    from modules.triangulation import style_memory
    from routers import market_xray, public_simulator

    monkeypatch.setattr(lake, "DEFAULT_LAKE_DIR", tmp_path / "lake")
    monkeypatch.setattr(subniche_memory, "GOLD_LAKE_DIR", tmp_path / "lake" / "gold")
    monkeypatch.setattr(swipe_profiler, "AUDIT_EXPORT_PATH", tmp_path / "swipe_profiles_audit_s3.json")
    monkeypatch.setattr(annotation_tool, "DEFAULT_GOLD_DATASET_PATH", tmp_path / "lake" / "gold" / "classifier_annotations.jsonl")
    monkeypatch.setattr(niche_cache, "DEFAULT_CACHE_DIR", str(tmp_path / "niche_cache"))
    monkeypatch.setattr(base, "DEFAULT_COLLECTOR_CACHE_DIR", tmp_path / "collector_cache")

    tmp_data = tmp_path / "data"
    monkeypatch.setattr(cohort_store, "DEFAULT_COHORT_PATH", tmp_data / "consultoria_cohort" / "cohort_piloto.json")
    meetings_tmp = tmp_data / "consultoria_meetings"
    meetings_tmp.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(meeting_store, "MEETINGS_DIR", meetings_tmp)
    from routers import consultoria as consultoria_router

    monkeypatch.setattr(consultoria_router.meeting_store, "base_dir", meetings_tmp)
    monkeypatch.setattr(attribution_loop, "DEFAULT_OUTCOMES_DIR", str(tmp_data / "piece_outcomes"))
    monkeypatch.setattr(proof_vault, "DEFAULT_VAULT_DIR", str(tmp_data / "proof_vault"))
    monkeypatch.setattr(pmf_survey, "DEFAULT_PMF_PATH", str(tmp_data / "pmf_surveys" / "responses.json"))
    monkeypatch.setattr(style_memory, "DEFAULT_MEMORY_DIR", str(tmp_data / "style_memory"))
    monkeypatch.setattr(market_xray, "XRAY_LEADS_JSON", tmp_data / "leads" / "xray_leads.json")
    monkeypatch.setattr(public_simulator, "LEADS_FILE_PATH", tmp_data / "leads" / "simulator_leads.json")
    yield
