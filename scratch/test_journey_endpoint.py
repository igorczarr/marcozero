from database.connection import SessionLocal
from database.models import Tenant, User
from modules.central.plan_engine import journey_view

db = SessionLocal()
try:
    tenant = db.query(Tenant).first()
    user = tenant.users[0] if tenant.users else db.query(User).first()

    data = journey_view(db, tenant, user)
    print("journey_view call succeeded!")
    print("current_month:", data["current_month"])
    print("current_week:", data["current_week"])
    print("total_months:", data["total_months"])
    print("Phase 1:")
    p1 = data["phases"][0]
    print(" - Name:", p1["name"])
    print(" - Focus:", p1["focus"])
    print(" - Total missions:", p1["total"])
    print(" - State:", p1["state"])
    print("Missions in Month 1:")
    for m in p1["missions"]:
        print(f"   * {m['code']} (wk={m['week']}): {m['title']}")
    
    print("\nMonth 1 Meta Theme:", data["all_month_metas"]["1"]["theme"])
    print("Decision Question:", data["all_month_metas"]["1"]["decision_question"])
    print("Primary Indicator:", data["all_month_metas"]["1"]["primary_indicator"])
finally:
    db.close()
