with open('routers/persona_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = """from modules.persona_engine.orchestrator import PersonaResearchOrchestrator"""
repl1 = """from modules.persona_engine.orchestrator import PersonaResearchOrchestrator
from modules.billing.access import require_feature"""

target2 = """    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):"""
repl2 = """    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _access = Depends(require_feature("persona_study"))
):"""

assert target1 in text, "target1 not found"
assert target2 in text, "target2 not found"

text = text.replace(target1, repl1, 1)
text = text.replace(target2, repl2, 1)

with open('routers/persona_engine.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated routers/persona_engine.py with persona_study feature gate!")
