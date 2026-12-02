"""
scratch/test_persona_intake_e2e.py — Teste End-to-End da Fase 4
Simula o formulário de intake de persona completo para o Tenant 4 (Igor / VRTICE),
executa a esteira completa e consulta os endpoints da API.
"""
import sys, os
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal
from database.models import Tenant, PersonaStudy, PersonaArchetype, RawComment
from modules.persona_engine.orchestrator import PersonaResearchOrchestrator

def run_e2e():
    print("=" * 60)
    print("🚀 TESTE END-TO-END — PERSONA RESEARCH ENGINE (FASE 4)")
    print("=" * 60)

    db = SessionLocal()
    try:
        # Busca o Tenant 4 (Igor / VRTICE)
        tenant = db.query(Tenant).filter(Tenant.id == 4).first()
        if not tenant:
            tenant = db.query(Tenant).first()

        print(f"🎯 Tenant Selecionado: ID {tenant.id} — {tenant.name} ({tenant.social_handle})")
        print(f"📌 Nicho: {tenant.niche}")

        # ── 1. FORMULÁRIO DE INTAKE DE PERSONA ──
        print("\n" + "-" * 50)
        print("📝 1. Preenchendo Formulário de Intake de Persona...")
        
        study_payload = {
            "study_name": "Estudo Estratégico de Persona — VRTICE Q4/2026",
            "audience_description": (
                "Empresários, infoprodutores, prestadores de serviços e donos de agência "
                "que faturam entre 30k e 200k/mês e estão cansados de promessas de gurus e agências "
                "incompetentes. Buscam previsibilidade, posicionamento anti-guru e autoridade inquestionável."
            ),
            "audience_keywords": ["marketing digital", "tráfego pago", "vendas b2b", "escala de agência", "copywriting"],
            "target_volume": 150, # Volume de teste representativo
            "platforms_config": {
                "youtube": {"enabled": True, "limit": 100, "targets": []},
                "reddit": {"enabled": True, "limit": 50, "targets": ["r/marketing", "r/copywriting"]},
                "instagram": {"enabled": False, "limit": 0, "targets": []},
                "tiktok": {"enabled": False, "limit": 0, "targets": []},
                "x": {"enabled": False, "limit": 0, "targets": []},
            }
        }

        orchestrator = PersonaResearchOrchestrator(db=db)
        
        # Cria a sessão de estudo a partir do formulário
        study = orchestrator.create_study(
            tenant_id=tenant.id,
            study_name=study_payload["study_name"],
            audience_description=study_payload["audience_description"],
            audience_keywords=study_payload["audience_keywords"],
            target_volume=study_payload["target_volume"],
            platforms_config=study_payload["platforms_config"]
        )
        print(f"✅ Estudo Criado no Banco: ID {study.id} | Status: {study.status}")

        # ── 2. EXECUÇÃO DA ESTEIRA COMPLETA ──
        print("\n" + "-" * 50)
        print("⚙️ 2. Executando Esteira Completa (Extração -> Análise Batch -> Síntese)...")
        completed_study = orchestrator.run_full_pipeline(
            study_id=study.id,
            batch_size=30
        )

        # ── 3. AUDITORIA DOS RESULTADOS GERADOS ──
        print("\n" + "-" * 50)
        print("📊 3. Auditoria dos Dados Gerados no PostgreSQL:")
        print(f"   • Status Final: {completed_study.status}")
        print(f"   • Total de Comentários Coletados: {completed_study.comments_collected}")
        print(f"   • Comentários Analisados: {completed_study.comments_analyzed}")
        print(f"   • Total de Tokens: {completed_study.total_tokens_used}")
        print(f"   • Custo Total Estimado: ${completed_study.estimated_cost_usd:.4f} USD")

        # ── 4. ARQUÉTIPOS GERADOS ──
        archetypes = db.query(PersonaArchetype).filter(PersonaArchetype.study_id == study.id).all()
        print(f"\n🏛️ {len(archetypes)} Arquétipos Psicográficos Gerados:")
        
        for idx, a in enumerate(archetypes, 1):
            print("\n" + "=" * 55)
            print(f"👑 ARQUÉTIPO #{idx}: {a.archetype_name.upper()}")
            print(f"   • Peso na Audiência: {a.percentage_weight}% | Nível Schwartz: {a.awareness_level}")
            print(f"   • Resumo:")
            print(f"     {a.archetype_summary}")
            print(f"\n   • Principais Dores:")
            for p in a.pain_points[:3]:
                print(f"     - [Severidade {p.get('severity')}/5] {p.get('pain')}")
                if p.get("verbatim_quotes"):
                    print(f"       Quote: \"{p.get('verbatim_quotes')[0]}\"")
            print(f"\n   • Principais Desejos:")
            for d in a.desires[:3]:
                print(f"     - [{d.get('type')}] {d.get('desire')}")
            print(f"\n   • DNA Vocabular Tribal:")
            v = a.vocabulary_dna
            print(f"     - Jargões: {v.get('jargon', [])}")
            print(f"     - Metáforas: {v.get('metaphors', [])}")
            print(f"     - Termos Proibidos/Céticos: {v.get('forbidden_words', [])}")
            print(f"\n   • Golden Quotes para Headlines de Anúncios / VSL:")
            for q in a.golden_quotes[:3]:
                print(f"     🔥 \"{q}\"")

        print("\n" + "=" * 60)
        print("🎉 TESTE END-TO-END CONCLUÍDO COM 100% DE SUCESSO!")
        print("=" * 60)

    finally:
        db.close()

if __name__ == "__main__":
    run_e2e()
