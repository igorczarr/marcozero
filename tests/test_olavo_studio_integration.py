"""Testes da integração do Olavo (Copywriter Sênior Embutido no Estúdio)."""
from __future__ import annotations

import uuid
from datetime import date, timedelta

from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.marco_zero_models import PrismaEvidence
from database.models import (
    BrandEquity,
    ClientBriefing,
    PersonaStudy,
    Tenant,
    User,
)
from database.studio_v3_models import StudioPlan, StudioPlanItem
from main import app
from modules.prisma_engine.complete_study_adapter import build_prisma_complete_modules
from modules.studio.batch_production import (
    craft_draft_for_plan_item,
    save_and_transition_queue_item,
)


def _seed_olavo_workspace(db):
    uid = uuid.uuid4().hex[:8]
    user = User(
        email=f"olavo-{uid}@vrtice.local",
        name="Dr. Olavo Teste",
        hashed_password="x",
        role="admin",
        is_active=True,
    )
    db.add(user)
    db.flush()

    tenant = Tenant(
        name=f"Clínica Olavo {uid}",
        niche="Odontologia Estética e Lentes",
        social_handle=f"@clinica_{uid}",
        owner_id=user.id,
    )
    db.add(tenant)
    db.flush()

    db.add(AccountEntitlement(user_id=user.id, tier="studio", billing_status="active"))
    db.add(
        ClientBriefing(
            tenant_id=tenant.id,
            niche="Odontologia Estética",
            project_name="Protocolo 3D",
            business_goal="Gerar avaliações de lentes em resina e porcelana",
            unique_value_proposition_raw="Planejamento 3D reversível antes de qualquer desgaste",
        )
    )
    db.add(
        BrandEquity(
            tenant_id=tenant.id,
            tone_of_voice="Direto, técnico e humano",
            shadow_fear="Medo de ficar com dente artificial",
        )
    )

    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="PRISMA Olavo",
        platforms_config={"method": "PRISMA"},
        macro_niche_slug="saude",
        subniche_slug="odontologia_estetica_lentes",
        status="completed",
        synthesis_result={
            "fase_p": {"commercial_bottleneck": "Comparação de preço por falta de critério técnico"},
            "fase_s": {"unique_mechanism": "Protocolo 3D Reversível"},
            "fase_m": {
                "big_idea": "Beleza dental sem desgaste irreversível",
                "editorial_territories": ["Critério Técnico", "Bastidores 3D"],
            },
        },
    )
    db.add(study)
    db.flush()

    ev = PrismaEvidence(
        study_id=study.id,
        tenant_id=tenant.id,
        code="E001",
        platform="instagram",
        territory="objeções",
        excerpt="Tenho receio de desgastar dente saudável para colocar lente.",
        source_title="Comentário IG",
        content_hash=f"hash_{uid}",
    )
    db.add(ev)

    plan = StudioPlan(
        tenant_id=tenant.id,
        horizon="1m",
        title="Plano Olavo Mensal",
        business_model="clinica",
        primary_objective="Avaliações qualificadas",
        cadence_per_week=3,
        start_date=date.today(),
        end_date=date.today() + timedelta(days=30),
    )
    db.add(plan)
    db.flush()

    item = StudioPlanItem(
        plan_id=plan.id,
        tenant_id=tenant.id,
        scheduled_date=date.today() + timedelta(days=1),
        slot_order=1,
        channel="instagram",
        format="reels",
        role_family="brand",
        content_tier="hero",
        pillar_name="Critério Técnico",
        title="Por que o planejamento 3D evita arrependimento",
        cep_code="CEP_01",
        cep_trigger="medo de desgaste dental",
        target_kpi="Salvamentos e Direct",
        strategic_rationale="Ataca a objeção central antes do orçamento.",
        swipe_study_label="Carta #01 Bifurcação",
    )
    db.add(item)
    db.commit()
    db.refresh(user)
    db.refresh(tenant)
    db.refresh(study)
    db.refresh(ev)
    db.refresh(plan)
    db.refresh(item)
    return user, tenant, study, ev, plan, item


def test_prisma_outputs_olavo_config_pack():
    db = SessionLocal()
    try:
        _, tenant, study, ev, _, _ = _seed_olavo_workspace(db)
        complete = build_prisma_complete_modules(study, tenant, [ev])
        pack = complete["olavo_config_pack"]
        assert pack["schema"] == "olavo_prisma_config_v1"
        assert pack["positioning_core"]["big_idea"] == "Beleza dental sem desgaste irreversível"
        assert pack["brand_guardrails"]["is_regulated"] is True
        assert len(pack["persona_anchors"]["voice_quotes"]) == 1
    finally:
        db.close()


def test_olavo_silent_draft_refine_and_formula_override(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, tenant, _, _, plan, item = _seed_olavo_workspace(db)
        token = create_access_token({"sub": user.email})
        gate_and_dna = {"dna": {"brand_name": tenant.name, "voice_tone": "Direto"}}

        asset = craft_draft_for_plan_item(
            db,
            item=item,
            plan=plan,
            gate_and_dna=gate_and_dna,
            swipe_by_id={},
            regenerate=True,
        )
        db.commit()
        db.refresh(asset)

        meta = asset.sources_cited[0]
        assert meta["created_in"] == "Olavo_Studio_v1"
        snap = meta["olavo_formula_snapshot"]
        assert snap is not None
        assert snap["debriefing_skeleton"]["cep_code"] == "CEP_01"
        assert "E001" in snap["cited_evidences"]

        client = TestClient(app)
        refine_res = client.post(
            f"/api/copywriter/{tenant.id}/studio-items/{item.id}/refine",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "instruction": "Deixe o primeiro bloco mais direto",
                "current_blocks": meta["script_blocks"],
                "current_hook": asset.hook,
                "current_caption_body": meta["caption_body"],
                "current_cta": asset.cta,
            },
        )
        assert refine_res.status_code == 200, refine_res.text
        assert refine_res.json()["formula_preserved"] is True

        # Cliente altera estrutura removendo blocos e apagando [E001] -> deve detectar divergência
        div_res = client.post(
            f"/api/copywriter/{tenant.id}/studio-items/{item.id}/check-divergence",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "edited_blocks": [{"id": "custom_1", "tag": "Bloco Único", "role": "swipe_50", "content": "Texto livre sem prova."}],
                "edited_hook": "Gancho alterado manualmente",
                "edited_caption_body": "Legenda livre",
                "edited_cta": "Comente aqui",
            },
        )
        assert div_res.status_code == 200, div_res.text
        div_data = div_res.json()
        assert div_data["diverged"] is True
        assert len(div_data["warnings"]) >= 2

        # Salva assumindo responsabilidade: fórmula original permanece intacta e StyleMemory aprende
        saved = save_and_transition_queue_item(
            db,
            item=item,
            tenant=tenant,
            blocks=[{"id": "custom_1", "tag": "Bloco Único", "role": "swipe_50", "content": "Texto autoral cirúrgico e direto."}],
            caption_hook="Gancho alterado manualmente",
            caption_body="Legenda livre",
            caption_cta="Comente aqui",
            acknowledge_formula_override=True,
        )
        assert saved["draft"]["formula_override_acknowledged"] is True
        assert saved["draft"]["olavo_formula_snapshot"]["original_hook"] == snap["original_hook"]
    finally:
        db.close()


def test_style_memory_hybrid_rehydration_and_cold_start_edit(monkeypatch, tmp_path):
    monkeypatch.setattr("modules.triangulation.style_memory.DEFAULT_MEMORY_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        from database.copywriter_models import (
            CopywriterFeedback,
            CopywriterMessage,
            CopywriterThread,
            ensure_copywriter_schema,
        )
        from modules.triangulation.style_memory_hydration import ensure_style_memory_hydrated

        ensure_copywriter_schema(db.get_bind())
        user, tenant, _, _, plan, item = _seed_olavo_workspace(db)

        # 1) Feedback do Copywriter no PostgreSQL
        cw_thread = CopywriterThread(
            tenant_id=tenant.id,
            user_id=user.id,
            title="Thread Híbrida Olavo",
            format_focus="reels",
        )
        db.add(cw_thread)
        db.flush()
        cw_msg = CopywriterMessage(
            thread_id=cw_thread.id,
            role="assistant",
            content="Protocolo generico com sinergia clinica.",
            format_requested="reels",
            structured_piece_json={"hook": "Gancho Copywriter"},
        )
        db.add(cw_msg)
        db.flush()
        db.add(
            CopywriterFeedback(
                tenant_id=tenant.id,
                message_id=cw_msg.id,
                user_id=user.id,
                verdict="edited",
                edited_copy="Planejamento reversivel direto com criterio clinico.",
            )
        )
        db.commit()

        # 2) Edição no Estúdio (cria ContentAsset + preserva original_ai_draft)
        craft_draft_for_plan_item(
            db,
            item=item,
            plan=plan,
            gate_and_dna={"dna": {"brand_name": tenant.name, "voice_tone": "Direto"}},
            swipe_by_id={},
            regenerate=True,
        )
        db.commit()

        save_and_transition_queue_item(
            db,
            item=item,
            tenant=tenant,
            blocks=[{"id": "b1", "tag": "Abertura", "role": "identity_50", "content": "Bastidor odontologico preciso e transparente."}],
            caption_hook="Gancho Estudio Editado",
            caption_body="Legenda limpa sem jargao.",
            caption_cta="Agende avaliacao",
            acknowledge_formula_override=True,
        )

        # 3) Simula redeploy no Render apagando o JSON local
        json_file = tmp_path / f"tenant_{tenant.id}.json"
        if json_file.exists():
            json_file.unlink()
        assert not json_file.exists()

        profile_after_read = ensure_style_memory_hydrated(db, tenant.id)
        assert profile_after_read["learned_edits_count"] >= 2
        assert json_file.exists()

        # 4) Cold-start com edição ANTES de qualquer leitura (`had_local_state=False`):
        # não pode duplicar nem apagar o histórico prévio do PostgreSQL
        json_file.unlink()
        assert not json_file.exists()

        second_item = StudioPlanItem(
            plan_id=plan.id,
            tenant_id=tenant.id,
            scheduled_date=date.today() + timedelta(days=2),
            slot_order=1,
            channel="instagram",
            format="carrossel",
            role_family="brand",
            content_tier="hub",
            pillar_name="Critério Técnico",
            title="Segundo roteiro no cold-start",
        )
        db.add(second_item)
        db.commit()
        db.refresh(second_item)

        saved_second = save_and_transition_queue_item(
            db,
            item=second_item,
            tenant=tenant,
            blocks=[{"id": "b2", "tag": "Prova", "role": "identity_50", "content": "Diagnostico digital detalhado antes do preparo."}],
            caption_hook="Segundo Gancho",
            caption_body="Corpo claro",
            caption_cta="Salve este guia",
        )
        assert saved_second["item_id"] == second_item.id

        # Verifica contagem exata sem duplicação do item recém-salvo
        import json as _json
        persisted = _json.loads(json_file.read_text(encoding="utf-8"))
        piece_ids = [e.get("piece_id") for e in persisted.get("edits", [])]
        assert f"cw_msg_{cw_msg.id}" in piece_ids
        assert piece_ids.count(saved_second["asset_id"]) == 1
        assert len(persisted["edits"]) == 3
    finally:
        db.close()
