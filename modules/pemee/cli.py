"""PEMEE — CLI executavel para o vertical slice de Pesquisa & Espionagem Etica de Funis."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from sqlalchemy.orm import Session

from modules.pemee.research_service import (
    capture_public_funnel_url,
    evaluate_project_research_gate,
    ingest_manual_capture,
    init_research_project,
    render_research_audit_markdown,
)
from modules.pemee.schemas import ResearchCharter
from modules.pemee.study_cli import dispatch_study_command, register_study_subcommands


def _default_session_factory() -> Callable[[], Session]:
    from database.connection import SessionLocal

    return SessionLocal


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m modules.pemee.cli", description="PEMEE Research & Funnel CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-project", help="Inicializa projeto PEMEE e perguntas do Research Charter.")
    p_init.add_argument("--tenant-id", type=int, required=True)
    p_init.add_argument("--slug", required=True)
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--category", required=True)
    p_init.add_argument("--charter-json", required=True)
    p_init.add_argument("--project-id", default=None)
    p_init.add_argument("--pilot", action="store_true")

    p_cap = sub.add_parser("capture-url", help="Captura URL publica respeitando robots.txt e anti-bot.")
    p_cap.add_argument("--tenant-id", type=int, required=True)
    p_cap.add_argument("--project-id", required=True)
    p_cap.add_argument("--url", required=True)
    p_cap.add_argument("--surface", default="landing_pages")
    p_cap.add_argument("--competitor", default=None)
    p_cap.add_argument("--source-id", default="competitor_public_web")
    p_cap.add_argument("--limitations", default="")

    p_ing = sub.add_parser("ingest-manual", help="Ingere captura manual/exportada com validacao legal e SHA-256.")
    p_ing.add_argument("--tenant-id", type=int, required=True)
    p_ing.add_argument("--project-id", required=True)
    p_ing.add_argument("--source-id", required=True)
    p_ing.add_argument("--url-or-ref", required=True)
    p_ing.add_argument("--surface", required=True)
    p_ing.add_argument("--input-file", required=True)
    p_ing.add_argument("--permission-verified", action="store_true")
    p_ing.add_argument("--competitor", default=None)
    p_ing.add_argument("--limitations", default="")

    p_gate = sub.add_parser("evaluate-gate", help="Avalia automaticamente o Gate Pesquisa nao-compensatorio.")
    p_gate.add_argument("--tenant-id", type=int, required=True)
    p_gate.add_argument("--project-id", required=True)
    p_gate.add_argument("--essential-source", action="append", default=None)

    p_rep = sub.add_parser("report", help="Gera relatorio Markdown auditavel da Pesquisa.")
    p_rep.add_argument("--tenant-id", type=int, required=True)
    p_rep.add_argument("--project-id", required=True)
    p_rep.add_argument("--out", default=None)

    register_study_subcommands(sub)

    return parser


def _print_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))


def main(
    argv: Optional[Sequence[str]] = None,
    session_factory: Optional[Callable[[], Session]] = None,
) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    factory = session_factory or _default_session_factory()
    db = factory()
    try:
        if args.command == "init-project":
            raw_charter = json.loads(Path(args.charter_json).read_text(encoding="utf-8"))
            raw_charter.setdefault("tenant_id", args.tenant_id)
            raw_charter.setdefault("project_id", args.project_id or args.slug)
            charter = ResearchCharter.model_validate(raw_charter)
            row = init_research_project(
                db,
                tenant_id=args.tenant_id,
                slug=args.slug,
                name=args.name,
                category=args.category,
                charter=charter,
                is_pilot=args.pilot,
                project_id=args.project_id,
            )
            _print_json({"project_id": row.id, "tenant_id": row.tenant_id, "slug": row.slug})
            return 0

        if args.command == "capture-url":
            res = capture_public_funnel_url(
                db,
                tenant_id=args.tenant_id,
                project_id=args.project_id,
                url=args.url,
                surface=args.surface,
                competitor_name=args.competitor,
                catalog_source_id=args.source_id,
                limitations=args.limitations,
            )
            _print_json(res)
            return 0

        if args.command == "ingest-manual":
            text = Path(args.input_file).read_text(encoding="utf-8")
            res = ingest_manual_capture(
                db,
                tenant_id=args.tenant_id,
                project_id=args.project_id,
                catalog_source_id=args.source_id,
                url_or_ref=args.url_or_ref,
                surface=args.surface,
                raw_text=text,
                has_explicit_permission=args.permission_verified,
                limitations=args.limitations,
                competitor_name=args.competitor,
            )
            _print_json(res)
            return 0

        if args.command == "evaluate-gate":
            res = evaluate_project_research_gate(
                db,
                tenant_id=args.tenant_id,
                project_id=args.project_id,
                essential_source_ids=args.essential_source,
            )
            evaluation = res["evaluation"]
            _print_json({
                "evaluation": evaluation.model_dump(),
                "checklist": res["checklist"],
                "inventory": res["inventory"],
            })
            return 0 if evaluation.passed else 2

        if args.command == "report":
            md = render_research_audit_markdown(
                db, tenant_id=args.tenant_id, project_id=args.project_id
            )
            if args.out:
                out_path = Path(args.out)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(md, encoding="utf-8")
                _print_json({"report_path": str(out_path), "bytes": len(md.encode("utf-8"))})
            else:
                print(md)
            return 0

        study_rc = dispatch_study_command(args, db, _print_json)
        if study_rc is not None:
            return study_rc

        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
