"""
scratch/test_pipeline.py — Teste do Pipeline de Análise e Síntese de Arquétipos (Fase 3)
"""
import sys, os
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal
from database.models import PersonaStudy, RawComment, PersonaArchetype, Tenant
from modules.persona_engine.orchestrator import PersonaResearchOrchestrator

def test_phase_3():
    print("=" * 60)
    print("🧪 TESTE DO PIPELINE DE ANÁLISE E SÍNTESE — FASE 3")
    print("=" * 60)

    db = SessionLocal()
    try:
        # Busca o estudo de teste com comentários já coletados
        study = db.query(PersonaStudy).order_by(PersonaStudy.id.desc()).first()
        if not study:
            print("❌ Nenhum estudo encontrado. Execute test_extractors.py primeiro.")
            return

        print(f"🎯 Testando com Estudo ID: {study.id} ({study.study_name})")
        comment_count = db.query(RawComment).filter(RawComment.study_id == study.id).count()
        print(f"📊 Comentários brutos disponíveis para análise: {comment_count}")

        orchestrator = PersonaResearchOrchestrator(db=db)

        # Executa o pipeline de análise e síntese
        completed_study = orchestrator.run_full_pipeline(
            study_id=study.id,
            batch_size=25,
            skip_extraction_if_has_comments=True
        )

        print("\n" + "=" * 60)
        print("🔍 VERIFICAÇÃO DOS RESULTADOS NO BANCO")
        print("=" * 60)
        
        archetypes = db.query(PersonaArchetype).filter(PersonaArchetype.study_id == study.id).all()
        print(f"🏛️ Arquétipos criados no PostgreSQL: {len(archetypes)}")

        for a in archetypes:
            print("\n" + "#" * 50)
            print(f"👤 ARQUÉTIPO: {a.archetype_name} (Peso: {a.percentage_weight}% | Schwartz: {a.awareness_level})")
            print(f"📝 Resumo: {a.archetype_summary}")
            print(f"⚡ Top Dores ({len(a.pain_points)}):")
            for p in a.pain_points[:2]:
                print(f"   - [Severidade {p.get('severity')}] {p.get('pain')}")
                if p.get("verbatim_quotes"):
                    print(f"     Quote: \"{p.get('verbatim_quotes')[0]}\"")
            print(f"🎯 Top Desejos ({len(a.desires)}):")
            for d in a.desires[:2]:
                print(f"   - [{d.get('type')}] {d.get('desire')}")
            print(f"🗣️ Vocabulário DNA:")
            v = a.vocabulary_dna
            print(f"   - Jargões: {v.get('jargon', [])[:4]}")
            print(f"   - Metáforas: {v.get('metaphors', [])[:3]}")
            print(f"🔥 Golden Quotes ({len(a.golden_quotes)}):")
            for gq in a.golden_quotes[:2]:
                print(f"   - \"{gq}\"")

        assert len(archetypes) > 0, "Nenhum arquétipo foi gerado!"
        print("\n🎉 FASE 3 VALIDADA E HOMOLOGADA COM SUCESSO!")

    finally:
        db.close()

if __name__ == "__main__":
    test_phase_3()
