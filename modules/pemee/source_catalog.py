"""PEMEE — Catalogo permanente de fontes autorizadas, limites metodologicos e compliance."""
from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel, ConfigDict

from modules.pemee.constitution import SourceAccessPolicy


class SourceCatalogEntry(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    category: str
    access_policy: SourceAccessPolicy
    funnel_surfaces: List[str]
    useful_for: str
    methodological_limits: str
    compliance_notes: str


def _s(
    source_id: str,
    name: str,
    category: str,
    policy: SourceAccessPolicy,
    useful_for: str,
    limits: str,
    compliance: str,
    funnel_surfaces: List[str] | None = None,
) -> SourceCatalogEntry:
    return SourceCatalogEntry(
        id=source_id,
        name=name,
        category=category,
        access_policy=policy,
        funnel_surfaces=funnel_surfaces or [],
        useful_for=useful_for,
        methodological_limits=limits,
        compliance_notes=compliance,
    )


SOURCE_CATALOG: Dict[str, SourceCatalogEntry] = {
    "ibge_cempre": _s(
        "ibge_cempre", "IBGE — CEMPRE", "brazil_public", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Universo de empresas formais, unidades locais, atividade economica, porte e distribuicao geografica.",
        "Atualizacao anual; nao representa isoladamente demanda especifica por um servico.",
        "Dados publicos oficiais IBGE com citacao de fonte e ano.",
    ),
    "receita_cnpj": _s(
        "receita_cnpj", "Receita Federal — Dados Abertos CNPJ", "brazil_public", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Cadastro empresarial, natureza juridica, CNAE e localizacao.",
        "Ajuda a dimensionar base de empresas, mas nao demonstra intencao de compra.",
        "Bases publicas abertas; evitar uso indevido de dados pessoais de socios (LGPD).",
    ),
    "rais": _s(
        "rais", "RAIS", "brazil_public", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Estabelecimentos, emprego, ocupacoes e atividade economica.",
        "Defasagem de publicacao; proxy estrutural de oferta/emprego, nao demanda direta.",
        "Dados publicos agregados governamentais.",
    ),
    "consumidor_gov_br": _s(
        "consumidor_gov_br", "Consumidor.gov.br", "brazil_public", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Reclamacoes, assuntos, resolucoes e indicadores de atendimento no Brasil.",
        "Canal especifico de reclamacoes; nao representa estatisticamente todos os clientes.",
        "Dados abertos; preservar contexto e pseudonimizar identificadores.",
        ["reviews", "atendimento_publico"],
    ),
    "sebrae": _s(
        "sebrae", "Sebrae", "brazil_public", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Estudos, relatorios, orientacao empresarial e panorama de pequenos negocios.",
        "Recortes metodologicos variam por estudo; conferir data e universo.",
        "Consulta publica e citacao institucional.",
    ),
    "google_trends": _s(
        "google_trends", "Google Trends", "digital_intel", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Interesse relativo em pesquisas ao longo do tempo e por regiao.",
        "Dados normalizados; nao mede tamanho absoluto de mercado nem intencao de compra.",
        "Uso publico respeitando limites de requisicao.",
    ),
    "google_search_console": _s(
        "google_search_console", "Google Search Console", "first_party", SourceAccessPolicy.FIRST_PARTY_CONSENT,
        "Consultas, impressoes, cliques e desempenho organico real do proprio cliente.",
        "Cobre apenas o dominio conectado e buscas organicas Google.",
        "Somente com autorizacao OAuth/primeira parte do cliente.",
    ),
    "meta_ad_library": _s(
        "meta_ad_library", "Meta Ad Library", "ads_creative", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Anuncios ativos, criativos, promessas, formatos e anunciantes no Facebook/Instagram.",
        "Historico varia por categoria/regiao; duracao de anuncio nao prova conversao.",
        "Consulta publica oficial respeitando termos da plataforma.",
        ["anuncios", "hooks", "landing_pages"],
    ),
    "tiktok_creative_center": _s(
        "tiktok_creative_center", "TikTok Creative Center", "ads_creative", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Anuncios selecionados por regiao, setor, objetivo e padroes criativos.",
        "Top Ads e curado e nao representa todo o universo de anuncios do TikTok.",
        "Consulta publica sem contorno de autenticacao ou rate limits.",
        ["anuncios", "hooks", "criativos"],
    ),
    "google_ads_transparency": _s(
        "google_ads_transparency", "Google Ads Transparency Center", "ads_creative", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Anuncios de anunciantes verificados em produtos Google (ate 1 ano pos-veiculacao).",
        "Exibe apenas anunciantes verificados; ausencia nao prova falta de trafego pago.",
        "Consulta publica oficial.",
        ["anuncios", "landing_pages"],
    ),
    "clickbank": _s(
        "clickbank", "ClickBank Marketplace", "offer_marketplace", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Sinais de ofertas, CVR inicial de afiliados, EPC, comissao media e Gravity.",
        "Comissao media e ganho de afiliado, nao faturamento nem margem do produtor.",
        "Leitura publica respeitando termos; classificar como PLATFORM_SIGNAL.",
        ["ofertas", "paginas_vendas", "vsl_lsl", "checkout_publico", "materiais_afiliados"],
    ),
    "hotmart": _s(
        "hotmart", "Hotmart Marketplace", "offer_marketplace", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Temperatura, avaliacoes, comissoes, formatos e materiais publicos de promocao.",
        "Temperatura alta pode refletir mais afiliados competindo, nao rentabilidade liquida.",
        "Leitura publica respeitando termos; classificar como PLATFORM_SIGNAL.",
        ["ofertas", "paginas_vendas", "checkout_publico", "materiais_afiliados", "reviews"],
    ),
    "similarweb": _s(
        "similarweb", "Similarweb", "digital_intel", SourceAccessPolicy.AUTHORIZED_LICENSED,
        "Estimativas de trafego, canais e comportamento digital de dominios.",
        "Estimativas com maior erro em sites pequenos; nao equivale a analytics real.",
        "Uso conforme licenca contratada.",
        ["site", "canais"],
    ),
    "semrush": _s(
        "semrush", "Semrush", "digital_intel", SourceAccessPolicy.AUTHORIZED_LICENSED,
        "Palavras-chave, concorrentes organicos, anuncios, backlinks e visibilidade.",
        "Metricas modeladas/estimadas; validar contra Search Console quando disponivel.",
        "Uso conforme licenca contratada.",
        ["site", "seo", "anuncios"],
    ),
    "ahrefs": _s(
        "ahrefs", "Ahrefs", "digital_intel", SourceAccessPolicy.AUTHORIZED_LICENSED,
        "Busca organica, palavras-chave e analise de backlinks.",
        "Volume de busca estimado; varia por pais e sazonabilidade.",
        "Uso conforme licenca contratada.",
        ["site", "seo"],
    ),
    "sparktoro": _s(
        "sparktoro", "SparkToro", "digital_intel", SourceAccessPolicy.AUTHORIZED_LICENSED,
        "Descoberta de fontes, influenciadores e ambientes de consumo de conteudo.",
        "Baseado em paineis/sinais publicos; menor cobertura em micronichos locais.",
        "Uso conforme licenca contratada.",
        ["redes_sociais", "canais"],
    ),
    "openalex": _s(
        "openalex", "OpenAlex", "academic", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Metadados de artigos cientificos, citacoes, autores e areas de pesquisa.",
        "Qualidade metodologica deve ser avaliada por artigo individual.",
        "API/base aberta com atribuicao adequada.",
    ),
    "crossref": _s(
        "crossref", "Crossref", "academic", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "API publica para metadados bibliograficos e DOIs.",
        "Metadados apenas; nao substitui leitura do metodo e limitacoes do estudo.",
        "API publica respeitando polite pool e atribuicao.",
    ),
    "semantic_scholar": _s(
        "semantic_scholar", "Semantic Scholar", "academic", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Dados de artigos, abstracts, autores e grafo de citacoes.",
        "Nem todo estudo indexado passou por revisao por pares rigorosa.",
        "Uso conforme termos da API publica.",
    ),
    "scielo": _s(
        "scielo", "SciELO", "academic", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Literatura cientifica revisada por pares da America Latina e Brasil.",
        "Cobertura forte regional; complementar com bases internacionais.",
        "Acesso aberto com citacao bibliografica.",
    ),
    "capes_periodicos": _s(
        "capes_periodicos", "Portal de Periodicos CAPES", "academic", SourceAccessPolicy.RESTRICTED_REQUIRES_PERMISSION,
        "Acesso a periodicos academicos e revisoes sistematicas licenciadas.",
        "Acesso depende de credencial/instituicao autorizada.",
        "Proibido redistribuir artigos protegidos; usar apenas citacao e sintese.",
    ),
    "google_scholar": _s(
        "google_scholar", "Google Scholar", "academic", SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Descoberta exploratoria de artigos academicos, teses e citacoes.",
        "Sem API oficial estavel; nao e base exaustiva para revisao sistematica.",
        "Consulta manual/respeitosa sem burlar protecoes anti-bot.",
    ),
    "reddit_data_api": _s(
        "reddit_data_api", "Reddit Data API", "community", SourceAccessPolicy.BLOCKED_COMMERCIAL,
        "Discussoes publicas e comunidades tematicas.",
        "Amostra enviesada para usuarios ativos da plataforma.",
        "Politica restringe uso comercial e treinamento de modelos sem permissao expressa.",
        ["comentarios", "comunidades"],
    ),
    "client_first_party_crm": _s(
        "client_first_party_crm", "Dados de Primeira Parte do Cliente (CRM/Vendas/Atendimento)", "first_party",
        SourceAccessPolicy.FIRST_PARTY_CONSENT,
        "Vendas ganhas/perdidas, propostas, conversas, churn, ticket e recorrencia reais.",
        "Qualidade limitada por cobertura e disciplina de preenchimento do cliente.",
        "Somente com contrato/autorizacao do cliente e pseudonimizacao LGPD.",
        ["crm", "vendas", "atendimento"],
    ),
    "competitor_public_web": _s(
        "competitor_public_web", "Site / Landing Page Publica de Concorrente", "competitive_web",
        SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Estrutura publica de posicionamento, ofertas, precos, promessas, CTAs, garantias e links de funil.",
        "Retrata apenas a superficie publica capturada na data; nao prova taxa de conversao nem receita.",
        "Respeitar robots.txt e termos; proibido burlar login, paywall ou CAPTCHA (SCIP/LGPD).",
        ["site", "landing_pages", "paginas_vendas", "checkout_publico", "vsl_lsl"],
    ),
    "authorized_funnel_material": _s(
        "authorized_funnel_material", "Material de Funil Autorizado (E-mail/VSL/Anuncio Arquivado)", "funnel_material",
        SourceAccessPolicy.FIRST_PARTY_CONSENT,
        "Sequencias de e-mail, transcricoes de VSL/LSL, anuncios e materiais de funil fornecidos com autorizacao.",
        "Material pode representar recorte temporal especifico; persistencia nao prova lucro ou conversao.",
        "Somente com consentimento/origem licita registrada e pseudonimizacao LGPD quando aplicavel.",
        ["emails_autorizados", "vsl_lsl", "anuncios", "paginas_vendas", "materiais_afiliados"],
    ),
    "primary_human_research": _s(
        "primary_human_research", "Pesquisa Primaria Humana (Entrevistas/JTBD/Surveys/Win-Loss)", "primary_research",
        SourceAccessPolicy.FIRST_PARTY_CONSENT,
        "Motivacoes, gatilhos, objecoes, criterios de escolha e relatos reais de clientes/nao-clientes.",
        "Suficiencia depende de poder de informacao ou tamanho/desenho amostral; nao generalizar alem do recorte.",
        "Consentimento informado LGPD obrigatorio e pseudonimizacao de participantes.",
        ["entrevistas", "pesquisa_quantitativa", "win_loss"],
    ),
    "youtube_public_voc": _s(
        "youtube_public_voc", "YouTube — Comentarios e Transcricoes Publicas (VoC)", "social_voc",
        SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Vocabulario real, dores, frustracoes e objecoes publicas em videos B2B/marketing via API oficial.",
        "Amostra autosselecionada; util para VoC/dores, nao representa decisores B2B nem prova WTP.",
        "YouTube Data API v3 oficial (YOUTUBE_API_KEY) + pseudonimizacao LGPD obrigatoria de autores.",
        ["comentarios", "transcricoes", "comunidades"],
    ),
    "public_reviews_voc": _s(
        "public_reviews_voc", "Avaliacoes e Reclamacoes Publicas (VoC)", "social_voc",
        SourceAccessPolicy.AUTHORIZED_PUBLIC,
        "Avaliacoes e reclamacoes publicas abertas complementando consumidor_gov_br.",
        "Vies de extremos (muito satisfeitos/insatisfeitos); nao representa todo o universo comprador.",
        "Coleta publica respeitando robots.txt, sem bypass anti-bot/login e com pseudonimizacao LGPD.",
        ["reviews", "comentarios"],
    ),
    "x_social_licensed": _s(
        "x_social_licensed", "X (Twitter) — Discussoes Publicas (Licenciado)", "social_voc",
        SourceAccessPolicy.AUTHORIZED_LICENSED,
        "Discussoes publicas, dores e objecoes no X via API oficial ou provedor licenciado (APIFY_TOKEN).",
        "Vies de usuarios ativos/vocalizadores no X; nao representa decisores B2B nem prova WTP.",
        "Exige licenca/token ativo (APIFY_TOKEN/API oficial); proibido login burner; pseudonimizacao LGPD.",
        ["comentarios", "comunidades"],
    ),
    "instagram_social_licensed": _s(
        "instagram_social_licensed", "Instagram — Legendas e Comentarios Publicos (Licenciado)", "social_voc",
        SourceAccessPolicy.AUTHORIZED_LICENSED,
        "Legendas e comentarios publicos do Instagram via provedor licenciado (APIFY_TOKEN).",
        "Amostra enviesada para audiencia engajada em rede social; nao comprova vendas ou margem.",
        "Exige licenca/token ativo (APIFY_TOKEN); sem contorno de login privado; pseudonimizacao LGPD.",
        ["comentarios", "redes_sociais"],
    ),
}


def assert_source_allowed(
    source_id: str,
    *,
    commercial_use: bool = True,
    has_explicit_permission: bool = False,
) -> SourceCatalogEntry:
    """Valida se a fonte esta autorizada sob a politica legal/SCIP/LGPD do PEMEE."""
    if source_id not in SOURCE_CATALOG:
        raise KeyError(f"Fonte nao registrada no catalogo PEMEE: {source_id}")
    entry = SOURCE_CATALOG[source_id]
    if entry.access_policy == SourceAccessPolicy.BLOCKED_COMMERCIAL and commercial_use and not has_explicit_permission:
        raise PermissionError(
            f"Fonte '{entry.id}' bloqueada para uso comercial sem permissao expressa: {entry.compliance_notes}"
        )
    if entry.access_policy == SourceAccessPolicy.RESTRICTED_REQUIRES_PERMISSION and not has_explicit_permission:
        raise PermissionError(
            f"Fonte '{entry.id}' exige permissao/credencial explicita antes do uso: {entry.compliance_notes}"
        )
    if entry.access_policy == SourceAccessPolicy.FIRST_PARTY_CONSENT and not has_explicit_permission:
        raise PermissionError(
            f"Fonte '{entry.id}' exige consentimento explicito do cliente (primeira parte/LGPD)."
        )
    return entry


def list_funnel_audit_sources() -> List[SourceCatalogEntry]:
    """Lista fontes permitidas que cobrem superficies de espionagem etica de funis completos."""
    return [
        entry
        for entry in SOURCE_CATALOG.values()
        if entry.funnel_surfaces and entry.access_policy != SourceAccessPolicy.BLOCKED_COMMERCIAL
    ]
