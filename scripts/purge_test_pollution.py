"""Remove poluicao de testes (pytest) do Data Lake e do cache de nichos.

Uso:
    python scripts/purge_test_pollution.py            # dry-run (lista o que seria removido)
    python scripts/purge_test_pollution.py --apply    # move para backup/ e limpa

Escopo: somente ARQUIVOS (lake gold/silver, cache de nicho). Linhas de banco sao tratadas por
`--db` (dry-run) e `--db --apply`, apenas para subnichos `learned_custom` de teste conhecidos.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TEST_MARKERS = ("bioacustica", "sorriso_facil", "implantes_express", "clinica-rival", "rival_1")
FAKE_COMPETITOR_MARKERS = ("rival", "relato público", "relato publico", "baseline")


def _is_test_path(p: Path) -> bool:
    low = str(p).lower()
    return any(m in low for m in TEST_MARKERS)


SYNTHETIC_HOST_SUFFIXES = (".example.org", ".example.com", ".global.org", ".public.org", ".test")


def purge_synthetic_silver_signals(apply: bool) -> list[str]:
    """Remove das particoes `silver/niche=*` apenas sinais com host sintetico (fixtures de teste)."""
    import pyarrow.parquet as pq
    from urllib.parse import urlparse

    from modules.prisma_engine.lake import PrismaDataLake

    lake = PrismaDataLake()
    report: list[str] = []
    for d in sorted((lake.lake_dir / "silver").glob("niche=*")):
        slug = d.name.split("niche=", 1)[1]
        sigs = lake.read_niche_silver(slug, limit=100000)
        kept = [s for s in sigs if not urlparse(s.source_url).netloc.lower().endswith(SYNTHETIC_HOST_SUFFIXES)]
        removed = len(sigs) - len(kept)
        if removed:
            report.append(f"silver {slug[:50]}: -{removed} sintetico(s), restam {len(kept)}")
            if apply:
                parquet = d / "signals.parquet"
                backup = ROOT / "backup" / "silver_before_filter" / d.name
                backup.mkdir(parents=True, exist_ok=True)
                shutil.copy2(parquet, backup / "signals.parquet")
                if kept:
                    pq.write_table(lake._signals_to_arrow_table(kept), parquet)
                else:
                    parquet.unlink()
    return report


def purge_files(apply: bool) -> list[Path]:
    targets: list[Path] = []
    for base in (ROOT / "storage" / "lake" / "gold", ROOT / "storage" / "lake" / "silver", ROOT / "data" / "persona_niche_cache"):
        if not base.exists():
            continue
        for child in base.iterdir():
            if _is_test_path(child):
                targets.append(child)
            elif child.is_dir() and child.name.startswith("macro="):
                targets.extend(g for g in child.iterdir() if _is_test_path(g))
    if apply and targets:
        backup = ROOT / "backup" / f"purge_{datetime.now():%Y%m%d_%H%M%S}"
        backup.mkdir(parents=True, exist_ok=True)
        for t in targets:
            dest = backup / t.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(t), str(dest))
    return targets


def purge_db(apply: bool) -> list[str]:
    from database.connection import SessionLocal
    from database.marco_zero_models import PrismaSubnicheDossier, PrismaTaxonomyNode

    report: list[str] = []
    db = SessionLocal()
    try:
        for d in db.query(PrismaSubnicheDossier).all():
            refs = list(d.reference_competitors or [])
            clean = [
                r for r in refs
                if not any(m in str(r.get("name", "")).lower() for m in FAKE_COMPETITOR_MARKERS)
            ]
            if len(clean) != len(refs):
                report.append(f"{d.subniche_slug}: {len(refs) - len(clean)} concorrente(s) falso(s)")
                if apply:
                    d.reference_competitors = clean
        for n in db.query(PrismaTaxonomyNode).filter(PrismaTaxonomyNode.status == "learned_custom").all():
            if any(m in str(n.slug).lower() for m in TEST_MARKERS):
                report.append(f"no de teste: {n.slug}")
                if apply:
                    d = db.query(PrismaSubnicheDossier).filter(PrismaSubnicheDossier.subniche_slug == n.slug).first()
                    if d is not None:
                        db.delete(d)
                    db.delete(n)
        if apply:
            db.commit()
    finally:
        db.close()
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--db", action="store_true")
    args = ap.parse_args()
    files = purge_files(args.apply)
    print(f"[{'APLICADO' if args.apply else 'DRY-RUN'}] arquivos/pastas de teste: {len(files)}")
    for f in files:
        print("  -", f.relative_to(ROOT))
    if args.db:
        for line in purge_db(args.apply):
            print("  [db]", line)
    for line in purge_synthetic_silver_signals(args.apply):
        print("  [lake]", line)
