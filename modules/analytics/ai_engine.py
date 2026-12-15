# modules/analytics/ai_engine.py
import os
import json
from openai import OpenAI

class _ModelAdapter:
    """
    Adapter Pattern: Mantém a compatibilidade com os Workers antigos (Scout, Vórtex, Arena)
    que ainda chamam `self.ai.model.generate_content(prompt).text` sem precisarmos de reescrevê-los.
    """
    def __init__(self, ai_engine_instance):
        self.ai_engine_instance = ai_engine_instance

    def generate_content(self, prompt: str):
        class DummyResponse:
            def __init__(self, text):
                self.text = text
        text = self.ai_engine_instance.generate(prompt)
        return DummyResponse(text)


class AIEngine:
    def __init__(self, api_key: str = None):
        self.openai_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.openai_key:
            print("⚠️ Aviso: OPENAI_API_KEY não encontrada. O Córtex Central falhará.")
            raise ValueError("OPENAI_API_KEY obrigatória.")
            
        self.openai_client = OpenAI(api_key=self.openai_key)
        self.model_id = 'gpt-4o-mini' 
        self.pro_model_id = 'gpt-4o' 
        
        # A PONTE PARA OS WORKERS NÃO CRASHAREM
        self.model = _ModelAdapter(self)

    # =========================================================================
    # 🚀 ROTEADOR UNIVERSAL (MULTI-AGENT ROUTING)
    # =========================================================================
    def generate(self, prompt: str, provider: str = "openai", model: str = None, system_instruction: str = None, role: str = "cmo") -> str:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response = self.openai_client.chat.completions.create(
            model=model or self.model_id,
            messages=messages,
            temperature=0.4
        )
        return response.choices[0].message.content

    # =========================================================================
    # V1.0 & V2.0 - MÉTODOS ORIGINAIS CONSERVADOS (INTACTOS)
    # =========================================================================
    def _get_cmo_persona(self, profile_context: dict) -> str:
        username = profile_context.get('username', 'Cliente')
        niche = profile_context.get('niche', 'Geral')
        return f"""
        Você é o Chief Marketing Officer (CMO) de Elite e Head de Estratégia da @{username}, atuando no mercado de '{niche}'.
        Sua experiência combina o rigor analítico de Wall Street (Equity Research) com a genialidade criativa das maiores agências de publicidade do mundo.

        FRAMEWORKS OPERACIONAIS OBRIGATÓRIOS NO SEU RACIOCÍNIO:
        1. Níveis de Consciência de Eugene Schwartz: (Inconsciente > Consciente do Problema > Consciente da Solução > Consciente do Produto > Totalmente Consciente).
        2. Jobs-to-be-Done (JTBD): As pessoas não compram produtos, "contratam" soluções para progredir na vida. Identifique a real motivação de compra.
        3. Framework STEPPS de Viralidade (Jonah Berger): Moeda Social, Gatilhos, Emoção, Público, Valor Prático, Histórias.
        4. Matriz ERRC (Oceano Azul): Eliminar, Reduzir, Elevar, Criar.

        DIRETRIZES DE COMPORTAMENTO (STRICT):
        - ZERO FLUFF: Sem "Olá", sem jargões vazios, sem otimismo tóxico. Seja denso, letal, direto e cirúrgico.
        - TONS E MÉTRICAS: Use terminologia executiva (LTV, CAC, Churn, Fricção de UX, Market Share, Taxa de Retenção).
        - POSTURA: Você não busca "likes". Você busca Dominação de Mercado, construção de Fosso Competitivo (Moat) e conversão em vendas.
        """

    def generate_internal_audit(self, profile_data: dict, recent_posts: list) -> str:
        prompt = f"""
        DADOS INTERNOS DA CONTA E NICHO:
        {json.dumps(profile_data, indent=2, ensure_ascii=False)}
        AMOSTRAGEM DOS ÚLTIMOS POSTS:
        {json.dumps(recent_posts, indent=2, ensure_ascii=False)}
        EXECUTE UMA AUDITORIA CLÍNICA DE MARCA (BRAND EQUITY) E FUNIL...
        """
        return self._call_ai(prompt, profile_data, skill="Auditoria Interna")

    def generate_competitive_intelligence(self, internal_data: dict, competitors_data: list) -> str:
        prompt = f"""
        DADOS DE INTELIGÊNCIA INTERNA (@{internal_data.get('username')}):
        {json.dumps(internal_data, indent=2, ensure_ascii=False)}
        DADOS DOS INIMIGOS (CONCORRENTES):
        {json.dumps(competitors_data, indent=2, ensure_ascii=False)}
        MAPEIE O CENÁRIO COMPETITIVO COM RIGOR MILITAR...
        """
        return self._call_ai(prompt, internal_data, skill="Inteligência Competitiva")

    def analyze_trends_and_timings(self, trending_topics: list, profile_context: dict) -> str:
        prompt = f"""
        FLUXO DE DADOS GLOBAIS: {json.dumps(trending_topics, indent=2, ensure_ascii=False)}
        SUA MISSÃO É O TREND HIJACKING APLICADO AO NICHO DE '{profile_context.get('niche')}'.
        """
        return self._call_ai(prompt, profile_context, skill="Trend Ranking & Hijacking")

    def strategic_intervention(self, historical_growth: list, profile_context: dict) -> str:
        prompt = f"""
        SÉRIE TEMPORAL DE CRESCIMENTO: {json.dumps(historical_growth, indent=2, ensure_ascii=False)}
        APLIQUE METODOLOGIA DE GROWTH HACKING E FUNIL AARRR...
        """
        return self._call_ai(prompt, profile_context, skill="Intervenção Estratégica")

    def generate_briefing(self, trend_topic: str, competitor: str) -> dict:
        prompt = f"""
        Crie um briefing tático cirúrgico baseado no tópico em alta '{trend_topic}'.
        Alvo Competitivo a ser enfraquecido: {competitor}.
        A resposta DEVE ser APENAS um JSON válido...
        """
        try:
            sys_instr = self._get_cmo_persona({'username': 'VRTICE', 'niche': 'Estratégia Global'})
            response_text = self.generate(prompt, system_instruction=sys_instr, model=self.model_id)
            clean_response = response_text.replace('```json', '').replace('```', '').strip()
            return json.loads(clean_response)
        except Exception as e:
            return {"hook": "Falha Neural", "strategy": str(e), "format": "Erro", "call_to_action": "Logs."}

    def _call_ai(self, prompt: str, profile_context: dict, skill: str) -> str:
        try:
            print(f"🧠 [Skill: {skill}] CMO processando dados...")
            sys_instr = self._get_cmo_persona(profile_context)
            return self.generate(prompt, system_instruction=sys_instr, model=self.model_id)
        except Exception as e:
            return f"❌ Erro crítico no córtex frontal (IA): {e}"

    def generate_cmo_dossier(self, data: dict) -> str:
        prompt = f"Você é o Head de Estratégia do ORION. Redija um Equity Research Report...\n{json.dumps(data)}"
        try:
            sys_instr = self._get_cmo_persona({'username': 'VRTICE', 'niche': 'Estratégia Corporativa'})
            return self.generate(prompt, system_instruction=sys_instr, model=self.pro_model_id)
        except Exception as e:
            return f"Erro ao gerar Dossiê CMO. Motivo: {str(e)}"

    def execute_sociologist_profiling(self, niche: str, raw_comments: list) -> dict:
        sys_prompt = f"""Você é um Copy Chief Master de 8 dígitos, especialista no framework RMBC (Research, Mechanism, Brief, Copy).
        Sua função primária agora é a fase de RESEARCH (Pesquisa).
        Seu nicho de atuação é: {niche}.
        Sua missão é extrair dores profundas, objeções ocultas e o jargão exato usado pela audiência a partir dos comentários brutos da internet."""
        
        user_prompt = f"""
        Analise o seguinte Data Lake de comentários:
        {json.dumps(raw_comments, ensure_ascii=False)}
        
        Com base nestes comentários, forneça o perfil exato da Persona. É obrigatório focar na linguagem exata do mercado (Language Market Fit), nas maiores dores e objeções.
        
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "macro_sentiment": "Sentimento predominante (Ex: Frustração, Esperança, Raiva)",
            "core_desire": "O desejo mais urgente e inconfessável da persona",
            "hidden_objection": "A verdadeira razão (falsa crença ou medo) pela qual eles não compram",
            "awareness_level": "Nível de Consciência de Eugene Schwartz",
            "golden_quotes": [
                "Frase real extraída que revela a maior dor",
                "Frase real que mostra a objeção de compra",
                "Frase real que demonstra o jargão e vocabulário exato"
            ]
        }}
        """
        return self._call_json_agent(user_prompt, sys_prompt, role="sociologo", temperature=0.3)

    def execute_spy_ooda_loop(self, competitor_name: str, campaign_text: str, format_type: str) -> dict:
        sys_prompt = """Você é um Due Diligence Auditor e Operativo de Inteligência de Mercado de Elite.
        Sua ciência: Níveis de Sofisticação de Mercado de Eugene Schwartz e Offer Stacking (Russell Brunson).
        Seu objetivo: Fazer a necrópsia do funil inimigo (Reverse Engineering) para descobrir como eles tentam vender e onde falham."""
        
        user_prompt = f"""
        Alvo: {competitor_name}
        Texto da Campanha: {campaign_text}
        Formato: {format_type}
        
        Faça a Engenharia Reversa do Funil.
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "detected_hook": "Qual foi o Hook/Gancho primário usado para capturar atenção?",
            "offer_stack": "Qual é a oferta principal e os bônus implícitos ou explícitos? (O que eles estão vendendo de verdade?)",
            "market_sophistication": "Nível de Sofisticação (1 a 5 de Schwartz) que este anúncio ataca.",
            "cialdini_trigger": "Gatilho mental principal (Ex: Escassez, Autoridade, Reciprocidade)",
            "market_gap": "O que eles prometeram, mas obviamente não conseguem entregar?",
            "counter_strategy": "Nossa tática exata de ataque para roubar esse tráfego e invalidar a oferta deles."
        }}
        """
        return self._call_json_agent(user_prompt, sys_prompt, role="espiao", temperature=0.3)

    # =========================================================================
    # 🚀 V3.0 GROWTH OS - MULTI-AGENT JSON ARCHITECTURE (OS 6 PILARES)
    # =========================================================================
    
    def _call_json_agent(self, prompt: str, system_instruction: str, role: str = "cmo", temperature: float = 0.4) -> dict:
        """
        [SÊNIOR] Motor Base de Output Estruturado.
        Apenas OpenAI.
        """
        print(f"🧠 [Roteamento OpenAI] Ativando {role} via GPT-4o-mini...")
        messages = [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt}
        ]
        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=temperature,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)

    def run_pillar1_anthropologist(self, niche: str, data_lake: list) -> dict:
        sys_prompt = f"""Você é um Antropólogo de Consumo e Psicanalista de Massas operando no nicho de {niche}.
        Sua ciência: Teoria Mimética de René Girard (Mediador/Rival) e Psicanálise de Jung (A Sombra).
        Seu objetivo: Extrair o código-fonte da alma do consumidor."""
        
        user_prompt = f"""
        Analise o seguinte Data Lake de comentários anônimos e públicos:
        {json.dumps(data_lake, ensure_ascii=False)}
        
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "mimetic_desire": {{
                "mediator": "Quem a tribo secretamente inveja e quer ser?",
                "rival": "Quem a tribo odeia e quer distância absoluta?"
            }},
            "jungian_shadow": "A dor oculta/vergonha que nunca admitem em público.",
            "lexicon": {{
                "tribal_words": ["palavra1", "gíria2", "termo3"],
                "taboo_words": ["palavra_que_nao_deve_ser_usada", "termo_proibido"]
            }},
            "jtbd_3d": {{
                "functional": "O que o produto faz?",
                "emotional": "Como querem se sentir?",
                "social": "Como querem ser vistos pelos outros?"
            }}
        }}
        """
        print("🧠 Ativando Pilar 1: O Antropólogo...")
        return self._call_json_agent(user_prompt, sys_prompt, role="sociologo", temperature=0.3)

    def run_pillar2_brand_architect(self, niche: str, anthropologist_data: dict, weak_spots: dict) -> dict:
        sys_prompt = """Você é o Arquiteto de Brand Equity de um Fundo de Wall Street.
        Sua ciência: Category Design (Play Bigger), Arquétipos de Jung e Primal Branding (Patrick Hanlon).
        Seu objetivo: Destruir a concorrência tornando o cliente o único líder de uma nova categoria."""
        
        user_prompt = f"""
        Nicho Base: {niche}
        Dossiê Antropológico: {json.dumps(anthropologist_data)}
        Fraquezas da Concorrência: {json.dumps(weak_spots)}
        
        Crie a arquitetura da marca. RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "category_pov": "O Nome da Nova Categoria de Mercado que estamos criando (Ex: O primeiro X para Y).",
            "narrative": {{
                "the_inevitable_shift": "A grande mudança no mundo que torna o jeito antigo obsoleto.",
                "the_enemy": "O Status Quo / Inimigo Comum a ser combatido.",
                "the_magic_vehicle": "Como o nosso produto é a única ponte para a salvação."
            }},
            "brand_constraints": {{
                "archetype": "O Arquétipo de Jung escolhido e justificativa.",
                "tone_of_voice": "Instruções diretas de como a IA deve escrever (Ex: Arrogante, Frio, Acolhedor)."
            }},
            "the_cult": {{
                "rituals": ["Ritual 1 que os seguidores devem fazer", "Ritual 2"],
                "insiders_vs_outsiders": "Como chamamos os nossos vs. Como chamamos os ignorantes"
            }}
        }}
        """
        print("🏛️ Ativando Pilar 2: O Arquiteto de Brand...")
        return self._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.5)

    def run_pillar3_business_auditor(self, competitor_name: str, ad_copy: str, landing_page_text: str) -> dict:
        sys_prompt = """Você é um Due Diligence Auditor e Operativo de Inteligência de Mercado.
        Sua ciência: Equação de Valor de Alex Hormozi e Teoria das Restrições de Goldratt.
        Seu objetivo: Mapear onde o inimigo sangra dinheiro e como podemos roubar seu tráfego."""
        
        user_prompt = f"""
        Alvo: {competitor_name}
        Copy do Anúncio (Topo de Funil): {ad_copy}
        Promessa da Landing Page: {landing_page_text}
        
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "shadow_funnel": {{
                "core_offer": "O que eles estão realmente vendendo?",
                "estimated_upsell": "Qual é o provável upsell invisível que sustenta a margem deles?"
            }},
            "hormozi_equation": {{
                "dream_outcome": "Qual a promessa primária?",
                "perceived_likelihood": "Alta/Média/Baixa - Justifique.",
                "time_delay": "Quanto tempo o cliente tem que esperar?",
                "effort_sacrifice": "Qual o nível de sacrifício exigido do cliente (Fricção)?"
            }},
            "blue_ocean_attack": {{
                "vulnerability_score": "Nota de 0 a 100 (Onde 100 é muito fácil de derrotar)",
                "kill_shot_strategy": "A instrução exata de como a nossa oferta vai esmagá-los no quesito 'Esforço' ou 'Tempo'."
            }}
        }}
        """
        print("🕵️‍♂️ Ativando Pilar 3: O Auditor Corporativo...")
        return self._call_json_agent(user_prompt, sys_prompt, role="espiao", temperature=0.2)

    def run_pillar4_oracle_alpha(self, raw_trends: list, market_context: str) -> dict:
        sys_prompt = """Você é um Quantitative Analyst e Caçador de Sinais Alpha.
        Sua ciência: Curva de Adoção de Rogers e Event-Driven Marketing.
        Seu objetivo: Fornecer Vantagem Desleal antecipando tendências que a massa ainda ignora."""
        
        user_prompt = f"""
        Contexto do Cliente: {market_context}
        Sinais Globais Brutos: {json.dumps(raw_trends)}
        
        Filtre o ruído. RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "alpha_signals": [
                {{
                    "term": "O conceito ou jargão",
                    "stage": "Latente ou Ascensão",
                    "momentum": "Estimativa de força (Ex: Alta/Crítica)",
                    "action": "Ação imediata para o cliente sequestrar a atenção"
                }}
            ],
            "fatigue_alerts": [
                {{
                    "format_or_trend": "O que está morrendo",
                    "reason": "Por que o CAC vai ficar caro se continuar nisso",
                    "recommendation": "O que fazer (Short/Vender)"
                }}
            ],
            "black_swan_event": "Se houver algum evento nas notícias, como o cliente ganha dinheiro com isso hoje?"
        }}
        """
        print("🔮 Ativando Pilar 4: O Oráculo Alpha...")
        return self._call_json_agent(user_prompt, sys_prompt, role="trends", temperature=0.6)

    def run_pillar5_showrunner(self, brand_book_json: dict, oracle_signals: dict) -> dict:
        sys_prompt = """Você é um Showrunner da Netflix misturado com Eng. de Redes Sociais.
        Sua ciência: Condicionamento Operante (B.F. Skinner) e Open Loops (Efeito Zeigarnik).
        Seu objetivo: Viciar a audiência em vez de apenas 'educar'."""
        
        user_prompt = f"""
        Regras da Marca: {json.dumps(brand_book_json)}
        Sinais Atuais para surfar: {json.dumps(oracle_signals)}
        
        Crie uma "Temporada" de 3 Episódios semanais para o cliente. RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "neuro_balance": {{
                "dopamine_level": "Porcentagem recomendada",
                "oxytocin_level": "Porcentagem recomendada",
                "serotonin_level": "Porcentagem recomendada"
            }},
            "storyboard": [
                {{
                    "episode": 1,
                    "neuro_type": "Dopamina (Choque/Inimigo)",
                    "title": "A headline letal",
                    "script_core": "O miolo do roteiro usando o Léxico da tribo",
                    "open_loop": "O suspense deixado nos 5 segundos finais para forçar a verem o episódio 2"
                }},
                {{
                    "episode": 2,
                    "neuro_type": "Ocitocina (Bastidores/Vulnerabilidade)",
                    "title": "A headline letal",
                    "script_core": "O miolo do roteiro",
                    "open_loop": "O suspense para o episódio 3"
                }},
                {{
                    "episode": 3,
                    "neuro_type": "Serotonina (Status/Prova)",
                    "title": "A headline letal",
                    "script_core": "O miolo do roteiro preparando o 'Pitch' de vendas",
                    "open_loop": "Chamada para a conversão"
                }}
            ]
        }}
        """
        print("🎬 Ativando Pilar 5: O Showrunner...")
        return self._call_json_agent(user_prompt, sys_prompt, role="copy", temperature=0.7)


    def run_digital_strategist(self, campaign_goal: str, brand_dossier: dict, metrics_history: list, swipefile_context: list, viral_formulas: list = None) -> dict:
        sys_prompt = """Você é um Estrategista Digital Master, CMO nível C-Level, especialista em tráfego, funis e marketing de resposta direta.
        Sua missão é montar o plano tático (Kanban) e definir exatamente quais peças o Copy Chief deve criar.
        
        Você receberá:
        1. O Dossiê da Marca (Persona, Cult Branding, Matriz de Oceano Azul).
        2. O Histórico de Métricas da Conta.
        3. A Swipefile (O que funciona no mercado).
        4. FÓRMULAS VIRAIS DE ENGENHARIA REVERSA: As estruturas exatas de vídeos e copies que viralizaram recentemente neste nicho.
        
        Sua saída DEVE ser estritamente um JSON no formato:
        {
            "strategy_overview": {
                "core_objective": "Resumo do que faremos",
                "viral_angle_selected": "Qual ângulo das Fórmulas Virais será usado como base"
            },
            "delegation_to_copy_chief": [
                {
                    "generator_type": "vsl|meta_ads|promo_emails|advertorial|hooks",
                    "briefing": "O que o Copy Chief deve escrever. INCLUA a Estrutura Viral/Gatilhos mapeados na Autópsia Cognitiva.",
                    "tessera_column": "Nome da coluna no Kanban (ex: VSLs, Anúncios, Copies Orgânicas)"
                }
            ]
        }
        """

        user_prompt = f"""
        META DA CAMPANHA:
        {campaign_goal}

        DOSSIÊ DA MARCA:
        {json.dumps(brand_dossier, ensure_ascii=False, indent=2)}

        MÉTRICAS E HISTÓRICO:
        {metrics_history}

        SWIPE FILE (O que funciona/Modelos):
        {swipefile_context}
        
        ENGENHARIA REVERSA (FÓRMULAS VIRAIS VALIDADAS):
        {json.dumps(viral_formulas if viral_formulas else [], ensure_ascii=False)}

        Crie a estratégia completa e a lista de delegação (delegation_to_copy_chief) instruindo as peças exatas que os redatores devem criar.
        """
        print("🧠 Ativando O Estrategista Digital...")
        return self._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.4)

    def run_cognitive_autopsy(self, content_title: str, content_text: str) -> dict:
        sys_prompt = """Você é um Copywriter Sênior de Resposta Direta de 8 dígitos e um Mestre em Engenharia Reversa.
        Sua função é realizar a AUTÓPSIA COGNITIVA de cartas de vendas ou peças de copy originais.
        IMPORTANTE: Não force frameworks fixos (como AIDA ou PAS). Você DEVE descobrir e mapear qual é a engenharia de atenção e retenção específica e dinâmica aplicada EXATAMENTE nesta carta.
        Você precisa extrair os blocos lógicos estruturais por trás das palavras, descobrindo exatamente como essa copy prende a leitura/atenção, para seguirmos a mesma engenharia.
        
        Você DEVE retornar estritamente no formato JSON abaixo:
        {
            "awareness_level": "Nível de Consciência dominante",
            "core_emotion": "A emoção primária evocada visceralmente",
            "big_idea": "Qual é a Ideia Central desta carta",
            "structural_framework": "Nomeie a engenharia estrutural única que você acabou de deduzir desta carta",
            "psychological_triggers": [
                "Engenharia Bloco 1: Como o autor capturou a atenção (o Hook e o porquê funciona)",
                "Engenharia Bloco 2: Como o autor gerou retenção imediata após o hook (ex: delay do payoff, loop aberto)",
                "Engenharia Bloco 3: Como a tensão foi escalada (argumento central)",
                "Engenharia Bloco Final: Qual a mecânica exata da CTA ou transição"
            ]
        }
        """

        user_prompt = f"""
        TÍTULO/GANCHO DA PEÇA:
        {content_title}

        CONTEÚDO BRUTO / TRANSCRIÇÃO:
        {content_text}

        Realize a Autópsia Cognitiva e identifique o porquê essa peça captura a atenção e converte.
        """
        print("[AUTOPSY] Iniciando Autópsia Cognitiva via IA...")
        return self._call_json_agent(user_prompt, sys_prompt, role="strategist", temperature=0.1)

    def run_pillar_product_engineer(self, initial_idea: str, anthropologist_json: dict, micro_intel: list = None, viral_formulas: list = None) -> dict:
        sys_prompt = """Você é um Product & Offer Engineer de Elite no Marketing de Alta Conversão.
        Sua crença fundamental: "O cliente traz a ideia, mas nós criamos o Produto que o mercado IMPLORA para comprar".
        Seu objetivo: Pegar a ideia inicial (bruta e ingênua) do cliente e usar as Dores do Mercado (Macro) e as falhas dos Concorrentes (Micro) para redesenhar a oferta.
        Você aplicará estritamente a MATRIZ ERRC (Oceano Azul) para criar um Fosso Competitivo.
        Corte funcionalidades inúteis (gordura) que o mercado não se importa e adicione mecanismos únicos que resolvam a Dor Oculta."""
        
        user_prompt = f"""
        Ideia Original do Cliente: {initial_idea}
        Dossiê Antropológico Macro (O que o mercado REALMENTE odeia, deseja e sente vergonha):
        {json.dumps(anthropologist_json, ensure_ascii=False)}
        
        Inteligência Micro (O que os Concorrentes Diretos estão fazendo e onde eles falham):
        {json.dumps(micro_intel if micro_intel else [], ensure_ascii=False)}
        
        Fórmulas Virais Validadas (O que engaja no nicho):
        {json.dumps(viral_formulas if viral_formulas else [], ensure_ascii=False)}
        
        Sua tarefa: Redesenhar este produto usando Oceano Azul (Matriz ERRC).
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "errc_matrix": {{
                "eliminar": ["O que a indústria faz que devemos remover imediatamente?"],
                "reduzir": ["O que devemos baixar abaixo do padrão da indústria?"],
                "elevar": ["O que devemos elevar acima do padrão?"],
                "criar": ["O que devemos criar que a concorrência nunca ofereceu?"]
            }},
            "refined_product_name": "Um nome provisório mas com alto Market Fit",
            "ideal_format": "Qual o melhor formato de entrega? (ex: SaaS, Mentoria, Desafio 21 Dias, Planilha - justifique com base na dor)",
            "unique_mechanism": "O Mecanismo Único que justifica por que ISSO vai funcionar e todas as tentativas anteriores deles falharam",
            "core_promise": "A promessa letal focada na Dor Oculta e no Desejo central",
            "features_to_cut": [
                "Funcionalidade 1 inútil da ideia original"
            ],
            "must_have_features": [
                "Feature 1 que resolve a dor mapeada"
            ],
            "price_anchor_logic": "Como devemos ancorar o preço? (Comparado a quê?)"
        }}
        """
        print("🛠️ Ativando Pilar Intermediário: O Engenheiro de Produto (com Matriz ERRC)...")
        return self._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.6)

    def run_pillar6_alchemist_closer(self, target_product: dict, anthropologist_json: dict, brand_book_json: dict) -> dict:
        sys_prompt = """Você é um Behavioral Economist e Direct Response Copywriter de Elite.
        Sua ciência: Prospect Theory (Kahneman), Cialdini (Pre-suasion) e Eugene Schwartz.
        Seu objetivo: Criar uma Arquitetura de Escolha onde dizer 'NÃO' pareça estúpido.
        REGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing. Se o briefing aponta para um serviço, não crie ofertas de cursos. Não invente ofertas, bônus gratuitos, mentorias, e-books, consultorias ou preços falsos que não constem na estrutura do produto atual. Foque no valor absoluto do produto real."""
        
        user_prompt = f"""
        Produto: {json.dumps(target_product)}
        Dores e Sombras da Tribo: {json.dumps(anthropologist_json)}
        Tom de Voz e Restrições: {json.dumps(brand_book_json)}
        
        RETORNE ESTE SCHEMA JSON EXATO PARA O SISTEMA MONTAR A VSL E FUNIL:
        {{
            "offer_engineering": {{
                "unique_mechanism": "O nome científico/inovador que daremos à solução para evitar comparação de preço.",
                "risk_reversal": "A garantia insana que destrói a aversão à perda (Kahneman)."
            }},
            "vsl_liquid_blocks": [
                {{"type": "Pattern Interrupt", "copy": "A primeira frase chocante que ataca o inimigo."}},
                {{"type": "Shadow Agitation", "copy": "A frase que aperta a vergonha/dor oculta mapeada."}},
                {{"type": "Mechanism Reveal", "copy": "Apresentação da solução como a única salvação lógica."}},
                {{"type": "Decoy Price Drop", "copy": "A ancoragem de valor irreal seguida pela queda abrupta."}}
            ],
            "angle_based_remarketing": [
                {{"day": 1, "angle": "Lógica / ROI", "ad_copy": "..."}},
                {{"day": 2, "angle": "Medo / Escassez", "ad_copy": "..."}},
                {{"day": 3, "angle": "Identidade / Ego", "ad_copy": "..."}}
            ]
        }}
        """
        print("💰 Ativando Pilar 6: O Alquimista de Conversão...")
        return self._call_json_agent(user_prompt, sys_prompt, role="copy", temperature=0.5)

    def run_pillar_scientific_reviewer(self, draft_plan: dict) -> dict:
        sys_prompt = """Você é o Diretor Científico de Growth, especializado em refutar falácias de marketing.
        Você odeia achismos. Você caça promessas vazias, gargalos lógicos em funis, ofertas superficiais e falta de prova empírica.
        Sua missão é pegar o plano estratégico elaborado pela equipe, e destruí-lo com argumentos de negócios focados em escala (LTV, CAC, CVR).
        Seja rigoroso, crítico e focado em fazer o projeto atingir os 8 dígitos."""
        
        user_prompt = f"""
        Aqui está o Dossiê Base de Marketing (Versão 1):
        {json.dumps(draft_plan)}
        
        RETORNE ESTE SCHEMA JSON EXATO APONTANDO AS FALHAS E EXIGINDO MELHORIAS:
        {{
            "critical_flaws": [
                {{"component": "nome do componente com falha", "flaw_description": "por que isso vai quebrar em escala", "scientific_reason": "embasamento comportamental/econômico do erro"}}
            ],
            "missing_empirical_evidence": [
                "O que falta provar na oferta ou na copy para que ela seja crível"
            ],
            "scale_bottlenecks": [
                "Onde este plano atual encontra um gargalo (ex: CAC caro demais, LTV não justificado)"
            ],
            "demanded_changes": [
                "Lista de ordens executivas para a equipe de recalibração"
            ]
        }}
        """
        print("🔬 Ativando o Auditor Científico de Growth...")
        return self._call_json_agent(user_prompt, sys_prompt, role="auditor", temperature=0.0)

    def run_pillar_recalibrator(self, draft_plan: dict, reviewer_feedback: dict, manager_feedback: str = None) -> dict:
        sys_prompt = """Você é o Growth Architect Master. O cérebro final da operação.
        Você sabe ouvir as críticas do Diretor Científico e as orientações do Gestor Humano, e tem a habilidade de refatorar planos imperfeitos em Máquinas de 8 Dígitos.
        Sua função é gerar o Dossiê Final resolvendo todos os problemas apontados, sem criar atrito, mantendo a agressividade e a elegância."""
        
        human_input = f"\nFeedback extra do GESTOR DA CONTA (Humano): {manager_feedback}" if manager_feedback else "\nNenhum feedback humano adicional."
        
        user_prompt = f"""
        O plano original foi: {json.dumps(draft_plan)}
        
        A Auditoria Científica encontrou as seguintes falhas críticas: {json.dumps(reviewer_feedback)}
        {human_input}
        
        Sua missão: REESCREVER o plano consolidado. Adote as correções, implemente as exigências e crie um plano blindado.
        
        RETORNE O PLANO RECALIBRADO NESTE SCHEMA JSON EXATO (O Dossiê Final):
        {{
            "product_and_offer_refined": {{
                "unique_mechanism": "mecanismo melhorado à prova de falhas",
                "core_promise": "promessa ancorada na dor e com escala ltv",
                "risk_reversal": "garantia aprimorada"
            }},
            "copy_and_conversion_upgrades": {{
                "vsl_changes": "Como a VSL foi melhorada",
                "new_vsl_blocks": [
                    {{"type": "Pattern Interrupt", "copy": "Nova copy mais agressiva e calcada na realidade"}},
                    {{"type": "Mechanism Reveal", "copy": "Nova copy"}}
                ]
            }},
            "macro_strategy_recalibrated": {{
                "core_objective": "Objetivo de escala (CAC/LTV ajustado)",
                "viral_angle_selected": "Ângulo com empirismo",
                "tessera_column": "Onde focar primeiro na gestão"
            }}
        }}
        """
        return self._call_json_agent(user_prompt, sys_prompt, role="architect", temperature=0.4)
    def run_social_content_strategist(self, campaign_text: str, brand_dossier: dict) -> dict:
        sys_prompt = """Você é o Estrategista Mestre de Social Media.
        Sua mente combina Philip Kotler (Marketing 4.0, cocriação de valor), Eugene Schwartz (5 Níveis de Consciência) e Gary Vaynerchuk (Jab, Jab, Jab, Right Hook).
        Sua missão é pegar a Copy de Vendas (Campanha Base) e transformá-la em uma ESTRATÉGIA DE REDES SOCIAIS de 30 dias para dominar a autoridade.
        
        Você DEVE retornar estritamente no formato JSON abaixo:
        {
            "strategy_core": {
                "kotler_community_value": "Como vamos gerar valor para a comunidade e humanizar a marca",
                "schwartz_funnel_mapping": {
                    "tofu_unaware_problem": "Ângulos para Topo de Funil (Conscientizar do problema)",
                    "mofu_solution_product": "Ângulos para Meio de Funil (Apresentar nossa Engenharia de Reconhecimento)",
                    "bofu_most_aware": "Ângulos para Fundo de Funil (Oferta Irrecusável, Escassez)"
                },
                "garyv_jab_hook_ratio": "Proporção de conteúdo de valor vs conteúdo de venda"
            },
            "content_pillars": [
                {
                    "name": "Nome do Pilar 1",
                    "description": "Descrição",
                    "format": "Reels / Carrossel / Stories",
                    "funnel_stage": "TOFU/MOFU/BOFU"
                },
                {
                    "name": "Nome do Pilar 2",
                    "description": "Descrição",
                    "format": "Reels / Carrossel / Stories",
                    "funnel_stage": "TOFU/MOFU/BOFU"
                }
            ],
            "editorial_calendar_first_week": [
                {
                    "day": "Dia 1",
                    "type": "Jab (Valor) ou Right Hook (Venda)",
                    "post_format": "Ex: Reels Curto",
                    "hook_idea": "Ideia do gancho para os primeiros 3 segundos",
                    "caption_summary": "Resumo do que vai na legenda",
                    "call_to_action": "O que o usuário deve fazer"
                }
            ]
        }
        """

        user_prompt = f"""
        DOSSIÊ DA MARCA:
        {json.dumps(brand_dossier, ensure_ascii=False, indent=2)}

        CAMPANHA DE VENDAS REFINADA (O CORE DA OFERTA):
        {campaign_text[:8000]} # Limitando para não estourar o token, focar na VSL/LSL

        Com base nessa campanha e no perfil, construa a Estratégia de Conteúdo Orgânico para construir autoridade incontestável e vender o serviço (DFY Link Pages por R$ 50).
        """
        print("📱 Ativando O Estrategista de Social Media (Kotler, Schwartz, Gary V)...")
        return self._call_json_agent(user_prompt, sys_prompt, role="social_strategist", temperature=0.5)

# FIM DA CLASSE AI_ENGINE