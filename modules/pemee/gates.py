"""PEMEE — Avaliadores deterministicos dos 4 Stage Gates nao-compensatorios."""
from __future__ import annotations

from typing import List, Tuple

from pydantic import BaseModel, Field


class GateEvaluation(BaseModel):
    gate_name: str
    passed: bool
    blocking_failures: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class ResearchGateInput(BaseModel):
    scope_defined: bool
    source_origins_registered: bool
    inventory_reconciled: bool
    all_sources_permitted: bool
    essential_sources_located: bool
    limitations_recorded: bool


class StudyGateInput(BaseModel):
    pertinent_evidences: bool
    context_and_population_bounded: bool
    fact_vs_inference_separated: bool
    contradictions_analyzed: bool
    independence_verified_for_corroboration: bool
    critical_claims_human_reviewed: bool


class ModelingGateInput(BaseModel):
    promise_matches_delivery_capacity: bool
    mechanism_exists_and_demonstrable: bool
    price_covers_known_costs: bool
    guarantees_operationally_viable: bool
    differentiators_tied_to_alternatives: bool
    advertising_claims_have_proof: bool


class ExecutionGateInput(BaseModel):
    assets_produced: bool
    client_approved: bool
    tracking_configured: bool
    owners_assigned: bool
    kpis_defined: bool
    results_recorded: bool
    learning_analyzed: bool


def _evaluate_non_compensatory(gate_name: str, checks: List[Tuple[bool, str]]) -> GateEvaluation:
    failures = [message for ok, message in checks if not ok]
    return GateEvaluation(gate_name=gate_name, passed=len(failures) == 0, blocking_failures=failures)


def evaluate_research_gate(checklist: ResearchGateInput) -> GateEvaluation:
    return _evaluate_non_compensatory(
        "Gate Pesquisa",
        [
            (checklist.scope_defined, "Escopo e Research Charter nao definidos."),
            (checklist.source_origins_registered, "Origem dos dados nao registrada."),
            (checklist.inventory_reconciled, "Inventario de coleta nao reconciliado."),
            (checklist.all_sources_permitted, "Existem fontes sem permissao legal ou de uso."),
            (checklist.essential_sources_located, "Fontes essenciais nao foram localizadas."),
            (checklist.limitations_recorded, "Limitacoes do material coletado nao registradas."),
        ],
    )


def evaluate_study_gate(checklist: StudyGateInput) -> GateEvaluation:
    return _evaluate_non_compensatory(
        "Gate Estudo",
        [
            (checklist.pertinent_evidences, "Conclusoes relevantes sem evidencias pertinentes."),
            (checklist.context_and_population_bounded, "Contexto e populacao nao delimitados."),
            (checklist.fact_vs_inference_separated, "Fato e inferencia nao estao claramente distinguidos."),
            (checklist.contradictions_analyzed, "Contradicoes e evidencias contrarias nao analisadas."),
            (checklist.independence_verified_for_corroboration, "Independencia das fontes nao verificada para corroboracao."),
            (checklist.critical_claims_human_reviewed, "Afirmacoes criticas sem revisao humana."),
        ],
    )


def evaluate_modeling_gate(checklist: ModelingGateInput) -> GateEvaluation:
    return _evaluate_non_compensatory(
        "Gate Modelagem",
        [
            (checklist.promise_matches_delivery_capacity, "Promessa nao corresponde a capacidade real de entrega."),
            (checklist.mechanism_exists_and_demonstrable, "Mecanismo nao existe ou nao e demonstravel."),
            (checklist.price_covers_known_costs, "Preco ignora custos conhecidos."),
            (checklist.guarantees_operationally_viable, "Garantias nao sao operacionalmente viaveis."),
            (checklist.differentiators_tied_to_alternatives, "Diferenciais desconectados das alternativas competitivas reais."),
            (checklist.advertising_claims_have_proof, "Afirmacoes publicitarias sem prova adequada."),
        ],
    )


def evaluate_execution_gate(checklist: ExecutionGateInput) -> GateEvaluation:
    return _evaluate_non_compensatory(
        "Gate Execucao",
        [
            (checklist.assets_produced, "Ativos de execucao nao produzidos."),
            (checklist.client_approved, "Execucao sem aprovacao explicita do cliente."),
            (checklist.tracking_configured, "Rastreamento nao configurado."),
            (checklist.owners_assigned, "Responsaveis nao atribuidos."),
            (checklist.kpis_defined, "KPIs nao definidos."),
            (checklist.results_recorded, "Resultados nao registrados."),
            (checklist.learning_analyzed, "Aprendizado comercial nao analisado."),
        ],
    )
