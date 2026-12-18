"""
PRISMA 2.1 — Renderizadores Markdown de Profundidade para Domínio II (12 Entregáveis),
Auditoria do Corpus e Linhagem do Evidence Graph (`prisma_book_domain2_md.py`).
"""
from __future__ import annotations

from typing import Any, Dict, List


def fmt_md_table(headers: List[str], rows: List[List[Any]]) -> str:
    if not rows:
        return "_Sem registros nesta seção._\n"
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = ["| " + " | ".join(str(c or "-").replace("|", "/").replace("\n", " ") for c in r) + " |" for r in rows]
    return "\n".join([head, sep, *body]) + "\n"


def render_domain2_part_markdown(d04: Dict[str, Any], d05: Dict[str, Any], d06: Dict[str, Any]) -> str:
    """Renderiza Parte III com 8 planos VoC, Krippendorff real e os 12 entregáveis do Domínio II."""
    out: List[str] = []
    voc8 = d04.get("voc_eight_planes") or {}
    rel = d04.get("coding_reliability") or {}
    if voc8:
        out.append("#### 1. Matriz VoC de 8 Planos de Linguagem (D04)")
        out.append(fmt_md_table(["Plano VoC", "Qtd", "Participação (%)"], [[k, (v or {}).get("count", 0), (v or {}).get("share_pct", 0.0)] for k, v in voc8.items()]))
        if rel:
            out.append(f"- **Confiabilidade de Codificação:** `krippendorff_alpha={rel.get('krippendorff_alpha')}` · `acordo={rel.get('percent_agreement')}` · `itens={rel.get('n_items_coded')}` (`{rel.get('method')}`)\n")
    else:
        planes = d04.get("language_planes") or {}
        out.append("#### Planos de Linguagem (D04 — Busca vs. Espontânea vs. Compra)")
        out.append(fmt_md_table(["Plano", "Qtd"], [[k, (v or {}).get("count", 0)] for k, v in planes.items()]))

    if d04.get("needs_map"):
        out.append("#### 2. Mapa de Necessidades do Consumidor")
        out.append(fmt_md_table(["ID", "Necessidade", "Prioridade", "Evidências", "Nível"], [[n.get("need_id"), n.get("need"), n.get("priority"), ", ".join(n.get("evidence_codes") or []), n.get("epistemic_level")] for n in d04["needs_map"]]))

    segs = d05.get("behavioral_segments") or d05.get("segments") or []
    if segs:
        out.append("#### 3. Segmentos Comportamentais (Critérios Salminen)")
        out.append(fmt_md_table(["ID", "Segmento", "Amostra (n)", "Nível", "Contexto Operacional"], [[s.get("segment_id"), s.get("name"), s.get("sample_size"), s.get("epistemic_level"), s.get("operational_context") or s.get("status_label")] for s in segs]))

    if d05.get("jtbd_by_segment"):
        out.append("#### 4. Jobs to Be Done (JTBD) por Segmento")
        out.append(fmt_md_table(["Segmento", "Funcionais", "Emocionais", "Sociais", "Nível"], [[j.get("segment_id"), "; ".join(j.get("functional_jobs") or []), "; ".join(j.get("emotional_jobs") or []), "; ".join(j.get("social_jobs") or []), j.get("epistemic_level")] for j in d05["jtbd_by_segment"]]))

    triad = d04.get("pains_triad") or {}
    if triad:
        out.append("#### 5. Tríade de Dores (Funcionais, Emocionais & Sociais)")
        rows = []
        for kind_lbl, key in (("Funcional", "functional_pains"), ("Emocional", "emotional_pains"), ("Social", "social_pains")):
            for it in (triad.get(key) or []):
                rows.append([kind_lbl, it.get("statement"), ", ".join(it.get("evidence_codes") or []), it.get("epistemic_level")])
        out.append(fmt_md_table(["Dimensão", "Dor Observada/Inferida", "Evidências", "Nível"], rows))

    if d06.get("buying_circumstances"):
        out.append("#### 6. Circunstâncias de Compra (Category Entry Points)")
        out.append(fmt_md_table(["CEP", "Situação Gatilho", "Contexto", "Evidências", "Nível"], [[c.get("cep_id"), c.get("trigger_situation"), c.get("context"), ", ".join(c.get("evidence_codes") or []), c.get("epistemic_level")] for c in d06["buying_circumstances"]]))

    if d06.get("switching_barriers"):
        out.append("#### 7. Barreiras de Mudança & Inércia")
        out.append(fmt_md_table(["Barreira", "Tipo", "Mecanismo", "Evidências", "Nível"], [[b.get("barrier"), b.get("barrier_type"), b.get("mechanism"), ", ".join(b.get("evidence_codes") or []), b.get("epistemic_level")] for b in d06["switching_barriers"]]))

    if d06.get("selection_criteria"):
        out.append("#### 8. Critérios de Escolha dos Compradores")
        out.append(fmt_md_table(["Critério", "Importância", "Como Avaliam", "Evidências", "Nível"], [[s.get("criterion"), s.get("importance"), s.get("how_buyers_evaluate"), ", ".join(s.get("evidence_codes") or []), s.get("epistemic_level")] for s in d06["selection_criteria"]]))

    lang_arch = d04.get("language_architecture") or {}
    if lang_arch:
        out.append("#### 9. Arquitetura de Linguagem (Espontânea vs. Compra)")
        out.append(f"- **Distinção Uso vs. Compra:** {lang_arch.get('usage_vs_buying_distinction')}")
        out.append(f"- **Léxico Espontâneo:** {', '.join(lang_arch.get('spontaneous_lexicon') or [])}")
        out.append(f"- **Léxico Comercial:** {', '.join(lang_arch.get('commercial_lexicon') or [])}\n")

    objs = d06.get("traceable_objections") or d06.get("objection_cards") or []
    out.append("#### 10. Objeções Rastreáveis (Fato vs. Inferência)")
    out.append(fmt_md_table(["Código", "Objeção", "Evidência", "Base Epistêmica", "Nível"], [[o.get("card_id"), o.get("objection") or o.get("claim"), o.get("evidence_code") or o.get("platform"), o.get("fact_or_inference") or o.get("status"), o.get("epistemic_level")] for o in objs]))

    if d04.get("current_alternatives"):
        out.append("#### 11. Alternativas Atuais & Não-Consumo")
        out.append(fmt_md_table(["Alternativa", "Categoria", "Força Percebida", "Fricção Operacional"], [[a.get("alternative"), a.get("category"), a.get("perceived_strength"), a.get("operational_friction")] for a in d04["current_alternatives"]]))

    if d06.get("commercial_hypotheses"):
        out.append("#### 12. Hipóteses Comerciais & Critério de Falseamento")
        out.append(fmt_md_table(["ID", "Hipótese", "Suporte", "Contra-Evidência", "O Que Falsearia", "Nível"], [[h.get("hypothesis_id"), h.get("statement"), ", ".join(h.get("supporting_codes") or []), ", ".join(h.get("counter_evidence_codes") or []) or "-", h.get("what_would_falsify"), h.get("epistemic_level")] for h in d06["commercial_hypotheses"]]))

    val_plan = d06.get("primary_validation_plan") or {}
    if val_plan:
        out.append("#### 13. Plano de Validação Primária com Compradores Reais (Classe A)")
        out.append(f"- **Meta:** `{val_plan.get('target_interviews')}` entrevistas · **Perfil:** {val_plan.get('recruitment_profile')}")
        out.append(f"- **Blocos do Roteiro:** {', '.join(val_plan.get('interview_blocks') or [])}")
        out.append(f"- **Validação Quantitativa Posterior:** {val_plan.get('quant_followup_design')}\n")

    return "\n".join(out)


def render_corpus_audit_and_graph_markdown(p3: Dict[str, Any], p4: Dict[str, Any]) -> tuple[str, str]:
    """Renderiza manifesto de saneamento do corpus (Peça 03) e linhagem do Evidence Graph (Peça 04)."""
    audit = p3.get("corpus_audit_manifest") or {}
    audit_lines: List[str] = []
    if audit:
        audit_lines.append("### Saneamento Físico do Corpus (4 Tiers & Quarentena Legal)")
        tiers = audit.get("by_relevance_tier") or {}
        audit_lines.append(fmt_md_table(["Tier de Relevância", "Registros"], [[k, v] for k, v in tiers.items()]))
        audit_lines.append(
            f"- **Duplicatas removidas:** `{audit.get('duplicates_removed', 0)}` · "
            f"**Quarentena por plataforma:** `{audit.get('quarantined_by_platform', {})}` · "
            f"**Dominância máxima na amostra:** `{round(float(audit.get('selected_max_platform_share', 0.0)) * 100, 1)}%` "
            f"(limite `<= {round(float(audit.get('max_platform_share_limit', 0.5)) * 100, 0)}%`)\n"
        )

    eg = p4.get("evidence_graph_summary") or {}
    graph_lines: List[str] = [
        f"- **Nós por Tipo:** `{eg.get('by_node_type', {})}` · **Arestas por Tipo:** `{eg.get('by_edge_type', {})}`",
        f"- **Integridade da Cadeia:** `{eg.get('chain_integrity_ratio', 0.0)}` · **Nós Isolados:** `{eg.get('isolated_nodes_count', 0)}` · **Decisões Órfãs:** `{eg.get('orphan_decisions_count', 0)}` · **Claims com Contra-Evidência:** `{eg.get('contradicted_claims_count', 0)}`\n",
    ]
    lineage = eg.get("decision_lineage") or {}
    if lineage:
        graph_lines.append("### Linhagem Rastreável das Decisões (DEC -> CLM -> EV -> SRC)")
        rows = [
            [
                code,
                (info or {}).get("dimension"),
                ", ".join((info or {}).get("claims") or []),
                ", ".join(((info or {}).get("evidence_codes") or [])[:6]),
                ", ".join((info or {}).get("sources") or []),
                "Sim" if (info or {}).get("has_contradictions") else "Não",
            ]
            for code, info in lineage.items()
        ]
        graph_lines.append(fmt_md_table(["Decisão", "Dim.", "Claims", "Evidências", "Fontes", "Contra-Evidência?"], rows))
    return "\n".join(audit_lines), "\n".join(graph_lines)
