with open('routers/business_memory.py', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = "from modules.central import map_engine, plan_engine"
repl1 = """from modules.central import map_engine, plan_engine
from modules.billing.access import require_feature"""
assert target1 in text, "target1 not found"
text = text.replace(target1, repl1, 1)

target2 = """@router.post("/linkpage-briefing")
def save_linkpage_briefing(
    payload: LinkPageBriefingPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):"""

repl2 = """@router.post("/linkpage-briefing")
def save_linkpage_briefing(
    payload: LinkPageBriefingPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _access = Depends(require_feature("linkpage"))
):"""
assert target2 in text, "target2 not found"
text = text.replace(target2, repl2, 1)

with open('routers/business_memory.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated routers/business_memory.py with linkpage feature gate!")
