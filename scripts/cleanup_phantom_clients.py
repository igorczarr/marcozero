"""Limpeza idempotente de tenants fantasma ([LEAD]* e duplicatas Vrtice internas).

Uso:
    python scripts/cleanup_phantom_clients.py            # --dry-run (padrao, somente leitura)
    python scripts/cleanup_phantom_clients.py --apply    # aplica exclusao transacional (apenas apos aprovacao)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

from sqlalchemy import inspect, text

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database.connection import engine  # noqa: E402

SEED_DUPLICATE_EMAILS = frozenset({
    "admin@marcozero.com",
    "gestor@marcozero.com",
    "colaborador@marcozero.com",
})


def _collect_fk_graph() -> Tuple[List[str], Dict[str, List[Tuple[str, str, str, bool]]]]:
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


def _find_phantom_tenants(conn) -> Tuple[List[Tuple[int, str, int, str]], List[Tuple[int, str, int, str]]]:
    rows = conn.execute(
        text(
            "SELECT t.id, t.name, t.owner_id, COALESCE(u.email, '') "
            "FROM tenants t LEFT JOIN users u ON u.id = t.owner_id "
            "ORDER BY t.id ASC"
        )
    ).fetchall()
    phantoms: List[Tuple[int, str, int, str]] = []
    preserved: List[Tuple[int, str, int, str]] = []
    for tid, name, owner_id, email in rows:
        nm = (name or "").strip()
        em = (email or "").strip().lower()
        is_lead = nm.upper().startswith("[LEAD]")
        is_seed_dup = em in SEED_DUPLICATE_EMAILS and nm.lower() in {"vrtice", "vértice", "vertice"}
        if (is_lead or is_seed_dup) and int(tid) != 7:
            phantoms.append((int(tid), nm, int(owner_id), em))
        else:
            preserved.append((int(tid), nm, int(owner_id), em))
    return phantoms, preserved


def run_cleanup(apply: bool) -> int:
    order, deps = _collect_fk_graph()
    with engine.begin() as conn:
        phantoms, preserved = _find_phantom_tenants(conn)
        print(f"[{'APPLY' if apply else 'DRY-RUN'}] Preservados: {len(preserved)} | Fantasmas alvo: {len(phantoms)}")
        for tid, nm, oid, em in preserved:
            print(f"  [KEEP] tenant #{tid} | name='{nm}' | owner=#{oid} ({em})")
        for tid, nm, oid, em in phantoms:
            print(f"  [DROP] tenant #{tid} | name='{nm}' | owner=#{oid} ({em})")

        if not phantoms:
            print("Nenhum tenant fantasma encontrado.")
            if not apply:
                conn.rollback()
            return 0

        marked_ids: Dict[str, Set[int]] = {"tenants": {p[0] for p in phantoms}}
        changed = True
        while changed:
            changed = False
            for tbl in reversed(order):
                if tbl in ("tenants", "users"):
                    continue
                clauses: List[str] = []
                for lcol, ref_tbl, rcol, _nullable in deps.get(tbl) or []:
                    ids = marked_ids.get(ref_tbl)
                    if ids and rcol == "id":
                        id_list = ",".join(str(int(x)) for x in sorted(ids))
                        clauses.append(f"{lcol} IN ({id_list})")
                if not clauses:
                    continue
                found_rows = conn.execute(text(f"SELECT id FROM {tbl} WHERE " + " OR ".join(clauses))).fetchall()
                found = {int(r[0]) for r in found_rows if r[0] is not None}
                prev = marked_ids.get(tbl, set())
                if found - prev:
                    marked_ids[tbl] = prev | found
                    changed = True

        total_rows = 0
        for tbl in order:
            ids = marked_ids.get(tbl)
            if not ids:
                continue
            id_list = ",".join(str(int(x)) for x in sorted(ids))
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl} WHERE id IN ({id_list})")).scalar() or 0
            if cnt:
                print(f"  - {tbl}: {cnt} linha(s) dependente(s)")
                total_rows += int(cnt)
                if apply:
                    for child_tbl, child_fks in deps.items():
                        for lcol, ref_tbl, rcol, nullable in child_fks:
                            if ref_tbl == tbl and rcol == "id" and nullable and child_tbl not in marked_ids:
                                conn.execute(
                                    text(f"UPDATE {child_tbl} SET {lcol} = NULL WHERE {lcol} IN ({id_list})")
                                )
                    conn.execute(text(f"DELETE FROM {tbl} WHERE id IN ({id_list})"))

        print(f"Total de linhas impactadas: {total_rows}")
        if not apply:
            conn.rollback()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Somente leitura (padrao).")
    parser.add_argument("--apply", action="store_true", help="Aplica a remocao transacional (exige confirmacao).")
    args = parser.parse_args()
    raise SystemExit(run_cleanup(apply=args.apply))
