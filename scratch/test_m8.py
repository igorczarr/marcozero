import sys
import os
sys.path.insert(0, os.getcwd())

from database.connection import SessionLocal
from database.models import Tenant, User
from modules.central.plan_engine import seed_catalog, journey_view, build_continuity_panel
from modules.central.journey_catalog import MONTH_08_META, JOURNEY_VERSION

print(f"Testing M8... JOURNEY_VERSION: {JOURNEY_VERSION}")
db = SessionLocal()
try:
    tenant = db.query(Tenant).first()
    user = db.query(User).first()
    if not tenant or not user:
        print("No tenant or user found in DB!")
        sys.exit(1)
        
    print(f"Using tenant: {tenant.id}, user: {user.id}")
    seed_catalog(db)
    
    panel = build_continuity_panel(db, tenant)
    print("Continuity panel keys for M8:")
    print(" - month8_assets:", len(panel.get("month8_assets", [])))
    print(" - month8_missions_completed:", len(panel.get("month8_missions_completed", [])))
    print(" - month8_transfer_to_month_9:", bool(panel.get("month8_transfer_to_month_9")))
    print(" - open_question:", panel.get("month8_transfer_to_month_9", {}).get("open_question"))
    
    view = journey_view(db, tenant, user)
    phases = view.get("phases", [])
    m8_phase = next((p for p in phases if p.get("month") == 8), None)
    if m8_phase:
        missions = m8_phase.get("missions", [])
        print(f"Month 8 phase found with {len(missions)} missions:")
        for m in missions:
            print(f"  [{m['code']}] Wk {m['week']} ({m.get('area')}) - {m.get('title')}")
        assert len(missions) == 12, f"Expected 12 missions in Month 8, found {len(missions)}"
    else:
        print("ERROR: Month 8 phase not found!")
        sys.exit(1)
        
    metas = view.get("all_month_metas", {})
    print(f"All month metas count: {len(metas)}, keys: {list(metas.keys())}")
    assert "8" in metas, "Month 8 meta missing from all_month_metas!"
    print("ALL M8 TESTS PASSED SUCCESSFULLY!")
finally:
    db.close()
