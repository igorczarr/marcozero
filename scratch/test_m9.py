import sys
import os
sys.path.insert(0, os.getcwd())

from database.connection import SessionLocal
from database.models import Tenant, User
from modules.central.plan_engine import seed_catalog, journey_view, build_continuity_panel
from modules.central.journey_catalog import MONTH_09_META, JOURNEY_VERSION

print(f"Testing M9... JOURNEY_VERSION: {JOURNEY_VERSION}")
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
    print("Continuity panel keys for M9:")
    print(" - month9_assets:", len(panel.get("month9_assets", [])))
    print(" - month9_missions_completed:", len(panel.get("month9_missions_completed", [])))
    print(" - month9_transfer_to_month_10:", bool(panel.get("month9_transfer_to_month_10")))
    print(" - open_question:", panel.get("month9_transfer_to_month_10", {}).get("open_question"))
    
    view = journey_view(db, tenant, user)
    phases = view.get("phases", [])
    m9_phase = next((p for p in phases if p.get("month") == 9), None)
    if m9_phase:
        missions = m9_phase.get("missions", [])
        print(f"Month 9 phase found with {len(missions)} missions:")
        for m in missions:
            print(f"  [{m['code']}] Wk {m['week']} ({m.get('area')}) - {m.get('title')}")
        assert len(missions) == 12, f"Expected 12 missions in Month 9, found {len(missions)}"
    else:
        print("ERROR: Month 9 phase not found!")
        sys.exit(1)
        
    metas = view.get("all_month_metas", {})
    print(f"All month metas count: {len(metas)}, keys: {list(metas.keys())}")
    assert "9" in metas, "Month 9 meta missing from all_month_metas!"
    print("ALL M9 TESTS PASSED SUCCESSFULLY!")
finally:
    db.close()
