with open('routers/business_memory.py', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = "from modules.billing.access import require_feature"
repl1 = "from modules.billing.access import require_feature, require_active_access"
assert target1 in text, "target1 not found"
text = text.replace(target1, repl1, 1)

target2 = 'router = APIRouter(prefix="/api/business-memory", tags=["Memória Estratégica & Meu Negócio"])'
repl2 = 'router = APIRouter(prefix="/api/business-memory", tags=["Memória Estratégica & Meu Negócio"], dependencies=[Depends(require_active_access)])'
assert target2 in text, "target2 not found"
text = text.replace(target2, repl2, 1)

with open('routers/business_memory.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated routers/business_memory.py with require_active_access!")
