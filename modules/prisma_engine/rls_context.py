"""Bootstrap transacional estrito de RLS (app.tenant_id / app.project_id) para o PRISMA Research Core."""
from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session


def apply_rls_transaction_context(
    db: Session,
    *,
    tenant_id: int,
    project_id: int,
    switch_role: bool = False,
) -> None:
    """Aplica GUCs locais a transacao (`set_config(..., true)`) e opcionalmente alterna para `prisma_app_rw`."""
    bind = db.get_bind()
    if bind is None or bind.dialect.name != "postgresql":
        return
    if switch_role:
        db.execute(text("SET LOCAL ROLE prisma_app_rw"))
    db.execute(text("SELECT set_config('app.tenant_id', :tid, true)"), {"tid": str(int(tenant_id))})
    db.execute(text("SELECT set_config('app.project_id', :pid, true)"), {"pid": str(int(project_id))})


def bootstrap_study_rls_context(
    db: Session,
    *,
    tenant_id: int,
    study_id: int,
    switch_role: bool = False,
) -> int:
    """Valida titularidade do estudo por tenant e ativa o contexto transacional estrito de RLS."""
    row = db.execute(
        text("SELECT project_id FROM persona_studies WHERE id = :sid AND tenant_id = :tid"),
        {"sid": int(study_id), "tid": int(tenant_id)},
    ).fetchone()
    if row is None:
        raise PermissionError(f"Estudo {study_id} nao encontrado ou nao pertence ao tenant {tenant_id}.")
    project_id = row[0]
    if project_id is None:
        raise ValueError(f"Estudo {study_id} ainda nao possui project_id associado para isolamento RLS.")
    apply_rls_transaction_context(db, tenant_id=tenant_id, project_id=int(project_id), switch_role=switch_role)
    return int(project_id)
