from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import text

from database.checkup_models import (
    CheckupQuestionnaire,
    CheckupDimension,
    CheckupQuestion,
    CheckupOption,
    CheckupBand,
    CheckupFinding,
)
from modules.checkup.seed_data import QUESTIONNAIRE_V1_DATA


def seed_checkup_questionnaire_v1(db: Session) -> CheckupQuestionnaire:
    """
    Semeia o Questionário v1 de forma idempotente conforme D1 §4 e §5.
    """
    # 0. Renomear tabela legado se ainda existir como diagnostic_leads
    try:
        db.execute(text("ALTER TABLE IF EXISTS diagnostic_leads RENAME TO diagnostic_leads_legacy;"))
        db.commit()
    except Exception:
        db.rollback()

    # 1. Verificar se versão 1 já existe
    q = db.query(CheckupQuestionnaire).filter(CheckupQuestionnaire.version == 1).first()
    if q:
        if q.status != "active":
            # Aposenta qualquer outro ativo e ativa a v1
            db.query(CheckupQuestionnaire).filter(CheckupQuestionnaire.status == "active").update({"status": "retired"})
            q.status = "active"
            q.published_at = datetime.now(timezone.utc)
            db.commit()
        return q

    # 2. Desativar qualquer questionário ativo anterior
    db.query(CheckupQuestionnaire).filter(CheckupQuestionnaire.status == "active").update({"status": "retired"})

    # 3. Criar questionário v1
    q = CheckupQuestionnaire(
        version=QUESTIONNAIRE_V1_DATA["version"],
        status="active",
        title=QUESTIONNAIRE_V1_DATA["title"],
        engine_version=QUESTIONNAIRE_V1_DATA["engine_version"],
        published_at=datetime.now(timezone.utc),
    )
    db.add(q)
    db.flush()

    # 4. Criar Dimensões
    dim_map = {}
    for d_data in QUESTIONNAIRE_V1_DATA["dimensions"]:
        dim = CheckupDimension(
            questionnaire_id=q.id,
            code=d_data["code"],
            name=d_data["name"],
            weight=d_data["weight"],
            position=d_data["position"],
            mission_code=d_data.get("mission_code"),
        )
        db.add(dim)
        db.flush()
        dim_map[d_data["code"]] = dim

    # 5. Criar Perguntas e Opções
    for q_data in QUESTIONNAIRE_V1_DATA["questions"]:
        dim_id = dim_map[q_data["dimension_code"]].id if q_data.get("dimension_code") else None
        quest = CheckupQuestion(
            questionnaire_id=q.id,
            dimension_id=dim_id,
            code=q_data["code"],
            kind=q_data["kind"],
            prompt=q_data["prompt"],
            help_text=q_data.get("help_text"),
            position=q_data["position"],
            required=q_data.get("required", True),
        )
        db.add(quest)
        db.flush()

        for opt_data in q_data["options"]:
            opt = CheckupOption(
                question_id=quest.id,
                code=opt_data["code"],
                label=opt_data["label"],
                value=opt_data["value"],
                is_unknown=opt_data.get("is_unknown", False),
                tag=opt_data.get("tag"),
                position=opt_data["position"],
            )
            db.add(opt)

    # 6. Criar Faixas (Bands)
    for b_data in QUESTIONNAIRE_V1_DATA["bands"]:
        band = CheckupBand(
            questionnaire_id=q.id,
            code=b_data["code"],
            label=b_data["label"],
            min_score=b_data["min_score"],
            max_score=b_data["max_score"],
            summary=b_data["summary"],
            cta_text=b_data["cta_text"],
        )
        db.add(band)

    # 7. Criar Findings
    for f_data in QUESTIONNAIRE_V1_DATA["findings"]:
        dim = dim_map[f_data["dimension_code"]]
        finding = CheckupFinding(
            questionnaire_id=q.id,
            dimension_id=dim.id,
            level=f_data["level"],
            body=f_data["body"],
            first_step=f_data["first_step"],
        )
        db.add(finding)

    db.commit()
    db.refresh(q)
    return q
