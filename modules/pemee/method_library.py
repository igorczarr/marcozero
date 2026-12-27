"""PEMEE KB-01 — Method Library estruturada e selecao condicional por pergunta de pesquisa."""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple, cast

from pydantic import BaseModel, ConfigDict

from modules.pemee.constitution import PemeeStep
from modules.pemee.method_catalog_ext import build_extended_methods


class MethodDefinition(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    authors: str
    step: PemeeStep
    purpose: str
    origin: str
    foundation: str
    applications: Tuple[str, ...]
    questions_answered: Tuple[str, ...]
    required_data: Tuple[str, ...]
    execution_steps: Tuple[str, ...]
    expected_outputs: Tuple[str, ...]
    limits: str
    usage_risks: str
    references: Tuple[str, ...]
    examples: Tuple[str, ...]
    recommendation_criteria: Tuple[str, ...]
    anti_patterns: Tuple[str, ...]
    question_tags: Tuple[str, ...]
    business_types: Tuple[str, ...] = ("general", "b2b", "b2c", "local", "infoproduct", "saas")


def _m(
    method_id: str,
    name: str,
    authors: str,
    step: PemeeStep,
    purpose: str,
    origin: str,
    foundation: str,
    questions: Tuple[str, ...],
    required_data: Tuple[str, ...],
    limits: str,
    risks: str,
    refs: Tuple[str, ...],
    tags: Tuple[str, ...],
    anti_patterns: Tuple[str, ...],
    business_types: Tuple[str, ...] = ("general", "b2b", "b2c", "local", "infoproduct", "saas"),
    applications: Optional[Tuple[str, ...]] = None,
    execution_steps: Optional[Tuple[str, ...]] = None,
    expected_outputs: Optional[Tuple[str, ...]] = None,
    examples: Optional[Tuple[str, ...]] = None,
    recommendation_criteria: Optional[Tuple[str, ...]] = None,
) -> MethodDefinition:
    return MethodDefinition(
        id=method_id,
        name=name,
        authors=authors,
        step=step,
        purpose=purpose,
        origin=origin,
        foundation=foundation,
        applications=applications or (purpose,),
        questions_answered=questions,
        required_data=required_data,
        execution_steps=execution_steps or ("Definir pergunta.", "Coletar dados pertinentes.", "Sintetizar com rastreabilidade."),
        expected_outputs=expected_outputs or (f"Artefato estruturado de {name}",),
        limits=limits,
        usage_risks=risks,
        references=refs,
        examples=examples or (questions[0],),
        recommendation_criteria=recommendation_criteria or tags,
        anti_patterns=anti_patterns,
        question_tags=tags,
        business_types=business_types,
    )


METHOD_LIBRARY: Dict[str, MethodDefinition] = {
    "jtbd_switch_interview": _m(
        "jtbd_switch_interview",
        "Jobs to Be Done / Switch Interview",
        "Clayton Christensen / Christensen Institute",
        PemeeStep.PESQUISA,
        "Reconstruir acontecimentos reais de compra e as 4 forcas que impulsionam ou resistem a mudanca.",
        "Teoria de inovacao e escolha do consumidor.",
        "Pressao atual, atracao da nova solucao, habitos e ansiedade.",
        ("Por que o cliente contratou um concorrente?", "O que disparou a busca por solucao?"),
        ("interviews", "win_loss"),
        "Depende de memoria do entrevistado e nao mede prevalencia estatistica isoladamente.",
        "Perguntar hipoteses futuras em vez de reconstruir uma compra real.",
        ("Christensen Institute — Jobs to Be Done",),
        ("why_bought", "competitor_switch", "triggers", "objections"),
        ("Tratar desejo hipotetico como comportamento real.",),
    ),
    "odi_adapted": _m(
        "odi_adapted",
        "Outcome-Driven Innovation (Adaptacao Nao-Certificada)",
        "Tony Ulwick / Strategyn (adaptacao proprietaria PEMEE)",
        PemeeStep.ESTUDO,
        "Identificar resultados desejados mal atendidos e oportunidades de inovacao.",
        "Abordagem estruturada baseada em JTBD.",
        "Importancia vs. satisfacao percebida nas solucoes atuais.",
        ("Quais necessidades estao mal atendidas?",),
        ("interviews", "surveys"),
        "O metodo completo ODI e proprietario; esta adaptacao NAO e uma implementacao formal certificada.",
        "Confundir pontuacao qualitativa pequena com validacao estatistica.",
        ("Strategyn — Outcome-Driven Innovation",),
        ("unmet_needs", "innovation_opportunity"),
        ("Apresentar a adaptacao como certificacao ODI oficial.",),
        business_types=("general", "b2b", "saas", "infoproduct"),
    ),
    "blue_ocean_errc": _m(
        "blue_ocean_errc",
        "Blue Ocean Strategy (Strategy Canvas, Six Paths e ERRC)",
        "W. Chan Kim & Renee Mauborgne",
        PemeeStep.ESTUDO,
        "Reconstruir curva de valor, investigar nao-clientes e propor diferenciacao viavel.",
        "Pesquisa estrategica de reconstrucao de mercado.",
        "Fatores de competicao, nao-clientes, Six Paths e matriz ERRC.",
        ("O que o mercado valoriza e como competir diferente?",),
        ("competitors", "offers", "consumer_signals"),
        "ERRC isolado nao cria Oceano Azul; toda proposta exige evidencia, hipotese explicita e viabilidade.",
        "Exercicio de criatividade sem base competitiva nem economia unitaria.",
        ("Blue Ocean Strategy — Kim & Mauborgne",),
        ("differentiation", "value_curve", "blue_ocean"),
        ("Chamar nicho com poucos concorrentes de Oceano Azul sem evidencia.",),
    ),
    "porter_five_forces": _m(
        "porter_five_forces",
        "Cinco Forcas de Porter",
        "Michael E. Porter",
        PemeeStep.ESTUDO,
        "Compreender estrutura competitiva, substitutos e distribuicao de valor no setor.",
        "Economia industrial e estrategia competitiva.",
        "Rivalidade, compradores, fornecedores, substitutos e novos entrantes.",
        ("Como a categoria distribui valor e lucro?",),
        ("market_structure", "competitors"),
        "Exige evidencia documental; nao deve virar classificacao automatica alta/media/baixa.",
        "Preenchimento generico por LLM sem dados reais do setor.",
        ("HBS — The Five Competitive Forces",),
        ("market_structure", "profit_pool", "substitutes"),
        ("Atribuir notas arbitrarias sem fonte documental.",),
        business_types=("general", "b2b", "saas", "local"),
    ),
    "pestel": _m(
        "pestel",
        "Analise PESTEL",
        "Francis Aguilar / literatura de estrategia",
        PemeeStep.ESTUDO,
        "Mapear fatores externos politicos, economicos, sociais, tecnologicos, ambientais e legais.",
        "Monitoramento macroambiental estrategico.",
        "Impacto regulatorio, economico e tecnologico sobre a categoria.",
        ("Quais fatores externos podem alterar o mercado?",),
        ("market_structure", "regulatory_sources"),
        "Util como contexto; nao substitui analise de concorrencia nem comportamento de compra.",
        "Listar tendencias globais sem conexao causal com o cliente.",
        ("Literatura classica de analise macroambiental",),
        ("macro_trends", "regulation", "external_risks"),
        ("Empilhar noticias irrelevantes ao modelo de receita.",),
    ),
    "swot_tows": _m(
        "swot_tows",
        "SWOT / TOWS",
        "Heinz Weihrich (TOWS) + literatura de estrategia",
        PemeeStep.ESTUDO,
        "Cruzar fatores internos e externos evidenciados para gerar alternativas estrategicas.",
        "Planejamento estrategico aplicado.",
        "S/W internos e O/T externos combinados em opcoes SO, WO, ST e WT.",
        ("Quais oportunidades combinam com a capacidade real da empresa?",),
        ("claims", "internal_capacity", "market_structure"),
        "Ferramenta de sintese, nunca metodologia central isolada; cada item precisa de fonte.",
        "SWOT inventada apos leitura superficial de site.",
        ("Weihrich (1982) — The TOWS Matrix",),
        ("strategic_options", "internal_external_fit"),
        ("Preencher SWOT sem vincular itens a evidencias observadas.",),
    ),
    "ideo_hcd": _m(
        "ideo_hcd",
        "Human-Centered Design",
        "IDEO",
        PemeeStep.MODELAGEM,
        "Equilibrar desejabilidade humana, viabilidade economica e viabilidade tecnica.",
        "Design de produtos e servicos centrados nas pessoas.",
        "Observacao, sintese, ideacao, prototipagem e teste.",
        ("Como transformar descobertas em oferta e experiencia testaveis?",),
        ("observations", "internal_capacity"),
        "Nao substitui pesquisa de mercado ou analise financeira formal.",
        "Priorizar experiencia desejavel economicamente inviavel.",
        ("IDEO — Design Thinking",),
        ("service_design", "prototyping", "offer_design"),
        ("Ignorar restricoes operacionais e de margem na modelagem.",),
    ),
    "dunford_positioning": _m(
        "dunford_positioning",
        "Positioning Canvas (Obviously Awesome)",
        "April Dunford",
        PemeeStep.MODELAGEM,
        "Posicionar a solucao a partir das alternativas competitivas reais e capacidades diferenciadas.",
        "Posicionamento de produtos e servicos.",
        "Alternativas, atributos diferenciados, valor, melhor segmento e categoria.",
        ("Qual posicao e mais relevante diante das escolhas reais do comprador?",),
        ("competitors", "segments", "claims"),
        "Depende de alinhamento real com capacidade de entrega e percepcao do cliente.",
        "Definir categoria aspiracional que o comprador nao entende.",
        ("April Dunford — Obviously Awesome",),
        ("positioning", "category", "differentiation"),
        ("Escolher posicionamento ignorando alternativas que o cliente realmente compara.",),
    ),
    "ehrenberg_bass_ceps": _m(
        "ehrenberg_bass_ceps",
        "Category Entry Points & Ativos Distintivos",
        "Byron Sharp / Ehrenberg-Bass Institute",
        PemeeStep.MODELAGEM,
        "Mapear situacoes concretas de compra para disponibilidade mental e codigos de reconhecimento.",
        "Marketing science baseado em dados empiricos de categoria.",
        "Elicitacao e quantificacao de CEPs e ativos distintivos de marca.",
        ("Quais situacoes devem orientar mensagens e conteudos?",),
        ("consumer_signals", "interviews", "surveys"),
        "CEPs ideais exigem elicitacao com compradores e quantificacao posterior.",
        "Tratar temas genericos de editorial como se fossem CEPs validados.",
        ("Ehrenberg-Bass Institute — How Brands Grow",),
        ("ceps", "brand_salience", "messaging", "editorial"),
        ("Inventar CEPs sem ancorar em situacoes reais de compra.",),
    ),
    "binet_field_long_short": _m(
        "binet_field_long_short",
        "The Long and the Short of It (Marca vs. Ativacao)",
        "Les Binet & Peter Field (IPA)",
        PemeeStep.MODELAGEM,
        "Equilibrar construcao de marca de longo prazo e ativacao comercial de curto prazo.",
        "Banco de eficacia publicitaria da IPA.",
        "Horizonte duplo de metricas e investimento adequado ao contexto da categoria.",
        ("Como equilibrar construcao de marca e conversao imediata?",),
        ("internal_metrics", "business_goals"),
        "Nao existe proporcao universal 60/40 aplicavel indistintamente a todas as empresas.",
        "Impor 60/40 fixo como regra rigida em qualquer estagio ou ticket.",
        ("IPA — The Long and the Short of It",),
        ("brand_vs_activation", "budget_allocation", "kpi_design"),
        ("Adotar divisao fixa universal 60/40 sem considerar contexto, ticket e maturidade.",),
    ),
}
METHOD_LIBRARY.update(cast(Dict[str, MethodDefinition], build_extended_methods(_m)))


def select_methods_for_question(
    question_tag: str,
    business_type: str = "general",
    available_data: Optional[Sequence[str]] = None,
) -> List[MethodDefinition]:
    """Seleciona apenas metodos pertinentes a pergunta, tipo de negocio e dados disponiveis."""
    tag = question_tag.strip().lower()
    biz = business_type.strip().lower() or "general"
    data_set = {d.strip().lower() for d in (available_data or []) if d.strip()}

    selected: List[MethodDefinition] = []
    for method in METHOD_LIBRARY.values():
        if tag not in method.question_tags:
            continue
        if biz != "general" and biz not in method.business_types:
            continue
        if data_set and not (set(method.required_data) & data_set):
            continue
        selected.append(method)
    return selected
