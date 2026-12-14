"""Limpeza idempotente de tenants e usuarios sintéticos de teste no PostgreSQL (Neon).

Uso:
    python scripts/purge_test_tenants_db.py            # --dry-run (padrão, somente leitura)
    python scripts/purge_test_tenants_db.py --apply    # aplica remoção transacional + backup de JSONs locais
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Tuple

from sqlalchemy import inspect, text

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database.connection import engine  # noqa: E402

KEEP_TENANT_IDS: Set[int] = {4, 5, 7, 372, 373, 374}
KEEP_USER_IDS: Set[int] = {1, 2, 356, 362, 363}

TEST_EMAIL_PATTERNS = (
    "@test.com",
    "@teste.com",
    "@agencia-f7.com",
    "@marcozero.test",
    "fase6_tester_",
    "test_2310",
    "admin_totp_",
    "cliente_",
    "gestor_",
    "colaborador_",
    "colab_",
    "client_",
    "admin_3e33",
    "test_trial_",
    "piloto_teste_",
    "teste@admin.com",
    "admin@orion.local",
    "cliente@orion.com",
    "igor@test.com",
)


def _is_synthetic_email(email: str) -> bool:
    low = (email or "").strip().lower()
    return any(pat in low for pat in TEST_EMAIL_PATTERNS)


def _validate_invariants(conn) -> Tuple[List[int], List[int]]:
    admin_row = conn.execute(text("SELECT id, email FROM users WHERE id = 2")).fetchone()
    if not admin_row or (admin_row[1] or "").strip().lower() != "igorczarr@gmail.com":
        raise RuntimeError(f"Invariante falhou: User(id=2) esperado 'igorczarr@gmail.com', encontrado={admin_row}")

    t7 = conn.execute(text("SELECT id, owner_id, name FROM tenants WHERE id = 7")).fetchone()
    t4 = conn.execute(text("SELECT id, owner_id, name FROM tenants WHERE id = 4")).fetchone()
    if not t7 or t7[1] != 2:
        raise RuntimeError(f"Invariante falhou: Tenant(id=7) esperado owner_id=2, encontrado={t7}")
    if not t4 or t4[1] != 1:
        raise RuntimeError(f"Invariante falhou: Tenant(id=4) esperado owner_id=1, encontrado={t4}")

    all_users = conn.execute(text("SELECT id, email, role FROM users ORDER BY id")).fetchall()
    non_test_extra = [
        (uid, email, role)
        for uid, email, role in all_users
        if uid not in KEEP_USER_IDS and not _is_synthetic_email(email)
    ]
    if non_test_extra:
        raise RuntimeError(
            f"Encontrados usuários fora de KEEP_USER_IDS que não casam padrão de teste: {non_test_extra}"
        )

    del_users = [uid for uid, _em, _r in all_users if uid not in KEEP_USER_IDS]
    all_tenants = conn.execute(text("SELECT id FROM tenants ORDER BY id")).fetchall()
    del_tenants = [tid for (tid,) in all_tenants if tid not in KEEP_TENANT_IDS]
    return del_tenants, del_users


def _collect_fk_graph() -> Tuple[List[str], Dict[str, List[Tuple[str, str, str, bool]]]]:
    """Retorna tabelas em ordem topológica (filhos -> pais) e suas FKs."""
    insp = inspect(engine)
    tables = insp.get_table_names()
    deps: Dict[str, List[Tuple[str, str, str, bool]]] = {}
    parents_of: Dict[str, Set[str]] = {t: set() for t in tables}

    for tbl in tables:
        col_nullable = {c["name"]: bool(c.get("nullable", True)) for c in insp.get_columns(tbl)}
        fks: List[Tuple[str, str, str, bool]] = []
        for fk in insp.get_foreign_keys(tbl):
            ref = fk["referred_table"]
            for lcol, rcol in zip(fk["constrained_columns"], fk["referred_columns"]):
                fks.append((lcol, ref, rcol, col_nullable.get(lcol, True)))
                if ref != tbl and ref in parents_of:
                    parents_of[tbl].add(ref)
        deps[tbl] = fks

    # Kahn invertido: primeiro tabelas sem filhos (folhas), depois pais
    children_of: Dict[str, Set[str]] = {t: set() for t in tables}
    for tbl, ps in parents_of.items():
        for p in ps:
            children_of[p].add(tbl)

    out_degree = {t: len(children_of[t]) for t in tables}
    queue = sorted([t for t, deg in out_degree.items() if deg == 0])
    order: List[str] = []
    while queue:
        cur = queue.pop(0)
        order.append(cur)
        for p in sorted(parents_of[cur]):
            out_degree[p] -= 1
            if out_degree[p] == 0:
                queue.append(p)
    for t in tables:
        if t not in order:
            order.append(t)
    return order, deps


def _purge_local_json_files(apply: bool) -> List[Path]:
    targets: List[Path] = []
    for folder in (ROOT / "data" / "consultoria_meetings", ROOT / "data" / "style_memory"):
        if not folder.exists():
            continue
        for p in sorted(folder.glob("tenant_*.json")):
            m = re.match(r"tenant_(\d+)\.json$", p.name)
            if m and int(m.group(1)) not in KEEP_TENANT_IDS:
                targets.append(p)
    if apply and targets:
        backup_dir = ROOT / "backup" / f"purge_tenants_{datetime.now():%Y%m%d_%H%M%S}"
        backup_dir.mkdir(parents=True, exist_ok=True)
        for p in targets:
            dest = backup_dir / p.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dest))
    return targets


def run_purge(apply: bool) -> int:
    order, deps = _collect_fk_graph()

    with engine.begin() as conn:
        del_tenants, del_users = _validate_invariants(conn)
        print(
            f"[{'APPLY' if apply else 'DRY-RUN'}] Tenants: manter={len(KEEP_TENANT_IDS)}, "
            f"remover={len(del_tenants)} | Users: manter={len(KEEP_USER_IDS)}, remover={len(del_users)}"
        )

        # Mapeia IDs a deletar por tabela (começando por tenants e users)
        marked_ids: Dict[str, Set[int]] = {"tenants": set(del_tenants), "users": set(del_users)}

        # Propaga marcação top-down (pais -> filhos) para capturar tabelas multi-hop
        changed = True
        while changed:
            changed = False
            for tbl in reversed(order):
                if tbl in ("tenants", "users"):
                    continue
                fks = deps.get(tbl) or []
                clauses: List[str] = []
                for lcol, ref_tbl, rcol, _nullable in fks:
                    ids = marked_ids.get(ref_tbl)
                    if ids and rcol == "id":
                        id_list = ",".join(str(int(x)) for x in sorted(ids))
                        clauses.append(f"{lcol} IN ({id_list})")
                if not clauses:
                    continue
                rows = conn.execute(text(f"SELECT id FROM {tbl} WHERE " + " OR ".join(clauses))).fetchall()
                found = {int(r[0]) for r in rows if r[0] is not None}
                prev = marked_ids.get(tbl, set())
                if found - prev:
                    marked_ids[tbl] = prev | found
                    changed = True

        # Executa deleção na ordem folhas -> pais
        total_deleted_rows = 0
        for tbl in order:
            ids = marked_ids.get(tbl)
            if not ids:
                continue
            id_list = ",".join(str(int(x)) for x in sorted(ids))
            count = conn.execute(text(f"SELECT COUNT(*) FROM {tbl} WHERE id IN ({id_list})")).scalar() or 0
            if count == 0:
                continue
            print(f"  - {tbl}: {count} linha(s)")
            total_deleted_rows += int(count)
            if apply:
                # Limpa referências nullable de linhas preservadas antes de apagar o pai
                for child_tbl, child_fks in deps.items():
                    for lcol, ref_tbl, rcol, nullable in child_fks:
                        if ref_tbl == tbl and rcol == "id" and nullable and child_tbl not in marked_ids:
                            conn.execute(
                                text(f"UPDATE {child_tbl} SET {lcol} = NULL WHERE {lcol} IN ({id_list})")
                            )
                conn.execute(text(f"DELETE FROM {tbl} WHERE id IN ({id_list})"))

        print(f"Total de linhas marcadas no banco: {total_deleted_rows}")
        if not apply:
            conn.rollback()

    local_files = _purge_local_json_files(apply=apply)
    print(f"Arquivos locais tenant_*.json fora da lista: {len(local_files)}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Aplica a limpeza em transação única.")
    args = parser.parse_args()
    raise SystemExit(run_purge(apply=args.apply))
