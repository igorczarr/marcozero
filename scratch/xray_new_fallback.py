    # 2. Redação determinística de contingência (sem rede): enxuta, direta e sem clichê
    sat_list = red_ocean[:3] or [
        "Atendimento personalizado e de qualidade",
        "Os melhores profissionais do mercado",
        "Fale com a gente e peça seu orçamento",
    ]
    bonus_ex = bonuses[0] if bonuses else "uma avaliação inicial com escopo claro"
    guar_ex = guarantees[0] if guarantees else f"transparência de etapas dentro das regras de {reg_body}"
    first_sat = sat_list[0]

    positioning_opportunity = {
        "title": f"Em {seg_label}, quem explica como decide ganha de quem só promete",
        "summary": (
            f"Em {scope}, quase todo mundo de {seg_label} diz a mesma coisa: \"{first_sat}\". "
            "O cliente lê isso dez vezes por dia e já não acredita em nenhuma. Sem diferença visível, "
            "ele compara pelo único número que entende: o preço. "
            f"A posição vaga é a de quem mostra, antes do orçamento, como decide cada caso. Um bom começo: {bonus_ex}."
        ),
        "saturated_promises_to_avoid": sat_list,
    }

    errc_action_plan = {
        "eliminar": "; ".join(errc_base.get("eliminar") or sat_list[:2]),
        "reduzir": "; ".join(errc_base.get("reduzir") or ["Conversa de WhatsApp sem contexto, que termina em \"qual o valor?\""]),
        "elevar": "; ".join(errc_base.get("elevar") or ["Mostrar o método antes de falar de preço"]),
        "criar": f"Uma etapa inicial com nome próprio, que você apresenta como regra da casa: {bonus_ex}.",
    }

    pains = [
        {
            "rank": "1",
            "pain": f"\"Vou pagar caro e receber o mesmo que todo mundo entrega\"",
            "buyer_inner_monologue": f"Todo mundo de {seg_label} fala que é o melhor. Como eu sei quem é de verdade?",
            "commercial_impact": "O cliente pede o orçamento, some e volta pedindo desconto, ou fecha com o mais barato.",
            "antidote": "Mostre um caso, um número ou um bastidor do seu trabalho antes de qualquer preço.",
        },
        {
            "rank": "2",
            "pain": "\"Se eu chamar, vão me empurrar um pacote fechado\"",
            "buyer_inner_monologue": "Se eu mandar mensagem, vão me pressionar. Prefiro olhar mais um pouco antes.",
            "commercial_impact": "Muita gente vê seu conteúdo, salva e nunca chama. A venda morre antes da primeira mensagem.",
            "antidote": f"Deixe claro como funciona o primeiro contato e que não há compromisso: {bonus_ex}.",
        },
        {
            "rank": "3",
            "pain": "\"Não é urgente, deixo para o mês que vem\"",
            "buyer_inner_monologue": "Ainda dá para esperar. Quando apertar, eu resolvo.",
            "commercial_impact": "A espera é a sua maior concorrente: o cliente não escolhe outro, ele só não decide.",
            "antidote": "Conte o que acontece com quem adia, com um exemplo real e sem exagero.",
        },
    ]

    competitor_blindspot = {
        "title": "Ninguém ensina o cliente a escolher",
        "summary": (
            f"Em {scope}, os perfis de {seg_label} falam de si: formação, estrutura, tempo de mercado. "
            "Quase nenhum explica o que o cliente deveria perguntar antes de contratar. "
            "Quem não tem essa referência decide pelo preço."
        ),
        "strategic_warning": "Publique esta semana um conteúdo com as 3 perguntas que o cliente deve fazer a qualquer profissional do seu segmento. Quem ensina a escolher vira a régua dos outros.",
    }

    kw = swipe_info["cta_keyword"]
    script_blocks = [
        {
            "stage": "00:00 – 00:04 · ABERTURA",
            "spoken_copy": f"Antes de fechar com qualquer profissional de {seg_label}, faça estas três perguntas. A segunda separa quem entrega de quem só promete.",
        },
        {
            "stage": "00:04 – 00:20 · O ERRO COMUM",
            "spoken_copy": f"Quase todo mundo vai te dizer: \"{first_sat}\". Só que isso não diz nada sobre como o seu caso vai ser resolvido.",
        },
        {
            "stage": "00:20 – 00:42 · O CAMINHO CERTO",
            "spoken_copy": f"Aqui, antes de qualquer proposta, a gente faz uma etapa inicial: {bonus_ex}. Assim você decide com clareza, não por impulso.",
        },
        {
            "stage": "00:42 – 00:55 · CONVITE",
            "spoken_copy": f"Se você quer as três perguntas por escrito, me manda a palavra {kw} no direct que eu te envio.",
        },
    ]

    weekly_commercial_angle = {
        "title": f"3 perguntas para fazer antes de contratar qualquer profissional de {seg_label}",
        "hook": f"Antes de pedir orçamento em {seg_label}, faça estas três perguntas. A segunda evita a maioria dos arrependimentos.",
        "structure": [f"{b['stage']}: {b['spoken_copy']}" for b in script_blocks],
    }

    ready_to_record_script = {
        "swipe_reference": swipe_info["swipe_reference"],
        "why_this_structure_works": swipe_info["principle"],
        "blocks": script_blocks,
    }

    whatsapp_closing_playbook = {
        "cta_keyword": kw,
        "opening_reply": "Oi! Que bom que você pediu. Já te mando as três perguntas. Antes, me conta rapidinho: o que está te fazendo procurar isso agora?",
        "qualifying_question": "O que você precisa resolver nos próximos 60 dias, e o que já tentou antes que não deu certo?",
        "risk_reversal_offer": f"{bonus_ex}, com {guar_ex}.",
    }

    quick_win_72h = [
        f"Dia 1 · Troque a frase \"{first_sat}\" da sua bio e do seu destaque por uma frase que diga como você decide.",
        f"Dia 2 · Grave o roteiro acima e publique com a palavra {kw} como convite.",
        "Dia 3 · Mande a pergunta de qualificação para as 10 últimas pessoas que pediram preço e sumiram.",
    ]

    return {
        "business_name": biz,
        "segment": seg,
        "city_or_scope": scope,
        "resolved_subniche": intel.get("subniche_slug"),
        "sector_intelligence": sector_intelligence,
        "positioning_opportunity": positioning_opportunity,
        "errc_action_plan": errc_action_plan,
        "top_audience_pains": pains,
        "competitor_blindspot": competitor_blindspot,
        "weekly_commercial_angle": weekly_commercial_angle,
        "ready_to_record_script": ready_to_record_script,
        "whatsapp_closing_playbook": whatsapp_closing_playbook,
        "quick_win_72h": quick_win_72h,
        "sample_transparency": {
            "mode": "pre_study_snapshot_v2",
            "note": (
                "Este Raio-X usa a leitura setorial do Marco Zero. Na plataforma completa, o sistema pesquisa "
                "9 fontes públicas sobre os seus concorrentes de verdade e mostra a origem de cada conclusão."
            ),
        },
    }


