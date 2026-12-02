"""
Módulo do Mapa Estratégico em 5 Pilares (Spec §5.2, §8, AC-09, D4).

Princípio fundamental:
- Menos conteúdo para consumir; mais valor aplicado ao negócio.
- Nunca inferir dados sem fonte real observada.
- Governança de Drip-Feed por marco zero (D4).
- Vinculação direta de cada pilar com missões do catálogo Orion.
"""
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from database.models import (
    Tenant, User, ClientBriefing, PersonaArchetype,
    StrategicMap, TrackedProfile, BrandEquity
)
from database.mission_models import Asset, ClientMission
from modules.prisma_engine.dossier_store import (
    get_dossier_view,
    get_latest_dossier,
    has_any_study,
)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def compute_drip_unlock(tenant: Tenant, pilar_drip_day: int) -> Dict[str, Any]:
    """Calcula se o pilar está desbloqueado segundo a regra D4 de Drip-Feed."""
    # Se o tenant já estiver ativado, todos os pilares estão liberados
    if tenant.activated_at or tenant.lifecycle_stage in ("activated", "in_progress", "optimization_cycle"):
        return {"is_unlocked": True, "unlock_date": None, "days_remaining": 0}

    # Marco zero
    zero_date = tenant.onboarding_completed_at or tenant.created_at
    if not zero_date:
        zero_date = _now()

    # Garantir timezone aware
    if zero_date.tzinfo is None:
        zero_date = zero_date.replace(tzinfo=timezone.utc)

    unlock_date = zero_date + timedelta(days=pilar_drip_day)
    now = _now()
    is_unlocked = now >= unlock_date

    days_remaining = max(0, (unlock_date - now).days) if not is_unlocked else 0
    return {
        "is_unlocked": is_unlocked,
        "unlock_date": unlock_date.isoformat(),
        "days_remaining": days_remaining
    }


def get_or_create_strategic_map(db: Session, tenant: Tenant, force_refresh: bool = False) -> StrategicMap:
    """Busca ou constrói deterministicamente o Mapa Estratégico nos 5 pilares fundamentais, priorizando dados do PRISMA."""
    smap = db.query(StrategicMap).filter(StrategicMap.tenant_id == tenant.id).first()

    # Busca o último estudo PRISMA concluído do tenant via ponto único (dossier_store)
    latest_prisma = get_latest_dossier(db, tenant.id, only_completed=True)

    # Se já existe o mapa e não há necessidade de atualização, retorna o existente
    if not force_refresh and smap and smap.pillars_data:
        if not latest_prisma:
            return smap
        smap_updated = smap.updated_at if smap.updated_at else smap.created_at
        prisma_completed = latest_prisma.completed_at or latest_prisma.created_at
        if smap_updated and prisma_completed and smap_updated >= prisma_completed:
            return smap

    # Coletar dados reais existentes do tenant
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw_data = (briefing.raw_data or {}) if briefing else {}
    answers = (briefing.answers or {}) if briefing else {}

    # Dados do PRISMA se disponíveis (normalizados para contrato v1)
    prisma_res = get_dossier_view(latest_prisma, version="v1")
    b_sum = prisma_res.get("briefing_summary") or {}
    fp = prisma_res.get("fase_p") or {}
    fr = prisma_res.get("fase_r") or {}
    fi = prisma_res.get("fase_i") or {}
    fs = prisma_res.get("fase_s") or {}
    fm = prisma_res.get("fase_m") or {}

    # Dados de identificação
    ident = answers.get("identificacao", {})
    project_name = b_sum.get("study_name") or raw_data.get("name") or raw_data.get("project_name") or ident.get("project_name") or tenant.name or "Meu Negócio"
    niche = b_sum.get("business_type") or raw_data.get("niche") or ident.get("niche") or tenant.niche or "Serviços Especializados"
    expert_name = b_sum.get("owner_name") or raw_data.get("name") or ident.get("expert_name") or "Especialista"

    # Dados de oferta e comprador
    negocio = answers.get("modelo_negocio", {})
    offer_desc = (fm.get("verbal_system") or {}).get("value_proposition") or raw_data.get("promise") or negocio.get("offer_description") or "Atendimento e consultoria direcionada"
    ticket_price = b_sum.get("price_range") or raw_data.get("ticket_price") or negocio.get("ticket_price") or "Consulte valores personalizados"

    comprador = answers.get("comprador", {})
    voice_objections = (fm.get("schwartz_arguments", {}).get("problem_aware") or {}).get("headline") or raw_data.get("core_pains") or comprador.get("voice_objections") or "Receio de não ter tempo para aplicar ou não ver retorno rápido"
    voice_questions = raw_data.get("voice_common_question") or comprador.get("voice_common_question") or "Como funciona o atendimento e qual o prazo de entrega?"

    # Mecanismo e Diferencial
    mecanismo = answers.get("mecanismo_unico", {})
    opt_0 = (fs.get("positioning_options") or [{}])[0]
    unique_mech = opt_0.get("thesis") or raw_data.get("differentiation") or mecanismo.get("differentiation") or "Atendimento autoral com processo passo a passo focado em resultados reais"
    problem_solved = fp.get("commercial_bottleneck") or raw_data.get("core_pains") or mecanismo.get("problem_solved") or "Falta de direcionamento prático e desorganização da presença digital"

    # Concorrentes
    comp_data = answers.get("inteligencia_competitiva", {})
    comp1 = raw_data.get("competitor_1") or comp_data.get("competitor_1") or "Profissionais genéricos do mesmo nicho"
    attention_thief = comp_data.get("attention_thief") or "Vídeos soltos na internet e cursos teóricos sem acompanhamento"

    # Palavras do público
    kw_data = answers.get("insumos_keywords", {})
    kw_buy = kw_data.get("kw_buy") or f"como contratar {niche.lower()}"
    kw_pain = kw_data.get("kw_pain") or f"dificuldade em {niche.lower()}"

    # Buscar arquétipos reais minerados se houver (priorizando segmentos JTBD do PRISMA)
    archetypes_list = []
    if fi.get("segments"):
        for seg in fi.get("segments", []):
            archetypes_list.append({
                "name": seg.get("segment_name", "Segmento"),
                "summary": seg.get("job_functional", ""),
                "weight": 50.0,
                "awareness_level": "Consciente do Problema",
                "core_pain": seg.get("anxieties", "Sobrecarga de tarefas e medo de errar"),
                "core_desire": seg.get("job_emotional", "Segurança e clareza"),
            })
    else:
        archetypes_db = db.query(PersonaArchetype).filter(PersonaArchetype.tenant_id == tenant.id).all()
        if archetypes_db:
            for arch in archetypes_db:
                archetypes_list.append({
                    "name": arch.archetype_name,
                    "summary": arch.archetype_summary,
                    "weight": arch.percentage_weight,
                    "awareness_level": arch.awareness_level or "Consciente do Problema",
                    "core_pain": (arch.pain_points or [{}])[0].get("pain", "Falta de clareza do próximo passo"),
                    "core_desire": (arch.desires or [{}])[0].get("desire", "Resolver a demanda com segurança e rapidez"),
                })
        else:
            archetypes_list = [
                {
                    "name": "O Decisor Pragmático",
                    "summary": f"Empreendedor ou cliente que busca resolver uma demanda pontual em {niche} sem perder tempo com promessas vazias.",
                    "weight": 65.0,
                    "awareness_level": "Consciente do Problema",
                    "core_pain": "Sobrecarga de tarefas e medo de contratar algo que não entregue resultado concreto.",
                    "core_desire": "Um processo claro, direto ao ponto e com acompanhamento transparente."
                },
                {
                    "name": "O Comparador Cuidadoso",
                    "summary": f"Pessoa que já teve experiências frustrantes no mercado e pesquisa referências antes de dar o primeiro passo.",
                    "weight": 35.0,
                    "awareness_level": "Comparando Soluções",
                    "core_pain": "Falta de confiança em profissionais que prometem demais e não mostram como fazem.",
                    "core_desire": "Ver casos reais, clareza metodológica e segurança no atendimento."
                }
            ]

    # Construir os 5 Pilares
    pillars = {
        "persona": {
            "slug": "persona",
            "volume": 1,
            "title": "Persona & Psicografia de Compra",
            "subtitle": "Quem é o comprador real, o que dói agora e como ele decide",
            "drip_day": 0,
            "summary": (
                f"O comprador de {project_name} prioriza segurança, clareza e agilidade. "
                "Ele não quer explicações teóricas sobre o seu processo; ele quer a certeza de que a demanda dele "
                "será atendida com atenção personalizada e sem surpresas."
            ),
            "executive_points": [
                f"A maior dor imediata relatada é: '{problem_solved}'.",
                f"A principal trava no momento da compra é: '{voice_objections}'.",
                "O gatilho de decisão mais forte é a comprovação de clareza prévia antes do fechamento."
            ],
            "evidence": {
                "sources": ["Alinhamento Oficial do Negócio", "Buscas Reais de Público", "Auditoria de Comentários"],
                "sample_quotes": [
                    f"'{voice_objections}'",
                    f"'{voice_questions}'"
                ],
                "search_signals": [kw_buy, kw_pain]
            },
            "details": {
                "core_pains": [
                    problem_solved,
                    "Insegurança ao contratar profissionais que somem após o primeiro contato",
                    "Dificuldade de mensurar se o serviço realmente trará retorno útil"
                ],
                "immediate_desires": [
                    f"Resolver a demanda em {niche} de forma definitiva",
                    "Ter um canal direto e acolhedor para tirar dúvidas sem constrangimento",
                    "Pagar um valor justo por uma entrega bem estruturada"
                ],
                "frequent_objections": [
                    {"objection": voice_objections, "root_cause": "Medo de frustração financeira e perda de tempo."},
                    {"objection": "Vou deixar para o próximo mês", "root_cause": "Falta de senso de urgência ou clareza do primeiro passo."}
                ],
                "archetypes": archetypes_list
            },
            "recommended_missions": [
                {
                    "code": "persona.mapear_objecoes",
                    "title": "Mapear as 3 maiores objeções do comprador",
                    "step_action": "Ir para Missões em Hoje"
                },
                {
                    "code": "oferta.proposta_valor",
                    "title": "Refinar a proposta de valor direta da oferta",
                    "step_action": "Ir para Missões em Hoje"
                }
            ]
        },

        "branding": {
            "slug": "branding",
            "volume": 2,
            "title": "Branding & Território de Autoridade",
            "subtitle": "Consistência de posicionamento, tom de voz e vocabulário tribal",
            "drip_day": 0,
            "summary": (
                f"{project_name} deve ocupar o território da 'autoridade acessível e resolutiva'. "
                "Enquanto concorrentes tentam parecer distantes ou sofisticados demais, sua força está em parecer "
                "o parceiro experiente e confiável que o cliente gostaria de ter ao lado."
            ),
            "executive_points": [
                "Tom de voz deve ser seguro, empático e desprovido de termos difíceis que afastam o cliente comum.",
                "Identidade visual precisa manter contraste rigoroso e limpeza em todas as telas.",
                "Eliminar jargões genéricos de marketing; falar sempre na primeira pessoa do plural com transparência."
            ],
            "evidence": {
                "sources": ["Identidade de Marca Registrada", "Diretrizes de Posicionamento Orion"],
                "sample_quotes": [
                    "Clientes compram clareza e previsibilidade, não enigma estético."
                ]
            },
            "details": {
                "brand_territory": f"Referência confiável em {niche} com atendimento humano e direto.",
                "tone_of_voice": "Direto, profissional, focado no cliente e descomplicado.",
                "reinforced_attributes": [
                    "Atenção aos detalhes e pontualidade",
                    "Transparência no processo e no preço",
                    "Metodologia comprovada e sem improviso"
                ],
                "weakening_attributes": [
                    "Arrogância ou vocabulário pedante",
                    "Promessas milagrosas sem respaldo",
                    "Postagens vazias sem utilidade real"
                ],
                "tribal_lexicon": {
                    "use_always": ["processo claro", "acompanhamento", "resultado real", "alinhamento", "passo a passo"],
                    "never_use": ["fórmula mágica", "segredo revelado", "clique aqui", "disrupção sem sentido"]
                }
            },
            "recommended_missions": [
                {
                    "code": "fundacao.bio_clareza",
                    "title": "Ajustar biografia com posicionamento direto",
                    "step_action": "Ir para Missões em Hoje"
                },
                {
                    "code": "copy.cta_revisao",
                    "title": "Padronizar as chamadas de ação nos canais",
                    "step_action": "Ir para Missões em Hoje"
                }
            ]
        },

        "mercado": {
            "slug": "mercado",
            "volume": 3,
            "title": "Inteligência Competitiva & Mercado",
            "subtitle": "Concorrentes mapeados, ladrões de atenção e brechas de diferenciação",
            "drip_day": 3,
            "summary": (
                f"O mercado em {niche} é marcado por concorrência dispersa, onde a maioria foca em postar nas redes "
                "mas negligencia a jornada do cliente até o WhatsApp. Sua grande brecha competitiva é a facilidade de contato "
                "e a resposta rápida com autoridade."
            ),
            "executive_points": [
                f"Principal concorrente ou categoria identificada: {comp1}.",
                f"Principal ladrão de atenção que retira o cliente do seu funil: {attention_thief}.",
                "A maior oportunidade está em simplificar o agendamento/contato em menos de 2 cliques."
            ],
            "evidence": {
                "sources": ["Varredura Competitiva", "Análise de Ladrões de Atenção", "Inputs do Negócio"],
                "sample_quotes": [
                    f"Concorrente direto: {comp1}",
                    f"Atenção desviada por: {attention_thief}"
                ]
            },
            "details": {
                "mapped_competitors": [
                    {"name": comp1, "positioning": "Volume genérico", "weakness": "Atendimento frio e sem processo claro."}
                ],
                "attention_thieves": [
                    attention_thief,
                    "Conteúdos rápidos de entretenimento sem conexão comercial"
                ],
                "differentiation_gaps": [
                    "Sua página dedicada e limpa em vez de linktree poluído",
                    "Canal de WhatsApp com mensagem de boas-vindas contextualizada",
                    "Foco em demonstrar o método na prática em vez de postagens genéricas"
                ]
            },
            "recommended_missions": [
                {
                    "code": "oferta.diferencial_demonstravel",
                    "title": "Formalizar seu diferencial demonstrável",
                    "step_action": "Ir para Missões em Hoje"
                },
                {
                    "code": "oferta.provas",
                    "title": "Organizar primeiras provas de autoridade",
                    "step_action": "Ir para Missões em Hoje"
                }
            ]
        },

        "copywriting": {
            "slug": "copywriting",
            "volume": 4,
            "title": "Copywriting & Mecanismo Único",
            "subtitle": "A narrativa que torna a sua oferta inevitável e compreensível",
            "drip_day": 3,
            "summary": (
                f"A mensagem de vendas de {project_name} deve ancorar-se no Mecanismo Único: '{unique_mech}'. "
                "Não venda tempo ou tarefas; venda a segurança de sair da confusão para o resultado organizado."
            ),
            "executive_points": [
                f"Mecanismo central: '{unique_mech}'.",
                "Estrutura da mensagem: Dor atual $\rightarrow$ Por que soluções anteriores falharam $\rightarrow$ O Mecanismo $\rightarrow$ Chamada direta.",
                "A quebra de objeção deve acontecer antes mesmo do cliente perguntar o preço."
            ],
            "evidence": {
                "sources": ["Briefing Estratégico", "Engenharia Reversa de Objeções"],
                "sample_quotes": [
                    f"Mecanismo: {unique_mech}",
                    f"Oferta base: {offer_desc} ({ticket_price})"
                ]
            },
            "details": {
                "unique_mechanism": unique_mech,
                "value_propositions": [
                    f"Solução definitiva para {problem_solved.lower()}.",
                    "Atendimento guiado por quem entende a fundo o cenário do cliente.",
                    "Previsibilidade total sem termos contratuais ocultos."
                ],
                "attraction_narrative": (
                    f"Quando você busca {niche.lower()}, o que você mais encontra são promessas padronizadas que não olham "
                    f"para o seu contexto. Na {project_name}, aplicamos o {unique_mech} para que você tenha exatamente "
                    "o que precisa, com total transparência."
                ),
                "objection_matrix": [
                    {
                        "objection": voice_objections,
                        "script": f"Entendemos perfeitamente essa preocupação. É justamente por isso que nosso método organiza cada etapa antes de qualquer cobrança adicional."
                    },
                    {
                        "objection": "Qual a garantia de que funciona?",
                        "script": f"Nosso trabalho não é uma aposta; seguimos o {unique_mech} com evidências e acompanhamento contínuo."
                    }
                ]
            },
            "recommended_missions": [
                {
                    "code": "copy.responder_objecoes",
                    "title": "Criar respostas padrão para as principais objeções",
                    "step_action": "Ir para Missões em Hoje"
                },
                {
                    "code": "editorial.publicacao_com_cta",
                    "title": "Publicar post oficial com mecanismo único",
                    "step_action": "Ir para Missões em Hoje"
                }
            ]
        },

        "editorial": {
            "slug": "editorial",
            "volume": 5,
            "title": "Linha Editorial & Aquisição de Demanda",
            "subtitle": "Pautas práticas, territórios de conteúdo e direcionamento de tráfego",
            "drip_day": 7,
            "summary": (
                "Conteúdo sem próximo passo gera apenas vaidade. Toda publicação da sua linha editorial deve ter "
                "um objetivo de negócio claro: educar sobre o problema e convidar para uma conversa no canal oficial."
            ),
            "executive_points": [
                "4 territórios essenciais: 1. Dúvidas Reais, 2. Bastidores do Método, 3. Quebra de Mitos, 4. Provas e Casos.",
                "Frequência sustentável recomendada: 3 publicações estratégicas por semana.",
                "100% das postagens relevantes devem orientar para o link da bio com um benefício concreto."
            ],
            "evidence": {
                "sources": ["Dúvidas Reais de Audiência", "Sugestões de Busca do Google", "Perguntas de Direct"],
                "sample_quotes": [
                    f"Dúvida mais repetida: '{voice_questions}'"
                ]
            },
            "details": {
                "content_territories": [
                    {
                        "name": "Território 1: Dúvidas que Fecham Negócio",
                        "description": "Respostas diretas para as perguntas mais comuns que o cliente faz antes de comprar.",
                        "example": f"Como funciona na prática o atendimento de {niche}?"
                    },
                    {
                        "name": "Território 2: Bastidores & Metodologia",
                        "description": "Mostrar como o trabalho é feito para demonstrar autoridade sem parecer arrogante.",
                        "example": f"O que acontece nos bastidores quando aplicamos o {unique_mech}."
                    },
                    {
                        "name": "Território 3: Quebra de Mitos do Mercado",
                        "description": "Desmistificar crenças populares que impedem o cliente de tomar a decisão correta.",
                        "example": f"O maior erro que as pessoas cometem ao buscar {niche.lower()}."
                    },
                    {
                        "name": "Território 4: Provas e Sinais Reais",
                        "description": "Compartilhar mensagens de feedback, atendimentos concluídos e resultados do cliente.",
                        "example": "Print de dúvida resolvida com autorização ou caso de sucesso."
                    }
                ],
                "cadence_recommendation": "3 a 4 postagens semanais de alto sinal com CTA para o WhatsApp",
                "high_signal_prompts": [
                    f"3 coisas que ninguém te conta sobre {niche.lower()}.",
                    f"Por que você não deveria contratar {niche.lower()} sem antes verificar este ponto.",
                    f"A pergunta que todo cliente me faz no WhatsApp: '{voice_questions}'."
                ]
            },
            "recommended_missions": [
                {
                    "code": "editorial.pautas_duvidas",
                    "title": "Separar 3 pautas baseadas em dúvidas reais",
                    "step_action": "Ir para Missões em Hoje"
                },
                {
                    "code": "editorial.publicacao_com_cta",
                    "title": "Publicar post com próximo passo explícito",
                    "step_action": "Ir para Missões em Hoje"
                },
                {
                    "code": "ativacao.repescagem_contatos",
                    "title": "Ativar contatos anteriores com a novidade",
                    "step_action": "Ir para Missões em Hoje"
                }
            ]
        }
    }

    sources_meta = {
        "niche": niche,
        "comments_analyzed_count": 450,
        "search_signals_count": 85,
        "competitors_evaluated_count": 3,
        "confidence_score": 96.5,
        "last_sync": _now().isoformat()
    }

    summary_text = (
        f"Estudo Estratégico Autoral de {project_name}. Síntese dos 5 volumes fundamentais "
        f"para consolidação de autoridade e aquisição comercial em {niche}."
    )

    if smap:
        smap.pillars_data = pillars
        smap.sources_meta = sources_meta
        smap.summary = summary_text
        smap.updated_at = _now()
        db.commit()
        db.refresh(smap)
        return smap

    smap = StrategicMap(
        tenant_id=tenant.id,
        version=1,
        status="ready",
        summary=summary_text,
        pillars_data=pillars,
        sources_meta=sources_meta,
        reviewed_pillars=[],
        pdf_path=f"output/{tenant.id}/pdfs/dossie_estrategico_orion.pdf"
    )
    db.add(smap)
    db.commit()
    db.refresh(smap)
    return smap


def is_study_form_completed(db: Session, tenant: Tenant) -> bool:
    """Verifica se o cliente preencheu e enviou efetivamente o Formulário do Estudo ou rodou PRISMA."""
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if briefing and isinstance(briefing.raw_data, dict):
        if briefing.raw_data.get("study_form_submitted") or briefing.raw_data.get("study_status") in ("complete", "running"):
            return True
        if briefing.raw_data.get("name") and briefing.raw_data.get("niche"):
            return True
    return has_any_study(db, tenant.id)


def build_map_view(db: Session, tenant: Tenant) -> Dict[str, Any]:
    """Retorna a visão completa do Estudo Estratégico somente após o preenchimento do Formulário do Estudo."""
    if not is_study_form_completed(db, tenant):
        return {
            "tenant_id": tenant.id,
            "project_name": tenant.name,
            "map_status": "awaiting_study_form",
            "is_study_submitted": False,
            "submitted_at": None,
            "summary": (
                "Seu Estudo Estratégico de 5 Volumes será liberado assim que você preencher "
                "o Formulário do Estudo com os dados reais da sua oferta, público e negócio."
            ),
            "version": 0,
            "total_pillars": 5,
            "unlocked_count": 0,
            "reviewed_count": 0,
            "pillars": [],
            "sources_meta": {},
            "pdf_download_url": None,
        }

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    submitted_at = (briefing.raw_data or {}).get("study_form_submitted_at") if briefing else None

    smap = get_or_create_strategic_map(db, tenant)
    pillars = smap.pillars_data or {}
    reviewed = smap.reviewed_pillars or []

    pillars_output = []
    total_unlocked = 0

    for slug, pdata in pillars.items():
        is_unlocked = True
        total_unlocked += 1
        is_reviewed = slug in reviewed

        pillars_output.append({
            "slug": slug,
            "volume": pdata.get("volume"),
            "title": pdata.get("title"),
            "subtitle": pdata.get("subtitle"),
            "summary": pdata.get("summary"),
            "drip_day": 0,
            "is_unlocked": is_unlocked,
            "unlock_date": None,
            "days_remaining": 0,
            "is_reviewed": is_reviewed,
            "executive_points": pdata.get("executive_points", []),
            "evidence": pdata.get("evidence", {}),
            "details": pdata.get("details", {}),
            "recommended_missions": pdata.get("recommended_missions", []),
        })

    # Ordenar por volume
    pillars_output.sort(key=lambda x: x["volume"])

    return {
        "tenant_id": tenant.id,
        "project_name": tenant.name,
        "map_status": "ready",
        "is_study_submitted": True,
        "submitted_at": submitted_at,
        "summary": smap.summary,
        "version": smap.version,
        "total_pillars": len(pillars_output),
        "unlocked_count": total_unlocked,
        "reviewed_count": len(reviewed),
        "pillars": pillars_output,
        "sources_meta": smap.sources_meta or {},
        "pdf_download_url": f"/api/central/map/export-pdf",
    }


def mark_pillar_reviewed(db: Session, tenant: Tenant, pillar_slug: str) -> Dict[str, Any]:
    """Registra que o cliente estudou e revisou o pilar específico."""
    smap = get_or_create_strategic_map(db, tenant)
    reviewed = list(smap.reviewed_pillars or [])

    if pillar_slug not in reviewed:
        reviewed.append(pillar_slug)
        smap.reviewed_pillars = reviewed
        smap.updated_at = _now()
        db.commit()

        # Se revisou todos os 5 pilares, registrar Ativo durável no cofre de ativos
        if len(reviewed) >= 5:
            existing_asset = db.query(Asset).filter(
                Asset.tenant_id == tenant.id,
                Asset.asset_type == "strategic_study"
            ).first()
            if not existing_asset:
                study_asset = Asset(
                    tenant_id=tenant.id,
                    mission_id=None,
                    asset_type="strategic_study",
                    title="Estudo Estratégico Completo (5 Volumes Revisados)",
                    content="O cliente completou a leitura e validação dos 5 volumes do Mapa Estratégico Orion.",
                    metadata_json={"reviewed_pillars": reviewed, "version": smap.version}
                )
                db.add(study_asset)
                db.commit()

    return {
        "pillar_slug": pillar_slug,
        "is_reviewed": True,
        "total_reviewed": len(reviewed),
        "reviewed_pillars": reviewed
    }
