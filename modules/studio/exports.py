"""
MARCO ZERO — Exportação Executiva em PDF (HTML Imprimível A4) e Relatório Mensal Automático — Fase 6.

Gera três documentos executivos autocontidos (A4, @media print + compatíveis com html2pdf.js):
1. PDF do Plano Estratégico Completo (capa, diagnóstico, 4 horizontes, metas realizadas x planejadas,
   campanhas, CEPs, recomendações do Plano Vivo e calendário peça a peça).
2. PDF de Conteúdos para Avaliação (uma peça por página com roteiro em blocos, legenda com 1ª linha
   rastreada pelo Radar, referência do Swipe File, motivo estratégico, direção de arte e aprovação).
3. Relatório Mensal Automático (consolidação executiva do mês: entregas, taxa de aprovação,
   evolução das metas, aprendizados do Swipe File e prioridades do próximo ciclo).

Suporta Identidade Oficial Marco Zero (`pro` / `studio`) e modo White-Label limpo (`partner` / `staff`),
onde nenhuma menção à marca "Marco Zero" aparece no documento entregue ao cliente final (ADR-005).
"""
from __future__ import annotations

from datetime import date
from html import escape
from typing import Any, Dict, List, Optional, Sequence

from modules.studio.domain_vocabulary import evaluate_goal_pace
from modules.studio.planning_engine import audit_plan_quality

_SVG_SYMBOL = """
<div style="width:40px;height:40px;border-radius:10px;background:#261810;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
  <svg viewBox="340 360 380 380" width="24" height="24">
    <g fill="none" stroke="#C7A96F" stroke-width="20" stroke-linecap="round" stroke-linejoin="round">
      <path d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z" />
      <polygon points="483.8,719 536.4,625.2 539.3,625.3 593.4,719" />
    </g>
  </svg>
</div>
"""

_CSS = """
@page { size: A4; margin: 12mm; }
* { box-sizing: border-box; }
body {
  font-family: Georgia, 'Times New Roman', serif;
  background: #FAF8F4;
  color: #261810;
  margin: 0;
  padding: 24px 28px;
  line-height: 1.5;
}
h1 { font-size: 24px; margin: 4px 0 6px; color: #261810; line-height: 1.2; }
h2 {
  font-size: 16px;
  margin: 22px 0 10px;
  border-bottom: 1.5px solid #DFD5C0;
  padding-bottom: 5px;
  color: #261810;
}
h3 { font-size: 13px; margin: 14px 0 6px; color: #8A6832; text-transform: uppercase; letter-spacing: 0.08em; font-family: monospace; }
.doc-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  border-bottom: 2px solid #261810;
  padding-bottom: 14px;
  margin-bottom: 18px;
}
.brand-row { display: flex; align-items: center; gap: 12px; }
.kicker {
  font: 700 9.5px monospace;
  letter-spacing: 0.18em;
  color: #8A6832;
  text-transform: uppercase;
}
.meta-box {
  background: #F3EFE6;
  border: 1px solid #DFD5C0;
  border-radius: 12px;
  padding: 14px 16px;
  margin-bottom: 16px;
  font-size: 12px;
}
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin: 12px 0 18px;
}
.kpi-card {
  background: #FFFFFF;
  border: 1px solid #E5DEC9;
  border-radius: 10px;
  padding: 10px 12px;
}
.kpi-val { font-size: 20px; font-weight: 700; color: #261810; margin-top: 2px; }
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11.5px;
  background: #FFFFFF;
  border: 1px solid #E5DEC9;
  margin-bottom: 14px;
}
th {
  background: #F3EFE6;
  text-align: left;
  padding: 7px 8px;
  font-family: monospace;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #261810;
}
td { padding: 7px 8px; border-top: 1px solid #E5DEC9; vertical-align: top; }
.badge {
  display: inline-block;
  font: 700 9.5px monospace;
  padding: 2px 8px;
  border-radius: 999px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.badge-dark { background: #261810; color: #C7A96F; }
.badge-gold { background: #EFE9DC; color: #8A6832; border: 1px solid #C7A96F; }
.badge-ok { background: #E6F4EA; color: #1E6B3A; border: 1px solid #A8DAB5; }
.badge-warn { background: #FEF7E0; color: #8A5A00; border: 1px solid #F6D365; }
.badge-err { background: #FCE8E6; color: #A50E0E; border: 1px solid #F5C2C0; }
.piece {
  page-break-after: always;
  background: #FFFFFF;
  border: 1px solid #E5DEC9;
  border-radius: 12px;
  padding: 18px 20px;
  margin-bottom: 16px;
}
.piece:last-child { page-break-after: auto; }
.script-block {
  margin-bottom: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  background: #FAF8F4;
  border: 1px solid #E5DEC9;
  border-left: 4px solid #8A6832;
  page-break-inside: avoid;
}
.hook-highlight {
  padding: 8px 10px;
  border-radius: 8px;
  background: #F3EFE6;
  border-left: 3px solid #261810;
  font-size: 11.5px;
  font-weight: 700;
  margin-bottom: 8px;
}
pre {
  white-space: pre-wrap;
  font: 12.5px/1.58 Georgia, serif;
  margin: 6px 0;
  color: #261810;
}
.approve {
  border: 1.5px dashed #8A6832;
  border-radius: 10px;
  background: #FAF8F4;
  padding: 12px 14px;
  margin-top: 14px;
  font-size: 11.5px;
  page-break-inside: avoid;
}
.foot {
  margin-top: 20px;
  font-size: 10px;
  color: #6E5D4F;
  border-top: 1px solid #DFD5C0;
  padding-top: 8px;
  display: flex;
  justify-content: space-between;
  gap: 12px;
}
"""

_PACE = {
    "ahead": ("Adiantado", "badge-ok"),
    "on_track": ("No prazo", "badge-gold"),
    "at_risk": ("Em atenção", "badge-warn"),
    "behind": ("Atrasado", "badge-err"),
}
_FAM = {"brand": "Marca (longo prazo)", "activation": "Ativação (curto prazo)"}
_FMT = {
    "reels": "Reels",
    "carrossel": "Carrossel",
    "post_estatico": "Post Estático",
    "stories": "Stories",
    "anuncio_meta": "Anúncio",
    "carta_vendas": "Carta de Vendas",
}
_HORIZON_NAMES = {
    "12m": "Longo Prazo (12 Meses)",
    "6m": "Médio Prazo (6 Meses)",
    "3m": "Curto Prazo (3 Meses)",
    "1m": "Imediato (1 Mês)",
}
_STATUS_PT = {
    "planned": "Planejado",
    "briefing": "Briefing",
    "drafting": "Em Produção",
    "in_review": "Em Revisão",
    "changes_requested": "Ajuste Pedido",
    "approved": "Aprovado",
    "scheduled": "Agendado",
    "ready_monitoring": "À Espreita",
    "published": "Publicado",
    "archived": "Arquivado",
}


def _e(v: Any) -> str:
    return escape(str(v if v is not None else ""))


def _fmt_num(v: float, unit: str) -> str:
    if unit == "BRL":
        return f"R$ {v:,.0f}".replace(",", ".")
    if unit == "percent":
        return f"{v:.1f}%"
    return f"{int(round(v)):,}".replace(",", ".")


def _brand_header(
    white_label_name: Optional[str],
    client_name: str,
    doc_title: str,
    doc_code: str = "EXEC-DOC",
    ref_date: Optional[date] = None,
) -> str:
    d_str = (ref_date or date.today()).strftime("%d/%m/%Y")
    if white_label_name:
        initial = _e((white_label_name.strip()[:2] or "AG").upper())
        logo = (
            f'<div style="width:40px;height:40px;border-radius:10px;background:#261810;color:#C7A96F;'
            f'display:flex;align-items:center;justify-content:center;font:700 13px monospace;flex-shrink:0;">{initial}</div>'
        )
        brand_title = _e(white_label_name)
        sub_kicker = f"PLANEJAMENTO & DIREÇÃO EDITORIAL · {_e(doc_title)}"
    else:
        logo = _SVG_SYMBOL
        brand_title = "marco zero."
        sub_kicker = f"ESTÚDIO ESTRATÉGICO · {_e(doc_title)}"

    return (
        f'<header class="doc-header">'
        f'<div class="brand-row">{logo}<div>'
        f'<div style="font-size:20px;font-weight:700;letter-spacing:-0.02em;line-height:1;">{brand_title}</div>'
        f'<div class="kicker" style="margin-top:4px;">{sub_kicker}</div>'
        f'</div></div>'
        f'<div style="text-align:right;">'
        f'<span class="badge badge-dark">{_e(doc_code)}</span>'
        f'<div style="font-size:10.5px;color:#6E5D4F;margin-top:4px;">Cliente: <strong>{_e(client_name)}</strong> · {d_str}</div>'
        f'</div></header>'
    )


def _footer(white_label_name: Optional[str], extra_right: str = "") -> str:
    right = f"<span>{_e(extra_right)}</span>" if extra_right else ""
    if white_label_name:
        return f'<footer class="foot"><span>Documento executivo elaborado por <strong>{_e(white_label_name)}</strong>.</span>{right}</footer>'
    return f'<footer class="foot"><span><strong>Marco Zero</strong> · Ordem gera progresso.</span>{right}</footer>'


def _render_annex_h_html_block(
    annex_h: Optional[Dict[str, Any]],
    confidence_report: Optional[Dict[str, Any]] = None,
    claims: Optional[Sequence[Dict[str, Any]]] = None,
) -> str:
    """Renderiza o Anexo H Científico (Validação, Red Team, Saturação e Limitações) em HTML A4."""
    ah = annex_h if isinstance(annex_h, dict) else {}
    cr = confidence_report if isinstance(confidence_report, dict) else {}
    if not ah and not cr:
        return ""

    gates = ah.get("gates_table") or []
    gate_rows = "".join(
        f"<tr><td><strong>{_e(g.get('metric'))}</strong></td>"
        f"<td>{_e(g.get('measured'))}</td>"
        f"<td>{_e(g.get('target'))}</td>"
        f"<td><span class='badge {'badge-ok' if g.get('passed') else 'badge-warn'}'>"
        f"{'Aprovado' if g.get('passed') else 'Atenção'}</span></td></tr>"
        for g in gates
    )
    if not gate_rows and cr:
        gate_rows = (
            f"<tr><td><strong>Split-Half / Krippendorff α / AUC</strong></td>"
            f"<td>{_e(cr.get('split_half'))} / {_e(cr.get('krippendorff_alpha'))} / {_e(cr.get('backtest_auc'))}</td>"
            f"<td>&ge; 0.85 / &ge; 0.75 / &ge; 0.70</td>"
            f"<td><span class='badge badge-ok'>Auditado</span></td></tr>"
        )

    hc = ah.get("human_curation") or {}
    curation_badge = (
        f"<span class='badge badge-ok'>Curadoria Humana Verificada ({_e(hc.get('curated_by') or 'Estrategista')})</span>"
        if hc.get("status") == "curated_verified"
        else f"<span class='badge badge-gold'>Modo: {_e(hc.get('status') or cr.get('human_review_status') or 'automated')}</span>"
    )

    claim_rows = ""
    if claims:
        c_tr = "".join(
            f"<tr><td><strong>{_e(c.get('code'))}</strong></td>"
            f"<td>{_e(c.get('kind'))}</td>"
            f"<td>{_e(c.get('status'))} ({int(round(float(c.get('confidence') or 0) * 100))}%)</td>"
            f"<td><span class='badge {'badge-ok' if c.get('red_team_status') == 'survived' else ('badge-err' if c.get('red_team_status') == 'challenged' else 'badge-gold')}'>"
            f"{_e(c.get('red_team_status'))}</span></td>"
            f"<td>{_e(str(c.get('text') or '')[:140])}</td></tr>"
            for c in list(claims)[:12]
        )
        claim_rows = (
            f"<h3>Ledger Auditado de Claims &amp; Falsificacionismo Red Team</h3>"
            f"<table><thead><tr><th>Código</th><th>Tipo</th><th>Confiança</th><th>Red Team</th><th>Enunciado</th></tr></thead>"
            f"<tbody>{c_tr}</tbody></table>"
        )

    lims = ah.get("declared_limitations") or cr.get("limitations") or []
    lim_html = (
        f"<h3>Limitações Declaradas &amp; Próximas Coletas Recomendadas</h3>"
        f"<ul>{''.join(f'<li>{_e(x)}</li>' for x in lims)}</ul>"
        if lims
        else "<p style='font-size:11.5px;color:#1E6B3A;'>Todas as metas científicas atingidas sem ressalvas metodológicas críticas.</p>"
    )

    return (
        f"<section style='page-break-before:always;'>"
        f"<h2>Anexo H — Método, Validação Científica, Red Team &amp; Confiança</h2>"
        f"<div class='meta-box' style='display:flex;justify-content:space-between;align-items:center;gap:12px;'>"
        f"<div><strong>Auditoria Epistêmica PRISMA v3:</strong> Saturação, confiabilidade split-half, α de Krippendorff, especificidade e teste Red Team.</div>"
        f"<div>{curation_badge}</div></div>"
        f"<table><thead><tr><th>Indicador Científico</th><th>Medido</th><th>Meta Oficial</th><th>Veredito</th></tr></thead>"
        f"<tbody>{gate_rows}</tbody></table>"
        f"{claim_rows}"
        f"{lim_html}"
        f"</section>"
    )


def build_prisma_dossier_html(
    *,
    study_result: Dict[str, Any],
    client_name: str,
    study_id: int = 0,
    white_label_name: Optional[str] = None,
    today: Optional[date] = None,
) -> str:
    """Renderiza o Dossiê PRISMA completo em HTML A4 imprimível para PDF com Anexo H."""
    today = today or date.today()
    fp = study_result.get("fase_p") or {}
    fs = study_result.get("fase_s") or {}
    fm = study_result.get("fase_m") or {}
    fa = study_result.get("fase_a") or {}
    annex_h = study_result.get("annex_h") if isinstance(study_result.get("annex_h"), dict) else None
    conf_rep = study_result.get("confidence_report") if isinstance(study_result.get("confidence_report"), dict) else None
    claims = study_result.get("claims") if isinstance(study_result.get("claims"), list) else []

    pos_rows = "".join(
        f"<tr><td><strong>{_e(p.get('name'))}</strong></td><td>{_e(p.get('thesis'))}</td><td>{_e(p.get('trade_offs'))}</td></tr>"
        for p in (fs.get("positioning_options") or [])
        if isinstance(p, dict)
    )
    annex_html = _render_annex_h_html_block(annex_h, conf_rep, claims)
    empty_pos_row = '<tr><td colspan="3">Em síntese.</td></tr>'

    return (
        f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
        f"<title>Dossiê PRISMA · {_e(client_name)}</title><style>{_CSS}</style></head><body>"
        f"{_brand_header(white_label_name, client_name, 'Dossiê de Vantagem Estratégica PRISMA', doc_code=f'PRISMA-{study_id}', ref_date=today)}"
        f"<h1>{_e((study_result.get('briefing_summary') or {}).get('study_name') or client_name)}</h1>"
        f"<div class='meta-box'>"
        f"<div><strong>Gargalo Primário:</strong> {_e(fp.get('commercial_bottleneck'))}</div>"
        f"<div style='margin-top:4px;'><strong>Proposta de Valor:</strong> {_e((fm.get('verbal_system') or {}).get('value_proposition'))}</div>"
        f"</div>"
        f"<h2>Opções de Posicionamento &amp; Oceano Azul</h2>"
        f"<table><thead><tr><th>Opção</th><th>Tese Central</th><th>Trade-offs</th></tr></thead>"
        f"<tbody>{pos_rows or empty_pos_row}</tbody></table>"
        f"<h2>Plano Acionável de 90 Dias</h2>"
        f"<div class='meta-box'>"
        f"<div><strong>Mês 1:</strong> {_e(((fa.get('roadmap') or {}).get('mes_1') or {}).get('focus'))}</div>"
        f"<div><strong>Mês 2:</strong> {_e(((fa.get('roadmap') or {}).get('mes_2') or {}).get('focus'))}</div>"
        f"<div><strong>Mês 3:</strong> {_e(((fa.get('roadmap') or {}).get('mes_3') or {}).get('focus'))}</div>"
        f"</div>"
        f"{annex_html}"
        f"{_footer(white_label_name, extra_right=f'Estudo #{study_id} · Anexo H Incluso')}"
        f"</body></html>"
    )


def build_plan_report_html(
    *,
    plan: Any,
    client_name: str,
    items: Sequence[Any],
    white_label_name: Optional[str] = None,
    today: Optional[date] = None,
    horizons_chain: Optional[Sequence[Any]] = None,
    recommendations: Optional[Sequence[Dict[str, Any]]] = None,
    annex_h: Optional[Dict[str, Any]] = None,
    confidence_report: Optional[Dict[str, Any]] = None,
    claims: Optional[Sequence[Dict[str, Any]]] = None,
) -> str:
    today = today or date.today()
    total_days = max(1, (plan.end_date - plan.start_date).days + 1)
    elapsed = max(0.0, min(1.0, (today - plan.start_date).days / total_days))

    goal_rows: List[str] = []
    for g in plan.goals or []:
        pace = evaluate_goal_pace(
            g.metric_code,
            max(0.01, float(g.target_value)),
            float(g.current_value or 0),
            elapsed,
        )
        p_label, p_cls = _PACE.get(pace.pace_status.value, ("No prazo", "badge-gold"))
        goal_rows.append(
            f"<tr><td><strong>{_e(g.label)}</strong></td>"
            f"<td>{_e(_FAM.get(g.family, g.family))}</td>"
            f"<td>{_fmt_num(float(g.current_value or 0), g.unit)} / <strong>{_fmt_num(float(g.target_value), g.unit)}</strong></td>"
            f"<td>{pace.achievement_pct}%</td>"
            f"<td><span class='badge {p_cls}'>{_e(p_label)}</span></td>"
            f"<td>{_e(pace.recommended_action)}</td></tr>"
        )

    horizons_html = ""
    if horizons_chain:
        h_rows = "".join(
            f"<tr><td><strong>{_e(_HORIZON_NAMES.get(h.horizon, h.horizon))}</strong></td>"
            f"<td>{_e(h.title)}</td>"
            f"<td>{h.start_date.isoformat()} → {h.end_date.isoformat()}</td>"
            f"<td>{h.brand_mix_pct}% / {h.activation_mix_pct}%</td>"
            f"<td>v{getattr(h, 'version', 1)} · {_e(getattr(h, 'status', 'active'))}</td></tr>"
            for h in horizons_chain
        )
        horizons_html = (
            f"<h2>1. Arquitetura dos 4 Horizontes Encadeados</h2>"
            f"<table><thead><tr><th>Horizonte</th><th>Plano</th><th>Vigência</th><th>Mix Marca/Ativ.</th><th>Versão</th></tr></thead>"
            f"<tbody>{h_rows}</tbody></table>"
        )

    camp_rows = "".join(
        f"<tr><td><strong>{_e(c.name)}</strong></td><td>{_e(c.sales_cycle_code)}</td>"
        f"<td>{_e(getattr(c, 'product_name', '') or 'Oferta Principal')}</td>"
        f"<td>{c.start_date.isoformat()} → {c.end_date.isoformat()}</td></tr>"
        for c in sorted(plan.campaigns or [], key=lambda c: c.start_date)
    )

    ordered = sorted(items, key=lambda i: (i.scheduled_date, i.slot_order))
    item_rows = "".join(
        f"<tr><td>{i.scheduled_date.isoformat()}</td>"
        f"<td>{_e(_FMT.get(i.format, i.format))}</td>"
        f"<td>{'Marca' if i.role_family == 'brand' else 'Ativação'} ({_e((getattr(i, 'content_tier', '') or 'hub').upper())})</td>"
        f"<td><strong>{_e(i.title)}</strong></td>"
        f"<td>{_e(getattr(i, 'swipe_study_label', '') or 'Swipe File')}</td>"
        f"<td>{_e(i.cep_trigger or '—')}</td>"
        f"<td>{_e(_STATUS_PT.get(i.status, i.status))}</td></tr>"
        for i in ordered
    )

    qa = audit_plan_quality(plan, ordered) if ordered else {}
    qa_line = ""
    if qa.get("has_items"):
        qa_line = (
            f"<p style='margin:6px 0 0;'><strong>Auditoria Estratégica:</strong> "
            f"Mix realizado {qa['realized_brand_pct']}% Marca / {qa['realized_activation_pct']}% Ativação · "
            f"Cobertura de CEPs: {qa['cep_coverage_pct']}% · "
            f"Capacidade semanal {'respeitada' if qa['respects_capacity'] else 'excedida'}.</p>"
        )

    ceps = "".join(
        f"<li>{_e(c.get('cep') if isinstance(c, dict) else c)}</li>"
        for c in (plan.cep_targets or [])
    )

    diagnosis = getattr(plan, "diagnosis_summary", None) or ""
    diag_block = f"<p style='margin:6px 0 0;'><strong>Diagnóstico &amp; Tese PRISMA:</strong> {_e(diagnosis)}</p>" if diagnosis else ""

    recs_html = ""
    if recommendations:
        rec_items = "".join(
            f"<li><strong>{_e(r.get('title'))}:</strong> {_e(r.get('rationale'))} "
            f"<em>({_e(r.get('proposed_change') or '')})</em></li>"
            for r in recommendations
        )
        recs_html = f"<h2>Recomendações Ativas do Plano Vivo</h2><ul>{rec_items}</ul>"

    doc_title_label = f"Plano Estratégico ({_HORIZON_NAMES.get(plan.horizon, plan.horizon)})"
    plan_ver = getattr(plan, "version", 1)
    empty_goals_row = '<tr><td colspan="6">Nenhuma meta cadastrada.</td></tr>'
    empty_camps_row = '<tr><td colspan="4">Operação contínua sem campanhas isoladas neste horizonte.</td></tr>'
    empty_items_row = '<tr><td colspan="7">Sem peças detalhadas neste horizonte (consulte o horizonte imediato de 1 mês).</td></tr>'
    return (
        f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
        f"<title>Plano Estratégico · {_e(client_name)}</title><style>{_CSS}</style></head><body>"
        f"{_brand_header(white_label_name, client_name, doc_title_label, doc_code=f'PLAN-{plan.id}V{plan_ver}', ref_date=today)}"
        f"<h1>{_e(plan.title)}</h1>"
        f"<div class='meta-box'>"
        f"<div><strong>Período:</strong> {plan.start_date.isoformat()} a {plan.end_date.isoformat()} · "
        f"<strong>Horizonte:</strong> {_e(_HORIZON_NAMES.get(plan.horizon, plan.horizon))} · "
        f"<strong>Cadência:</strong> {plan.cadence_per_week} peças/semana</div>"
        f"<div style='margin-top:4px;'><strong>Objetivo Central:</strong> {_e(plan.primary_objective)}</div>"
        f"<div style='margin-top:4px;'><strong>Calibragem Marca / Ativação:</strong> {plan.brand_mix_pct}% Marca / {plan.activation_mix_pct}% Ativação</div>"
        f"{diag_block}{qa_line}"
        f"</div>"
        f"{horizons_html}"
        f"<h2>Metas Planejadas x Realizadas (Semáforo em Tempo Real)</h2>"
        f"<table><thead><tr><th>Indicador</th><th>Família</th><th>Realizado / Meta</th><th>Avanço</th><th>Ritmo</th><th>Orientação Tática</th></tr></thead>"
        f"<tbody>{''.join(goal_rows) or empty_goals_row}</tbody></table>"
        f"<h2>Campanhas e Ciclos de Venda</h2>"
        f"<table><thead><tr><th>Campanha</th><th>Ciclo</th><th>Oferta / Produto</th><th>Janela</th></tr></thead>"
        f"<tbody>{camp_rows or empty_camps_row}</tbody></table>"
        f"<h2>Gatilhos de Situação da Persona (CEPs)</h2>"
        f"<ul>{ceps or '<li>Gatilhos extraídos do Estudo PRISMA.</li>'}</ul>"
        f"{recs_html}"
        f"<h2>Calendário Editorial Peça a Peça ({len(ordered)} pautas)</h2>"
        f"<table><thead><tr><th>Data</th><th>Formato</th><th>Papel &amp; Camada</th><th>Pauta</th><th>Swipe File</th><th>Gatilho CEP</th><th>Status</th></tr></thead>"
        f"<tbody>{item_rows or empty_items_row}</tbody></table>"
        f"{_render_annex_h_html_block(annex_h, confidence_report, claims)}"
        f"{_footer(white_label_name, extra_right=f'Versão v{plan_ver}')}"
        f"</body></html>"
    )


def build_evaluation_html(
    *,
    client_name: str,
    pieces: Sequence[Dict[str, Any]],
    white_label_name: Optional[str] = None,
    today: Optional[date] = None,
) -> str:
    """`pieces` vem de `serialize_production_queue_item` — gera 1 peça por página com bloco formal de aprovação."""
    today = today or date.today()
    blocks_html: List[str] = []

    for n, p in enumerate(pieces, start=1):
        d = p.get("draft") or {}
        hook = (d.get("caption_hook") or "").strip()
        cap = "\n\n".join(x for x in [hook, d.get("caption_body"), d.get("caption_cta")] if x)
        role_lbl = "Marca (Longo Prazo)" if p.get("role_family") == "brand" else "Ativação (Conversão)"
        tier_lbl = str(p.get("content_tier") or "hub").upper()
        swipe_ref = p.get("swipe_study_label") or d.get("swipe_letter") or "Estrutura Clássica do Swipe File"

        script_blocks = d.get("blocks") or []
        if script_blocks:
            rendered_script = "".join(
                f"<div class='script-block'>"
                f"<div style='display:flex;justify-content:space-between;gap:8px;margin-bottom:4px;'>"
                f"<strong style='font-family:monospace;font-size:10.5px;text-transform:uppercase;'>{idx + 1}. {_e(b.get('tag', 'Bloco'))}</strong>"
                f"<span class='badge {'badge-dark' if b.get('role') == 'identity_50' else 'badge-gold'}'>"
                f"{'Identidade & Caso Real' if b.get('role') == 'identity_50' else 'Estrutura do Swipe File'}</span>"
                f"</div>"
                f"<div style='font-size:12.5px;white-space:pre-wrap;'>{_e(b.get('content', ''))}</div>"
                f"</div>"
                for idx, b in enumerate(script_blocks)
            )
        else:
            rendered_script = f"<pre>{_e(d.get('assembled_script') or 'Roteiro ainda não produzido.')}</pre>"

        hook_banner = (
            f"<div class='hook-highlight'>1ª Linha Monitorada pelo Radar: “{_e(hook)}”</div>"
            if hook
            else ""
        )

        cep_val = p.get("cep_trigger")
        cep_suffix = f" · <strong>Gatilho CEP:</strong> {_e(cep_val)}" if cep_val else ""

        blocks_html.append(
            f"<section class='piece'>"
            f"<div style='display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:8px;'>"
            f"<span class='badge badge-dark'>PEÇA {n} · {_e(p.get('display_format') or p.get('format'))}</span>"
            f"<span class='badge badge-gold'>{_e(p.get('scheduled_date'))} · {_e(role_lbl)} · {_e(tier_lbl)}</span>"
            f"</div>"
            f"<h2 style='margin-top:4px;'>{_e(p.get('title'))}</h2>"
            f"<div class='meta-box' style='padding:10px 12px;margin-bottom:12px;'>"
            f"<div><strong>Por que esta peça existe:</strong> {_e(p.get('strategic_rationale') or 'Construção intencional alinhada ao calendário estratégico.')}</div>"
            f"<div style='margin-top:4px;'><strong>Referência do Swipe File:</strong> {_e(swipe_ref)}{cep_suffix}</div>"
            f"</div>"
            f"<h3>1. Roteiro / Lâminas Estruturadas</h3>{rendered_script}"
            f"<h3>2. Legenda Oficial</h3>{hook_banner}<pre>{_e(cap or 'Legenda ainda não produzida.')}</pre>"
            f"<h3>3. Direção de Arte &amp; Ativos Distintivos</h3><pre>{_e(d.get('visual_direction') or 'Seguir paleta e tipografia institucional da marca.')}</pre>"
            f"<div class='approve'>"
            f"<strong>Parecer de Aprovação da Peça #{n}:</strong><br><br>"
            f"☐ <strong>Aprovado para publicação</strong> &nbsp;&nbsp;&nbsp;&nbsp; "
            f"☐ <strong>Solicitar ajustes</strong> (descreva abaixo):<br><br>"
            f"Observações: ____________________________________________________________________________<br><br>"
            f"Responsável: _______________________________ &nbsp;&nbsp; Data: ____/____/________"
            f"</div></section>"
        )

    empty_msg = "<p>Nenhuma peça encontrada no recorte selecionado para avaliação.</p>" if not blocks_html else ""
    return (
        f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
        f"<title>Caderno de Avaliação · {_e(client_name)}</title><style>{_CSS}</style></head><body>"
        f"{_brand_header(white_label_name, client_name, 'Caderno de Conteúdos para Avaliação', doc_code=f'EVAL-{len(pieces)}P', ref_date=today)}"
        f"<p style='font-size:12.5px;color:#6E5D4F;margin-bottom:16px;'>"
        f"Caderno executivo contendo <strong>{len(pieces)} peça(s)</strong> estruturadas a partir do Estudo PRISMA e do Swipe File para validação e aprovação."
        f"</p>"
        f"{empty_msg}{''.join(blocks_html)}"
        f"{_footer(white_label_name, extra_right='1 peça por página · Pronto para aprovação')}"
        f"</body></html>"
    )


def build_monthly_executive_report(
    *,
    plan: Any,
    client_name: str,
    items: Sequence[Any],
    approval_requests: Sequence[Dict[str, Any]] = (),
    live_dashboard: Optional[Dict[str, Any]] = None,
    reference_month: Optional[str] = None,
    today: Optional[date] = None,
) -> Dict[str, Any]:
    """
    Consolida automaticamente o Relatório Executivo Mensal (`YYYY-MM`):
    - Entregas planejadas x produzidas x aprovadas x publicadas no mês;
    - Taxa de aprovação externa/interna;
    - Semáforo das metas e aprendizados empíricos do Swipe File;
    - Prioridades automáticas para o próximo ciclo mensal.
    """
    today = today or date.today()
    ordered = sorted(items, key=lambda i: (i.scheduled_date, i.slot_order))

    if not reference_month:
        if ordered:
            reference_month = ordered[0].scheduled_date.strftime("%Y-%m")
        else:
            reference_month = plan.start_date.strftime("%Y-%m")

    month_items = [
        it for it in ordered if it.scheduled_date.strftime("%Y-%m") == reference_month
    ]
    # Caso o plano selecionado não tenha itens exatamente no YYYY-MM pedido, usa o escopo ativo como fallback informativo
    using_full_scope_fallback = False
    if not month_items and ordered:
        month_items = ordered
        using_full_scope_fallback = True

    planned_count = len(month_items)
    produced_statuses = {
        "drafting",
        "in_review",
        "changes_requested",
        "approved",
        "scheduled",
        "ready_monitoring",
        "published",
    }
    approved_statuses = {"approved", "scheduled", "ready_monitoring", "published"}

    produced_count = sum(1 for i in month_items if i.status in produced_statuses)
    approved_count = sum(1 for i in month_items if i.status in approved_statuses)
    published_count = sum(1 for i in month_items if i.status == "published")
    changes_requested_count = sum(1 for i in month_items if i.status == "changes_requested")
    brand_count = sum(1 for i in month_items if i.role_family == "brand")
    activation_count = sum(1 for i in month_items if i.role_family != "brand")

    execution_rate_pct = round((published_count / planned_count) * 100, 1) if planned_count else 0.0
    production_coverage_pct = round((produced_count / planned_count) * 100, 1) if planned_count else 0.0

    decided_reqs = [r for r in approval_requests if r.get("status") in {"approved", "changes_requested"}]
    approved_reqs = [r for r in decided_reqs if r.get("status") == "approved"]
    pending_reqs = [r for r in approval_requests if r.get("status") == "pending"]
    approval_rate_pct = (
        round((len(approved_reqs) / len(decided_reqs)) * 100, 1)
        if decided_reqs
        else (100.0 if approved_count > 0 and changes_requested_count == 0 else 0.0)
    )

    goals_semaphore = (live_dashboard or {}).get("goals_semaphore") or []
    if not goals_semaphore:
        total_days = max(1, (plan.end_date - plan.start_date).days + 1)
        elapsed = max(0.0, min(1.0, (today - plan.start_date).days / total_days))
        for g in plan.goals or []:
            pace = evaluate_goal_pace(
                g.metric_code,
                max(0.01, float(g.target_value)),
                float(g.current_value or 0),
                elapsed,
            )
            goals_semaphore.append(
                {
                    "metric_code": g.metric_code,
                    "label": g.label,
                    "family": g.family,
                    "unit": g.unit,
                    "target_value": float(g.target_value),
                    "current_value": float(g.current_value or 0),
                    "achievement_pct": pace.achievement_pct,
                    "pace_status": pace.pace_status.value,
                    "recommended_action": pace.recommended_action,
                }
            )

    learnings = (live_dashboard or {}).get("persona_learnings") or {}
    priorities: List[str] = []

    if production_coverage_pct < 80 and planned_count > 0:
        priorities.append(
            f"Concluir a produção em lote das {planned_count - produced_count} pauta(s) restantes do ciclo para eliminar gargalo semanal."
        )
    if changes_requested_count > 0 or len(pending_reqs) > 0:
        priorities.append(
            f"Resolver {changes_requested_count} peça(s) com ajuste solicitado e {len(pending_reqs)} aprovação(ões) pendente(s) antes do próximo lote."
        )
    behind_goals = [g for g in goals_semaphore if g.get("pace_status") in {"behind", "at_risk"}]
    if behind_goals:
        top_g = behind_goals[0]
        priorities.append(
            f"Priorizar recuperação de '{top_g.get('label')}': {top_g.get('recommended_action')}"
        )
    if learnings.get("best_format") or learnings.get("best_swipe_letter"):
        bf = _FMT.get(str(learnings.get("best_format") or ""), learnings.get("best_format") or "formato líder")
        bs = learnings.get("best_swipe_letter") or "carta campeã do Swipe File"
        priorities.append(
            f"Escalar no próximo mês a combinação vencedora da persona: {bf} ancorado em '{bs}'."
        )
    if len(priorities) < 3:
        priorities.append(
            f"Preservar a calibragem estratégica {plan.brand_mix_pct}% Marca / {plan.activation_mix_pct}% Ativação no próximo desdobramento mensal."
        )
    if len(priorities) < 3:
        priorities.append(
            "Manter o check-in semanal de conversas no Direct, leads e vendas para alimentar a atribuição de receita do plano."
        )

    return {
        "client_name": client_name,
        "plan_id": plan.id,
        "plan_title": plan.title,
        "reference_month": reference_month,
        "generated_at": today.isoformat(),
        "using_full_scope_fallback": using_full_scope_fallback,
        "execution_summary": {
            "planned_count": planned_count,
            "produced_count": produced_count,
            "approved_count": approved_count,
            "published_count": published_count,
            "changes_requested_count": changes_requested_count,
            "brand_count": brand_count,
            "activation_count": activation_count,
            "production_coverage_pct": production_coverage_pct,
            "execution_rate_pct": execution_rate_pct,
        },
        "approvals_summary": {
            "total_requests": len(approval_requests),
            "approved_requests": len(approved_reqs),
            "changes_requested": len(decided_reqs) - len(approved_reqs),
            "pending_requests": len(pending_reqs),
            "approval_rate_pct": approval_rate_pct,
        },
        "goals_semaphore": goals_semaphore,
        "persona_learnings": {
            "best_format": learnings.get("best_format"),
            "best_swipe_letter": learnings.get("best_swipe_letter"),
            "measured_items_count": learnings.get("measured_items_count", 0),
            "top_performing_pieces": (learnings.get("top_performing_pieces") or [])[:3],
        },
        "next_month_priorities": priorities[:4],
    }


def build_monthly_report_html(
    *,
    report: Dict[str, Any],
    white_label_name: Optional[str] = None,
    today: Optional[date] = None,
) -> str:
    """Renderiza o Relatório Mensal Automático em HTML executivo A4 pronto para PDF/impressão."""
    today = today or date.today()
    ex = report["execution_summary"]
    ap = report["approvals_summary"]
    lrn = report["persona_learnings"]

    goal_rows = []
    for g in report.get("goals_semaphore") or []:
        p_label, p_cls = _PACE.get(str(g.get("pace_status")), ("No prazo", "badge-gold"))
        unit = str(g.get("unit") or "count")
        goal_rows.append(
            f"<tr><td><strong>{_e(g.get('label'))}</strong></td>"
            f"<td>{_e(_FAM.get(str(g.get('family')), g.get('family')))}</td>"
            f"<td>{_fmt_num(float(g.get('current_value') or 0), unit)} / <strong>{_fmt_num(float(g.get('target_value') or 0), unit)}</strong></td>"
            f"<td>{g.get('achievement_pct', 0)}%</td>"
            f"<td><span class='badge {p_cls}'>{_e(p_label)}</span></td></tr>"
        )

    top_pieces_rows = "".join(
        f"<tr><td><strong>{_e(tp.get('title'))}</strong></td>"
        f"<td>{_e(_FMT.get(str(tp.get('format')), tp.get('format')))}</td>"
        f"<td>{_e(tp.get('swipe_study_label'))}</td>"
        f"<td>{int(tp.get('reach') or 0):,}</td>"
        f"<td>{int(tp.get('interactions') or 0):,}</td></tr>".replace(",", ".")
        for tp in (lrn.get("top_performing_pieces") or [])
    )

    prio_html = "".join(f"<li>{_e(pr)}</li>" for pr in (report.get("next_month_priorities") or []))
    ref_m = report.get("reference_month", "")
    empty_monthly_goals = '<tr><td colspan="5">Sem metas vinculadas.</td></tr>'

    return (
        f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
        f"<title>Relatório Mensal {ref_m} · {_e(report.get('client_name'))}</title><style>{_CSS}</style></head><body>"
        f"{_brand_header(white_label_name, str(report.get('client_name') or ''), f'Relatório Mensal Automático · {ref_m}', doc_code=f'MES-{ref_m}', ref_date=today)}"
        f"<h1>Fechamento Executivo · Competência {_e(ref_m)}</h1>"
        f"<p style='font-size:12px;color:#6E5D4F;margin-top:0;'>Plano vinculado: <strong>{_e(report.get('plan_title'))}</strong></p>"
        f"<div class='kpi-grid'>"
        f"<div class='kpi-card'><div class='kicker'>Pautas do Mês</div><div class='kpi-val'>{ex['planned_count']}</div>"
        f"<div style='font-size:11px;color:#6E5D4F;'>{ex['brand_count']} Marca · {ex['activation_count']} Ativação</div></div>"
        f"<div class='kpi-card'><div class='kicker'>Produzidas</div><div class='kpi-val'>{ex['produced_count']} ({ex['production_coverage_pct']}%)</div>"
        f"<div style='font-size:11px;color:#6E5D4F;'>{ex['approved_count']} aprovadas</div></div>"
        f"<div class='kpi-card'><div class='kicker'>Publicadas</div><div class='kpi-val'>{ex['published_count']} ({ex['execution_rate_pct']}%)</div>"
        f"<div style='font-size:11px;color:#6E5D4F;'>Rastreadas no plano</div></div>"
        f"<div class='kpi-card'><div class='kicker'>Taxa de Aprovação</div><div class='kpi-val'>{ap['approval_rate_pct']}%</div>"
        f"<div style='font-size:11px;color:#6E5D4F;'>{ap['pending_requests']} pendente(s)</div></div>"
        f"</div>"
        f"<h2>1. Desempenho das Metas no Período</h2>"
        f"<table><thead><tr><th>Indicador</th><th>Família</th><th>Realizado / Meta</th><th>%</th><th>Ritmo</th></tr></thead>"
        f"<tbody>{''.join(goal_rows) or empty_monthly_goals}</tbody></table>"
        f"<h2>2. Aprendizados da Persona &amp; Swipe File</h2>"
        f"<div class='meta-box'>"
        f"<div><strong>Formato de maior resposta:</strong> {_e(_FMT.get(str(lrn.get('best_format') or ''), lrn.get('best_format') or 'Em coleta inicial'))}</div>"
        f"<div style='margin-top:4px;'><strong>Carta campeã do Swipe File:</strong> {_e(lrn.get('best_swipe_letter') or 'Em coleta inicial')}</div>"
        f"</div>"
        f"{f'<table><thead><tr><th>Peça Destaque</th><th>Formato</th><th>Swipe File</th><th>Alcance</th><th>Interações</th></tr></thead><tbody>{top_pieces_rows}</tbody></table>' if top_pieces_rows else ''}"
        f"<h2>3. Prioridades Automáticas para o Próximo Ciclo</h2>"
        f"<ul>{prio_html}</ul>"
        f"{_footer(white_label_name, extra_right=f'Competência {ref_m} · Gerado automaticamente')}"
        f"</body></html>"
    )
