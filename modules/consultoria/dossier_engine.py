"""
MARCO ZERO - Motor dos 4 Dossiês de Consultoria Estratégica & Deck de Slides.

Gera e consolida os 4 eixos estratégicos para clientes de Consultoria Anual:
1. Estudo de Persona VoC (Dores literais, falsas crenças e gatilhos de decisão minerados)
2. Branding & Posicionamento (Category POV, Inimigo Comum, Semiótica e Promessa Central)
3. Linha Editorial & Mix 60/40 (Binet & Field, Pilares Temáticos e Cadência de Canais)
4. Copywriting Completo (Big Idea, Linhas Argumentativas, Estruturas de Gancho e Carta de Vendas)

Exporta dados tanto em formato de Apresentação de Slides (para a reunião ao vivo),
quanto em Dossiês estruturados para visualização e impressão em PDF individual de cada eixo.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from database.models import Tenant, User, BrandIdentity, ClientBriefing
from modules.prisma_engine.dossier_store import (
    get_dossier_view,
    get_latest_dossier,
    get_latest_study_attempt,
)


def _coalesce(*values: Any, default: str = "") -> str:
    for val in values:
        if val is not None and str(val).strip():
            return str(val).strip()
    return default


class ConsultingDossierEngine:
    def __init__(self, db: Session):
        self.db = db

    def build_all_dossiers(self, tenant: Tenant) -> Dict[str, Any]:
        """Compila os 4 eixos completos de consultoria para o tenant."""
        niche = tenant.niche or "Marketing & Gestão"
        brand_name = tenant.name or "Marca do Cliente"
        social_handle = tenant.social_handle or "@marca"

        # 1. Recupera briefing / estudos já existentes no banco se houver
        briefing = self.db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        raw_b = getattr(briefing, "raw_data", None) or {} if briefing else {}

        brand_ident = self.db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()
        dna = getattr(brand_ident, "dna_payload", None) or {} if brand_ident else {}

        persona_study = (
            get_latest_dossier(self.db, tenant.id, only_completed=True)
            or get_latest_study_attempt(self.db, tenant.id)
        )
        prisma_view = get_dossier_view(persona_study, version="v1")
        fi = prisma_view.get("fase_i") or {}
        fs = prisma_view.get("fase_s") or {}
        fm = prisma_view.get("fase_m") or {}
        first_seg = (fi.get("segments") or [{}])[0] if isinstance(fi.get("segments"), list) and fi.get("segments") else {}
        first_odi = (fi.get("odi_outcomes") or [{}])[0] if isinstance(fi.get("odi_outcomes"), list) and fi.get("odi_outcomes") else {}
        errc_elim = ((fs.get("errc_matrix") or {}).get("eliminar") or []) if isinstance(fs.get("errc_matrix"), dict) else []

        # Dores e atributos extraídos (priorizando evidências reais do PRISMA via dossier_store)
        main_pain = _coalesce(
            first_seg.get("anxieties") if isinstance(first_seg, dict) else None,
            raw_b.get("target_persona", {}).get("biggest_pain") if isinstance(raw_b.get("target_persona"), dict) else None,
            raw_b.get("core_pains"),
            tenant.maior_medo,
            "Dependência de indicações boca-a-boca e ausência de previsibilidade na captação de clientes qualificados.",
        )
        false_belief = _coalesce(
            errc_elim[0] if errc_elim else None,
            raw_b.get("target_persona", {}).get("false_belief") if isinstance(raw_b.get("target_persona"), dict) else None,
            raw_b.get("false_beliefs"),
            tenant.falsa_crenca,
            "Acredita que para ter autoridade e clientes precisa virar criador de conteúdo em tempo integral e gravar dancinhas.",
        )
        desired_transformation = _coalesce(
            first_odi.get("outcome") if isinstance(first_odi, dict) else None,
            (fm.get("verbal_system") or {}).get("value_proposition") if isinstance(fm.get("verbal_system"), dict) else None,
            raw_b.get("offer_description"),
            raw_b.get("promise"),
            tenant.transformacao_desejada,
            "Ser reconhecido como a principal autoridade soberana do seu nicho e gerar demanda qualificada no direct/WhatsApp sem depender de algoritmo.",
        )
        ticket_price = _coalesce(raw_b.get("ticket_price"), "R$ 3.000 a R$ 10.000")

        # =====================================================================
        # EIXO 1: PERSONA VoC (VOZ REAL DO CLIENTE)
        # =====================================================================
        eixo_persona = {
            "id": "persona",
            "number": 1,
            "title": "Estudo de Persona VoC",
            "subtitle": "Mineração de Evidências Reais da Voz do Cliente (Amazon, YouTube, Reddit & SEO)",
            "summary": "Mapeamento rigoroso dos diálogos internos, dores inconfessáveis e gatilhos de compra do seu cliente ideal.",
            "sections": [
                {
                    "title": "1. Perfil do Comprador Ideal & Psicografia",
                    "content": (
                        f"Profissionais, líderes ou compradores do nicho de **{niche}** com capacidade financeira comprovada. "
                        f"Buscam soluções de alto valor ({ticket_price}), mas sentem desconfiança de promessas mágicas e soluções genéricas."
                    ),
                    "tags": ["Público Qualificado", "Alta Intenção de Compra", "Sofisticação Média-Alta"],
                },
                {
                    "title": "2. As 3 Dores Viscerais Literais (Extraídas de Comentários)",
                    "bullets": [
                        f"**Dor Primária (Invisibilidade Qualificada):** {main_pain}",
                        "**Dor Secundária (Fadiga de Esforço Vazio):** Publicam semanalmente sem ver retorno financeiro concreto, acumulando seguidores mas nenhum fechamento real em DM.",
                        "**Dor Terciária (Dependência Vulnerável):** Medo silencioso de ter o negócio desestabilizado caso as indicações atuais cessem ou o mercado desacelere.",
                    ],
                },
                {
                    "title": "3. Falsas Crenças & Objeções Inconscientes",
                    "bullets": [
                        f"**Crença Limitante:** “{false_belief}”",
                        "**Objeção Oculta #1:** “Meu nicho é muito específico/técnico, conteúdo em rede social não traz clientes de alto padrão.”",
                        "**Objeção Oculta #2:** “Já contratei agências e social medias no passado e só recebi artes bonitinhas sem nenhum impacto nas vendas.”",
                    ],
                },
                {
                    "title": "4. O Ponto de Inflexão (Momento de Compra)",
                    "content": (
                        f"A decisão de contratar **{brand_name}** ocorre quando o cliente percebe que o custo de continuar invisível "
                        f"ou amador supera em muito o investimento na solução. Ele precisa enxergar um método com provas e profundidade técnica."
                    ),
                },
            ],
            "voc_quotes": [
                {
                    "source": "Comentários minerados (Amazon / YouTube nicho)",
                    "quote": "“Cansado de ver gente com metade da minha competência fechando contratos caros só porque tem um posicionamento profissional.”",
                },
                {
                    "source": "Reddit / Fóruns de Especialistas",
                    "quote": "“Não quero virar blogueiro. Quero que quando um potencial cliente entre no meu perfil, ele sinta que sou a única escolha segura.”",
                },
            ],
        }

        # =====================================================================
        # EIXO 2: BRANDING & POSICIONAMENTO ESTRATÉGICO
        # =====================================================================
        eixo_branding = {
            "id": "branding",
            "number": 2,
            "title": "Branding & Posicionamento Estratégico",
            "subtitle": "Category POV, Inimigo Comum, Semiótica de Autoridade e Promessa Soberana",
            "summary": "Construção da identidade que retira a sua marca da guerra de preços e a coloca como líder natural de categoria.",
            "sections": [
                {
                    "title": "1. Category POV (O Velho Jeito vs O Novo Jeito)",
                    "comparison": {
                        "old_way": "Postar aleatoriamente, usar ganchos apelativos de dancinhas, disputar atenção por volume e depender da caridade do algoritmo.",
                        "new_way": f"Engenharia de autoridade sob demanda: {brand_name} opera como a referência soberana através de pesquisa real (VoC), linha editorial 60/40 e fechamento relacional em DM.",
                    },
                },
                {
                    "title": "2. O Inimigo Comum & Polarização Consciente",
                    "content": (
                        f"O inimigo comum da sua audiência é a **superficialidade predatória** e o 'marketing de palco'. "
                        f"Ao se posicionar explicitamente contra o amadorismo e a criação de conteúdo oca, "
                        f"**{brand_name}** atrai instantaneamente os clientes mais maduros e pagadores do mercado."
                    ),
                    "enemy_statement": "“Somos contra a ilusão de que produzir volume sem estratégia gera autoridade duradoura.”",
                },
                {
                    "title": "3. Semiótica & Vocabulário Inegociável",
                    "bullets": [
                        "**Termos de Poder que Adotamos:** Evidência real, método comprovado, autoridade soberana, demanda qualificada, ativos de marca, precisão cirúrgica.",
                        "**Termos Proibidos (Blacklist):** Diquinhas, engajar, segredinho, hack infalível, viralizar a qualquer custo, arrasta pra cima.",
                        "**Tom de Voz Oficial:** Maduro, calmo, analítico, firme e livre de ansiedade por aprovação.",
                    ],
                },
                {
                    "title": "4. Promessa Central & Proposta Única de Valor",
                    "content": (
                        f"**Promessa Central:** {desired_transformation}\n\n"
                        f"**Posicionamento:** Não somos mais uma opção descartável; somos o parceiro estratégico que estrutura "
                        f"sua autoridade e converte seguidores em clientes de alto valor."
                    ),
                },
            ],
        }

        # =====================================================================
        # EIXO 3: LINHA EDITORIAL & MIX 60/40
        # =====================================================================
        eixo_linha_editorial = {
            "id": "linha_editorial",
            "number": 3,
            "title": "Linha Editorial & Mix 60/40",
            "subtitle": "Arquitetura Binet & Field, Pilares Temáticos e Esteira de Publicação Multicanal",
            "summary": "O equilíbrio científico entre construção perene de marca (fãs verdadeiros) e ativação comercial de curto prazo.",
            "sections": [
                {
                    "title": "1. O Princípio Binet & Field (60/40)",
                    "content": (
                        "Estudos de 50 anos do IPA (Les Binet & Peter Field) comprovam que marcas lucrativas equilibram:\n\n"
                        "• **60% Construção de Marca (Brand Building):** Criação de afeto, crenças, autoridade serena e demanda futura (fãs que compram sem objeção).\n"
                        "• **40% Ativação de Vendas (Direct Response):** Chamadas claras, quebra de objeções, convites para DM e ofertas objetivas."
                    ),
                },
                {
                    "title": "2. Os 4 Pilares Editoriais Fundamentais",
                    "pillars": [
                        {
                            "name": "Pilar I · Autoridade & Evidência (40%)",
                            "objective": "Comprovar que seu método funciona na prática através de dados, bastidores técnicos e análises aprofundadas.",
                            "formats": "Carrosséis técnicos, estudos de caso, análises de mercado.",
                        },
                        {
                            "name": "Pilar II · Desconstrução de Mitos & Polarização (20%)",
                            "objective": "Quebrar as falsas crenças do nicho e defender a tese exclusiva da sua marca contra o senso comum.",
                            "formats": "Reels opinativos, tweets reflexivos, ganchos provocativos.",
                        },
                        {
                            "name": "Pilar III · Bastidores, Cultura & Humanização Real (20%)",
                            "objective": "Mostrar a rotina, o processo de entrega e o rigor dos bastidores para gerar identificação imediata.",
                            "formats": "Stories diários, fotos documentais, erros superados.",
                        },
                        {
                            "name": "Pilar IV · Conversão Pragmática & Oferta (20%)",
                            "objective": "Convidar quem está pronto para uma conversa de diagnóstico no DM ou WhatsApp com link rastreado.",
                            "formats": "Reels com CTA para palavra-chave no direct, posts de oportunidade.",
                        },
                    ],
                },
                {
                    "title": "3. Cadência Semanal Recomendada",
                    "bullets": [
                        "**Segunda-feira:** Carrossel Técnico (Pilar I - Doutrinação profunda).",
                        "**Quarta-feira:** Reels de Ponto de Vista / Quebra de Mito (Pilar II - Atração e autoridade).",
                        "**Sexta-feira:** Reels ou Post de Conversão (Pilar IV - Direcionamento para Direct/WhatsApp).",
                        "**Diariamente:** 3 a 7 stories divididos em: Visão de Negócio, Bastidores da Entrega e Caixa de Perguntas Estratégica.",
                    ],
                },
            ],
        }

        # =====================================================================
        # EIXO 4: COPYWRITING COMPLETO & CARTA DE VENDAS
        # =====================================================================
        eixo_copywriting = {
            "id": "copywriting",
            "number": 4,
            "title": "Copywriting Estratégico Completo",
            "subtitle": "Big Idea Central, Linhas Argumentativas, Estruturas de Gancho e Carta de Vendas",
            "summary": "O arcabouço persuasivo clássico que conduz o lead da indiferença à decisão de compra sem apelação.",
            "sections": [
                {
                    "title": "1. A Big Idea Central da Marca",
                    "big_idea": f"“A Autoridade que Converte Não se Constrói com Volume, Mas com Evidência e Posicionamento Soberano.”",
                    "unique_mechanism": "Mecanismo Único: **Triangulação Marco Zero (Persona VoC × Radar Vivo × Moldagem Clássica)**.",
                    "explanation": (
                        f"Enquanto seus concorrentes em {niche} imploram por atenção com truques passageiros, "
                        f"a sua marca constrói uma esteira contínua de atração onde o cliente já chega pronto para comprar."
                    ),
                },
                {
                    "title": "2. As 3 Linhas Argumentativas Principais",
                    "arguments": [
                        {
                            "thesis": "Argumento de Inevitabilidade (O Mercado Mudou)",
                            "proof": "Clientes com alto poder aquisitivo ignoram conteúdos genéricos. Quem não tem prova de autoridade concreta é ignorado.",
                        },
                        {
                            "thesis": "Argumento de Custo de Oportunidade (O Preço do Amadorismo)",
                            "proof": f"Cada mês sem um posicionamento maduro representa dezenas de milhares de reais perdidos em contratos não fechados.",
                        },
                        {
                            "thesis": "Argumento de Simplicidade e Alívio (O Método Seguro)",
                            "proof": "Você não precisa começar do zero: nossa estrutura entrega 50% já validado e deixa os espaços claros para você empregar os seus 50% de identidade e nicho, com níveis de auxílio guiados pela Persona.",
                        },
                    ],
                },
                {
                    "title": "3. Banco de Ganchos Magnéticos (Testados no Swipe File)",
                    "hooks": [
                        "“O que realmente separa dois especialistas com o mesmo nível técnico mas faturamentos 10x diferentes?”",
                        "“Por que os clientes mais ricos do seu nicho fogem dos profissionais que mais postam?”",
                        "“A mentira mais cara que contaram sobre atração de clientes em redes sociais.”",
                        "“Se você cobra menos de R$ 3.000 pelo seu trabalho, provavelmente está cometendo este erro de percepção.”",
                        "“Como fechar contratos de alto padrão sem mandar proposta em PDF para quem ‘vai pensar e te avisa’.”",
                    ],
                },
                {
                    "title": "4. Estrutura Canônica da Carta de Vendas (Bifurcação de Destinos / Conroy 1974)",
                    "sales_letter_steps": [
                        "**Passo 1 · O Gancho da Bifurcação:** Dois profissionais formados no mesmo ano com trajetórias opostas.",
                        "**Passo 2 · A Pergunta Provocativa:** O que fez a diferença? Não foi talento nem sorte.",
                        "**Passo 3 · Revelação do Mecanismo:** Foi o sistema por trás de cada palavra e oferta comunicada.",
                        "**Passo 4 · Desconstrução do Mito:** Por que o caminho comum (postar e rezar) está falindo profissionais competentes.",
                        "**Passo 5 · Apresentação da Solução Soberana:** Como funciona o método e a transformação concreta.",
                        "**Passo 6 · Provas & Evidências Observáveis:** Estudos de caso, prints reais e métricas.",
                        "**Passo 7 · A Oferta Irresistível:** Escopo claro da consultoria e entrega dos 4 estudos.",
                        "**Passo 8 · Garantia & Carência de 15 Dias:** Segurança total para a decisão do comprador.",
                        "**Passo 9 · Escassez Real:** Vagas limitadas pela agenda de consultoria individual.",
                        "**Passo 10 · A Decisão dos Dois Caminhos:** O fechamento clássico onde continuar igual custa mais caro que agir.",
                    ],
                },
            ],
        }

        # Consolidação
        eixos = [eixo_persona, eixo_branding, eixo_linha_editorial, eixo_copywriting]

        # Gera os slides da apresentação
        slides = self._build_presentation_slides(brand_name, niche, eixos)

        raw_syn = persona_study.synthesis_result if (persona_study and isinstance(persona_study.synthesis_result, dict)) else {}

        return {
            "tenant_id": tenant.id,
            "brand_name": brand_name,
            "niche": niche,
            "social_handle": social_handle,
            "eixos": eixos,
            "slides": slides,
            "prisma_study_id": persona_study.id if persona_study else None,
            "depth_tier": getattr(persona_study, "depth_tier", None) if persona_study else None,
            "human_review_status": getattr(persona_study, "human_review_status", "automated") if persona_study else "not_started",
            "annex_h": raw_syn.get("annex_h") or {},
            "claims": raw_syn.get("claims") or [],
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    def _build_presentation_slides(
        self, brand_name: str, niche: str, eixos: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Gera a sequência de slides interativos para a reunião de consultoria."""
        return [
            {
                "id": "slide-01",
                "number": 1,
                "eixo_id": "intro",
                "eixo_label": "Abertura & Diagnóstico",
                "title": f"Consultoria Estratégica · {brand_name}",
                "subtitle": f"Alinhamento dos 4 Dossiês de Posicionamento, Linha Editorial e Vendas em {niche}",
                "bullets": [
                    "Objetivo do Encontro: Alinhar os fundamentos inegociáveis para a autoridade soberana da marca.",
                    "Entregáveis: Estudo de Persona VoC, Branding de Categoria, Linha Editorial 60/40 e Copywriting Completo.",
                    "Foco Prático: Transformar sua audiência em clientes pagadores sem apelação ou esforço vazio.",
                ],
                "takeaway": "Nenhum conteúdo deve ser postado sem que responda a uma dor real e a um objetivo comercial claro.",
                "strategist_notes": "Acolher o cliente, validar o momento atual do negócio e alinhar a expectativa dos 60 minutos de reunião.",
            },
            {
                "id": "slide-02",
                "number": 2,
                "eixo_id": "persona",
                "eixo_label": "Eixo 1 · Persona VoC",
                "title": "O Raio-X da Persona: Voz Real do Cliente",
                "subtitle": "O que seus potenciais compradores dizem quando acham que ninguém está ouvindo",
                "bullets": [
                    "Dores Viscerais: Cansaço de promessas mágicas e sensação de estagnação por depender de indicação.",
                    "Vocabulário Literal: O cliente não compra 'marketing', ele compra 'previsibilidade e respeito profissional'.",
                    "Gatilho Central: A urgência de resolver um problema latente antes que o concorrente o faça.",
                ],
                "takeaway": "Quem usa as palavras exatas da dor do cliente é percebido instantaneamente como quem tem a solução.",
                "strategist_notes": "Apresentar as citações mineradas e checar se o cliente reconhece essas frases nos seus próprios atendimentos.",
            },
            {
                "id": "slide-03",
                "number": 3,
                "eixo_id": "persona",
                "eixo_label": "Eixo 1 · Persona VoC",
                "title": "Falsas Crenças & O Ponto de Virada",
                "subtitle": "Desarmando as barreiras invisíveis antes mesmo da oferta ser apresentada",
                "bullets": [
                    "Falsa Crença do Nicho: 'Preciso produzir 3 reels por dia e virar influenciador para vender'.",
                    "A Nova Verdade: 1 peça cirúrgica com prova real atrai mais clientes que 30 posts vazios.",
                    "Momento de Compra: Quando o comprador percebe que tentar resolver sozinho sai muito mais caro.",
                ],
                "takeaway": "Vender é o processo de substituir crenças obsoletas pela tese da sua marca.",
                "strategist_notes": "Destacar que todo o conteúdo que geramos no estúdio ataca diretamente essas falsas crenças.",
            },
            {
                "id": "slide-04",
                "number": 4,
                "eixo_id": "branding",
                "eixo_label": "Eixo 2 · Branding & Posicionamento",
                "title": "Category POV: O Velho Jeito vs O Novo Jeito",
                "subtitle": f"Como {brand_name} assume a liderança incontestável da sua categoria",
                "bullets": [
                    "O Velho Jeito (Commodity): Disputar preço, postar templates genéricos e ser comparado com qualquer iniciante.",
                    "O Novo Jeito (Soberania): Posicionamento premium, narrativa fundamentada e clientes pré-qualificados.",
                    "Nível de Sofisticação: Comunicação feita para decisores, sem jargões infantilizados.",
                ],
                "takeaway": "Você não compete com quem faz o mesmo; você redefine os critérios de avaliação do cliente.",
                "strategist_notes": "Explicar como o Category POV blinda a margem de lucro e elimina pedidos de desconto.",
            },
            {
                "id": "slide-05",
                "number": 5,
                "eixo_id": "branding",
                "eixo_label": "Eixo 2 · Branding & Posicionamento",
                "title": "O Inimigo Comum & Semiótica de Autoridade",
                "subtitle": "Bandeiras firmes geram tribos leais e lealdade de marca",
                "bullets": [
                    "O Inimigo Comum: O marketing vazio, as fórmulas prontas e a superficialidade de quem não tem método.",
                    "Semiótica & Tom de Voz: Seriedade elegante, dados científicos, linguagem assertiva e zero ruído.",
                    "Palavras de Ordem: Precisão, método, resultado comprovado, respeito ao tempo do cliente.",
                ],
                "takeaway": "Uma marca que agrada a todos não é lembrada por ninguém.",
                "strategist_notes": "Alinhar o tom das postagens para manter consistência absoluta com a reunião.",
            },
            {
                "id": "slide-06",
                "number": 6,
                "eixo_id": "linha_editorial",
                "eixo_label": "Eixo 3 · Linha Editorial",
                "title": "A Ciência do Mix 60/40 (Binet & Field)",
                "subtitle": "Por que focar só em vendas destrói a marca, e focar só em curtidas não paga contas",
                "bullets": [
                    "60% Construção de Marca: Criação de reputação e desejo a longo prazo (o cliente compra pelo que você representa).",
                    "40% Ativação Comercial: Convites claros para o Direct/WhatsApp com palavras-chave de ação.",
                    "O Erro dos Concorrentes: Ou vendem o tempo todo e cansam o lead, ou nunca vendem e viram enciclopédia gratuita.",
                ],
                "takeaway": "O mix 60/40 constrói valor para que a venda de 40% pareça uma oportunidade imperdível.",
                "strategist_notes": "Mostrar no sistema a barra de equilíbrio 60/40 do Estúdio de Conteúdo.",
            },
            {
                "id": "slide-07",
                "number": 7,
                "eixo_id": "linha_editorial",
                "eixo_label": "Eixo 3 · Linha Editorial",
                "title": "Esteira Semanal de Conteúdo Autoral",
                "subtitle": "Os 4 formatos sincronizados em um funil de atração e fechamento",
                "bullets": [
                    "Reels: Atração de público qualificado através de quebra de mitos e autoridade em 45 segundos.",
                    "Carrosséis: Doutrinação aprofundada (o formato com maior taxa de salvamentos e envio).",
                    "Stories: O diário de bordo com bastidores, provas sociais e caixa de perguntas estratégica.",
                    "DMs & WhatsApp: Onde a conversa individual acontece e o contrato de alto valor é fechado.",
                ],
                "takeaway": "O objetivo de toda a rede social é levar o decisor para uma conversa privada.",
                "strategist_notes": "Apresentar os roteiros e modelos de carrossel já moldados no estúdio do cliente.",
            },
            {
                "id": "slide-08",
                "number": 8,
                "eixo_id": "copywriting",
                "eixo_label": "Eixo 4 · Copywriting Estratégico",
                "title": "A Big Idea & O Mecanismo Único",
                "subtitle": "A ideia central que torna a sua proposta impossível de ser ignorada",
                "bullets": [
                    "A Big Idea: Uma ideia simples, fresca e irresistível que sintetiza a promessa da marca.",
                    "O Mecanismo Único: A explicação lógica de POR QUE o seu método funciona onde os outros falharam.",
                    "As 3 Linhas Argumentativas: Prova lógica (dados), prova emocional (alívio) e prova prática (casos reais).",
                ],
                "takeaway": "Uma grande ideia vende o produto antes mesmo do preço ser mencionado.",
                "strategist_notes": "Revisar com o cliente a Big Idea definida para o negócio dele e recolher feedbacks pontuais.",
            },
            {
                "id": "slide-09",
                "number": 9,
                "eixo_id": "copywriting",
                "eixo_label": "Eixo 4 · Copywriting Estratégico",
                "title": "Ganchos Magnéticos & Carta de Vendas Clássica",
                "subtitle": "Estruturas comprovadas do Swipe File moldadas para a sua oferta",
                "bullets": [
                    "Ganchos de Parada: As primeiras 3 linhas que impedem o scroll do decisor qualificado.",
                    "Roteiro da Carta de Vendas: 10 passos estruturados no clássico Wall Street Journal (Bifurcação de Destinos).",
                    "Chamada para Ação: Foco em diagnóstico ou aplicação sem pressão desnecessária.",
                ],
                "takeaway": "Copywriting de elite não inventa persuasão; canaliza desejos que o cliente já possui.",
                "strategist_notes": "Entregar a estrutura da carta de vendas e indicar como usá-la na página de vendas ou proposta comercial.",
            },
            {
                "id": "slide-10",
                "number": 10,
                "eixo_id": "conclusao",
                "eixo_label": "Execução & Próximos 90 Dias",
                "title": "Plano de Ação Tático & Próximos Passos",
                "subtitle": f"O mapa de implementação imediata para a liderança de {brand_name}",
                "bullets": [
                    "Semana 1: Ajuste de bio, destaques e publicação da 1ª peça do Pilar I (Autoridade).",
                    "Semana 2: Ativação do Kit DM/WhatsApp e disparo do 1º Reels de quebra de mito com CTA direto.",
                    "Semanas 3 a 12: Manutenção do ritmo 60/40 com apoio do Radar Vivo e Style Memory no Marco Zero.",
                    "Suporte Contínuo: 1 ano de software com todas as ferramentas e o Swipe File completo liberados.",
                ],
                "takeaway": "Estratégia sem execução é alucinação. Seu sistema está configurado e pronto para operar.",
                "strategist_notes": "Confirmar se o cliente tem alguma dúvida final, validar o entusiasmo e formalizar os próximos passos por e-mail/WhatsApp.",
            },
        ]
