import json
import codecs
from database.connection import SessionLocal
from database.models import Tenant, SocialInsight, PersonaDossier, BrandDossier, CopyGenerationLog

db = SessionLocal()

tenant = db.query(Tenant).order_by(Tenant.id.desc()).first()

with codecs.open(r"C:\Users\igorc\.gemini\antigravity\brain\90b2bb5e-2ade-4cfc-8b29-07a2ed4873fa\walkthrough.md", "w", "utf-8") as f:
    f.write(f"# Resultados do Teste Orchestrado (Tenant {tenant.id})\n\n")
    
    # 1. YouTube comments
    yt_insights = db.query(SocialInsight).filter_by(tenant_id=tenant.id, platform="YouTube").all()
    f.write("## Comentários Coletados no YouTube\n")
    for i, y in enumerate(yt_insights):
        f.write(f"{i+1}. [Likes: {y.intensity}] {y.quote}\n")
    f.write("\n")
    
    # 2. Persona Study
    persona = db.query(PersonaDossier).filter_by(tenant_id=tenant.id).first()
    f.write("## Dossiê de Persona (Engenharia Comportamental)\n")
    if persona:
        f.write("```json\n")
        f.write(json.dumps(persona.golden_quotes, indent=2, ensure_ascii=False))
        f.write("\n```\n\n")
        
    # 3. Brand Lock (Cult + Blue Ocean)
    brand = db.query(BrandDossier).filter_by(tenant_id=tenant.id).first()
    f.write("## Dossiê de Marca (Cult Branding + Matriz ERRC)\n")
    if brand:
        f.write("### Cult Branding\n")
        f.write("```json\n")
        f.write(json.dumps(brand.cult_branding, indent=2, ensure_ascii=False))
        f.write("\n```\n\n")
        f.write("### Categoria de Oceano Azul (ERRC Matrix)\n")
        f.write("```json\n")
        f.write(json.dumps(brand.errc_matrix, indent=2, ensure_ascii=False))
        f.write("\n```\n\n")
        
    # 4. Copy Generation Logs
    copies = db.query(CopyGenerationLog).filter_by(tenant_id=tenant.id).all()
    f.write("## Estratégia de Marketing e Peças de Copy Produzidas\n")
    for copy in copies:
        f.write(f"### Tipo: {copy.asset_type}\n")
        f.write(f"{copy.generated_copy}\n\n")

print("Resultados gravados no walkthrough.md com sucesso.")
