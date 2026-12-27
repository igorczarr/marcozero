"""PEMEE — Constituicao Metodologica, enums canonicos, papeis, KBs, entregaveis e Stage Gates."""
from __future__ import annotations

from enum import Enum
from typing import Dict, Tuple

from pydantic import BaseModel, ConfigDict

from modules.pemee.gates import (
    ExecutionGateInput,
    GateEvaluation,
    ModelingGateInput,
    ResearchGateInput,
    StudyGateInput,
    evaluate_execution_gate,
    evaluate_modeling_gate,
    evaluate_research_gate,
    evaluate_study_gate,
)


class PemeeStep(str, Enum):
    PESQUISA = "pesquisa"
    ESTUDO = "estudo"
    MODELAGEM = "modelagem"
    EXECUCAO = "execucao"
    APRENDIZAGEM = "aprendizagem"


class KnowledgeState(str, Enum):
    OBSERVED = "observed"
    CORROBORATED = "corroborated"
    INFERRED = "inferred"
    HYPOTHESIS = "hypothesis"
    UNKNOWN = "unknown"


class OfferPerformanceClass(str, Enum):
    VERIFIED_COMMERCIAL_RESULT = "verified_commercial_result"
    PLATFORM_SIGNAL = "platform_signal"
    DISTRIBUTION_SIGNAL = "distribution_signal"
    CREATIVE_PERSISTENCE_SIGNAL = "creative_persistence_signal"
    ACCEPTANCE_SIGNAL = "acceptance_signal"
    DOCUMENTED_FAILURE = "documented_failure"
    UNKNOWN_RESULT = "unknown_result"


class KnowledgeBaseId(str, Enum):
    KB01_METHOD = "KB-01"
    KB02_RESEARCH = "KB-02"
    KB03_MARKET = "KB-03"
    KB04_CONSUMER = "KB-04"
    KB05_COMPETITIVE = "KB-05"
    KB06_OFFER = "KB-06"
    KB07_CREATIVE = "KB-07"
    KB08_GROWTH = "KB-08"


class SpecialistRoleId(str, Enum):
    STRATEGY_RESEARCH_DIRECTOR = "strategy_research_director"
    CONSUMER_INTELLIGENCE = "consumer_intelligence"
    MARKET_INTELLIGENCE = "market_intelligence"
    COMPETITIVE_INTELLIGENCE = "competitive_intelligence"
    DATA_RESEARCH_SCIENCE = "data_research_science"
    BRAND_POSITIONING = "brand_positioning"
    OFFER_PRODUCT_STRATEGY = "offer_product_strategy"
    GROWTH_PERFORMANCE = "growth_performance"
    CREATIVE_EDITORIAL = "creative_editorial"
    RED_TEAM_AUDITOR = "red_team_auditor"
    FINAL_EDITOR_DIRECTOR = "final_editor_director"


class DeliverableId(str, Enum):
    CONSUMER_INTELLIGENCE = "01_consumer_intelligence"
    MARKET_INTELLIGENCE = "02_market_intelligence"
    COMPETITIVE_INTELLIGENCE = "03_competitive_intelligence"
    STRATEGIC_OPPORTUNITY = "04_strategic_opportunity"
    BRAND_POSITIONING = "05_brand_positioning_blueprint"
    OFFER_PRODUCT = "06_offer_product_blueprint"
    MARKETING_COMMUNICATION = "07_marketing_communication_blueprint"
    GROWTH_SALES_EXECUTION = "08_growth_sales_execution_plan"


class SourceAccessPolicy(str, Enum):
    AUTHORIZED_PUBLIC = "authorized_public"
    AUTHORIZED_LICENSED = "authorized_licensed"
    FIRST_PARTY_CONSENT = "first_party_consent"
    RESTRICTED_REQUIRES_PERMISSION = "restricted_requires_permission"
    BLOCKED_COMMERCIAL = "blocked_commercial"


class _FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class KnowledgeBaseSpec(_FrozenModel):
    id: KnowledgeBaseId
    name: str
    content_scope: str


class SpecialistRoleSpec(_FrozenModel):
    id: SpecialistRoleId
    title: str
    steps: Tuple[PemeeStep, ...]
    responsibility: str
    forbidden_conclusions: Tuple[str, ...]
    independent_from_generation: bool = False


class DeliverableSpec(_FrozenModel):
    id: DeliverableId
    order: int
    title: str
    summary: str


EPISTEMIC_DISCLAIMER = (
    "O PEMEE e uma sintese metodologica fundamentada em praticas consolidadas, "
    "ainda nao declarada como cientificamente validada; sua eficacia integrada sera "
    "demonstrada progressivamente por aplicacoes reais, auditorias e resultados comerciais."
)

KNOWLEDGE_BASES: Dict[KnowledgeBaseId, KnowledgeBaseSpec] = {
    KnowledgeBaseId.KB01_METHOD: KnowledgeBaseSpec(id=KnowledgeBaseId.KB01_METHOD, name="Method Library", content_scope="Frameworks, teorias, instrumentos, protocolos e limitacoes."),
    KnowledgeBaseId.KB02_RESEARCH: KnowledgeBaseSpec(id=KnowledgeBaseId.KB02_RESEARCH, name="Research Library", content_scope="Estudos academicos, cientificos, institucionais e metodologicos."),
    KnowledgeBaseId.KB03_MARKET: KnowledgeBaseSpec(id=KnowledgeBaseId.KB03_MARKET, name="Market Intelligence", content_scope="Fontes, dados, tendencias e categorias de mercado."),
    KnowledgeBaseId.KB04_CONSUMER: KnowledgeBaseSpec(id=KnowledgeBaseId.KB04_CONSUMER, name="Consumer Intelligence", content_scope="Entrevistas, pesquisas, segmentos, JTBD e voz do cliente."),
    KnowledgeBaseId.KB05_COMPETITIVE: KnowledgeBaseSpec(id=KnowledgeBaseId.KB05_COMPETITIVE, name="Competitive Intelligence", content_scope="Empresas, produtos, concorrentes, precos, anuncios e funis."),
    KnowledgeBaseId.KB06_OFFER: KnowledgeBaseSpec(id=KnowledgeBaseId.KB06_OFFER, name="Offer Intelligence", content_scope="Cartas de vendas, paginas, VSLs, ofertas e mecanismos comerciais."),
    KnowledgeBaseId.KB07_CREATIVE: KnowledgeBaseSpec(id=KnowledgeBaseId.KB07_CREATIVE, name="Creative & Messaging", content_scope="Hooks, argumentos, estruturas narrativas, linhas editoriais e pecas."),
    KnowledgeBaseId.KB08_GROWTH: KnowledgeBaseSpec(id=KnowledgeBaseId.KB08_GROWTH, name="Growth & Learning", content_scope="Campanhas, experimentos, resultados, conversoes e aprendizados autorizados."),
}

SPECIALIST_ROLES: Dict[SpecialistRoleId, SpecialistRoleSpec] = {
    SpecialistRoleId.STRATEGY_RESEARCH_DIRECTOR: SpecialistRoleSpec(
        id=SpecialistRoleId.STRATEGY_RESEARCH_DIRECTOR,
        title="Diretor de Estrategia e Pesquisa",
        steps=(PemeeStep.PESQUISA, PemeeStep.ESTUDO, PemeeStep.MODELAGEM),
        responsibility="Define problema, Research Charter, escopo e decisoes estrategicas.",
        forbidden_conclusions=("Aprovar conclusoes sem lastro em evidencias ou pular Stage Gates.",),
    ),
    SpecialistRoleId.CONSUMER_INTELLIGENCE: SpecialistRoleSpec(
        id=SpecialistRoleId.CONSUMER_INTELLIGENCE,
        title="Especialista em Consumer Intelligence",
        steps=(PemeeStep.PESQUISA, PemeeStep.ESTUDO),
        responsibility="Conduz sintese de clientes, JTBD, segmentos, jornada e entrevistas.",
        forbidden_conclusions=("Criar personas ficticias para preencher lacunas de pesquisa.",),
    ),
    SpecialistRoleId.MARKET_INTELLIGENCE: SpecialistRoleSpec(
        id=SpecialistRoleId.MARKET_INTELLIGENCE,
        title="Especialista em Market Intelligence",
        steps=(PemeeStep.PESQUISA, PemeeStep.ESTUDO),
        responsibility="Analisa economia, categoria, demanda, tendencias e estrutura setorial.",
        forbidden_conclusions=("Tratar Google Trends ou cadastro CNPJ como prova direta de demanda compradora.",),
    ),
    SpecialistRoleId.COMPETITIVE_INTELLIGENCE: SpecialistRoleSpec(
        id=SpecialistRoleId.COMPETITIVE_INTELLIGENCE,
        title="Especialista em Competitive Intelligence",
        steps=(PemeeStep.PESQUISA, PemeeStep.ESTUDO),
        responsibility="Audita concorrencia, alternativas, anuncios, ofertas e funis publicos eticos.",
        forbidden_conclusions=("Inferir lucro ou conversao apenas por persistencia de anuncio ou volume de afiliados.",),
    ),
    SpecialistRoleId.DATA_RESEARCH_SCIENCE: SpecialistRoleSpec(
        id=SpecialistRoleId.DATA_RESEARCH_SCIENCE,
        title="Especialista em Data & Research Science",
        steps=(PemeeStep.PESQUISA, PemeeStep.ESTUDO, PemeeStep.APRENDIZAGEM),
        responsibility="Garante qualidade, amostragem, confiabilidade de codificacao e evidencia.",
        forbidden_conclusions=("Tratar amostra pequena ou netnografia como estatisticamente representativa.",),
    ),
    SpecialistRoleId.BRAND_POSITIONING: SpecialistRoleSpec(
        id=SpecialistRoleId.BRAND_POSITIONING,
        title="Especialista em Brand & Positioning",
        steps=(PemeeStep.MODELAGEM,),
        responsibility="Modela posicionamento competitivo, marca, CEPs e tom de voz.",
        forbidden_conclusions=("Criar promessa de marca sem validar capacidade real de entrega do produto.",),
    ),
    SpecialistRoleId.OFFER_PRODUCT_STRATEGY: SpecialistRoleSpec(
        id=SpecialistRoleId.OFFER_PRODUCT_STRATEGY,
        title="Especialista em Offer & Product Strategy",
        steps=(PemeeStep.MODELAGEM,),
        responsibility="Desenha produto, oferta, preco, mecanismo real e garantias viaveis.",
        forbidden_conclusions=("Inventar mecanismo unico sem diferenciacao real ou garantia sem viabilidade.",),
    ),
    SpecialistRoleId.GROWTH_PERFORMANCE: SpecialistRoleSpec(
        id=SpecialistRoleId.GROWTH_PERFORMANCE,
        title="Especialista em Growth & Performance",
        steps=(PemeeStep.EXECUCAO, PemeeStep.APRENDIZAGEM),
        responsibility="Planeja aquisicao, CRO, campanhas, incrementabilidade e experimentos.",
        forbidden_conclusions=("Escolher canal sem considerar segmento, ticket, ciclo de venda e capacidade.",),
    ),
    SpecialistRoleId.CREATIVE_EDITORIAL: SpecialistRoleSpec(
        id=SpecialistRoleId.CREATIVE_EDITORIAL,
        title="Especialista em Creative & Editorial",
        steps=(PemeeStep.MODELAGEM, PemeeStep.EXECUCAO),
        responsibility="Constroi matriz argumentativa, hooks, linha editorial, copy, VSL e LSL.",
        forbidden_conclusions=("Copiar texto literal do Swipe File ou inventar provas/relatos pessoais.",),
    ),
    SpecialistRoleId.RED_TEAM_AUDITOR: SpecialistRoleSpec(
        id=SpecialistRoleId.RED_TEAM_AUDITOR,
        title="Red Team + Auditor Independente",
        steps=(PemeeStep.ESTUDO, PemeeStep.MODELAGEM, PemeeStep.EXECUCAO),
        responsibility="Procura contradicoes, falhas metodologicas e recomendacoes sem lastro nas fontes originais.",
        forbidden_conclusions=("Aprovar o proprio trabalho ou ocultar evidencias contrarias relevantes.",),
        independent_from_generation=True,
    ),
    SpecialistRoleId.FINAL_EDITOR_DIRECTOR: SpecialistRoleSpec(
        id=SpecialistRoleId.FINAL_EDITOR_DIRECTOR,
        title="Diretor de Estrategia e Editor Final",
        steps=(PemeeStep.MODELAGEM, PemeeStep.EXECUCAO),
        responsibility="Consolida os achados em uma estrategia unica, coerente e executavel.",
        forbidden_conclusions=("Declarar validacao cientifica previa ou publicar recomendacoes com gate reprovado.",),
    ),
}


BLUEPRINT_DELIVERABLES: Tuple[DeliverableSpec, ...] = (
    DeliverableSpec(id=DeliverableId.CONSUMER_INTELLIGENCE, order=1, title="Consumer Intelligence", summary="Segmentos, personas fundamentadas, JTBD, necessidades, gatilhos e objecoes."),
    DeliverableSpec(id=DeliverableId.MARKET_INTELLIGENCE, order=2, title="Market Intelligence", summary="Estrutura de mercado, demanda, tendencias, TAM/SAM/SOM e oportunidades."),
    DeliverableSpec(id=DeliverableId.COMPETITIVE_INTELLIGENCE, order=3, title="Competitive Intelligence", summary="Concorrentes, alternativas, precos, ofertas, funis e experiencia."),
    DeliverableSpec(id=DeliverableId.STRATEGIC_OPPORTUNITY, order=4, title="Strategic Opportunity", summary="SWOT/TOWS, Porter, ERRC, curva de valor e opcoes de diferenciacao."),
    DeliverableSpec(id=DeliverableId.BRAND_POSITIONING, order=5, title="Brand & Positioning Blueprint", summary="Identidade, posicionamento, narrativa, tom de voz e mensagens."),
    DeliverableSpec(id=DeliverableId.OFFER_PRODUCT, order=6, title="Offer & Product Blueprint", summary="Produto, mecanismo, oferta, preco, garantia, entregaveis e condicoes."),
    DeliverableSpec(id=DeliverableId.MARKETING_COMMUNICATION, order=7, title="Marketing & Communication Blueprint", summary="Linha argumentativa, hooks, editorial, campanhas, VSL/LSL e calendario."),
    DeliverableSpec(id=DeliverableId.GROWTH_SALES_EXECUTION, order=8, title="Growth & Sales Execution Plan", summary="Canais, funil, playbooks comerciais, metas, experimentos e medicao."),
)

__all__ = [
    "BLUEPRINT_DELIVERABLES",
    "EPISTEMIC_DISCLAIMER",
    "KNOWLEDGE_BASES",
    "SPECIALIST_ROLES",
    "DeliverableId",
    "DeliverableSpec",
    "ExecutionGateInput",
    "GateEvaluation",
    "KnowledgeBaseId",
    "KnowledgeBaseSpec",
    "KnowledgeState",
    "ModelingGateInput",
    "OfferPerformanceClass",
    "PemeeStep",
    "ResearchGateInput",
    "SourceAccessPolicy",
    "SpecialistRoleId",
    "SpecialistRoleSpec",
    "StudyGateInput",
    "evaluate_execution_gate",
    "evaluate_modeling_gate",
    "evaluate_research_gate",
    "evaluate_study_gate",
]
