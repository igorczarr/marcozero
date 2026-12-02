"""
Backfill otimizado de Entitlements para Usuários Existentes (Marco Zero).
"""
from datetime import datetime, timezone
import logging
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.models import Tenant, User

logger = logging.getLogger("billing.backfill")


def backfill_existing_users(db: Session) -> int:
    """Verifica e provisiona entitlement para todos os usuários sem registro em lote."""
    existing_ids = {r[0] for r in db.query(AccountEntitlement.user_id).all()}
    missing_users = db.query(User).filter(~User.id.in_(existing_ids)).all() if existing_ids else db.query(User).all()

    if not missing_users:
        return 0

    now = datetime.now(timezone.utc)
    tenants_by_owner = {t.owner_id: t.id for t in db.query(Tenant.id, Tenant.owner_id).all()}

    new_ents = [
        AccountEntitlement(
            user_id=u.id,
            tenant_id=tenants_by_owner.get(u.id),
            tier="legacy",
            billing_status="active",
            source="backfill",
            created_at=now,
            updated_at=now,
            last_synced_at=now,
        )
        for u in missing_users
    ]
    db.add_all(new_ents)
    db.commit()
    logger.info("[BILLING BACKFILL] %d usuários provisionados como 'legacy'.", len(new_ents))
    return len(new_ents)
