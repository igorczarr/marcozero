import os
import sys
import json
from datetime import datetime, timezone

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath("."))

from database.connection import SessionLocal
from database.models import User, Tenant, ClientBriefing, PersonaStudy, StrategicMap, PrismaEvidence
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.queue_manager import trigger_queue_worker, get_queue_metrics
from modules.central.map_engine import get_or_create_strategic_map, build_map_view
import modules.prisma_engine.briefing as prisma_briefing

def run_test():
    db = SessionLocal()
    try:
        # 1. Encontrar ou criar tenant de teste
        user = db.query(User).filter(User.email.ilike("%client%")).first()
        if not user:
            user = db.query(User).first()
        assert user, "Nenhum usuário encontrado no banco."

        tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
        if not tenant:
            tenant = db.query(Tenant).first()
        assert tenant, "Nenhum tenant encontrado no banco."

        print(f"=== TESTE DE SUBMISSÃO E ENTREGA DO ESTUDO ===")
        print(f"Tenant: ID {tenant.id} | Nome: {tenant.name} | Nicho: {tenant.niche}")

        # 2. Configurar briefing completo
        briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        if not briefing:
            briefing = ClientBriefing(tenant_id=tenant.id, raw_data={})
            db.add(briefing)
            db.commit()

        raw_data = {
            "name": "Dra. Helena Mendes",
            "social_handle": "@drahelenamendes",
            "business_type": "servico",
            "niche": "Ortodontia & Estética Facial",
            "promise": "Transformar sorrisos e harmonia facial com protocolo ortodôntico digital e previsibilidade total",
            "differentiation": "Protocolo Digital 3D FaceScan sem moldagens desconfortáveis e com visualização prévia do resultado",
            "ticket_price": "R$ 6.500 a R$ 14.000",
            "target_persona": "Mulheres e profissionais de 28 a 45 anos que buscam alinhar os dentes discretamente sem constrangimento social",
            "core_pains": "Medo de sentir dor, vergonha de usar aparelhos metálicos visíveis e receio de tratamentos que nunca terminam",
            "goal_short_term": "Aumentar em 40% a conversão de avaliações em contratos fechados",
            "goal_long_term": "Ser a clínica de referência em ortodontia invisível premium na região",
            "audience_size": "5k a 15k seguidores",
            "keywords": "invisalign rj, ortodontia invisivel, alinhadores transparentes, clinica odontologica estetica, sorriso harmonico",
            "competitor_1": "Clínicas populares de franquia odontológica",
            "attention_thief": "Vídeos virais de dicas caseiras de clareamento no TikTok",
            "voice_common_question": "Quanto tempo demora o tratamento com alinhador e dói para acostumar?",
            "data_authorization": "true",
            "study_form_submitted": True,
            "study_form_submitted_at": datetime.now(timezone.utc).isoformat(),
        }
        briefing.raw_data = raw_data
        db.commit()

        # 3. Validar integridade e campos obrigatórios
        values = prisma_briefing.normalize(raw_data)
        missing = prisma_briefing.missing_required(values)
        print(f"Campos obrigatórios pendentes: {missing}")
        assert len(missing) == 0, f"Deveria ter 0 pendentes, teve: {missing}"

        # 4. Criar PersonaStudy e rodar pipeline
        kwargs = prisma_briefing.to_persona_study_kwargs(values, tenant.id)
        kwargs["platforms_config"] = {**kwargs["platforms_config"], "depth": "essencial"}
        study = PersonaStudy(
            **kwargs,
            target_volume=0,
            status="queued",
            phase="PRISMA · Na fila de processamento",
            started_at=None,
        )
        db.add(study)
        db.commit()
        db.refresh(study)
        print(f"Estudo #{study.id} criado com status: {study.status}")

        # 5. Executar o pipeline analítico diretamente
        pipeline = PrismaPipeline(db)
        pipeline.run(study.id)

        # 6. Recarregar estudo e verificar entrega de resultados
        db.refresh(study)
        print(f"Estudo #{study.id} pós-execução: status={study.status} | phase={study.phase}")
        assert study.status == "complete", f"Status esperado 'complete', obteve '{study.status}'"
        assert study.synthesis_result is not None, "synthesis_result está vazio!"

        res = study.synthesis_result
        assert "fase_p" in res, "fase_p ausente"
        assert "fase_r" in res, "fase_r ausente"
        assert "fase_i" in res, "fase_i ausente"
        assert "fase_s" in res, "fase_s ausente"
        assert "fase_m" in res, "fase_m ausente"
        assert "fase_a" in res, "fase_a ausente"

        print(f"Fase P (Gargalo Comercial): {res['fase_p'].get('commercial_bottleneck')}")
        print(f"Fase I (Segmentos Mapeados): {len(res['fase_i'].get('segments', []))} segmentos")
        print(f"Fase S (Opções de Posicionamento): {len(res['fase_s'].get('positioning_options', []))} opções")
        print(f"Fase M (Proposta de Valor): {res['fase_m'].get('verbal_system', {}).get('value_proposition')}")
        print(f"Fase A (Score de Qualidade): {res['audit'].get('quality_gate', {}).get('score')}/100")

        # 7. Verificar Evidências Rastreáveis salvas
        evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
        print(f"Total de evidências salvas no banco: {len(evidences)}")
        assert len(evidences) > 0, "Nenhuma evidência gravada no banco!"

        # 8. Verificar que o StrategicMap foi regenerado com dados reais
        smap = get_or_create_strategic_map(db, tenant, force_refresh=True)
        assert smap is not None, "StrategicMap não encontrado"
        pillars = smap.pillars_data or {}
        print(f"Pilares gerados no StrategicMap: {list(pillars.keys())}")
        assert len(pillars) == 5, f"Esperado 5 pilares, obteve {len(pillars)}"
        assert "persona" in pillars and "branding" in pillars and "mercado" in pillars and "copywriting" in pillars and "editorial" in pillars

        # 9. Verificar build_map_view
        map_view = build_map_view(db, tenant)
        print(f"Map View Status: {map_view.get('map_status')} | Total Pilares: {map_view.get('total_pillars')}")
        assert len(map_view.get("pillars", [])) == 5, "Pilares na visão do mapa devem ser 5"

        print("=== TESTE CONCLUÍDO COM 100% DE SUCESSO! ===")
    finally:
        db.close()

if __name__ == "__main__":
    run_test()
