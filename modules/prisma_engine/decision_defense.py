"""
PRISMA Decision Defense Protocol & Painel Independente em 3 Papéis (`decision_defense.py`).

Executa revisão independente distinta da IA sintetizadora nos 3 papéis obrigatórios:
1. Revisor Metodológico (independência por entidade, generalizações, limites amostrais)
2. Revisor Estratégico (pontuação ponderada nas 10 dimensões da Rubrica Estratégica 0–100)
3. Revisor Adversarial / Premortem (objeções críticas classificadas em REFUTADA | MITIGADA | ACEITA | PENDENTE)
"""
from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Dict, List, Tuple

import httpx

RUBRIC_WEIGHTS: Tuple[Tuple[str, int], ...] = (
    ("Aderência à pergunta de pesquisa", 12),
    ("Disciplina de evidências e citações", 14),
    ("Profundidade de inteligência humana", 12),
    ("Mercado e concorrência", 10),
    ("Diagnóstico de marca", 8),
    ("Especificidade estratégica", 12),
    ("Oferta, mecanismo e economia", 8),
    ("Plano macro e micro", 10),
    ("Viabilidade de execução", 6),
    ("Mensuração e aprendizado", 8),
)


def _parse_json_safe(txt: str) -> Dict[str, Any]:
    clean = txt.strip()
    if clean.startswith("```"):
        clean = re.sub(r"^```(?:json)?\s*|\s*```$", "", clean, flags=re.IGNORECASE | re.DOTALL).strip()
    m = re.search(r"\{.*\}", clean, flags=re.DOTALL)
    if m:
        clean = m.group(0)
    clean = re.sub(r"\\u(?![0-9a-fA-F]{4})", r"\\\\u", clean)
    clean = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", clean)
    return json.loads(clean, strict=False)


def _compute_weighted_rubric(dims_raw: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], float, str]:
    by_name = {str(d.get("dimension") or "").strip().lower(): d for d in dims_raw if isinstance(d, dict)}
    rows: List[Dict[str, Any]] = []
    total = 0.0
    has_zero_critical = False
    critical_names = {"aderência à pergunta de pesquisa", "disciplina de evidências e citações", "especificidade estratégica"}

    for label, weight in RUBRIC_WEIGHTS:
        match = by_name.get(label.lower())
        if match is None:
            for k, v in by_name.items():
                if label.split()[0].lower() in k:
                    match = v
                    break
        raw_score = int(round(float((match or {}).get("score_0_4", 2))))
        score = max(0, min(4, raw_score))
        if score == 0 and label.lower() in critical_names:
            has_zero_critical = True
        contrib = round(weight * (score / 4.0), 2)
        total += contrib
        rows.append({
            "dimension": label,
            "weight": weight,
            "score_0_4": score,
            "weighted_points": contrib,
            "rationale": str((match or {}).get("rationale") or "Avaliação atribuída pelo painel independente."),
        })

    total = round(total, 2)
    if has_zero_critical or total < 60.0:
        band = "REPROVADO"
    elif total < 75.0:
        band = "REVISÃO ESTRUTURAL IMPORTANTE"
    elif total < 85.0:
        band = "APROVADO COM REVISÕES"
    else:
        band = "FORTE (SUJEITO A APROVAÇÃO HUMANA)"
    return rows, total, band


def run_three_role_audit_review(
    study_id: str,
    bundle: Dict[str, Any],
    output_json: Dict[str, Any],
    *,
    model: str = "gemini-3.5-flash-lite",
) -> Dict[str, Any]:
    """Executa auditoria independente em 3 papéis sobre o livro sintetizado antes da liberação."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY ausente para o painel independente em 3 papéis.")

    compact_sections = [
        {"section_id": s.get("section_id"), "title": s.get("title"), "content_markdown": str(s.get("content_markdown") or "")[:900]}
        for s in (output_json.get("sections") or [])
    ]
    payload = {
        "study_id": study_id,
        "quality_gate": output_json.get("quality_gate"),
        "findings": output_json.get("findings"),
        "decisions": output_json.get("decisions"),
        "unknowns_and_limitations": output_json.get("unknowns_and_limitations"),
        "competitor_dossiers": bundle.get("competitor_dossiers"),
        "sections_excerpt": compact_sections,
    }
    rubric_list = [{"dimension": d, "weight": w} for d, w in RUBRIC_WEIGHTS]
    prompt = (
        "Você é um painel independente com TRÊS revisores rigorosos auditando um Strategic Intelligence Book PRISMA antes da liberação comercial. "
        "NÃO seja indulgente: reconheça limites reais de estudo G1 exploratório sem entrevistas primárias Classe A ou dados internos Classe B.\n\n"
        f"RUBRICA OFICIAL (10 DIMENSÕES, NOTAS INTEIRAS 0..4):\n{json.dumps(rubric_list, ensure_ascii=False)}\n\n"
        f"ESTUDO PARA AUDITORIA:\n{json.dumps(payload, ensure_ascii=False)[:14000]}\n\n"
        "Retorne EXCLUSIVAMENTE JSON válido no formato:\n"
        "{\n"
        f'  "study_id": "{study_id}",\n'
        '  "methodological_review": {"verdict": "PASS_WITH_G1_LIMITS|REQUIRES_CORRECTION", "entity_independence_ok": true, "findings": ["..."], "remaining_gaps": ["..."]},\n'
        '  "strategic_review": {"dimensions": [{"dimension": "nome exato", "score_0_4": 0, "rationale": "..."}], "summary": "..."},\n'
        '  "adversarial_review_premortem": {\n'
        '    "premortem_verdict": "...",\n'
        '    "objections": [{"objection_id": "DEF-01", "role_origin": "Adversarial|Comercial|Operações|Financeiro|Cliente", "objection": "...", "status": "REFUTADA|MITIGADA|ACEITA|PENDENTE", "condition_or_treatment": "..."}]\n'
        "  }\n"
        "}"
    )
    synth_env = os.getenv("PRISMA_GEMINI_SYNTH_MODEL", "").strip()
    fallback_candidates = ("gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite-preview") if "3.1" in synth_env else ("gemini-3.1-flash-lite-preview", "gemini-3.1-flash-lite", "gemini-flash-lite-latest")
    models_pool = [model] + [m for m in fallback_candidates if m != model and m != synth_env]
    raw_txt = ""
    used_model = model
    for m_name in models_pool:
        ok = False
        for wait_s in (4, 8, 15, 20):
            resp = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent",
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.0, "maxOutputTokens": 8192},
                },
                timeout=120.0,
            )
            if resp.status_code in (429, 503):
                time.sleep(wait_s)
                continue
            if resp.status_code == 404:
                break
            resp.raise_for_status()
            parts = resp.json()["candidates"][0].get("content", {}).get("parts") or []
            raw_txt = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            used_model = m_name
            ok = True
            break
        if ok:
            break
    if not raw_txt:
        resp.raise_for_status()
    parsed = _parse_json_safe(raw_txt)

    sr = parsed.get("strategic_review") or {}
    rows, total, band = _compute_weighted_rubric(list(sr.get("dimensions") or []))
    valid_statuses = {"REFUTADA", "MITIGADA", "ACEITA", "PENDENTE"}
    adv = parsed.get("adversarial_review_premortem") or {}
    objs: List[Dict[str, Any]] = []
    for idx, obj in enumerate(adv.get("objections") or [], 1):
        if isinstance(obj, dict):
            st = str(obj.get("status") or "PENDENTE").strip().upper()
            objs.append({
                "objection_id": str(obj.get("objection_id") or f"DEF-{idx:02d}"),
                "role_origin": str(obj.get("role_origin") or "Adversarial"),
                "objection": str(obj.get("objection") or ""),
                "status": st if st in valid_statuses else "PENDENTE",
                "condition_or_treatment": str(obj.get("condition_or_treatment") or "Validar em campo Classe A."),
            })

    return {
        "study_id": study_id,
        "reviewer_model": used_model,
        "methodological_review": parsed.get("methodological_review") or {},
        "strategic_review": {
            "dimensions": rows,
            "weighted_score_0_100": total,
            "rubric_band": band,
            "summary": str(sr.get("summary") or ""),
        },
        "decision_defense_protocol": {
            "premortem_verdict": str(adv.get("premortem_verdict") or ""),
            "objections": objs,
            "counts_by_status": {s: sum(1 for o in objs if o["status"] == s) for s in ("REFUTADA", "MITIGADA", "ACEITA", "PENDENTE")},
        },
    }


def render_decision_defense_markdown(review: Dict[str, Any]) -> str:
    """Formata o parecer dos 3 revisores + Rubrica 10 Dimensões + Decision Defense Protocol em Markdown."""
    meth = review.get("methodological_review") or {}
    strat = review.get("strategic_review") or {}
    ddp = review.get("decision_defense_protocol") or {}
    lines = [
        "---",
        "## Anexo de Governança · Revisão Independente em 3 Papéis & PRISMA Decision Defense Protocol",
        f"**Modelo Auditor Independente:** `{review.get('reviewer_model')}` · **Veredito Metodológico:** `{meth.get('verdict', '-')}` · **Nota Ponderada (Rubrica 10 Dimensões):** `{strat.get('weighted_score_0_100', 0)}/100` (`{strat.get('rubric_band', '-')}`)",
        "",
        "### 1. Revisor Estratégico · Rubrica de 10 Dimensões (0–4)",
        "| Dimensão | Peso | Nota (0–4) | Pontos | Racional |",
        "| --- | --- | --- | --- | --- |",
    ]
    for d in strat.get("dimensions") or []:
        lines.append(f"| {d['dimension']} | {d['weight']} | {d['score_0_4']}/4 | {d['weighted_points']} | {str(d['rationale']).replace('|', '/')} |")
    lines.extend([
        "",
        f"**Síntese Estratégica:** {strat.get('summary') or '-'}",
        "",
        "### 2. Revisor Metodológico",
        *[f"- {x}" for x in (meth.get("findings") or [])],
        *[f"- **Lacuna aberta:** {x}" for x in (meth.get("remaining_gaps") or [])],
        "",
        "### 3. Revisor Adversarial (Premortem) & Decision Defense Protocol",
        f"**Premortem:** {ddp.get('premortem_verdict') or '-'}",
        "",
        "| ID | Papel | Objeção Crítica | Status Protocolo | Condição / Tratamento Exigido |",
        "| --- | --- | --- | --- | --- |",
    ])
    for o in ddp.get("objections") or []:
        lines.append(f"| {o['objection_id']} | {o['role_origin']} | {o['objection'].replace('|', '/')} | **{o['status']}** | {o['condition_or_treatment'].replace('|', '/')} |")
    return "\n".join(lines) + "\n"
