import re

# 1. Ajustar main.py
with open("main.py", "r", encoding="utf-8") as f:
    content = f.read()

# Injetar reconfigure e load_dotenv antes de qualquer import de routers
header = """import sys
import os

try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

from dotenv import load_dotenv
load_dotenv()
"""

# Remove import sys e import os do inicio e substitui pelo header
content = re.sub(r"^import sys\s+import os\s+", "", content)
content = header + content
# Remove o load_dotenv() que estava depois de routers
content = re.sub(r"\nload_dotenv\(\)\s*# Carrega o arquivo \.env\n", "\n", content)

with open("main.py", "w", encoding="utf-8") as f:
    f.write(content)

print("main.py ajustado com sucesso")

# 2. Ajustar routers/scout.py
with open("routers/scout.py", "r", encoding="utf-8") as f:
    scout_content = f.read()

# Substituir inicialização quebrada do ai_service
old_init = """GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ai_service = None
if GEMINI_API_KEY:
    try:
        from modules.analytics.ai_engine import AIEngine
        ai_service = AIEngine(GEMINI_API_KEY)
        print("✅ [SCOUT] Córtex IA inicializado com sucesso para OSINT e Arena.")
    except Exception as e:
        print(f"❌ [SCOUT] Falha crítica ao inicializar AIEngine: {e}")"""

new_init = """OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ai_service = None
try:
    from modules.analytics.ai_engine import AIEngine
    ai_service = AIEngine()
    print("[SCOUT] Córtex IA inicializado com sucesso para OSINT e Arena.")
except Exception as e:
    print(f"[SCOUT] AIEngine opcional nao inicializado: {e}")"""

if old_init in scout_content:
    scout_content = scout_content.replace(old_init, new_init)
    with open("routers/scout.py", "w", encoding="utf-8") as f:
        f.write(scout_content)
    print("routers/scout.py ajustado com sucesso")
else:
    print("old_init não encontrado exatamente em scout.py, verificando...")
