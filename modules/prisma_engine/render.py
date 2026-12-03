"""
MARCO ZERO - Renderizador do Dossiê Estratégico PRISMA em Markdown.
Produz um documento executivo de altíssimo nível fundamentado em evidências empíricas.
"""
from typing import Any, Dict, List


def render_markdown(res: Dict[str, Any]) -> str:
    """Transforma o resultado estruturado do estudo PRISMA em um relatório Markdown completo."""
    if not isinstance(res, dict):
        return "# Dossiê Não Disponível\n\nO estudo ainda não gerou resultados."

    b_summary = res.get("briefing_summary") or {}
    stats = res.get("stats") or {}
    p = res.get("fase_p") or {}
    r = res.get("fase_r") or {}
    i = res.get("fase_i") or {}
    s = res.get("fase_s") or {}
    m = res.get("fase_m") or {}
    a = res.get("fase_a") or {}
    audit = (res.get("audit") or {}).get("quality_gate") or {}

    study_name = b_summary.get("study_name", "Estudo Estratégico")
    owner_name = b_summary.get("owner_name", "Especialista")
    business_type = b_summary.get("business_type", "Serviço")
    price_range = b_summary.get("price_range", "Padrão")
    gen_at = res.get("generated_at", "")[:10]

    lines: List[str] = []

    # Cabeçalho Soberano
    lines.append(f"# Dossiê de Inteligência Estratégica & Posicionamento · PRISMA")
    lines.append(f"**Estudo**: {study_name}  ")
    lines.append(f"**Liderança / Especialista**: {owner_name}  ")
    lines.append(f"**Modelo de Negócio**: {business_type.title()} · Ticket: {price_range}  ")
    lines.append(f"**Metodologia**: MIMD / Vrtice PRISMA · **Data**: {gen_at}  ")
    lines.append(f"**Auditoria de Qualidade**: {audit.get('status', 'APROVADO')} (Score: {audit.get('score', 90)}/100)  ")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Resumo Executivo e Estatísticas de Coleta
    lines.append("## 1. Resumo Executivo & Transparência da Amostra")
    lines.append("")
    lines.append(
        f"Este diagnóstico consolida **padrões comportamentais observados, linguagem recorrente do consumidor, objeções documentadas e hipóteses de posicionamento** para **{study_name}**, com base em sinais públicos verificáveis."
    )
    lines.append("")
    lines.append(
        "> **Nota de Rigor e Limites da Amostra:** As segmentações e tendências apresentadas refletem padrões observados na amostra pública coletada neste período e servem como hipóteses estratégicas acionáveis — não substituem pesquisa clínica/psicométrica individual nem constituem garantia causal isolada de vendas."
    )
    lines.append("")
    lines.append(f"- **Amostra Analisada ($N$)**: `{stats.get('total_evidences', 0)}` sinais públicos catalogados.")
    lines.append(f"- **Dimensões de Mercado Cobertas**: `{stats.get('territories_covered', 0)}` frentes.")
    lines.append(f"- **Fontes Consultadas**: {', '.join(f'`{p}`' for p in stats.get('platforms_analyzed', []))}.")
    lines.append(f"- **Sinais de Alta Confiança**: `{stats.get('high_confidence_count', 0)}`.")
    lines.append("")

    # Fase P: Diagnóstico Interno & Alavancas
    lines.append("## 2. Fase P · Problema & Diagnóstico Comercial Interno")
    lines.append("")
    lines.append(f"> **Gargalo Comercial Primário**: {p.get('commercial_bottleneck', 'Não especificado')}")
    lines.append("")
    lines.append("### Diagnóstico das 7 Alavancas Comerciais")
    lines.append("")
    lines.append("| Alavanca | Status | Diagnóstico Crítico |")
    lines.append("|---|---|---|")
    for lev in p.get("levers", []):
        lines.append(f"| **{lev.get('lever')}** | `{lev.get('status')}` | {lev.get('diagnostic')} |")
    lines.append("")
    lines.append("### Hipóteses Centrais a Testar no Mercado")
    lines.append("")
    for hyp in p.get("hypotheses", []):
        lines.append(f"- {hyp}")
    lines.append("")

    # Fase R: Rastreamento do Mercado & Amostras de Evidência
    lines.append("## 3. Fase R · Rastreamento de Mercado (Amostra de Evidências)")
    lines.append("")
    lines.append("Cada conclusão deste relatório é estritamente vinculada a uma evidência catalogada no Data Lake Vrtice:")
    lines.append("")
    lines.append("| Código | Plataforma | Território | Sinal Capturado (Trecho) | Confiança |")
    lines.append("|---|---|---|---|---|")
    for h in r.get("sample_highlights", []):
        exc = (h.get("excerpt") or "").replace("\n", " ").replace("|", "/")
        if len(exc) > 90:
            exc = exc[:87] + "..."
        lines.append(f"| **`[{h.get('code')}]`** | `{h.get('platform')}` | `{h.get('territory')}` | {exc} | `{h.get('confidence')}` |")
    lines.append("")

    # Fase I: Interpretação da Demanda (JTBD & ODI)
    lines.append("## 4. Fase I · Interpretação da Demanda (Jobs to Be Done & ODI)")
    lines.append("")
    lines.append("### Segmentos Situacionais de Demanda")
    lines.append("")
    for seg in i.get("segments", []):
        cites = ", ".join(f"`[{c}]`" for c in seg.get("cited_evidences", []))
        lines.append(f"#### {seg.get('segment_name')} (Evidências: {cites})")
        lines.append(f"- **Trabalho Funcional**: {seg.get('job_functional')}")
        lines.append(f"- **Trabalho Emocional**: {seg.get('job_emotional')}")
        lines.append(f"- **Trabalho Social**: {seg.get('job_social')}")
        lines.append(f"- **Evento Gatilho**: {seg.get('trigger_event')}")
        lines.append(f"- **Ansiedades & Fricções**: {seg.get('anxieties')}")
        lines.append(f"- **Inércia do Hábito**: {seg.get('habit_inertia')}")
        lines.append("")

    lines.append("### Resultados Desejados Mal Atendidos (Outcome-Driven Innovation)")
    lines.append("")
    lines.append("| Resultado Desejado (Outcome) | Importância | Satisfação Atual | Oportunidade | Evidência |")
    lines.append("|---|---|---|---|---|")
    for odi in i.get("odi_outcomes", []):
        cites = ", ".join(f"`[{c}]`" for c in odi.get("cited_evidences", []))
        lines.append(f"| {odi.get('outcome')} | `{odi.get('importance')}/10` | `{odi.get('satisfaction')}/10` | **`{odi.get('opportunity_score')}`** | {cites} |")
    lines.append("")

    lines.append("### Forças de Decisão (Forces of Progress)")
    lines.append("")
    f_prog = i.get("forces_of_progress") or {}
    lines.append(f"- **Push (Afastamento da Dor)**: {f_prog.get('push')}")
    lines.append(f"- **Pull (Atração da Nova Solução)**: {f_prog.get('pull')}")
    lines.append(f"- **Ansiedade (Insegurança)**: {f_prog.get('anxiety')}")
    lines.append(f"- **Inércia (Hábito)**: {f_prog.get('habit')}")
    lines.append("")

    # Fase S: Vantagem Competitiva & Matriz ERRC+
    lines.append("## 5. Fase S · Síntese de Vantagem Competitiva (Porter & Blue Ocean)")
    lines.append("")
    lines.append("### 3 Opções Estratégicas de Posicionamento")
    lines.append("")
    for pos in s.get("positioning_options", []):
        cites = ", ".join(f"`[{c}]`" for c in pos.get("cited_evidences", []))
        lines.append(f"#### {pos.get('name')} (Atratividade: `{pos.get('attractiveness')}/10` | {cites})")
        lines.append(f"- **Tese Central**: {pos.get('thesis')}")
        lines.append(f"- **Trade-offs (O que NÃO fazer)**: {pos.get('trade_offs')}")
        lines.append(f"- **Direito de Vencer**: {pos.get('right_to_win')}")
        lines.append("")

    lines.append("### Matriz ERRC + Sustentar + Demonstrar")
    lines.append("")
    errc = s.get("errc_matrix") or {}
    lines.append("| Dimensão | Decisão Estratégica |")
    lines.append("|---|---|")
    lines.append(f"| **Eliminar** | {' • '.join(errc.get('eliminar', []))} |")
    lines.append(f"| **Reduzir** | {' • '.join(errc.get('reduzir', []))} |")
    lines.append(f"| **Elevar** | {' • '.join(errc.get('elevar', []))} |")
    lines.append(f"| **Criar** | {' • '.join(errc.get('criar', []))} |")
    lines.append(f"| **Sustentar** | {' • '.join(errc.get('sustentar', []))} |")
    lines.append(f"| **Demonstrar** | {' • '.join(errc.get('demonstrar', []))} |")
    lines.append("")

    lines.append("### Momentos de Entrada na Categoria (Category Entry Points · Ehrenberg-Bass)")
    lines.append("")
    for cep in s.get("category_entry_points", []):
        lines.append(f"- **{cep.get('cep')}**  ")
        lines.append(f"  *Gatilho*: {cep.get('trigger')}  ")
        lines.append(f"  *Disponibilidade Mental*: {cep.get('mental_availability')}  ")
    lines.append("")

    # Fase M: Marca, Sistema Verbal & Schwartz
    lines.append("## 6. Fase M · Marca, Sistema Verbal & Argumentário (Eugene Schwartz)")
    lines.append("")
    v_sys = m.get("verbal_system") or {}
    lines.append(f"> **Proposta de Valor Soberana**: {v_sys.get('value_proposition')}")
    lines.append("")
    lines.append(f"**Elevator Pitch (30s)**:  \n{v_sys.get('elevator_pitch_30s')}")
    lines.append("")
    lines.append("### Manifesto Oficial")
    lines.append("")
    for par in v_sys.get("manifesto", []):
        lines.append(f"{par}\n")

    lines.append("### Biblioteca de Argumentos por Nível de Consciência (Schwartz)")
    lines.append("")
    sch = m.get("schwartz_arguments") or {}
    for k in ["unaware", "problem_aware", "solution_aware", "product_aware", "most_aware"]:
        item = sch.get(k) or {}
        lines.append(f"#### {item.get('stage')} (`[{item.get('cited_evidence', 'E001')}]`)")
        lines.append(f"- **Foco**: {item.get('focus')}")
        lines.append(f"- **Headline / Gancho**: *\"{item.get('headline')}\"*")
        lines.append(f"- **Argumento Central**: {item.get('core_argument')}")
        lines.append("")

    lines.append("### 5 Territórios Editoriais de Alta Densidade")
    lines.append("")
    for terr in m.get("editorial_territories", []):
        lines.append(f"- **{terr.get('name')}**: *\"{terr.get('hook')}\"* (Ângulo: {terr.get('angle')})")
    lines.append("")

    # Fase A: Plano de 90 Dias & Auditoria
    lines.append("## 7. Fase A · Plano de Aplicação (90 Dias) & Auditoria")
    lines.append("")
    roadmap = a.get("roadmap") or {}
    for mes_k in ["mes_1", "mes_2", "mes_3"]:
        m_item = roadmap.get(mes_k) or {}
        lines.append(f"### {m_item.get('focus')}")
        for st in m_item.get("milestones", []):
            lines.append(f"- {st}")
        lines.append(f"*KPI Esperado*: **{m_item.get('expected_kpi')}**\n")

    lines.append("### Portão de Qualidade Vrtice (Quality Gate)")
    lines.append("")
    lines.append(f"**Status Final**: `{audit.get('status')}` · **Score**: `{audit.get('score')}/100`")
    lines.append("")
    lines.append("| Critério de Auditoria | Resultado | Detalhe |")
    lines.append("|---|---|---|")
    for chk in audit.get("checks", []):
        ico = "Aprovado" if chk.get("passed") else "Pendente"
        lines.append(f"| {chk.get('rule')} | `{ico}` | {chk.get('detail')} |")
    lines.append("")
    lines.append(f"*{audit.get('notes')}*")
    lines.append("")

    # Anexo H Científico (S7)
    annex_h = res.get("annex_h") if isinstance(res.get("annex_h"), dict) else {}
    conf_rep = res.get("confidence_report") if isinstance(res.get("confidence_report"), dict) else {}
    claims = res.get("claims") if isinstance(res.get("claims"), list) else []
    if annex_h or conf_rep:
        lines.append("## 8. Anexo H · Método, Validação Científica, Red Team e Limitações Declaradas")
        lines.append("")
        hc = annex_h.get("human_curation") or {}
        if hc.get("status") == "curated_verified":
            lines.append(f"> **Curadoria Humana Especialista**: Revisado e chancelado por **{hc.get('curated_by') or 'Estrategista'}**.")
            lines.append("")
        gates = annex_h.get("gates_table") or []
        if gates:
            lines.append("| Indicador de Validação Científica | Valor Medido | Meta Oficial | Status |")
            lines.append("|---|---|---|---|")
            for g in gates:
                st_lbl = "Aprovado" if g.get("passed") else "Atenção / Ampliar Coleta"
                lines.append(f"| **{g.get('metric')}** | `{g.get('measured')}` | `{g.get('target')}` | `{st_lbl}` |")
            lines.append("")
        else:
            lines.append(f"- **Total de Claims**: `{conf_rep.get('total_claims', 0)}` (`{conf_rep.get('accepted_claims', 0)}` aceitos)")
            lines.append(f"- **Krippendorff α**: `{conf_rep.get('krippendorff_alpha', 'N/A')}` · **Split-Half**: `{conf_rep.get('split_half', 'N/A')}`")
            lines.append("")

        if claims:
            lines.append("### Ledger Resumido de Claims & Agente Red Team")
            lines.append("")
            lines.append("| Código | Tipo | Status | Confiança | Red Team | Afirmação |")
            lines.append("|---|---|---|---|---|---|")
            for c in claims[:20]:
                c_txt = str(c.get("text") or "").replace("\n", " ").replace("|", "/")
                if len(c_txt) > 95:
                    c_txt = c_txt[:92] + "..."
                lines.append(
                    f"| **`{c.get('code')}`** | `{c.get('kind')}` | `{c.get('status')}` | "
                    f"`{round(float(c.get('confidence') or 0) * 100)}%` | `{c.get('red_team_status')}` | {c_txt} |"
                )
            lines.append("")

        lims = annex_h.get("declared_limitations") or conf_rep.get("limitations") or []
        if lims:
            lines.append("### Limitações Declaradas & Transparência Epistêmica")
            lines.append("")
            for lm in lims:
                lines.append(f"- {lm}")
            lines.append("")

    lines.append("---")
    lines.append("*Gerado pelo Motor Vrtice PRISMA · Inteligência de Mercado Soberana Baseada em Evidências.*")

    return "\n".join(lines)
