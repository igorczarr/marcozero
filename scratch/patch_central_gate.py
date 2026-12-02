with open('routers/central.py', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = "from modules.central import practical_library"
repl1 = """from modules.central import practical_library
from modules.billing.access import require_active_access"""
assert target1 in text, "target1 not found"
text = text.replace(target1, repl1, 1)

target2 = 'router = APIRouter(prefix="/api/central", tags=["Central Orion"])'
repl2 = 'router = APIRouter(prefix="/api/central", tags=["Central Orion"], dependencies=[Depends(require_active_access)])'
assert target2 in text, "target2 not found"
text = text.replace(target2, repl2, 1)

with open('routers/central.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated routers/central.py with require_active_access!")
