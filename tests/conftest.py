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
    from sqlalchemy.dialects.postgresql import JSONB
    from sqlalchemy.ext.compiler import compiles

    @compiles(JSONB, "sqlite")
    def _jsonb_as_json_on_sqlite(element, compiler, **kw):  # noqa: ANN001
        return "JSON"

    import database.marco_zero_models  # noqa: F401
    import database.marco_zero_2_models  # noqa: F401
    import database.studio_v3_models  # noqa: F401
    from database.connection import engine
    from database.models import Base

    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture(autouse=True)
def _isolate_lake_and_caches(monkeypatch, tmp_path):
    """Redireciona Data Lake, snapshots Gold, cache de nicho e cache de coletores para um tmp_path por teste."""
    from modules.persona_engine import niche_cache
    from modules.prisma_engine import lake, subniche_memory
    from modules.prisma_engine.collectors import base

    monkeypatch.setattr(lake, "DEFAULT_LAKE_DIR", tmp_path / "lake")
    monkeypatch.setattr(subniche_memory, "GOLD_LAKE_DIR", tmp_path / "lake" / "gold")
    monkeypatch.setattr(niche_cache, "DEFAULT_CACHE_DIR", str(tmp_path / "niche_cache"))
    monkeypatch.setattr(base, "DEFAULT_COLLECTOR_CACHE_DIR", tmp_path / "collector_cache")
    yield
