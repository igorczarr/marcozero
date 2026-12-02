import os
import json
from database.connection import SessionLocal
from database.models import Tenant, PersonaDossier, BrandDossier, CopyGenerationLog

db = SessionLocal()

# Get the last tenant
tenant = db.query(Tenant).order_by(Tenant.id.desc()).first()
tenant_id = tenant.id

# Export Persona
persona = db.query(PersonaDossier).filter_by(tenant_id=tenant_id).first()
if persona:
    with open('artifacts_export_persona.md', 'w', encoding='utf-8') as f:
        f.write("# 🎭 Persona Dossier\n\n")
        f.write(f"**Sentimento Macro:** {persona.macro_sentiment}\n\n")
        f.write(f"**Desejo Primal:** {persona.core_desire}\n\n")
        f.write(f"**Objeção Oculta:** {persona.hidden_objection}\n\n")
        f.write("## Perfil Psicológico de Jung\n")
        f.write(f"```json\n{json.dumps(persona.golden_quotes, indent=2, ensure_ascii=False)}\n```\n")

# Export Brand
brand = db.query(BrandDossier).filter_by(tenant_id=tenant_id).first()
if brand:
    with open('artifacts_export_brand.md', 'w', encoding='utf-8') as f:
        f.write("# 🛡️ Brand Dossier\n\n")
        f.write("## Cult Branding\n")
        f.write(f"```json\n{json.dumps(brand.cult_branding, indent=2, ensure_ascii=False)}\n```\n")
        f.write("## Blue Ocean Strategy\n")
        f.write(f"```json\n{json.dumps(brand.errc_matrix, indent=2, ensure_ascii=False)}\n```\n")

# Export Copies
logs = db.query(CopyGenerationLog).filter_by(tenant_id=tenant_id).all()
if logs:
    with open('artifacts_export_copies.md', 'w', encoding='utf-8') as f:
        f.write("# ✍️ Asset Generation Logs (The Copy Chief)\n\n")
        for log in logs:
            f.write(f"## {log.asset_type.upper()}\n")
            f.write(f"**Briefing:** {log.briefing}\n\n")
            f.write("### Estratégia e Raciocínio (AI Reasoning):\n")
            f.write(f"{log.ai_reasoning}\n\n")
            f.write("### Cópia Final:\n")
            f.write(f"{log.generated_copy}\n\n")
            f.write("---\n")

print("Export completed.")
