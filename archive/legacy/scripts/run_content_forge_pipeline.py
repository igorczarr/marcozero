import os
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
from database.connection import SessionLocal, init_db
from database.models import SwipeSource, SwipeAsset, BrandDossier, Tenant

from modules.workers.worker_cognitive_autopsy import CognitiveAutopsyWorker
from modules.content_forge.script_engine import ScriptForgeEngine

def seed_db_and_run_pipeline():
    print("🚀 Iniciando o Pipeline do Content Forge...")
    init_db()
    db = SessionLocal()
    
    # 1. Garantir que temos um Tenant (Cliente)
    tenant = db.query(Tenant).first()
    if not tenant:
        print("Criando Tenant Base...")
        from database.models import User
        user = db.query(User).first()
        if not user:
            user = User(email="admin@orion.com", hashed_password="xxx", role="admin", name="Admin")
            db.add(user)
            db.commit()
        tenant = Tenant(owner_id=user.id, name="Orion Master", social_handle="@orion_master", niche="Marketing e Estratégia")
        db.add(tenant)
        db.commit()
        
    # 2. Garantir um BrandDossier
    dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant.id).first()
    if not dossier:
        print("Criando Dossiê de Marca Base...")
        dossier = BrandDossier(
            tenant_id=tenant.id,
            persona_profile={"dores": ["Sem tempo para criar conteudo", "Sem ideias"], "desejos": ["Viralizar sem esforco", "Vender no automatico"]},
            cult_branding={"tone_of_voice": "Agressivo, Direto, Sênior e Sem enrolação", "archetype": "O Mago da Conversão"},
            errc_matrix={"eliminar": ["Postzinhos motivacionais"], "criar": ["Conteudo que retem e vende"]}
        )
        db.add(dossier)
        db.commit()

    # 3. Inserir Cartas de Ouro (Swipe Files de Exemplo)
    source = db.query(SwipeSource).filter_by(name="Cartas de Sucesso VRTICE").first()
    if not source:
        source = SwipeSource(name="Cartas de Sucesso VRTICE", category="Copywriting Direto", market="Marketing Digital")
        db.add(source)
        db.commit()
        
    # Cartas Clássicas / Textos Virais para teste
    swipes = [
        {
            "title": "A Carta de Wall Street Journal (História dos Dois Rapazes)",
            "content": "Querido leitor, há 25 anos, dois rapazes se formaram juntos. Eram parecidos, melhores alunos, cheios de sonhos. No último encontro da turma, descobrimos que ambos casaram, tiveram 3 filhos e foram trabalhar na mesma empresa. Um virou gerente de departamento. O outro virou presidente da empresa. O que fez a diferença? Não foi inteligência ou talento. Foi o conhecimento que cada um adquiriu e como aplicaram. É por isso que você precisa assinar o Wall Street Journal."
        },
        {
            "title": "O Segredo da Retenção (Instagram Viral Hook)",
            "content": "Se você quer crescer no Instagram em 2026, pare de postar dicas agora. O algoritmo mudou. O Instagram não quer educar as pessoas, ele quer viciar as pessoas na plataforma. Se você faz posts educativos e chatos, você está sendo punido. O segredo? Entretenimento polarizador. O que isso significa? Diga o que o seu mercado tem medo de dizer. Ataque um inimigo em comum no primeiro segundo do vídeo. E deixe a solução para os 5 segundos finais."
        }
    ]
    
    for s in swipes:
        # Só insere se não existir
        exists = db.query(SwipeAsset).filter_by(title_or_hook=s["title"]).first()
        if not exists:
            print(f"Inserindo SwipeAsset: {s['title']}")
            asset = SwipeAsset(
                source_id=source.id,
                tenant_id=tenant.id,
                asset_type="Copy Clássica",
                title_or_hook=s["title"],
                clean_content=s["content"]
            )
            db.add(asset)
    db.commit()
    tenant_id = tenant.id
    db.close()
    
    # 4. Rodar o Worker de Autópsia (Fase 1: Debriefing)
    print("\n⏳ [1/2] Iniciando Autópsia Cognitiva Sênior...")
    autopsy_worker = CognitiveAutopsyWorker(os.getenv("OPENAI_API_KEY"))
    autopsy_worker.process_pending_assets(limit=5)
    autopsy_worker.fechar_conexao()
    
    # 5. Rodar o Motor de Scripts (Fase 2: Geração)
    print("\n⏳ [2/2] Iniciando o Motor de Scripts (Content Forge)...")
    script_engine = ScriptForgeEngine(os.getenv("OPENAI_API_KEY"))
    script_engine.process_all_pending(tenant_id=tenant_id, limit=5)
    script_engine.fechar_conexao()
    
    print("\n✅ Processamento concluído com sucesso! Pode gerar o relatório de curadoria novamente.")

if __name__ == "__main__":
    load_dotenv()
    seed_db_and_run_pipeline()
