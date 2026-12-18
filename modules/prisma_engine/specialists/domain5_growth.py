"""
Domain V Specialist — Inteligência de Crescimento (D13–D15).
D13: Go-to-Market & Arquitetura Macro (multicanal além de redes sociais).
D14: Integrated Marketing Execution Blueprint (6 blocos A–F + 4 classes + ADR-05 60/40 e 50/50 experimentais).
D15: Mensuração, Experimentação Causal & Antecipação (3 horizontes + desenho randomizado/holdout).
"""

from __future__ import annotations

import math
from statistics import NormalDist
from typing import Any, Dict, List

from .contracts import (
    SpecialistOutput,
    StageGateCheck,
    evaluate_specialist_stage_gate,
    evidence_field,
)


def compute_two_proportion_sample_size(
    baseline_rate: float,
    mde_abs: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> int:
    """Calcula n mínimo por braço para comparação de duas proporções (teste bicaudal)."""
    p1 = min(0.98, max(0.02, float(baseline_rate)))
    p2 = min(0.99, max(0.01, p1 + float(mde_abs)))
    if abs(p2 - p1) < 1e-6:
        raise ValueError("mde_abs deve ser diferente de zero.")
    p_bar = (p1 + p2) / 2.0
    dist = NormalDist()
    z_alpha = dist.inv_cdf(1.0 - float(alpha) / 2.0)
    z_beta = dist.inv_cdf(float(power))
    num = (z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar)) + z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))) ** 2
    return int(math.ceil(num / ((p2 - p1) ** 2)))


def _build_d13_gtm(briefing: Dict[str, Any], domain4_strategy: Dict[str, Any]) -> Dict[str, Any]:
    ceps = ((domain4_strategy.get("D11") or {}).get("category_entry_points") or [])
    cep_titles = [str(c.get("situacao_compra") or "")[:90] for c in ceps[:2] if isinstance(c, dict)]

    channels = [
        {"channel": "busca_organica", "role": "Capturar demanda ativa de quem pesquisa solução operacional e compara alternativas", "priority": "alta", "metric": "Leads qualificados por intenção"},
        {"channel": "vendas_consultivas", "role": "Diagnóstico comercial 1:1 para converter decisão de implantação com clareza de escopo", "priority": "alta", "metric": "Show-up qualificado e taxa de fechamento"},
        {"channel": "parcerias", "role": "Distribuição B2B via contadores, BPO financeiro e consultores complementares", "priority": "alta", "metric": "Indicações qualificadas por parceiro"},
        {"channel": "crm_relacionamento", "role": "Reativação de orçamentos parados, onboarding e expansão de carteira", "priority": "alta", "metric": "Retenção e expansão líquida"},
        {"channel": "conteudo_marca", "role": "Construir memória nos Category Entry Points identificados antes da urgência", "priority": "media", "metric": "Lembrança estimulada e demanda direta"},
        {"channel": "midia_paga", "role": "Acelerar alcance e testes controlados de mensagem/oferta apenas após baseline definido", "priority": "media", "metric": "CAC incremental em holdout/teste"},
        {"channel": "comunidade", "role": "Reter clientes e pares em rituais práticos de troca operacional", "priority": "media", "metric": "Participação recorrente e NPS"},
        {"channel": "relacoes_publicas", "role": "Credibilidade local/setorial por meio de estudos de caso documentados", "priority": "exploratoria", "metric": "Menções e tráfego de referência"},
    ]

    return {
        "dimension_code": "D13",
        "title": "Go-to-Market & Arquitetura Macro Multicanal",
        "social_only_rejected": True,
        "target_ceps": cep_titles,
        "recommended_channels": channels,
        "gtm_sequence": ["1. Validação comercial e oferta (Vendas Consultivas + Parcerias)", "2. Captura de demanda (Busca Orgânica + CRM)", "3. Escala de memória e ativação (Conteúdo + Mídia Paga controlada)"],
        "epistemic_level": "E4_hypothesis",
    }


def _build_d14_execution_blueprint(briefing: Dict[str, Any], domains_i_iii: Dict[str, Any], domain4_strategy: Dict[str, Any]) -> Dict[str, Any]:
    d06_objs = ((domains_i_iii.get("domain_ii_human") or {}).get("dimensions") or {}).get("D06", {}).get("objection_cards", [])
    top_obj = str(d06_objs[0].get("claim") or "Receio de trocar planilha/WhatsApp por outro sistema") if d06_objs else "Receio de adoção"
    pos_opt = (((domain4_strategy.get("D11") or {}).get("positioning_alternatives") or [{}])[0])

    return {
        "dimension_code": "D14",
        "title": "Integrated Marketing Execution Blueprint",
        "A_plataforma_mensagens": {
            "mensagem_central": str(pos_opt.get("proposta_valor") or "Implantação operacional guiada para PMEs"),
            "promessas_principais": ["Clareza de escopo antes da contratação", "Migração assistida por etapas"],
            "argumentos_apoio": ["Núcleo padronizado reduz custo de erro", "Adequação respeita rotina existente"],
            "provas": ["Evidências observadas no corpus e demonstração prática do fluxo real"],
            "objecoes_e_respostas": [{"objecao": top_obj, "resposta_orientada": "Diagnóstico prévio mapeia apenas fluxos críticos antes de migrar a equipe."}],
            "vocabulario_autorizado": ["implantação assistida", "processo claro", "visibilidade operacional"],
            "termos_a_evitar": ["risco zero", "resultado garantido em X dias", "mágico", "infalível"],
        },
        "B_arquitetura_editorial": {
            "territorios": ["Custos ocultos do improviso", "Critérios para escolher ferramenta de gestão", "Bastidores reais de implantação"],
            "conteudo_por_etapa": {"pre_compra": "Diagnóstico de gargalos", "decisao": "Comparativo honesto de alternativas", "pos_compra": "Adoção da equipe"},
        },
        "C_linhas_argumentativas": [
            {
                "afirmacao": "Comprar software sem implantar processo mantém o caos em outro login.",
                "problema": "Subutilização de CRMs e retorno às planilhas.",
                "fundamento": "Adoção depende de encaixe com a rotina da equipe.",
                "evidencia": top_obj,
                "exemplo": "Equipe mantém venda duplicada no WhatsApp e no sistema.",
                "contra_argumento": "Um sistema self-service sai mais barato na mensalidade.",
                "resposta": "Mensalidade ociosa custa mais caro que implantação guiada de fluxo único.",
                "conclusao": "Comece estruturando os 3 fluxos críticos antes de expandir.",
                "cta": "Solicitar diagnóstico de aderência operacional.",
            }
        ],
        "D_calendario_integrado": {
            "cadence_overview": ["Semanas 1–2: Validação de oferta/escopo e entrevistas Classe A", "Semanas 3–6: Publicação de ativos de busca + prospecção via parcerias", "Semanas 7–12: Revisão de conversão e ajuste de narrativa por resultado"],
        },
        "E_cronograma_execucao": [
            {"atividade": "Definir limites contratuais da oferta e custo/hora", "responsavel": "Liderança/Operação", "prazo": "Semana 1", "canal": "Interno", "indicador": "Ficha de escopo fechada", "resultado_esperado": "Margem protegida"},
            {"atividade": "Executar 8–10 entrevistas com decisores PME", "responsavel": "Pesquisa/Comercial", "prazo": "Semanas 1–3", "canal": "Vendas Consultivas", "indicador": "Entrevistas Classe A", "resultado_esperado": "Validar disposição a pagar"},
            {"atividade": "Publicar páginas de comparação e FAQ de objeções", "responsavel": "Conteúdo/SEO", "prazo": "Semanas 3–6", "canal": "Busca Orgânica", "indicador": "Leads com intenção comercial", "resultado_esperado": "Demanda orgânica qualificada"},
        ],
        "F_arquitetura_oferta": {
            "escopo_padrao": "Definir explicitamente horas de diagnóstico, nº de fluxos, usuários e critério de aceite.",
            "limites_personalizacao": "Teto explícito para os 20% sob medida para evitar erosão de margem.",
            "politica_garantia_nota_juridica": "Substituir '30/60 dias em aberto' por cláusula contratual única validada juridicamente.",
        },
        "communication_governance": {
            "olavo_inheritance_rule": "O Estúdio/Olavo DEVE herdar a classificação abaixo antes de gerar peças.",
            "allowed_classes": {
                "fato": "Informação documental verificada; uso livre com citação.",
                "resultado_observado": "Caso real identificado com contexto e limitações explícitas.",
                "estimativa": "Cálculo derivado de premissas declaradas; apresentar como faixa.",
                "hipotese_comunicacao": "Tese em teste; PROIBIDO anunciar como promessa garantida.",
            },
        },
        "allocation_parameters": {
            "brand_vs_activation_split": {
                "ratio": "60/40",
                "status": "experimental_initial_parameter",
                "epistemic_level": "E4_hypothesis",
                "note": "Parâmetro experimental inicial (ADR-05) inspirado em Binet & Field; NÃO constitui regra universal.",
            },
            "olavo_mix": {
                "ratio": "50/50",
                "status": "experimental_initial_parameter",
                "epistemic_level": "E4_hypothesis",
                "note": "Mistura inicial testável; recalibrar conforme resposta real do funil.",
            },
        },
    }


def _build_d15_measurement(briefing: Dict[str, Any]) -> Dict[str, Any]:
    n_arm_conv = compute_two_proportion_sample_size(0.15, 0.08, alpha=0.05, power=0.80)
    controlled_exp = {
        "experiment_code": "EXP-01",
        "study_type": "controlled_experiment",
        "design_variant": "ab_test",
        "hypothesis": "Ângulo comparativo (planilha/WhatsApp vs fluxo integrado) altera taxa de conversão qualificada ou CPL-Q frente ao controle institucional.",
        "baseline_status": "E5_unknown",
        "assumed_baseline_for_sizing": 0.15,
        "mde_abs": 0.08,
        "alpha": 0.05,
        "power": 0.80,
        "sample_size_per_arm": n_arm_conv,
        "total_sample_size": n_arm_conv * 2,
        "minimum_sample_size": n_arm_conv * 2,
        "planned_duration_weeks": 6,
        "primary_metric": "Taxa de conversão para diagnóstico qualificado e CPL-Q",
        "win_criteria": f"Diferença >= 8 p.p. com p < 0.05 e poder 80% ({n_arm_conv} por braço)",
        "stop_rule": "Não encerrar antes de atingir n mínimo por braço ou 6 semanas completas; proibido peeking ad-hoc.",
        "confounders_control": "Randomização por lead/conta + estratificação por canal de origem e semana.",
        "inconclusive_action": "Descartar variante inferior e testar novo CEP de D11 em novo ciclo controlado.",
        "causal_design": "randomized_holdout_or_ab",
        "epistemic_level": "E4_hypothesis",
    }
    pilot_test = {
        "experiment_code": "PILOT-01",
        "study_type": "pilot_test",
        "hypothesis": "Oferta modular com limites explícitos de personalização é compreendida sem atrito em reuniões diagnósticas.",
        "baseline_status": "E5_unknown",
        "minimum_sample_size": 20,
        "sample_size_per_arm": 20,
        "total_sample_size": 20,
        "planned_duration_weeks": 3,
        "primary_metric": "Compreensão de escopo, objeções qualitativas e tempo de proposta",
        "win_criteria": "Clareza operacional aprovada em >= 80% das conversas piloto (NÃO constitui prova causal estatística).",
        "stop_rule": "Encerrar após 20 interações qualitativas estruturadas ou ajuste imediato se houver erro logístico grave.",
        "confounders_control": "Roteiro padronizado de diagnóstico com registro literal de objeções.",
        "inconclusive_action": "Refinar ficha de escopo e linguagem antes de escalar para experimento controlado.",
        "causal_design": "exploratory_pilot_not_causal",
        "epistemic_level": "E4_hypothesis",
    }
    observational = {
        "experiment_code": "OBS-01",
        "study_type": "observational_monitoring",
        "hypothesis": "Clientes com onboarding assistido nas 3 rotinas críticas apresentam maior retenção e margem líquida por hora.",
        "baseline_status": "E5_unknown",
        "minimum_sample_size": 15,
        "sample_size_per_arm": None,
        "total_sample_size": None,
        "planned_duration_weeks": 12,
        "primary_metric": "Horas reais de implantação, margem líquida e retenção 90d",
        "win_criteria": "Estabilização de margem >= 45% e acompanhamento longitudinal sem viés de seleção não declarado.",
        "stop_rule": "Revisão mensal de coorte; usar apenas como monitoramento observacional, nunca inferência causal pura.",
        "confounders_control": "Registro explícito de porte da empresa e maturidade prévia.",
        "inconclusive_action": "Converter variáveis críticas em hipótese randomizável no próximo ciclo.",
        "causal_design": "observational_tracking",
        "epistemic_level": "E4_hypothesis",
    }
    return {
        "dimension_code": "D15",
        "title": "Mensuração, Experimentação Causal & Antecipação",
        "three_horizons": {
            "H1_memoria_marca": ["Lembrança espontânea e estimulada", "Associação com Category Entry Points", "Reconhecimento de ativos distintivos"],
            "H2_demanda_comportamento": ["Buscas pela marca", "Leads qualificados por definição explícita", "Taxa de show-up e objeções registradas"],
            "H3_desempenho_economico": ["Receita", "Margem de contribuição após horas de implantação", "CAC vs LTV e retenção real"],
        },
        "causal_experiments_plan": [controlled_exp, pilot_test, observational],
        "measurement_tracks": {
            "pilot_tests": [pilot_test],
            "controlled_experiments": [controlled_exp],
            "observational_monitoring": [observational],
        },
        "causal_methodology_note": "Separação estrita PRISMA 2.1: Pilot Test (compreensão/logística, n=20), Controlled Experiment (poder estatístico 80%, alpha=0.05) e Observational Monitoring.",
    }


def run_domain5_growth_specialist(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    domains_i_iii: Dict[str, Any],
    domain4_strategy: Dict[str, Any],
    research_charter: Dict[str, Any],
    upstream_gate: StageGateCheck | None = None,
) -> SpecialistOutput:
    """Executa D13–D15 transformando estratégia em plano multicanal e experimentos causais."""
    d13 = _build_d13_gtm(briefing, domain4_strategy)
    d14 = _build_d14_execution_blueprint(briefing, domains_i_iii, domain4_strategy)
    d15 = _build_d15_measurement(briefing)

    gate = evaluate_specialist_stage_gate(
        gate_id="GATE_DOMAIN_V_GROWTH",
        research_charter=research_charter,
        evidence_count=len(evidences),
        upstream_gate=upstream_gate,
        min_direct_signals=12,
        extra_warnings=[
            "Experimentos D15 e parâmetros 60/40 e 50/50 de D14 marcados como E4_hypothesis até medição de baseline real."
        ],
    )
    refs = [str(evidence_field(ev, "code", "")) for ev in evidences[:25] if evidence_field(ev, "code", "")]
    return SpecialistOutput(
        domain_id="DOMINIO_V",
        domain_title="Inteligência de Crescimento (D13–D15)",
        dimensions={"D13": d13, "D14": d14, "D15": d15},
        stage_gate=gate,
        evidence_refs=refs,
    )
