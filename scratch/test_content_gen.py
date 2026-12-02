import sys
import os
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, init_db
from database.models import Tenant, ContentScript, BrandDossier, AudienceIntel
from modules.content_forge.worker_content_fusion import generate_content
from openai import OpenAI

def run_test():
    init_db()
    db = SessionLocal()
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    tenant_id = 4 # Igor Oliveira dos Santos
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
    intel = db.query(AudienceIntel).filter(AudienceIntel.tenant_id == tenant_id).limit(5).all()
    
    print(f"=== TESTE DE GERAÇÃO PARA: {tenant.name} ===\n")
    print(f"TEMAS ABORDADOS (Audience Intel):")
    for i in intel:
        print(f"- {i.topic} (Relevância: {i.relevance_score})")
    print("-" * 50)
    
    formats = ['reel', 'carousel', 'static']
    
    for fmt in formats:
        # Pega um script do vault para este formato
        script = db.query(ContentScript).filter(
            ContentScript.tenant_id == tenant_id,
            ContentScript.format_type == fmt
        ).first()
        
        if not script:
            print(f"Nenhum script encontrado para {fmt}.")
            continue
            
        print(f"\n================ FORMATO: {fmt.upper()} ================")
        print(f"[SCRIPT BASE DA CARTA]")
        print(f"Hook: {script.hook}")
        print(f"Framework: {script.retention_framework}")
        print(f"Corpo (Resumo): {script.script_body[:150]}...")
        
        slot = {
            "format_type": fmt,
            "content_pillar": "Marketing de Autoridade",
            "topic_suggestion": f"Estratégia avançada de {fmt} para dominar o nicho"
        }
        
        print("\n[GERANDO PEÇA FINAL COM GPT-4o-mini...]")
        result = generate_content(client, script, dossier, intel, slot)
        
        if result:
            print(f"\n[PEÇA FINAL GERADA]")
            print(f"HOOK: {result.get('hook')}")
            print(f"LEGENDA: {result.get('caption')}")
            print(f"SCRIPT COMPLETO:\n{result.get('full_script')}")
            print(f"CTA: {result.get('cta')}")
            print(f"HASHTAGS: {' '.join(result.get('hashtags', []))}")
        else:
            print("Falha ao gerar.")
            
    db.close()

if __name__ == "__main__":
    run_test()
