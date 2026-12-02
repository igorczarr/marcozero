import sys
import os
sys.path.insert(0, os.getcwd())

from database.connection import SessionLocal
from database.models import Tenant, User
from modules.central.plan_engine import seed_catalog, journey_view, build_continuity_panel
from modules.central.journey_catalog import MONTH_07_META, JOURNEY_VERSION

print(f"Testing M7... JOURNEY_VERSION: {JOURNEY_VERSION}")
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
    print("Continuity panel keys for M7:")
    print(" - month7_assets:", len(panel.get("month7_assets", [])))
    print(" - month7_missions_completed:", len(panel.get("month7_missions_completed", [])))
    print(" - month7_transfer_to_month_8:", bool(panel.get("month7_transfer_to_month_8")))
    print(" - open_question:", panel.get("month7_transfer_to_month_8", {}).get("open_question"))
    
    view = journey_view(db, tenant, user)
    phases = view.get("phases", [])
    m7_phase = next((p for p in phases if p.get("month") == 7), None)
    if m7_phase:
        missions = m7_phase.get("missions", [])
        print(f"Month 7 phase found with {len(missions)} missions:")
        for m in missions:
            print(f"  [{m['code']}] Wk {m['week']} ({m.get('area')}) - {m.get('title')}")
    else:
        print("ERROR: Month 7 phase not found!")
        
    metas = view.get("all_month_metas", {})
    print(f"All month metas count: {len(metas)}, keys: {list(metas.keys())}")
    assert "7" in metas, "Month 7 meta missing from all_month_metas!"
    print("ALL TESTS PASSED SUCCESSFULLY!")
finally:
    db.close()
