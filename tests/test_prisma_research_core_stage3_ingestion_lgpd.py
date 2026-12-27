"""Testes da Etapa 3 do Research Core: medium, redacao PII LGPD, cofre AES-256-GCM, idempotencia e rotas FastAPI."""
from __future__ import annotations

import json
import uuid

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from api.dependencies import create_access_token
from database.connection import SessionLocal
from database.models import PersonaStudy, Tenant, User
from database.research_core_models import RcConsentRecord, RcProject, RcSource, RcSourceSnapshot
from main import app as main_app
from modules.prisma_engine.rc_ingestion import (
    IdempotencyConflictError,
    LgpdValidationError,
    create_consent_record,
    ingest_primary_source,
    revoke_consent_and_erase,
    update_source_permission,
)
from modules.prisma_engine.rc_lgpd import extract_and_validate_medium, redact_pii
from modules.prisma_engine.rc_vault import read_snapshot_artifact, write_snapshot_artifact
from routers.prisma_research_core import router as rc_router

_SAMPLE_INTERVIEW_PT = (
    "Entrevistador: Como voce controla os pedidos e o financeiro hoje na sua empresa de servicos?\n"
    "Participante: Meu nome e Carlos Silva, CPF 123.456.789-01, e gerencio a empresa ACME Servicos Ltda "
    "(CNPJ 12.345.678/0001-99). Hoje tudo fica espalhado entre WhatsApp e planilhas porque nosso ultimo sistema "
    "travava no celular e nao tinha suporte rapido quando precisavamos corrigir o faturamento. "
    "Pode me responder no carlos.silva@acme.com.br ou (75) 99876-5432, @carlossilva ou https://linkedin.com/in/carlos-silva."
)


def _seed_study_env(db):
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"rc3_{tag}@test.local", hashed_password="pw", role="admin", name="Tester")
    db.add(user)
    db.flush()
    tenant = Tenant(owner_id=user.id, name=f"Tenant RC3 {tag}", social_handle=f"@rc3_{tag}")
    db.add(tenant)
    db.flush()
    proj = RcProject(tenant_id=tenant.id, slug=f"proj-{tag}", name="Projeto RC3")
    db.add(proj)
    db.flush()
    study = PersonaStudy(
        tenant_id=tenant.id,
        project_id=proj.id,
        study_name="Estudo Etapa 3",
        platforms_config={"method": "PRISMA"},
    )
    db.add(study)
    db.commit()
    return user, tenant, proj, study


def test_medium_validation_interview_and_crm_export():
    with pytest.raises(ValueError, match="INVALID_INTERVIEW_TRANSCRIPT"):
        extract_and_validate_medium(medium="interview_transcript", raw_text="Entrevistador: Oi?\nParticipante: Sim.")

    with pytest.raises(ValueError, match="INVALID_INTERVIEW_TRANSCRIPT"):
        extract_and_validate_medium(
            medium="interview_transcript",
            raw_text="Texto corrido longo sem separacao de turnos ou falas, apenas um bloco unico sobre processos internos e vendas de uma PME com mais de cento e cinquenta caracteres uteis no total.",
        )

    with pytest.raises(ValueError, match="UNSUPPORTED_LANGUAGE"):
        extract_and_validate_medium(
            medium="interview_transcript",
            raw_text="Interviewer: Bonjour monsieur, comment travaillez-vous aujourd'hui avec vos clients et vos factures?\nParticipant: Nous utilisons beaucoup de feuilles mais nous avons besoin de plus d'organisation dans notre entreprise chaque jour.",
        )

    ok_iv = extract_and_validate_medium(medium="interview_transcript", raw_text=_SAMPLE_INTERVIEW_PT)
    assert ok_iv["language"] == "pt" and ok_iv["turn_count"] >= 2

    ok_crm = extract_and_validate_medium(medium="crm_export", raw_text="cliente,plano,mrr\nEmpresa X,Essencial,800")
    assert ok_crm["extractor_engine"] == "json_direct" and ok_crm["mime_type"] == "application/json"

    with pytest.raises(ValueError, match="INVALID_CRM_EXPORT"):
        extract_and_validate_medium(medium="crm_export", raw_text="cliente,plano,mrr\n")


def test_lgpd_pii_redaction_clears_all_identifiers():
    anon, report = redact_pii(_SAMPLE_INTERVIEW_PT, extra_identifiers=["Carlos Silva", "ACME Servicos Ltda"])
    assert report["pii_leak_check_passed"] is True
    assert report["total_redactions"] >= 6
    for sensitive in ("123.456.789-01", "12.345.678/0001-99", "carlos.silva@acme.com.br", "99876-5432", "@carlossilva", "linkedin.com/in/carlos-silva", "Carlos Silva", "ACME Servicos Ltda"):
        assert sensitive not in anon


def test_vault_aes256_gcm_fail_closed_and_audit_log(tmp_path, monkeypatch):
    monkeypatch.delenv("PRISMA_VAULT_KEY", raising=False)
    sha = "a" * 64
    with pytest.raises(RuntimeError, match="PRISMA_VAULT_KEY_MISSING"):
        write_snapshot_artifact(b"segredo", tenant_id=1, project_id=2, content_sha256=sha, vault_root=tmp_path)

    key = "test-master-vault-key-32bytes"
    uri = write_snapshot_artifact(
        _SAMPLE_INTERVIEW_PT.encode("utf-8"),
        tenant_id=1,
        project_id=2,
        content_sha256=sha,
        actor_id="user:1",
        vault_root=tmp_path,
        vault_key=key,
    )
    bin_path = tmp_path / "t1" / "p2" / f"{sha}.bin"
    assert bin_path.exists()
    raw_disk = bin_path.read_bytes()
    assert b"Carlos Silva" not in raw_disk and b"123.456.789-01" not in raw_disk

    decrypted = read_snapshot_artifact(uri, actor_id="user:1", purpose="audit", vault_root=tmp_path, vault_key=key)
    assert "Carlos Silva" in decrypted.decode("utf-8")

    audit_lines = [json.loads(line) for line in (tmp_path / "_audit_log.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [a["action"] for a in audit_lines] == ["write", "read"]
    assert all("Carlos Silva" not in json.dumps(a) for a in audit_lines)


def test_ingestion_pending_review_idempotency_and_lgpd_revocation(tmp_path, monkeypatch):
    monkeypatch.setenv("PRISMA_VAULT_KEY", "unit-test-vault-key")
    monkeypatch.setenv("PRISMA_VAULT_DIR", str(tmp_path))
    db = SessionLocal()
    try:
        user, tenant, proj, study = _seed_study_env(db)
        consent = create_consent_record(
            db,
            tenant_id=tenant.id,
            project_id=proj.id,
            consent_code="TERM-01",
            consent_version="v1.0",
            controller_name="VRTICE",
            processor_name="VRTICE",
            purpose_scope="Entrevista exploratoria B2B",
        )

        # Sem consent_record_id quando legal_basis='consent' deve falhar
        with pytest.raises(LgpdValidationError):
            ingest_primary_source(
                db,
                tenant_id=tenant.id,
                project_id=proj.id,
                study_id=study.id,
                payload={"medium": "interview_transcript", "legal_basis": "consent", "raw_text": _SAMPLE_INTERVIEW_PT},
                vault_root=tmp_path,
            )

        res1 = ingest_primary_source(
            db,
            tenant_id=tenant.id,
            project_id=proj.id,
            study_id=study.id,
            payload={
                "medium": "interview_transcript",
                "legal_basis": "consent",
                "consent_record_id": consent.id,
                "permission_status": "approved_commercial",  # deve ser ignorado!
                "participant_pseudonym": "P-01",
                "extra_pii_identifiers": ["Carlos Silva"],
                "raw_text": _SAMPLE_INTERVIEW_PT,
            },
            idempotency_key="idem-entrevista-1",
            actor_id=f"user:{user.id}",
            vault_root=tmp_path,
        )
        db.commit()
        assert res1["permission_status"] == "pending_review"
        assert res1["idempotent_replay"] is False
        assert "123.456.789-01" not in res1["anonymized_text"]

        # Replay com mesma chave e mesmo payload
        res_replay = ingest_primary_source(
            db,
            tenant_id=tenant.id,
            project_id=proj.id,
            study_id=study.id,
            payload={
                "medium": "interview_transcript",
                "legal_basis": "consent",
                "consent_record_id": consent.id,
                "participant_pseudonym": "P-01",
                "raw_text": _SAMPLE_INTERVIEW_PT,
            },
            idempotency_key="idem-entrevista-1",
            vault_root=tmp_path,
        )
        assert res_replay["idempotent_replay"] is True and res_replay["source_id"] == res1["source_id"]

        # Mesma chave com payload diferente -> 409 conflict
        with pytest.raises(IdempotencyConflictError):
            ingest_primary_source(
                db,
                tenant_id=tenant.id,
                project_id=proj.id,
                study_id=study.id,
                payload={
                    "medium": "interview_transcript",
                    "legal_basis": "consent",
                    "consent_record_id": consent.id,
                    "raw_text": _SAMPLE_INTERVIEW_PT + "\nEntrevistador: Mais algum ponto?\nParticipante: Sim, suporte.",
                },
                idempotency_key="idem-entrevista-1",
                vault_root=tmp_path,
            )

        # Aprovacao antes da revogacao funciona
        upd = update_source_permission(
            db, tenant_id=tenant.id, project_id=proj.id, source_id=res1["source_id"], new_status="approved_internal", actor_id=f"user:{user.id}"
        )
        assert upd["permission_status"] == "approved_internal"

        # Revogacao LGPD apaga arquivo bruto do cofre, marca erased e revoga fonte
        rev = revoke_consent_and_erase(
            db, tenant_id=tenant.id, project_id=proj.id, consent_record_id=consent.id, actor_id=f"user:{user.id}", vault_root=tmp_path
        )
        db.commit()
        assert rev["status"] == "revoked" and rev["sources_revoked"] == 1 and rev["snapshots_erased"] == 1

        src = db.query(RcSource).filter(RcSource.id == res1["source_id"]).first()
        snap = db.query(RcSourceSnapshot).filter(RcSourceSnapshot.id == res1["snapshot_id"]).first()
        c_rec = db.query(RcConsentRecord).filter(RcConsentRecord.id == consent.id).first()
        assert src.permission_status == "revoked"
        assert snap.erasure_status == "erased" and snap.artifact_uri is None
        assert c_rec.status == "revoked"
        assert not (tmp_path / f"t{tenant.id}" / f"p{proj.id}" / f"{res1['content_sha256']}.bin").exists()

        with pytest.raises(LgpdValidationError):
            update_source_permission(
                db, tenant_id=tenant.id, project_id=proj.id, source_id=res1["source_id"], new_status="approved_commercial", actor_id=f"user:{user.id}"
            )
    finally:
        db.close()


def test_fastapi_primary_ingestion_and_consent_endpoints(tmp_path, monkeypatch):
    monkeypatch.setenv("PRISMA_VAULT_KEY", "api-test-vault-key")
    monkeypatch.setenv("PRISMA_VAULT_DIR", str(tmp_path))
    assert any(getattr(r, "path", "") == "/api/prisma/studies/{study_id}/primary-ingestion" for r in rc_router.routes)
    assert not any(getattr(r, "path", "").startswith("/api/prisma") for r in main_app.routes)

    api_app = FastAPI()
    api_app.include_router(rc_router)
    client = TestClient(api_app)
    db = SessionLocal()
    try:
        user, _tenant, proj, study = _seed_study_env(db)
        headers = {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}

        r_c = client.post(
            f"/api/prisma/projects/{proj.id}/consents",
            headers=headers,
            json={"consent_code": "API-T1", "controller_name": "VRTICE", "purpose_scope": "Entrevista B2B"},
        )
        assert r_c.status_code == 201
        cid = r_c.json()["consent_record_id"]

        r_bad = client.post(
            f"/api/prisma/studies/{study.id}/primary-ingestion",
            headers=headers,
            json={"medium": "interview_transcript", "legal_basis": "consent", "consent_record_id": cid, "raw_text": "curto demais"},
        )
        assert r_bad.status_code == 422

        body = {
            "medium": "interview_transcript",
            "legal_basis": "consent",
            "consent_record_id": cid,
            "participant_pseudonym": "P-API",
            "raw_text": _SAMPLE_INTERVIEW_PT,
        }
        r_ok = client.post(
            f"/api/prisma/studies/{study.id}/primary-ingestion",
            headers={**headers, "Idempotency-Key": "api-idem-1"},
            json=body,
        )
        assert r_ok.status_code == 201 and r_ok.json()["permission_status"] == "pending_review"

        r_rep = client.post(
            f"/api/prisma/studies/{study.id}/primary-ingestion",
            headers={**headers, "Idempotency-Key": "api-idem-1"},
            json=body,
        )
        assert r_rep.status_code == 200 and r_rep.json()["idempotent_replay"] is True

        r_conf = client.post(
            f"/api/prisma/studies/{study.id}/primary-ingestion",
            headers={**headers, "Idempotency-Key": "api-idem-1"},
            json={**body, "raw_text": _SAMPLE_INTERVIEW_PT + "\nEntrevistador: Ok.\nParticipante: Obrigado."},
        )
        assert r_conf.status_code == 409

        r_rev = client.post(f"/api/prisma/projects/{proj.id}/consents/{cid}/revoke", headers=headers, json={"reason": "pedido_titular"})
        assert r_rev.status_code == 200 and r_rev.json()["snapshots_erased"] == 1
    finally:
        db.close()
