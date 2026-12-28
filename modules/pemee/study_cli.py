"""PEMEE — Subcomandos CLI do Passo 02 (Estudo, entrevistas LGPD, Gate Estudo e entregaveis 01–03)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Callable, Optional

from sqlalchemy.orm import Session

from modules.pemee.study_audit import (
    evaluate_project_study_gate,
    render_study_deliverables_markdown,
)
from modules.pemee.study_service import (
    auto_code_project_observations,
    import_study_payload,
    ingest_interview_transcript,
    register_participant,
    review_claim_human,
)
from modules.pemee.voc_service import (
    collect_and_ingest_instagram_voc,
    collect_and_ingest_public_reviews,
    collect_and_ingest_x_voc,
    collect_and_ingest_youtube_voc,
)


def register_study_subcommands(sub: argparse._SubParsersAction) -> None:
    p_prt = sub.add_parser("add-participant", help="Cadastra participante pseudonimizado com consentimento LGPD.")
    p_prt.add_argument("--tenant-id", type=int, required=True)
    p_prt.add_argument("--project-id", required=True)
    p_prt.add_argument("--pseudonym", required=True)
    p_prt.add_argument("--consent-ref", required=True)
    p_prt.add_argument("--segment-hint", default="")
    p_prt.add_argument("--channel", default="")

    p_int = sub.add_parser("ingest-interview", help="Ingere transcricao de entrevista JTBD/Win-Loss (LGPD).")
    p_int.add_argument("--tenant-id", type=int, required=True)
    p_int.add_argument("--project-id", required=True)
    p_int.add_argument("--pseudonym", required=True)
    p_int.add_argument("--consent-ref", required=True)
    p_int.add_argument("--input-file", required=True)
    p_int.add_argument("--surface", default="entrevistas")
    p_int.add_argument("--segment-hint", default="")
    p_int.add_argument("--channel", default="")
    p_int.add_argument("--limitations", default="")

    p_cod = sub.add_parser("auto-code", help="Executa codificacao deterministica idempotente das observacoes.")
    p_cod.add_argument("--tenant-id", type=int, required=True)
    p_cod.add_argument("--project-id", required=True)

    p_imp = sub.add_parser("import-study", help="Importa JSON curado de segmentos, JTBDs, claims e counterclaims.")
    p_imp.add_argument("--tenant-id", type=int, required=True)
    p_imp.add_argument("--project-id", required=True)
    p_imp.add_argument("--input-json", required=True)

    p_rev = sub.add_parser("review-claim", help="Registra revisao humana explicita em uma claim.")
    p_rev.add_argument("--tenant-id", type=int, required=True)
    p_rev.add_argument("--project-id", required=True)
    p_rev.add_argument("--claim-id", required=True)
    p_rev.add_argument("--reviewer", required=True)
    p_rev.add_argument("--notes", default="")
    p_rev.add_argument("--state", default=None)

    p_sg = sub.add_parser("evaluate-study-gate", help="Avalia automaticamente o Gate Estudo nao-compensatorio.")
    p_sg.add_argument("--tenant-id", type=int, required=True)
    p_sg.add_argument("--project-id", required=True)

    p_del = sub.add_parser("render-deliverables", help="Gera Entregaveis Markdown 01–03 auditaveis.")
    p_del.add_argument("--tenant-id", type=int, required=True)
    p_del.add_argument("--project-id", required=True)
    p_del.add_argument("--out-dir", required=True)

    p_yt = sub.add_parser("collect-youtube-voc", help="Coleta VoC via YouTube Data API v3 oficial (LGPD).")
    p_yt.add_argument("--tenant-id", type=int, required=True)
    p_yt.add_argument("--project-id", required=True)
    p_yt.add_argument("--query", action="append", required=True)
    p_yt.add_argument("--max-videos", type=int, default=4)
    p_yt.add_argument("--max-comments", type=int, default=15)
    p_yt.add_argument("--include-transcripts", action="store_true")
    p_yt.add_argument("--limitations", default="")

    p_xv = sub.add_parser("collect-x-voc", help="Coleta VoC publico no X via provedor licenciado Apify.")
    p_xv.add_argument("--tenant-id", type=int, required=True)
    p_xv.add_argument("--project-id", required=True)
    p_xv.add_argument("--query", action="append", required=True)
    p_xv.add_argument("--max-items", type=int, default=25)
    p_xv.add_argument("--lang", default="pt")
    p_xv.add_argument("--actor-id", default=None)
    p_xv.add_argument("--limitations", default="")

    p_ig = sub.add_parser("collect-instagram-voc", help="Coleta VoC publico no Instagram via Apify licenciado.")
    p_ig.add_argument("--tenant-id", type=int, required=True)
    p_ig.add_argument("--project-id", required=True)
    p_ig.add_argument("--target", action="append", required=True)
    p_ig.add_argument("--max-items", type=int, default=15)
    p_ig.add_argument("--actor-id", default=None)
    p_ig.add_argument("--limitations", default="")

    p_rv = sub.add_parser("collect-reviews-url", help="Coleta avaliacoes/reclamacoes publicas respeitando robots.txt.")
    p_rv.add_argument("--tenant-id", type=int, required=True)
    p_rv.add_argument("--project-id", required=True)
    p_rv.add_argument("--url", required=True)
    p_rv.add_argument("--source-id", default="public_reviews_voc")
    p_rv.add_argument("--limitations", default="")


def dispatch_study_command(
    args: argparse.Namespace, db: Session, print_json: Callable[[Any], None]
) -> Optional[int]:
    if args.command == "add-participant":
        print_json(register_participant(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            pseudonym=args.pseudonym, lgpd_consent_ref=args.consent_ref,
            segment_hint=args.segment_hint, recruitment_channel=args.channel,
        ))
        return 0

    if args.command == "ingest-interview":
        text = Path(args.input_file).read_text(encoding="utf-8")
        print_json(ingest_interview_transcript(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            pseudonym=args.pseudonym, lgpd_consent_ref=args.consent_ref,
            transcript_text=text, surface=args.surface,
            segment_hint=args.segment_hint, recruitment_channel=args.channel,
            limitations=args.limitations,
        ))
        return 0

    if args.command == "auto-code":
        print_json(auto_code_project_observations(
            db, tenant_id=args.tenant_id, project_id=args.project_id
        ))
        return 0

    if args.command == "import-study":
        payload = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
        print_json(import_study_payload(
            db, tenant_id=args.tenant_id, project_id=args.project_id, payload=payload
        ))
        return 0

    if args.command == "review-claim":
        print_json(review_claim_human(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            claim_id=args.claim_id, reviewer_name=args.reviewer,
            review_notes=args.notes, approved_state=args.state,
        ))
        return 0

    if args.command == "evaluate-study-gate":
        res = evaluate_project_study_gate(
            db, tenant_id=args.tenant_id, project_id=args.project_id
        )
        evaluation = res["evaluation"]
        print_json({
            "evaluation": evaluation.model_dump(),
            "checklist": res["checklist"],
            "inventory": res["inventory"],
        })
        return 0 if evaluation.passed else 2

    if args.command == "render-deliverables":
        docs = render_study_deliverables_markdown(
            db, tenant_id=args.tenant_id, project_id=args.project_id
        )
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        written = {}
        for filename, content in docs.items():
            target = out_dir / filename
            target.write_text(content, encoding="utf-8")
            written[filename] = len(content.encode("utf-8"))
        print_json({"out_dir": str(out_dir), "files": written})
        return 0

    if args.command == "collect-youtube-voc":
        print_json(collect_and_ingest_youtube_voc(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            queries=args.query, max_videos_per_query=args.max_videos,
            max_comments_per_video=args.max_comments,
            include_transcripts=args.include_transcripts, limitations=args.limitations,
        ))
        return 0

    if args.command == "collect-x-voc":
        print_json(collect_and_ingest_x_voc(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            queries=args.query, max_items=args.max_items, lang=args.lang,
            actor_id=args.actor_id, limitations=args.limitations,
        ))
        return 0

    if args.command == "collect-instagram-voc":
        print_json(collect_and_ingest_instagram_voc(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            targets=args.target, max_items=args.max_items,
            actor_id=args.actor_id, limitations=args.limitations,
        ))
        return 0

    if args.command == "collect-reviews-url":
        print_json(collect_and_ingest_public_reviews(
            db, tenant_id=args.tenant_id, project_id=args.project_id,
            url=args.url, catalog_source_id=args.source_id, limitations=args.limitations,
        ))
        return 0

    return None
