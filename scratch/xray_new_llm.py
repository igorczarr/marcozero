def _try_llm_tailored_synthesis(
    req: MarketXRayRequest,
    *,
    seg_label: str,
    stage_label: str,
    reg_body: str,
    price_bands: List[str],
    porter_summary: str,
    red_ocean: List[str],
    bonuses: List[str],
    guarantees: List[str],
    swipe_info: Dict[str, str],
) -> Optional[Dict[str, Any]]:
    """
    Redação sob medida por LLM, ancorada nos dados reais do subnicho (promessas saturadas,
    faixas de ticket, regulação, sofisticação). Voz de consultor sênior brasileiro, sem léxico de IA.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or "PYTEST_CURRENT_TEST" in os.environ:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, timeout=55.0, max_retries=1)
        biz = req.business_name.strip()
        scope = (req.city_or_scope or "Brasil").strip()
        handle = (req.handle_or_url or "").strip()

        sys_prompt = (
            "Você é um consultor sênior de posicionamento e vendas no Brasil, com 15 anos de mercado e "
            "obsessão por copy de resposta direta (Schwartz, Ogilvy, Hopkins). Escreve como gente: frases curtas, "
            "concretas, com cenas reais do dia a dia do negócio. Nunca soa como IA.\n\n"
            "PROIBIDO (qualquer ocorrência invalida a resposta): destravar, alavancar, potencializar, otimizar, "
            "jornada, ecossistema, sinergia, holístico, robusto, solução completa, excelência, diferencial competitivo, "
            "atendimento humanizado, personalizado, mergulhar, no mundo atual, no cenário atual, 'é importante ressaltar', "
            "'em suma', 'ou seja,', 'vale destacar', 'Protocolo de Triagem', 'critério técnico' como muleta, "
            "e qualquer frase que sirva para qualquer nicho trocando só o nome.\n\n"
            "OBRIGATÓRIO: (1) cada item deve citar situação, número, objeto ou objeção que só existe NESTE segmento; "
            "(2) fale direto com o dono do negócio ('você'); (3) NUNCA use o nome da marca com artigo ('a X', 'da X'): "
            "se for nome de pessoa, trate como profissional autônomo; (4) monólogos do cliente em 1ª pessoa, no tom que "
            "ele realmente usaria no WhatsApp; (5) roteiro falado, natural, como se dito em voz alta; "
            f"(6) respeite a ética de {reg_body}: nada de promessa de resultado garantido; "
            "(7) cada seção deve entregar algo que o leitor consiga aplicar hoje; (8) JSON válido, sem texto fora dele."
        )

        user_prompt = f"""Monte o Raio-X de Mercado para:
- Nome informado: {biz}
- Segmento: {seg_label}
- Praça: {scope}
- Instagram/site: {handle or 'não informado'}
- Maturidade do mercado: {stage_label}
- Tickets praticados no setor: {', '.join(price_bands) if price_bands else 'consultivo'}
- Leitura competitiva do setor: {porter_summary}
- Promessas que TODO concorrente já repete (queimadas): {json.dumps(red_ocean, ensure_ascii=False)}
- Bônus/garantias comuns no setor: {json.dumps(bonuses + guarantees, ensure_ascii=False)}
- Estrutura persuasiva a aplicar no roteiro: {swipe_info['swipe_reference']} — {swipe_info['principle']}
- Palavra-chave do CTA: {swipe_info['cta_keyword']}

Entregue um JSON exatamente neste formato (textos em português do Brasil, naturais e específicos):
{{
  "positioning_opportunity": {{
    "title": "Tese de posicionamento em até 14 palavras, afirmativa e específica (não use o nome do negócio no título)",
    "summary": "3 a 4 frases: o que todo concorrente deste segmento faz igual, por que isso empurra o cliente para o preço e qual posição ainda está vaga para quem fala diferente. Cite um fato ou cena concreta.",
    "saturated_promises_to_avoid": ["3 frases literais que concorrentes deste segmento usam e que o cliente já ignora"]
  }},
  "errc_action_plan": {{
    "eliminar": "o que parar de dizer/fazer já",
    "reduzir": "o atrito concreto que trava o orçamento neste segmento",
    "elevar": "a prova que o cliente deste segmento realmente valoriza",
    "criar": "um ativo ou ritual proprietário simples, com nome sugerido entre aspas"
  }},
  "top_audience_pains": [
    {{"rank":"1","pain":"objeção real, dita como o cliente a sente","buyer_inner_monologue":"o que ele pensa e não fala (1ª pessoa, coloquial)","commercial_impact":"o que isso causa no caixa do dono, com exemplo prático","antidote":"o que mostrar ou dizer para desarmar antes do preço"}},
    {{"rank":"2","pain":"","buyer_inner_monologue":"","commercial_impact":"","antidote":""}},
    {{"rank":"3","pain":"","buyer_inner_monologue":"","commercial_impact":"","antidote":""}}
  ],
  "competitor_blindspot": {{
    "title": "nome curto do ponto cego",
    "summary": "o que a maioria dos concorrentes desta praça deixa sem resposta antes da venda, com exemplo concreto",
    "strategic_warning": "a jogada que você faria esta semana para ocupar esse espaço"
  }},
  "weekly_commercial_angle": {{
    "title": "título da pauta, que um cliente real clicaria",
    "hook": "abertura falada de 4 segundos, específica e difícil de ignorar"
  }},
  "ready_to_record_script": {{
    "why_this_structure_works": "1 a 2 frases simples sobre por que esta estrutura funciona com este público cético",
    "blocks": [
      {{"stage":"00:00 – 00:04 · ABERTURA","spoken_copy":"texto falado"}},
      {{"stage":"00:04 – 00:20 · O ERRO COMUM","spoken_copy":"texto falado"}},
      {{"stage":"00:20 – 00:42 · O CAMINHO CERTO","spoken_copy":"texto falado com um método ou critério nomeado"}},
      {{"stage":"00:42 – 00:55 · CONVITE","spoken_copy":"texto falado pedindo a palavra {swipe_info['cta_keyword']} no direct"}}
    ]
  }},
  "whatsapp_closing_playbook": {{
    "cta_keyword": "{swipe_info['cta_keyword']}",
    "opening_reply": "primeira mensagem de resposta, natural, sem cara de robô, sem despejar preço",
    "qualifying_question": "uma pergunta que separa quem só quer preço de quem vai comprar",
    "risk_reversal_offer": "um gesto de confiança ético (avaliação, garantia de escopo, etapa inicial) compatível com {reg_body}"
  }},
  "quick_win_72h": [
    "Dia 1 · ação concreta e específica para este segmento",
    "Dia 2 · ação concreta de publicação ou abordagem",
    "Dia 3 · ação concreta de conversa com contatos que já existem"
  ]
}}"""

        resp = client.chat.completions.create(
            model=os.getenv("XRAY_LLM_MODEL", "gpt-4o"),
            temperature=0.7,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        parsed = json.loads((resp.choices[0].message.content or "").strip())
        if isinstance(parsed, dict) and parsed.get("positioning_opportunity") and parsed.get("top_audience_pains"):
            return parsed
    except Exception as exc:
        logger.warning("Fallback determinístico acionado no Raio-X (%s): %s", req.segment, exc)
    return None


