"""
scratch/test_extractors.py — Teste unitário e de integração dos extratores da Fase 2
"""
import sys, os
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, engine
from database.models import PersonaStudy, RawComment, Tenant
from modules.persona_engine.extractors.youtube_extractor import YouTubeExtractor
from modules.persona_engine.extractors.reddit_extractor import RedditExtractor
from modules.persona_engine.extractors.instagram_extractor import InstagramExtractor
from modules.persona_engine.extractors.tiktok_extractor import TikTokExtractor
from modules.persona_engine.extractors.x_extractor import XExtractor

def run_tests():
    print("=" * 60)
    print("🧪 TESTE DOS EXTRATORES — FASE 2 (PERSONA RESEARCH ENGINE)")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        # Busca ou cria tenant de teste
        tenant = db.query(Tenant).filter(Tenant.id == 4).first()
        if not tenant:
            tenant = db.query(Tenant).first()
        
        print(f"🎯 Usando Tenant ID: {tenant.id} ({tenant.name} | Nicho: {tenant.niche})")

        # Cria um estudo temporário para testes
        test_study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="[TEST] Validação de Extratores Fase 2",
            target_volume=100,
            platforms_config={},
            audience_description="Profissionais e donos de agência buscando escala",
            audience_keywords=["marketing digital", "tráfego pago", "vendas"],
            status="extracting"
        )
        db.add(test_study)
        db.commit()
        db.refresh(test_study)
        print(f"📁 Estudo de teste criado: ID {test_study.id}")

        # ─── TESTE 1: Reddit Extractor ───
        print("\n" + "-" * 50)
        print("1️⃣ Testando RedditExtractor (Custo Zero / JSON Público)...")
        reddit_ext = RedditExtractor()
        reddit_comments = reddit_ext.extract(
            keywords=["marketing digital", "copywriting"],
            targets=["r/marketing", "r/copywriting"],
            limit=25,
            study_id=test_study.id,
            tenant_id=tenant.id,
            db=db
        )
        print(f"   -> Retornados {len(reddit_comments)} comentários do Reddit.")
        if reddit_comments:
            sample = reddit_comments[0]
            print(f"   -> Amostra: [{sample['author']}] {sample['text'][:80]}...")
            print(f"   -> Parent Topic: {sample['parent_topic']}")

        # ─── TESTE 2: YouTube Extractor ───
        print("\n" + "-" * 50)
        print("2️⃣ Testando YouTubeExtractor (YouTube API v3 / InnerTube)...")
        yt_ext = YouTubeExtractor()
        yt_comments = yt_ext.extract(
            keywords=["marketing digital vendas"],
            limit=30,
            study_id=test_study.id,
            tenant_id=tenant.id,
            db=db
        )
        print(f"   -> Retornados {len(yt_comments)} comentários do YouTube.")
        if yt_comments:
            sample = yt_comments[0]
            print(f"   -> Amostra: [{sample['author']}] {sample['text'][:80]}...")
            print(f"   -> Fonte: {sample['source_title']}")

        # ─── TESTE 3: Verificação no Banco de Dados ───
        print("\n" + "-" * 50)
        print("3️⃣ Validando persistência no PostgreSQL...")
        saved_count = db.query(RawComment).filter(RawComment.study_id == test_study.id).count()
        print(f"   -> Total de comentários gravados na tabela `raw_comments`: {saved_count}")
        
        db.refresh(test_study)
        print(f"   -> Contadores no estudo: YouTube={test_study.youtube_count}, Reddit={test_study.reddit_count}, Total={test_study.comments_collected}")

        assert saved_count > 0, "Nenhum comentário foi gravado no banco!"
        print("\n🎉 TODOS OS TESTES DA FASE 2 PASSARAM COM SUCESSO!")

    finally:
        db.close()

if __name__ == "__main__":
    run_tests()
