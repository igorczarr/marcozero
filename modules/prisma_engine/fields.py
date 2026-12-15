"""
Contrato único do Briefing PRISMA (fonte da verdade para backend e frontend).

Preserva rigorosamente a integridade dos campos do formulário original e do Marco Zero,
elevando o nível estratégico com micro-copy detalhado fundamentado nos frameworks:
- Jobs to Be Done (Christensen) & Outcome-Driven Innovation (Ulwick)
- Netnografia Digital (Kozinets) para extração massiva multi-fonte
- Vantagem Competitiva (Porter) & Estratégia do Oceano Azul (Kim & Mauborgne)
- Disponibilidade Mental & Category Entry Points (Ehrenberg-Bass)
- 5 Níveis de Consciência e Sofisticação de Mercado (Eugene Schwartz)

O frontend renderiza o formulário a partir de `build_schema()`;
`routers/business_memory.py` deriva o rascunho/autosave de `STUDY_FIELDS`.
"""
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


@dataclass(frozen=True)
class BriefingField:
    key: str
    step: int
    required: bool
    label: str
    kind: str = "text"  # text | textarea | select | checkbox
    hint: str = ""
    placeholder: str = ""
    rows: int = 2
    options: Tuple[Tuple[str, str], ...] = ()  # (value, label)
    raw_keys: Tuple[str, ...] = ()  # onde o valor já existe em ClientBriefing.raw_data
    bp_keys: Tuple[str, ...] = ()  # onde já existe em business_profile (Configurações)
    original_v3: str = ""  # rótulo no formulário original para rastreabilidade


BUSINESS_TYPES: Tuple[Tuple[str, str, str, str], ...] = (
    # (value, label, prompt específico do tipo, placeholder)
    ("servico", "Prestador de Serviço Especializado / Consultor",
     "Capacidade de atendimento, horas por cliente, metodologia de entrega e modelo de cobrança.",
     "Ex: 8 horas por cliente/mês, limite de 15 clientes ativos simultâneos, entrega em 4 sprints quinzenais."),
    ("produto", "Produto Físico / Fabricação / E-commerce",
     "Canais de distribuição, controle de estoque, margem bruta, logística e taxa de recompra.",
     "Ex: Vende em loja virtual própria e marketplaces, margem de 45%, recompra a cada 60 dias."),
    ("evento", "Evento / Palestra / Imersão Presencial ou Online",
     "Modelo de inscrição, taxa de comparecimento (show-up), experiência no local e esteira pós-evento.",
     "Ex: Inscrição por landing page, meta de 150 participantes, 70% de comparecimento nas edições anteriores com pitch para mentoria ao final."),
    ("assinatura", "Assinatura / Comunidade / Recorrência (SaaS ou Membresia)",
     "Jornada de onboarding/ativação, taxa de churn mensal, engajamento e retenção média.",
     "Ex: 70% completam a integração nos primeiros 7 dias, cancelamento médio no 4º mês por falta de aplicação prática."),
    ("local", "Negócio Local / Clínica / Estabelecimento Físico",
     "Raio de influência geográfica, concorrência no perímetro urbano e fontes de atração local.",
     "Ex: Atendimento num raio de 10 km, 4 concorrentes diretos no mesmo bairro, 50% chegam por busca no Google Maps e 30% por indicação."),
    ("b2b", "B2B Corporativo (Vendas Complexas para Empresas)",
     "Mapeamento do comprador econômico vs. usuário final, ciclo de decisão e objeções de compliance.",
     "Ex: O decisor final é o Diretor de Operações, mas o RH quem opera; ciclo médio de 45 dias com exigência de proposta técnica customizada."),
    ("saude", "Profissional de Saúde / Bem-Estar / Terapia",
     "Limites éticos de conselho de classe, confidencialidade, acolhimento e comunicação sóbria sem promessas levianas.",
     "Ex: Normas rígidas do conselho vedam sensacionalismo; foco em prevenção, adesão ao tratamento e segurança clínica."),
    ("infoproduto", "Educação Digital / Mentoria / Curso Online",
     "Taxa de conclusão dos módulos, suporte a dúvidas, entregáveis práticos e upsell para formato premium.",
     "Ex: 40% concluem o método nuclear, suporte via comunidade semanal, 25% dos alunos migram para a mentoria individual."),
    ("hibrido", "Híbrido / Portfólio Integrado de Soluções",
     "Quais ofertas geram maior margem de lucro vs. quais geram maior volume e visibilidade de marca.",
     "Ex: Palestras e eventos abrem o funil institucional; consultorias individuais garantem a margem alta de receita."),
)

DEPTH_LEVELS: Tuple[Tuple[str, str, str], ...] = (
    ("essencial", "Essencial · Mineração Focada",
     "Varredura em fontes públicas prioritárias, sinais de busca e mapeamento dos concorrentes diretos. Ideal para ofertas de entrada e serviços ágeis."),
    ("avancado", "Avançado · Análise Competitiva Ampla",
     "Mineração aprofundada multi-fonte (Google Suggest, Reclame Aqui, YouTube, concorrentes e termos correlatos). Recomendado para reformulação de ofertas."),
    ("profundo", "Profundo · Dossiê Estratégico Soberano",
     "Cobertura analítica máxima: mapeamento exaustivo de forças de progresso (JTBD), matriz ERRC completa, 5 níveis de Schwartz e plano de 90 dias."),
)

STEPS: Tuple[Tuple[int, str, str], ...] = (
    (1, "Identificação & Presença de Mercado",
     "Mapeamento dos dados do negócio e de autoridade. Estes dados identificam sua marca e orientam os robôs de extração empírica pública."),
    (2, "Modelo de Negócio, Oferta & Mecanismo Único",
     "A anatomia da sua solução comercial. Quanto mais específico for o seu mecanismo prático, mais autêntico e inimitável será o seu posicionamento."),
    (3, "Objetivos Comerciais & Alavancas",
     "Metas de tração, prazos e restrições inegociáveis. O motor PRISMA conecta a estratégia diretamente aos indicadores de receita e conversão."),
    (4, "O Comprador, Demandas Ocultas & Barreiras",
     "Investigação profunda de Jobs to Be Done e netnografia digital: as dores reais, a hesitação antes do fechamento e o motivo pelo qual outros falharam."),
    (5, "Experiência, Concorrência & Percepção de Marca",
     "Posicionamento competitivo (Porter), Matriz Oceano Azul e Disponibilidade Mental (Ehrenberg-Bass). Como se destacar sem disputar migalhas."),
    (6, "Insumos para a Pesquisa & Extração Massiva",
     "Termos empíricos, palavras-chave e sementes de busca que alimentarão os motores de mineração digital no Google, YouTube e redes."),
)

FIELDS: Tuple[BriefingField, ...] = (
    # ---------------------------------------------------------------- 1. Identificação & Presença de Mercado
    BriefingField(
        "name", 1, True, "Nome do Especialista / Porta-Voz",
        placeholder="Ex: A Nova Moeda (ou seu nome próprio / marca)",
        hint="Quem assina o posicionamento, a autoridade e os conteúdos estratégicos.",
        raw_keys=("project_name",), bp_keys=("brand_name",),
        original_v3="Nome do Especialista / Dono"
    ),
    BriefingField(
        "niche", 1, True, "Nome do Estudo / Nicho de Mercado",
        placeholder="Ex: Palestras Corporativas e Empreendedorismo",
        hint="Defina o nicho como você o compreende. O motor PRISMA testará essa percepção contra o que a demanda real busca.",
        raw_keys=("niche",), bp_keys=("niche",),
        original_v3="Nome do Estudo / Nicho de Mercado"
    ),
    BriefingField(
        "macro_niche_slug", 1, False, "Macro-Nicho Setorial (Pré-Estudo Marco Zero)",
        placeholder="Selecione o Macro-Nicho ou 'Outro'",
        hint="Ativa imediatamente a inteligência pré-estudada do setor para aprofundar o seu Oceano Azul.",
        raw_keys=("macro_niche_slug",), bp_keys=("macro_niche_slug",),
    ),
    BriefingField(
        "subniche_slug", 1, False, "Subnicho Micro de Especialidade",
        placeholder="Selecione o Subnicho ou 'Outro'",
        hint="Recorte micro onde disputamos atenção, margem e mecanismo único.",
        raw_keys=("subniche_slug",), bp_keys=("subniche_slug",),
    ),
    BriefingField(
        "custom_niche_label", 1, False, "Especifique seu Nicho / Subnicho Personalizado (se escolheu 'Outro')",
        placeholder="Ex: Clínica de Tricologia Integrativa e Transplante Capilar Feminino",
        hint="Caso seu subnicho não esteja na lista, o Marco Zero criará e memorizará um Pré-Estudo dedicado para ele.",
        raw_keys=("custom_niche_label",), bp_keys=("custom_niche_label",),
    ),
    BriefingField(
        "social_handle", 1, True, "Instagram do Especialista / Marca",
        placeholder="@usuario",
        hint="Utilizado para investigar vocabulário comunitário, ritos de engajamento e autoridade percebida.",
        raw_keys=("expert_instagram",), bp_keys=("instagram_handle",),
        original_v3="Instagram do Especialista"
    ),
    BriefingField(
        "google_business_name", 1, False, "Nome da Empresa no Google Meu Negócio",
        placeholder="Deixe em branco se a sua operação for 100% digital",
        hint="Usado para extrair avaliações públicas, notas de clientes e reclamações comuns no Google Maps.",
        raw_keys=("google_business_name",),
        original_v3="Nome da Empresa (Google Meu Negócio)"
    ),
    BriefingField(
        "category_service", 1, False, "Categoria nas Palavras do Cliente",
        placeholder="Ex: Evento presencial sobre novas tendências econômicas para empreendedores",
        hint="Como alguém que nunca ouviu falar de você pesquisaria a sua solução no Google?",
        raw_keys=("category_service",)
    ),
    BriefingField(
        "geo_scope", 1, False, "Abrangência Geográfica de Atuação",
        placeholder="Ex: Nacional (online) · Florianópolis e Grande Região · Brasil e Portugal",
        hint="Define os filtros territoriais de relevância na extração de tendências.",
        raw_keys=("city_state",), bp_keys=("city_state",)
    ),
    BriefingField(
        "website_url", 1, False, "Site Principal, Landing Page ou Link da Bio",
        placeholder="https://suapagina.com.br",
        hint="Página onde sua oferta atual, depoimentos ou inscrições estão hospedados.",
        raw_keys=("website_url",), bp_keys=("website_url",)
    ),

    # ---------------------------------------------------------------- 2. Modelo de Negócio, Oferta & Mecanismo Único
    BriefingField(
        "business_type", 2, True, "Tipo de Negócio", kind="select",
        options=tuple((v, lbl) for v, lbl, _, _ in BUSINESS_TYPES),
        hint="Escolha o modelo principal para calibrar os indicadores de conversão e atrito de compra.",
        raw_keys=("business_type",),
        original_v3="Tipo de Negócio"
    ),
    BriefingField(
        "promise", 2, True, "Descrição da Oferta / Produto (Promessa Nuclear)", kind="textarea", rows=3,
        placeholder="Ex: Palestra presencial demonstrando como a Economia da Solidão impacta os negócios no século atual e como se blindar contra transformações de mercado.",
        hint="Descreva o que é entregue, qual dor imediata resolve e qual transformação prática o comprador adquire.",
        raw_keys=("problem_solved",), bp_keys=("core_promise",),
        original_v3="Descrição da Oferta / Produto"
    ),
    BriefingField(
        "ticket_price", 2, False, "Ticket / Faixa de Preço",
        placeholder="Ex: Gratuita (com upsell) · R$ 2.500 a R$ 8.000 · R$ 350 / ingresso",
        hint="O valor comercial define o grau de sofisticação, risco percebido e tempo de decisão do comprador.",
        raw_keys=("ticket_price",), bp_keys=("flagship_price", "avg_ticket"),
        original_v3="Ticket / Faixa de Preço"
    ),
    BriefingField(
        "differentiation", 2, True, "Mecanismo Único / Diferencial Concreto", kind="textarea", rows=3,
        placeholder="Ex: Aplicação de dados comportamentais em tempo real, sem teorias acadêmicas vazias, permitindo que o participante saia com um plano de adaptação imediato.",
        hint="O que torna seu MÉTODO diferente? Fuja de clichês vazios ('atendimento com amor', 'exclusivo'). Explique a engrenagem real.",
        raw_keys=("differentiation",), bp_keys=("unique_mechanism",),
        original_v3="Mecanismo Único / Diferencial"
    ),
    BriefingField(
        "deliverables_process", 2, False, "Como Funciona a Entrega (Etapas da Jornada)",
        kind="textarea", rows=2,
        placeholder="Ex: 1) Boas-vindas e credenciamento; 2) Conteúdo imersivo de 3 horas com dinâmicas de aplicação; 3) Acesso a material complementar digital.",
        hint="O passo a passo vivenciado pelo comprador do momento em que fecha até a conclusão.",
        raw_keys=("deliverables_process",), bp_keys=("deliverables",)
    ),
    BriefingField(
        "capacity_info", 2, False, "Capacidade Operacional & Ocupação Atual",
        placeholder="Ex: 150 vagas no auditório · 30 atendimentos mensais com 60% de ocupação",
        hint="Permite que a estratégia calcule a urgência real de preenchimento de agenda ou vagas.",
        raw_keys=("capacity_info",)
    ),
    BriefingField(
        "type_specific_notes", 2, False, "Particularidades Operacionais do seu Modelo",
        kind="textarea", rows=2,
        hint="Especificidades que afetam sua entrega, margem ou relacionamento com o cliente.",
        raw_keys=("type_specific_notes",)
    ),

    # ---------------------------------------------------------------- 3. Objetivos Comerciais & Alavancas
    BriefingField(
        "goal_short_term", 3, True, "Objetivo de Curto Prazo (3 a 6 meses)", kind="textarea", rows=2,
        placeholder="Ex: Vender 150 vagas e lotar a edição deste semestre com clientes de alto perfil.",
        hint="Meta quantitativa tangível que direcionará as mensagens de conversão imediata.",
        raw_keys=("goal_short_term", "goal_short"),
        original_v3="Curto Prazo (3 a 6 meses)"
    ),
    BriefingField(
        "goal_long_term", 3, False, "Objetivo de Médio e Longo Prazo (1 a 3 anos)", kind="textarea", rows=2,
        placeholder="Ex: Tornar-se o evento de referência em economia comportamental no estado e lançar um circuito anual.",
        hint="Consolidação de marca, equity e expansão de mercado.",
        raw_keys=("goal_long_term",),
        original_v3="Médio e Longo Prazo (1 a 3 anos)"
    ),
    BriefingField(
        "primary_goal_30d", 3, False, "Meta Imediata (Próximos 30 Dias)",
        placeholder="Ex: Abrir inscrições e conquistar os primeiros 40 inscritos qualificados.",
        hint="Ação que precisa de validação e tração imediata no curto prazo.",
        raw_keys=("goal_short",)
    ),
    BriefingField(
        "success_metric", 3, False, "Indicador Soberano de Sucesso (KPI Real)",
        placeholder="Ex: 150 inscritos confirmados com 75% de taxa de presença presencial.",
        hint="Prefira métricas que colocam dinheiro no caixa ou geram clientes reais, não curtidas ou seguidores.",
        raw_keys=("success_metric",)
    ),
    BriefingField(
        "constraints", 3, False, "Restrições e Limites Inegociáveis", kind="textarea", rows=2,
        placeholder="Ex: Não fazemos promessas sensacionalistas de enriquecimento fácil; tempo do especialista limitado a 1 evento por mês.",
        hint="O que você NÃO aceita comprometer em nome do crescimento comercial.",
        raw_keys=("constraints",)
    ),

    # ---------------------------------------------------------------- 4. O Comprador, Demandas Ocultas & Barreiras (JTBD)
    BriefingField(
        "audience_size", 4, False, "Tamanho Atual da Audiência & Base de Clientes",
        placeholder="Ex: 1.000 seguidores no Instagram / 30 clientes ativos por mês / lista de 250 e-mails",
        hint="Audiência sem conversão não sustenta negócios; informe a base e a taxa de clientes reais.",
        raw_keys=("audience_size",),
        original_v3="Tamanho Atual da Audiência / Base de Clientes"
    ),
    BriefingField(
        "target_persona", 4, True, "Perfil do Cliente Ideal (Hipótese de Demanda - JTBD)", kind="textarea", rows=2,
        placeholder="Ex: Universitários, microempreendedores e profissionais autônomos que sentem medo da obsolescência econômica.",
        hint="Qual progresso a pessoa tenta alcançar quando procura você? Qual o momento de vida dela?",
        raw_keys=("buyer_occupation",), bp_keys=("target_buyer_role",),
        original_v3="Perfil do Cliente Ideal (Hipótese atual)"
    ),
    BriefingField(
        "core_pains", 4, True, "Objeção Principal (O que dizem antes de desistir)", kind="textarea", rows=2,
        placeholder="Ex: 'Não tenho tempo para ir', 'acho que isso é falácia/conversa fiada de internet', 'já fiz outros cursos e nada mudou'.",
        hint="A desculpa ou medo que o potencial comprador expressa no momento de decidir. O estudo desmontará essa barreira com argumentos de Schwartz.",
        raw_keys=("voice_objections",), bp_keys=("core_pain",),
        original_v3="Objeção Principal (O que eles dizem antes de desistir)"
    ),
    BriefingField(
        "voice_common_question", 4, False, "Pergunta Mais Repetida pelos Interessados",
        placeholder="Ex: 'Esse conteúdo serve para quem está começando do zero?' ou 'Quanto tempo dura?'",
        hint="Dúvidas recorrentes revelam onde a comunicação atual está falhando em gerar clareza.",
        raw_keys=("voice_common_question",)
    ),
    BriefingField(
        "best_clients", 4, False, "Perfil dos Seus Melhores Clientes Históricos", kind="textarea", rows=2,
        placeholder="Ex: Donos de pequenos negócios que já faturam e aplicaram o método no mesmo dia, trazendo resultados rápidos.",
        hint="Quem são os clientes com maior satisfação e menor atrito de fechamento? O que têm em comum?",
        raw_keys=("best_clients",)
    ),
    BriefingField(
        "lost_deals", 4, False, "Vendas Perdidas Recentes (Por que não fecharam?)", kind="textarea", rows=2,
        placeholder="Ex: Pessoas que acharam o horário ruim, não confiaram na autoridade por falta de depoimentos públicos, ou acharam muito avançado.",
        hint="Analise os casos em que o cliente quase comprou mas recuou no último instante.",
        raw_keys=("lost_deals",)
    ),

    # ---------------------------------------------------------------- 5. Experiência, Concorrência & Percepção de Marca
    BriefingField(
        "proof_points", 5, False, "Resultados, Provas Concretas e Credenciais",
        kind="textarea", rows=2,
        placeholder="Ex: Mais de 500 profissionais já treinados, casos reais de faturamento duplicado, 8 anos de experiência no mercado corporativo.",
        hint="Fatos inquestionáveis que sustentam sua promessa comercial perante o ceticismo do mercado.",
        raw_keys=("proof_points",)
    ),
    BriefingField(
        "friction_points", 5, False, "Pontos de Atrito na Jornada Atual do Cliente",
        kind="textarea", rows=2,
        placeholder="Ex: Dificuldade em preencher o formulário de inscrição, falta de lembretes antes do evento, atraso nas respostas do WhatsApp.",
        hint="Onde a experiência atual causa desistência involuntária?",
        raw_keys=("friction_points",)
    ),
    BriefingField(
        "competitor_1", 5, False, "Concorrentes Diretos e Perfis de Referência",
        kind="textarea", rows=2,
        placeholder="Ex: @concorrente1, Evento X de Negócios, Consultoria Alfa (nomes, perfis ou sites)",
        hint="Quem mais disputa a atenção e o bolso do seu público-alvo?",
        raw_keys=("competitor_1",)
    ),
    BriefingField(
        "competitors_alt", 5, False, "Alternativas e Substitutos (Não-Clientes)",
        kind="textarea", rows=2,
        placeholder="Ex: O cliente assiste vídeos soltos no YouTube, lê livros por conta própria ou simplesmente não faz nada esperando a crise passar.",
        hint="O que seu cliente faz se NÃO contratar ninguém? A inércia costuma ser o maior concorrente.",
        raw_keys=("competitors_alt",)
    ),
    BriefingField(
        "brand_perception_want", 5, False, "3 Atributos pelos Quais Quer Ser Reconhecido",
        placeholder="Ex: Rigor técnico, clareza cirúrgica e visão prática de futuro",
        hint="Qual impressão memorável você quer deixar na mente do comprador (Disponibilidade Mental de Ehrenberg-Bass)?",
        raw_keys=("brand_perception_want", "adjectives_want")
    ),
    BriefingField(
        "brand_perception_avoid", 5, False, "Associações e Estereótipos a Evitar Abusivamente",
        placeholder="Ex: Guru de palco, promessas vazias de faturamento fácil, arrogância, conteúdo superficial",
        hint="O que você abomina no mercado e jamais quer que seja associado à sua marca.",
        raw_keys=("brand_perception_avoid", "adjectives_avoid")
    ),
    BriefingField(
        "tone_of_voice", 5, False, "Tom de Voz Predominante",
        placeholder="Ex: Sóbrio, provocador, didático e acolhedor (evitar tons estridentes)",
        hint="O estilo verbal que guiará os roteiros, copies e anúncios gerados.",
        raw_keys=("current_tone",), bp_keys=("tone_of_voice",)
    ),

    # ---------------------------------------------------------------- 6. Insumos para a Pesquisa & Extração Massiva
    BriefingField(
        "keywords", 6, False, "Palavras-Chave e Sinais de Busca Empíricos", kind="textarea", rows=3,
        placeholder="Ex: como atrair clientes para minha loja, como lotar minha agenda, como empreender em 2026, técnicas para atrair clientes, economia da solidão",
        hint="Termos, dores e perguntas que seu público digita no Google e YouTube. O motor PRISMA usará estes termos para minerar comentários, sugestões e concorrentes. Separe por vírgulas.",
        raw_keys=("keywords",),
        original_v3="Palavras-Chave (Keywords)"
    ),
    BriefingField(
        "reference_links", 6, False, "Links de Apoio, Artigos e Vídeos Relevantes", kind="textarea", rows=2,
        placeholder="Ex: https://youtube.com/watch?v=... · https://concorrente.com/artigo · https://meuevento.com.br (um link por linha)",
        hint="Materiais com grande engajamento de comentários e discussões no seu nicho.",
        raw_keys=("reference_links",)
    ),
    BriefingField(
        "research_depth", 6, False, "Profundidade da Pesquisa PRISMA", kind="select",
        options=tuple((v, lbl) for v, lbl, _ in DEPTH_LEVELS),
        hint="Nível de abrangência da coleta empírica e dos desdobramentos de posicionamento.",
        raw_keys=("research_depth",)
    ),
    BriefingField(
        "data_authorization", 6, True, "Autorização para Mineração Pública Agregada", kind="checkbox",
        hint="Autorizo expressamente a coleta pública e agregada de dados de mercado para fins exclusivos de pesquisa estratégica, respeitando a privacidade de indivíduos (LGPD).",
        raw_keys=("data_authorization",)
    ),
)

STEP_COUNT = len(STEPS)
FIELD_KEYS = tuple(f.key for f in FIELDS)
FIELD_BY_KEY: Dict[str, BriefingField] = {f.key: f for f in FIELDS}
REQUIRED_KEYS = tuple(f.key for f in FIELDS if f.required)

# Formato consumido por routers/business_memory.py
STUDY_FIELDS: List[Tuple[str, int, bool, List[str], List[str]]] = [
    (f.key, f.step, f.required, list(f.raw_keys), list(f.bp_keys)) for f in FIELDS
]

AUTHORIZED_VALUES = {"sim", "true", "1", "on", "yes", "autorizo"}


def is_authorized(value: Any) -> bool:
    return str(value or "").strip().lower() in AUTHORIZED_VALUES


def build_schema() -> Dict[str, Any]:
    """Esquema serializável para o frontend renderizar o formulário modular soberano."""
    steps = []
    for number, title, intro in STEPS:
        steps.append({
            "step": number,
            "title": title,
            "intro": intro,
            "fields": [
                {
                    "key": f.key,
                    "label": f.label,
                    "kind": f.kind,
                    "required": f.required,
                    "hint": f.hint,
                    "placeholder": f.placeholder,
                    "rows": f.rows,
                    "options": [{"value": v, "label": lbl} for v, lbl in f.options],
                    "depends_on_type_prompt": f.key == "type_specific_notes",
                }
                for f in FIELDS
                if f.step == number
            ],
        })
    return {
        "method": "PRISMA",
        "version": "1.0",
        "steps": steps,
        "business_types": [
            {"value": v, "label": lbl, "type_specific_prompt": prompt, "type_specific_placeholder": ph}
            for v, lbl, prompt, ph in BUSINESS_TYPES
        ],
        "depth_levels": [{"value": v, "label": lbl, "description": d} for v, lbl, d in DEPTH_LEVELS],
    }


def type_specific_prompt(business_type: str) -> Tuple[str, str]:
    for value, _label, prompt, placeholder in BUSINESS_TYPES:
        if value == business_type:
            return prompt, placeholder
    return "", ""
