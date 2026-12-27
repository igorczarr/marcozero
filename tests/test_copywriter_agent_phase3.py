"""Testes automatizados da Fase 3 — Agente Copywriter Dedicado por Cliente."""
from __future__ import annotations

import json
import secrets
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.copywriter_models import CopywriterFeedback, CopywriterMessage, CopywriterThread
from database.marco_zero_models import ContentAsset, PrismaEvidence
from database.models import BrandEquity, ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.billing.access import invalidate as invalidate_access_cache
from modules.copywriter_agent.agent_service import CopywriterAgentService
from modules.triangulation.style_memory import StyleMemoryStore
from routers.copywriter_agent import router as copywriter_router


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(copywriter_router)
    return TestClient(app)


@pytest.fixture(autouse=True)
def _enable_prisma_for_legacy_copywriter_suite(monkeypatch):
    monkeypatch.setenv("PRISMA_ENABLED", "true")


def _seed_workspace(db):
    sfx = secrets.token_hex(4)
    user = User(email=f"cw_owner_{sfx}@test.com", hashed_password="pw", role="client", name="Dra. Marina")
    outsider = User(email=f"cw_out_{sfx}@test.com", hashed_password="pw", role="client", name="Externo")
    db.add_all([user, outsider])
    db.flush()

    db.add_all([
        AccountEntitlement(user_id=user.id, tier="studio", billing_status="active"),
        AccountEntitlement(user_id=outsider.id, tier="studio", billing_status="active"),
    ])

    tenant = Tenant(
        owner_id=user.id,
        name="Clínica Vértice Odonto",
        niche="Odontologia Estética",
        social_handle=f"@vertice_{sfx}",
        macro_niche_slug="odontologia",
        subniche_slug="lentes_biomimeticas",
        linkpage_data={
            "instagram_real": {
                "username": f"vertice_{sfx}",
                "clean_handle": f"vertice_{sfx}",
                "biography": "Odontologia biomimética com planejamento 3D.",
                "followers": 4200,
                "engagement_rate": 3.8,
                "last_synced_at": datetime.now(timezone.utc).isoformat(),
                "recent_posts": [
                    {"shortcode": "ABC1", "media_type": "Reels", "caption": "Por que planejamento 3D evita desgaste?", "likes": 190, "comments": 18}
                ],
            }
        },
    )
    outsider_tenant = Tenant(
        owner_id=outsider.id,
        name="Empresa Externa",
        niche="Varejo",
        social_handle=f"@externo_{sfx}",
    )
    db.add_all([tenant, outsider_tenant])
    db.flush()

    db.add(
        ClientBriefing(
            tenant_id=tenant.id,
            niche="Odontologia Estética",
            project_name="Protocolo 3D",
            business_goal="Elevar agendamentos de avaliação diagnóstica",
            unique_value_proposition_raw="Teste físico em boca antes da intervenção definitiva",
        )
    )
    db.add(
        BrandEquity(
            tenant_id=tenant.id,
            tone_of_voice="Direto, técnico-acessível e sem exageros comerciais",
            shadow_fear="Dente artificial e desgaste irreversível",
            lexicon_tribal=["planejamento 3D", "teste em boca"],
            lexicon_taboo=["barato", "milagre"],
        )
    )

    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="PRISMA Vértice",
        platforms_config={"method": "PRISMA"},
        macro_niche_slug="odontologia",
        subniche_slug="lentes_biomimeticas",
        status="complete",
        completed_at=datetime.now(timezone.utc),
        synthesis_result={
            "taxonomy": {"macro_slug": "odontologia", "subniche_slug": "lentes_biomimeticas", "subniche_name": "Lentes Biomiméticas"},
            "fase_p": {"commercial_bottleneck": "Pacientes comparando preço sem critério clínico"},
            "fase_s": {"category_entry_points": [{"cep": "Medo de desgaste excessivo"}], "unique_mechanism": "Teste reversível 3D"},
            "fase_m": {"big_idea": "Decisão segura começa vendo o resultado antes de tocar no dente"},
        },
    )
    db.add(study)
    db.flush()

    db.add(
        PrismaEvidence(
            study_id=study.id,
            tenant_id=tenant.id,
            code="E001",
            territory="voz_consumidor",
            platform="youtube",
            excerpt="Tenho medo de desgastar dente saudável e ficar artificial.",
            content_hash=secrets.token_hex(16),
        )
    )
    db.commit()

    invalidate_access_cache(user.id)
    invalidate_access_cache(outsider.id)
    return user, outsider, tenant


def test_live_context_assembly_and_summary(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, _, tenant = _seed_workspace(db)
        token = create_access_token({"sub": user.email})
        client = _make_client()

        res = client.get(
            f"/api/copywriter/{tenant.id}/context-summary",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["tenant_id"] == tenant.id
        assert data["instagram"]["followers"] == 4200
        assert data["prisma"]["has_study"] is True
        assert "Decisão segura" in data["prisma"]["big_idea"]
        assert "E001" in data["valid_evidence_codes"]
        assert data["regulatory"]["is_regulated"] is True
        assert data["briefing"]["has_briefing"] is True
    finally:
        db.close()


def test_threads_and_messages_tenant_isolation_anti_idor(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, outsider, tenant = _seed_workspace(db)
        owner_token = create_access_token({"sub": user.email})
        outsider_token = create_access_token({"sub": outsider.email})
        client = _make_client()

        create_res = client.post(
            f"/api/copywriter/{tenant.id}/threads",
            headers={"Authorization": f"Bearer {owner_token}"},
            json={"title": "Campanha Planejamento 3D", "format_focus": "reels"},
        )
        assert create_res.status_code == 200, create_res.text
        thread_id = create_res.json()["id"]

        msg_res = client.post(
            f"/api/copywriter/{tenant.id}/threads/{thread_id}/messages",
            headers={"Authorization": f"Bearer {owner_token}"},
            json={"content": "Crie um Reels sobre medo de desgaste e planejamento 3D.", "format_override": "reels"},
        )
        assert msg_res.status_code == 200, msg_res.text
        body = msg_res.json()
        assert body["user_message"]["role"] == "user"
        assert body["assistant_message"]["role"] == "assistant"
        assert body["assistant_message"]["guardrail_report"]["passed"] is True
        msg_id = body["assistant_message"]["id"]

        # Anti-IDOR para outsider em todas as rotas
        out_headers = {"Authorization": f"Bearer {outsider_token}"}
        assert client.get(f"/api/copywriter/{tenant.id}/context-summary", headers=out_headers).status_code == 403
        assert client.get(f"/api/copywriter/{tenant.id}/threads", headers=out_headers).status_code == 403
        assert client.get(f"/api/copywriter/{tenant.id}/threads/{thread_id}/messages", headers=out_headers).status_code == 403
        assert client.post(f"/api/copywriter/{tenant.id}/messages/{msg_id}/feedback", headers=out_headers, json={"verdict": "approved"}).status_code == 403
        assert client.post(f"/api/copywriter/{tenant.id}/messages/{msg_id}/save-to-calendar", headers=out_headers, json={}).status_code == 403
    finally:
        db.close()


def test_guardrail_retry_blocks_regulatory_promise_and_first_person_slot(tmp_path):
    db = SessionLocal()
    try:
        user, _, tenant = _seed_workspace(db)
        thread = CopywriterThread(tenant_id=tenant.id, user_id=user.id, title="Teste Guardrails", format_focus="reels")
        db.add(thread)
        db.commit()
        db.refresh(thread)

        calls = {"count": 0}

        def fake_llm(_messages):
            calls["count"] += 1
            if calls["count"] == 1:
                return json.dumps({
                    "title": "Reels Quebra de Objeção",
                    "format": "reels",
                    "hook": "Vamos alavancar seu sorriso e garantimos resultado em 24h.",
                    "blocks_50_50": [
                        {
                            "label": "Caso Clínico",
                            "type": "autoral",
                            "text": "[SEU TOQUE AUTORAL: Eu atendi um paciente semana passada e fiz 10 lentes]",
                        }
                    ],
                    "caption": "Texto inicial [E001] [E999]",
                    "cta": "Agende hoje",
                    "cited_evidences": ["E001", "E999"],
                })
            return json.dumps({
                "title": "Reels Critério 3D",
                "format": "reels",
                "hook": "O critério técnico que evita arrependimento antes da lente dental [E001].",
                "blocks_50_50": [
                    {"label": "Estrutura", "type": "estrutura", "text": "Mostre como a prova reversível em boca valida a escolha."},
                    {"label": "Prova Real", "type": "autoral", "text": "[SEU TOQUE AUTORAL: insira aqui um caso real autorizado da clínica.]"},
                ],
                "caption": "Planejamento 3D antes da decisão [E001].",
                "cta": "Envie CRITÉRIO no Direct.",
                "cited_evidences": ["E001"],
            })

        svc = CopywriterAgentService(style_store=StyleMemoryStore(memory_dir=str(tmp_path)), llm_fn=fake_llm)
        result = svc.send_message(db, tenant, thread, user, "Escreva um Reels técnico", "reels")

        assert calls["count"] == 2
        assistant = result["assistant_message"]
        report = assistant.guardrail_report_json
        assert report["retry_executed"] is True
        assert report["passed"] is True
        assert report["regulatory_violations"] == []
        assert report["cliche_violations"] == []
        assert report["valid_citations"] == ["E001"]
        assert "Eu atendi" not in assistant.content
    finally:
        db.close()


def test_feedback_loop_updates_style_memory(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, _, tenant = _seed_workspace(db)
        token = create_access_token({"sub": user.email})
        thread = CopywriterThread(tenant_id=tenant.id, user_id=user.id, title="Thread Estilo", format_focus="carrossel")
        db.add(thread)
        db.flush()
        msg = CopywriterMessage(
            thread_id=thread.id,
            role="assistant",
            content="Rascunho original longo sobre biomimética e acabamento dental.",
            format_requested="carrossel",
            structured_piece_json={"hook": "Como avaliar lentes antes de desgastar"},
        )
        db.add(msg)
        db.commit()

        client = _make_client()
        res = client.post(
            f"/api/copywriter/{tenant.id}/messages/{msg.id}/feedback",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "verdict": "edited",
                "user_diff_notes": "Usar frases curtas e linguagem de diagnóstico reversível",
                "edited_copy": "Versão direta: diagnóstico reversível e protocolo transparente para pacientes exigentes.",
            },
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["feedback"]["verdict"] == "edited"
        assert data["style_memory"]["learned_edits_count"] == 1
        assert "diagnostico" in data["style_memory"]["preferred_terms"]

        fb_db = db.query(CopywriterFeedback).filter(CopywriterFeedback.message_id == msg.id).first()
        assert fb_db is not None
        assert fb_db.verdict == "edited"
    finally:
        db.close()


def test_save_message_to_calendar_creates_asset_and_plan_item(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, _, tenant = _seed_workspace(db)
        token = create_access_token({"sub": user.email})
        plan = StudioPlan(
            tenant_id=tenant.id,
            horizon="1m",
            title="Plano Mensal Vértice",
            business_model="clinica",
            primary_objective="Gerar avaliações qualificadas",
            cadence_per_week=5,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
        )
        db.add(plan)
        db.flush()

        thread = CopywriterThread(tenant_id=tenant.id, user_id=user.id, title="Thread Calendário", format_focus="carrossel")
        db.add(thread)
        db.flush()
        msg = CopywriterMessage(
            thread_id=thread.id,
            role="assistant",
            content="Conteúdo completo do carrossel 50/50.",
            format_requested="carrossel",
            structured_piece_json={
                "title": "Carrossel Critério 3D",
                "format": "carrossel",
                "hook": "O critério invisível na escolha do especialista",
                "cta": "Envie CRITÉRIO no Direct",
                "strategic_rationale": "Ataca objeção de preço.",
            },
            cited_evidence_ids=["E001"],
        )
        db.add(msg)
        db.commit()

        client = _make_client()
        target_date = (date.today() + timedelta(days=2)).isoformat()
        res = client.post(
            f"/api/copywriter/{tenant.id}/messages/{msg.id}/save-to-calendar",
            headers={"Authorization": f"Bearer {token}"},
            json={"scheduled_date": target_date},
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["linked_to_plan"] is True
        assert data["content_asset_id"] is not None
        assert data["plan_item_id"] is not None

        asset = db.query(ContentAsset).filter(ContentAsset.id == data["content_asset_id"]).first()
        plan_item = db.query(StudioPlanItem).filter(StudioPlanItem.id == data["plan_item_id"]).first()
        db.refresh(msg)
        assert asset is not None and asset.plan_item_id == plan_item.id
        assert plan_item is not None and plan_item.plan_id == plan.id
        assert msg.saved_plan_item_id == plan_item.id
        assert msg.saved_content_asset_id == asset.id
    finally:
        db.close()


def test_style_memory_rehydrates_from_postgres_after_ephemeral_wipe(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, _, tenant = _seed_workspace(db)
        token = create_access_token({"sub": user.email})
        thread = CopywriterThread(tenant_id=tenant.id, user_id=user.id, title="Thread Rehidratação", format_focus="reels")
        db.add(thread)
        db.flush()
        msg = CopywriterMessage(
            thread_id=thread.id,
            role="assistant",
            content="Rascunho prolixo sobre odontologia tradicional e acabamento.",
            format_requested="reels",
            structured_piece_json={"hook": "Por que planejamento 3D evita desgaste"},
        )
        db.add(msg)
        db.commit()

        client = _make_client()
        fb_res = client.post(
            f"/api/copywriter/{tenant.id}/messages/{msg.id}/feedback",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "verdict": "edited",
                "user_diff_notes": "Preferir tom cirúrgico e direto",
                "edited_copy": "Protocolo biomimetico direto com previsibilidade digital.",
            },
        )
        assert fb_res.status_code == 200, fb_res.text

        # Simula redeploy efêmero no Render removendo o arquivo JSON em disco
        json_file = tmp_path / f"tenant_{tenant.id}.json"
        assert json_file.exists()
        json_file.unlink()
        assert not json_file.exists()

        # Ao consultar o resumo de contexto, o sistema deve re-hidratar automaticamente do banco
        ctx_res = client.get(
            f"/api/copywriter/{tenant.id}/context-summary",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert ctx_res.status_code == 200, ctx_res.text
        sm = ctx_res.json()["style_memory"]
        assert sm["learned_edits_count"] == 1
        assert "biomimetico" in sm["preferred_terms"]
        assert "prolixo" in sm["avoided_terms"]
        assert json_file.exists()
    finally:
        db.close()
