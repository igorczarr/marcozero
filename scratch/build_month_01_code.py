import sys

month_01_py = '''# =========================================================================
# MÊS 1 — FUNDAÇÃO ESTRATÉGICA E INTELIGÊNCIA DE MERCADO (12 MISSÕES, SEMANAS 1-4)
# =========================================================================

MONTH_01_MISSIONS = [
    # ---------------- SEMANA 1 (GLOBAL WEEK 1): IMERSÃO & ARENA ----------------
    _m(
        "m01.m1_1",
        1,
        1,
        "fundacao",
        "Missão 1.1 — Apresentar o negócio ao Marco Zero",
        25,
        "{nome}, o Marco Zero não é um formulário burocrático nem um checklist de tarefas operacionais precipitadas. Esta imersão inicial constrói o Perfil Estratégico de {marca} em 9 dimensões para que o sistema assuma a inteligência pesada de pesquisa e mercado.",
        [
            "Responda à entrevista estratégica guiada cobrindo identidade, histórico, equipe, oferta e canais de {marca}.",
            "Indique o ticket médio ({ticket}), a estimativa de custos diretos e a capacidade operacional mensal da sua empresa.",
            "Informe o status atual de sua página (se possui, se não possui, se está em produção ou se aguarda criação pela equipe técnica).",
            "Anexe ou aponte links de materiais comerciais existentes (propostas, apresentações, catálogos ou redes sociais).",
        ],
        "Entrevista Estratégica de Entrada & Perfil do Negócio (Template M1.1)",
        "PERFIL ESTRATÉGICO DO NEGÓCIO ({marca}):\\n\\n"
        "1. IDENTIDADE & OPERAÇÃO:\\n- Empresa: {marca}\\n- Segmento / Nicho: {nicho}\\n- Localização e Atuação: {cidade}\\n- Estrutura: [Solo / Equipe enxuta / Sócios]\\n\\n"
        "2. OFERTA & ECONOMIA:\\n- Oferta Principal Atual: {oferta_curta}\\n- Ticket Médio Estimado: {ticket}\\n- Capacidade Mensal de Atendimento: ___ clientes\\n- Margem Estimada: ___%\\n\\n"
        "3. CANAIS & PONTOS DE CONTATO:\\n- Como recebe clientes hoje: [Indicação / WhatsApp / Busca / Anúncios]\\n- Status de sua página: [Possui / Não possui / Em produção / A definir]\\n\\n"
        "4. AMBIÇÃO ESTRATÉGICA:\\n- Meta de faturamento ou contratos para os próximos 12 meses: {meta}\\n- Principal dor comercial imediata: ___",
        "Perfil Estratégico do Negócio preenchido com contexto suficiente para orientar a pesquisa e a inteligência competitiva.",
        "Perfil Estratégico do Negócio validado e registrado no Cockpit (Ativo M1.1).",
        mission_role="principal",
        intensity_tier="essencial",
        why_now="Sem entender as dimensões reais de operação, economia e ambição de {marca}, qualquer ação comercial ou de marketing seria mero palpite dispersivo.",
        what_to_do="Completar a entrevista estruturada de entrada para alimentar o motor de inteligência e diagnóstico do Marco Zero.",
        how_to_do="Preencha os campos com a realidade do seu momento presente, sem tentar embelezar dados. Fatos transparentes produzem estratégias certeiras.",
        deliverable="Perfil Estratégico do Negócio (Ativo M1.1).",
        next_step_unlocks="Alimenta o motor de diagnóstico e destrava a construção do Raio-X Empresarial 360° na Missão 1.2.",
        implementation_intention="Ao sentar para preencher, responderei com base nos números reais do último trimestre, sem arredondar para cima.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_2",
        1,
        1,
        "diagnostico",
        "Missão 1.2 — Construir o raio-X empresarial",
        30,
        "O Marco Zero transforma os dados da imersão em um Diagnóstico 360° de {marca} em 6 dimensões. A regra de ouro é separar com rigor o que foi Declarado pelo fundador, o que foi Observado em fontes concretas e o que é Interpretado provisoriamente.",
        [
            "Revise as 6 dimensões do Raio-X: Mercado, Público, Oferta, Comercial, Operação e Economia.",
            "Confira se as informações declaradas sobre {oferta_curta} e capacidade coincidem com a prática diária.",
            "Valide as observações de atrito comercial levantadas pelo sistema nos pontos de contato atuais.",
            "Aprove ou ajuste as 3 hipóteses interpretadas provisórias sobre a sustentabilidade e os gargalos do negócio.",
        ],
        "Raio-X Empresarial 360° — Diagnóstico de Realidade (Template M1.2)",
        "RAIO-X EMPRESARIAL 360° ({marca}):\\n\\n"
        "1. MERCADO & ARENA:\\n- Declarado: Atua no nicho de {nicho}.\\n- Observado: Categoria com forte concorrência por preço e mensagens padronizadas.\\n- Interpretado (Hipótese): Espaço claro para diferenciação por especialidade e método de entrega.\\n\\n"
        "2. PÚBLICO & DEMANDA:\\n- Declarado: Atende {publico}.\\n- Observado: Compradores com dúvida recorrente sobre escopo e prazo.\\n- Interpretado (Hipótese): Necessidade de clarificar a proposta antes do envio de orçamento.\\n\\n"
        "3. OFERTA & PRODUTO:\\n- Declarado: {oferta}\\n- Observado: Escopo amplo, risco de dispersão na entrega.\\n- Interpretado (Hipótese): Uma oferta de entrada focada aumentará a taxa de fechamento.\\n\\n"
        "4. COMERCIAL & CONVERSÃO:\\n- Declarado: Conversas manuais no WhatsApp.\\n- Observado: Sem roteiro padronizado de qualificação; follow-up dependente de memória.\\n\\n"
        "5. OPERAÇÃO & CAPACIDADE:\\n- Declarado: Atendimento direto pelo fundador.\\n- Observado: Gargalo de tempo em tarefas operacionais de atendimento.\\n\\n"
        "6. ECONOMIA & SUSTENTABILIDADE:\\n- Declarado: Ticket médio de {ticket}.\\n- Observado: Margem suficiente para crescer, dependente de regularidade de fechamento.",
        "Raio-X empresarial revisado com validação das distinções entre declarado, observado e interpretado.",
        "Diagnóstico Raio-X 360° validado e registrado na Memória Estratégica (Ativo M1.2).",
        mission_role="construcao",
        intensity_tier="essencial",
        why_now="A maioria das empresas toma decisões com base no que 'acha' que é verdade. Separar o que é fato observado do que é suposição evita investimentos errados.",
        what_to_do="Revisar o diagnóstico gerado pelo sistema e validar as forças e gargalos operacionais do negócio.",
        how_to_do="Leia atentamente os 6 blocos do Raio-X ao lado. Se alguma hipótese não fizer sentido, edite-a com base na sua rotina real.",
        deliverable="Raio-X Empresarial 360° do Negócio (Ativo M1.2).",
        next_step_unlocks="Fornece o alicerce para identificar a Arena Competitiva e os concorrentes reais na Missão 1.3.",
        implementation_intention="Ao analisar o Raio-X, serei honesto sobre os gargalos operacionais que travam as vendas hoje.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_3",
        1,
        1,
        "mercado",
        "Missão 1.3 — Identificar a arena competitiva da empresa",
        35,
        "{nome}, {marca} não disputa clientes apenas com os dois ou três concorrentes conhecidos da vizinhança ou da rede. A arena real é composta por 5 camadas: concorrentes diretos, indiretos, soluções substitutas, alternativas informais e a própria inércia do comprador.",
        [
            "Liste os concorrentes diretos que ofertam soluções semelhantes no mesmo segmento ({nicho}).",
            "Mapeie concorrentes indiretos e alternativas substitutas (ferramentas, softwares, tutoriais ou soluções caseiras).",
            "Identifique alternativas informais (planilhas improvisadas, parentes, 'fazer por conta própria').",
            "Descreva a inércia: por que os clientes em potencial adiam ou decidem não contratar nada?",
        ],
        "Mapa Inicial da Arena Competitiva em 5 Camadas (Template M1.3)",
        "MAPA DA ARENA COMPETITIVA ({marca}):\\n\\n"
        "CAMADA 1 — CONCORRENTES DIRETOS (Quem vende a mesma coisa):\\n"
        "- Concorrente A: ___ (Promessa: ___)\\n"
        "- Concorrente B: ___ (Promessa: ___)\\n\\n"
        "CAMADA 2 — CONCORRENTES INDIRETOS (Outras formas de resolver o problema):\\n"
        "- Exemplo: Clínicas integradas / Agências completas / Cursos / Assessorias\\n\\n"
        "CAMADA 3 — SOLUÇÕES SUBSTITUTAS (Ferramentas e tecnologia):\\n"
        "- Ferramentas automáticas / Aplicativos / Plataformas self-service\\n\\n"
        "CAMADA 4 — ALTERNATIVAS INFORMAIS (O famoso 'jeitinho'):\\n"
        "- Fazer internamente com funcionário / Pedir ajuda informal / Planilhas manuais\\n\\n"
        "CAMADA 5 — INÉRCIA (O maior concorrente de todos):\\n"
        "- Por que o cliente não compra nada: 'Está caro', 'Deixo para o mês que vem', 'Tenho medo de me arrepender'\\n"
        "- Custo de não fazer nada para o comprador: ___",
        "Mapa da Arena Competitiva categorizado nas 5 camadas com concorrentes e alternativas documentadas.",
        "Mapa da Arena Competitiva validado e integrado à inteligência de mercado (Ativo M1.3).",
        mission_role="campo",
        intensity_tier="essencial",
        why_now="Achar que concorre apenas com quem tem a mesma placa na rua cega o negócio para as soluções substitutas e para o maior concorrente de todos: a inércia.",
        what_to_do="Estruturar o mapa amplo de alternativas com as quais o seu comprador compara a sua oferta.",
        how_to_do="Lembre-se das últimas propostas não fechadas: o que o cliente fez em vez de fechar com você? Isso revelará os verdadeiros substitutos.",
        deliverable="Mapa Inicial da Arena Competitiva (Ativo M1.3).",
        next_step_unlocks="Fecha o marco da Semana 1 e prepara o terreno para a inteligência profunda de mercado da Semana 2.",
        implementation_intention="Identificarei ao menos duas alternativas substitutas que meus clientes costumam tentar antes de me procurar.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),

    # ---------------- SEMANA 2 (GLOBAL WEEK 2): INTELIGÊNCIA & MERCADO ----------------
    _m(
        "m01.m1_4",
        1,
        2,
        "mercado",
        "Missão 1.4 — Mapear o mercado e compreender a categoria",
        25,
        "Entender como a categoria de {nicho} se apresenta publicamente é o primeiro passo para não cometer os mesmos erros dos concorrentes. Vamos mapear produtos comuns, modelos de negócio, promessas frequentes e canais de descoberta.",
        [
            "Analise os padrões visuais e discursivos predominantes na categoria de {nicho}.",
            "Mapeie quais modelos comerciais predominam (cobrança pontual, mensalidade, comissão, pacote fechado).",
            "Identifique as 3 promessas mais repetidas que os compradores encontram em todos os lugares.",
            "Registre por onde os compradores começam a procurar quando precisam dessa solução.",
        ],
        "Panorama da Categoria e Dinâmica de Mercado (Template M1.4)",
        "PANORAMA DA CATEGORIA ({nicho}):\\n\\n"
        "1. MODELOS DE NEGÓCIO PREDOMINANTES:\\n- Modelo A: Cobrança por hora / sessão / projeto pontual\\n- Modelo B: Contratos mensais com escopo indefinido\\n\\n"
        "2. CANAIS DE DESCOBERTA MAIS COMUNS:\\n- Onde o comprador pesquisa: Busca do Google, Instagram, indicação de conhecidos, feiras locais.\\n\\n"
        "3. BENEFÍCIOS E PROMESSAS PADRÃO DA CATEGORIA:\\n- Promessa 1: 'Mais qualidade e excelência no atendimento'\\n- Promessa 2: 'Resultados rápidos e garantidos'\\n- Promessa 3: 'Atendimento humanizado e personalizado'\\n*(Nota: Promessas genéricas que já não diferenciam ninguém)*\\n\\n"
        "4. MUDANÇAS E TENDÊNCIAS OBSERVÁVEIS:\\n- O que está mudando no comportamento de compra: Compradores mais cautelosos, exigindo demonstração prévia e transparência de escopo.",
        "Panorama da categoria concluído com modelos de negócio, canais de descoberta e clichês de promessas documentados.",
        "Panorama da Categoria e Dinâmica de Mercado estruturado (Ativo M1.4).",
        mission_role="principal",
        intensity_tier="essencial",
        why_now="Quem não conhece os clichês da sua própria categoria acaba caindo na armadilha de prometer exatamente as mesmas coisas genéricas que todo mundo promete.",
        what_to_do="Documentar a forma como o mercado se apresenta para identificar onde a mensagem está saturada.",
        how_to_do="Abra 5 perfis e sites do seu setor. Anote as palavras que todos usam na biografia. Elas formam a lista de expressões a evitar.",
        deliverable="Panorama da Categoria e Dinâmica de Mercado (Ativo M1.4).",
        next_step_unlocks="Abre o caminho para a análise comparativa de 5 a 8 competidores na Missão 1.5.",
        implementation_intention="Anotarei os três clichês mais batidos da minha categoria para garantir que a mensagem de {marca} fuja deles.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_5",
        1,
        2,
        "concorrencia",
        "Missão 1.5 — Realizar uma análise competitiva aprofundada",
        40,
        "Esta missão é o núcleo de inteligência da Semana 2. Vamos dissecar entre 5 e 8 competidores relevantes de {marca} em 10 dimensões analíticas para descobrir exatamente onde estão as brechas comerciais que eles deixam abertas.",
        [
            "Selecione de 5 a 8 competidores relevantes identificados na arena competitiva.",
            "Preencha a matriz comparando promessa principal, oferta visível, provas, canais e diferenciais declarados.",
            "Identifique as forças reais que tornam alguns desses competidores fortes no mercado.",
            "Aponte as principais limitações observáveis e as lacunas de atendimento ou comunicação que nenhum deles resolve.",
        ],
        "Dossiê de Benchmark Competitivo em 10 Dimensões (Template M1.5)",
        "MATRIZ DE BENCHMARK COMPETITIVO ({marca}):\\n\\n"
        "QUADRO COMPARATIVO (5 a 8 Competidores):\\n"
        "| Competidor | Promessa Central | Oferta Visível | Provas Apresentadas | Canais de Atração | Pontos Fortes | Limitações Visíveis | Brecha Aberta |\\n"
        "| Competidor 1 | 'A mais tradicional' | Pacote genérico | Depoimentos soltos | Instagram | Reconhecimento de marca | Atendimento lento e impessoal | Acolhimento ágil |\\n"
        "| Competidor 2 | 'O mais barato' | Serviço básico | Nenhuma evidente | Google Ads | Preço baixo | Falhas de entrega e suporte | Qualidade com escopo fechado |\\n"
        "| Competidor 3 | 'Inovador e digital' | Assinatura | Prints de WhatsApp | TikTok / Reels | Comunicação jovem | Falta de comprovação técnica | Método estruturado |\\n"
        "| ... | ... | ... | ... | ... | ... | ... | ... |\\n\\n"
        "SÍNTESE DE INTELIGÊNCIA COMPETITIVA:\\n"
        "1. O que todos prometem igual: Rapidez, qualidade e dedicação.\\n"
        "2. O que quase nenhum deles demonstra: Processo claro passo a passo e garantia de escopo.\\n"
        "3. A maior brecha identificada para {marca}: Atendimento consultivo focado em {nicho} com tempo de resposta imediato.",
        "Matriz comparativa preenchida para 5 a 8 concorrentes com identificação clara de lacunas de mercado.",
        "Dossiê de Inteligência Competitiva consolidado (Ativo M1.5).",
        mission_role="construcao",
        intensity_tier="essencial",
        why_now="A vantagem competitiva não é inventada no vácuo; ela nasce exatamente das falhas e das promessas vazias que os concorrentes deixam sem cumprir.",
        what_to_do="Avaliar de 5 a 8 competidores sob critérios objetivos de promessa, prova, canal e fraquezas.",
        how_to_do="Use a tabela ao lado. Avalie como se você fosse um comprador exigente procurando motivos para desconfiar de cada um.",
        deliverable="Dossiê de Inteligência Competitiva (Ativo M1.5).",
        next_step_unlocks="Permite investigar a voz pública e entregar o Primeiro Valor Estratégico (PVE) na Missão 1.6.",
        implementation_intention="Ao comparar os concorrentes, focarei em descobrir o que eles prometem mas não conseguem provar.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_6",
        1,
        2,
        "mercado",
        "Missão 1.6 — Investigar a voz pública do mercado",
        30,
        "{nome}, até o 7º dia no Marco Zero você recebe o Primeiro Valor Estratégico (PVE): a descoberta do que os clientes reais estão dizendo publicamente sobre a sua categoria (em avaliações do Google, Reclame Aqui, fóruns e comentários em redes).",
        [
            "Examine os sinais públicos coletados pelo sistema sobre insatisfações e dúvidas de compradores no nicho de {nicho}.",
            "Identifique as 5 perguntas mais repetidas que os compradores fazem antes de tomar uma decisão.",
            "Documente as 3 queixas mais frequentes sobre serviços ou produtos similares no mercado.",
            "Registre o vocabulário real, as metáforas e as palavras literais que os clientes usam para descrever seu sofrimento.",
        ],
        "Mapa da Voz Pública do Mercado & Primeiro Valor Estratégico (Template M1.6)",
        "RELATÓRIO DE VOZ PÚBLICA DO MERCADO — PVE 7 DIAS ({marca}):\\n\\n"
        "1. AS 5 PERGUNTAS MAIS COMUNS DOS COMPRADORES ANTES DE FECHAR:\\n"
        "1) 'Quanto tempo vai demorar para eu ver o primeiro resultado?'\\n"
        "2) 'O que exatamente está incluso nesse valor?'\\n"
        "3) 'E se não der certo no meu caso específico?'\\n"
        "4) 'Vocês atendem ou dão suporte depois que eu pagar?'\\n"
        "5) 'Preciso me preocupar com custos adicionais surpresa?'\\n\\n"
        "2. AS 3 PRINCIPAIS QUEIXAS REGISTRADAS COM CONCORRENTES (Google Reviews / Reclame Aqui):\\n"
        "- Queixa 1: 'Demoram dias para responder no WhatsApp depois que fechei o contrato.'\\n"
        "- Queixa 2: 'Prometeram mundos e fundos, mas na hora da entrega foi tudo genérico.'\\n"
        "- Queixa 3: 'Ficaram me empurrando taxas e serviços extras não combinados.'\\n\\n"
        "3. VOCABULÁRIO LITERAL DO CLIENTE (Palavras para usar na sua comunicação):\\n"
        "- Expressões de alívio: 'Paz de espírito', 'Tirar esse peso das costas', 'Saber exatamente o próximo passo'.\\n"
        "- Expressões de dor: 'Estou perdido', 'Dinheiro jogado no lixo', 'Sensação de estar sendo enrolado'.\\n\\n"
        "PRIMEIRO VALOR ESTRATÉGICO CONSOLIDADO: Agora você sabe exatamente o que irrita o comprador e quais palavras destravam sua confiança.",
        "Mínimo de 10 sinais públicos reais documentados com dúvidas, queixas e vocabulário espontâneo do comprador.",
        "Mapa da Voz Pública do Mercado e Primeiro Valor Estratégico (PVE) registrado (Ativo M1.6).",
        mission_role="campo",
        intensity_tier="essencial",
        why_now="Chegar ao 7º dia sem uma entrega de valor concreto aumenta a frustração. O PVE entrega clareza sobre o comprador que o empreendedor levaria meses para mapear sozinho.",
        what_to_do="Documentar as dores, dúvidas e expressões literais dos compradores coletadas em fontes públicas abertas.",
        how_to_do="Leia as avaliações reais de clientes em concorrentes no Google Maps ou fóruns. Copie frases exatas ditas pelos compradores.",
        deliverable="Mapa da Voz Pública do Mercado & PVE (Ativo M1.6).",
        next_step_unlocks="Fecha o marco da Semana 2 e desbloqueia o mapeamento de situações de compra na Semana 3.",
        implementation_intention="Registrarei três expressões literais que clientes usam para incorporar imediatamente nas minhas conversas de vendas.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),

    # ---------------- SEMANA 3 (GLOBAL WEEK 3): PÚBLICO & OFERTA ----------------
    _m(
        "m01.m1_7",
        1,
        3,
        "publico",
        "Missão 1.7 — Identificar segmentos e situações prioritárias de compra",
        25,
        "Personas genéricas com idade e hobbies inventados não ajudam a vender. O que move a compra são as Situações Reais de Compra: em que circunstância exata a necessidade aparece, qual foi o gatilho e qual a urgência do comprador?",
        [
            "Mapeie os 2 a 3 segmentos reais de clientes que procuram {marca}.",
            "Identifique o evento disparador (gatilho) que faz o cliente acordar e decidir buscar ajuda agora.",
            "Analise o nível de urgência, o medo do erro e as alternativas imediatas consideradas em cada situação.",
            "Escolha a Situação de Compra Prioritária número 1 para concentrar o esforço inicial de posicionamento.",
        ],
        "Mapa de Segmentos e Situações Reais de Compra (Template M1.7)",
        "SITUAÇÕES REAIS DE COMPRA ({marca}):\\n\\n"
        "SITUAÇÃO PRIORITÁRIA 1 (Maior Urgência & Melhor Ticket):\\n"
        "- Quem é: {publico}\\n"
        "- Gatilho desencadeador: [Ex: O problema estourou e não pode mais ser adiado / Notificação legal / Perda financeira / Dor física]\\n"
        "- O que tenta resolver: Solução definitiva em prazo curto sem risco de retrabalho.\\n"
        "- O que já tentou antes: Soluções caseiras, ferramentas grátis ou um concorrente barato que deu errado.\\n"
        "- Urgência: Alta (precisa resolver em dias).\\n"
        "- Alternativas em mente: Fazer nada vs. Contratar o concorrente de sempre.\\n\\n"
        "SITUAÇÃO SECUNDÁRIA 2 (Planejada):\\n"
        "- Quem é: Comprador preventivo planejando melhoria estrutural.\\n"
        "- Gatilho: Início de novo trimestre, expansão ou mudança de fase.\\n"
        "- Urgência: Média (avalia propostas com calma).\\n\\n"
        "DECISÃO ESTRATÉGICA: A comunicação principal de {marca} focará na Situação Prioritária 1.",
        "Duas ou três situações reais de compra documentadas com gatilho, urgência e seleção da situação prioritária.",
        "Mapa de Segmentos e Situações de Compra Prioritárias registrado (Ativo M1.7).",
        mission_role="principal",
        intensity_tier="essencial",
        why_now="Tentar falar com todo mundo ao mesmo tempo faz a mensagem parecer irrelevante para todos. Escolher a situação de maior urgência aumenta a conversão imediata.",
        what_to_do="Identificar a circunstância de vida ou negócio que mais empurra o comprador para a sua oferta.",
        how_to_do="Pense nos últimos clientes que fecharam rápido: o que havia acabado de acontecer com eles antes de mandarem mensagem?",
        deliverable="Mapa de Segmentos e Situações de Compra Prioritárias (Ativo M1.7).",
        next_step_unlocks="Permite auditar a arquitetura da sua oferta em relação a essa situação na Missão 1.8.",
        implementation_intention="Identificarei com precisão o gatilho que faz o comprador perder o sono antes de me contratar.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_8",
        1,
        3,
        "oferta",
        "Missão 1.8 — Auditar a arquitetura da oferta atual",
        35,
        "Vender o que o cliente não entende ou não confia custa caro. Vamos auditar a oferta prioritária de {marca} ({oferta_curta}) em 8 componentes: escopo, entregáveis, promessa plausível, inclusões, exclusões, processo, provas e atritos.",
        [
            "Descreva com precisão cirúrgica a entrega de {oferta_curta}: o que o cliente recebe concretamente?",
            "Verifique se as promessas são demonstráveis ou se parecem exageradas / genéricas.",
            "Deixe explícito o que NÃO está incluído para blindar a operação contra clientes exigindo retrabalho.",
            "Identifique onde o cliente costuma hesitar ou fazer perguntas repetidas durante a negociação.",
        ],
        "Auditoria da Arquitetura da Oferta Prioritária (Template M1.8)",
        "AUDITORIA DA ARQUITETURA DA OFERTA ({marca}):\\n\\n"
        "1. ANATOMIA DA OFERTA PRIORITÁRIA:\\n- Nome da Solução: {oferta_curta}\\n- A quem se destina: Compradores na situação prioritária identificada na M1.7\\n- Transformação Concreta Prometida: [Benefício observável sem promessas milagrosas]\\n\\n"
        "2. ESCOPO & ENTREGÁVEIS:\\n- O que está incluso (passo a passo):\\n  1. Diagnóstico / Avaliação inicial estruturada\\n  2. Execução do plano técnico em ___ dias\\n  3. Sessão ou relatório de entrega e validação final\\n- O que NÃO está incluso (limites claros): Suporte fora do horário comercial, customizações fora do escopo homologado.\\n\\n"
        "3. PROVAS DE SUSTENTAÇÃO:\\n- Evidências reais disponíveis hoje: Casos anteriores, certificados, tempo de mercado ({diferencial}).\\n\\n"
        "4. AUDITORIA DE ATRITO:\\n- Onde o comprador trava: Hesitação no preço ({ticket}) ou medo de não conseguir aplicar.\\n- Correção necessária: Incluir roteiro de acompanhamento inicial nos primeiros 15 dias.",
        "Oferta prioritária auditada com escopo, entregáveis, limites, promessa verificável e plano de redução de atrito.",
        "Auditoria da Arquitetura da Oferta concluída e documentada (Ativo M1.8).",
        mission_role="construcao",
        intensity_tier="essencial",
        why_now="Ofertas confusas geram negociações arrastadas e clientes insatisfeitos no pós-venda. Clareza cirúrgica de escopo acelera o fechamento.",
        what_to_do="Revisar a composição e os limites da sua oferta para alinhá-la perfeitamente às dores reais da demanda.",
        how_to_do="Liste exatamente o que você entrega. Se houver itens que causam dor de cabeça recorrente, remova-os ou cobre à parte.",
        deliverable="Auditoria da Arquitetura da Oferta (Ativo M1.8).",
        next_step_unlocks="Alimenta a avaliação de viabilidade comercial e financeira na Missão 1.9.",
        implementation_intention="Definirei ao menos um limite de escopo inegociável para evitar retrabalho não remunerado.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_9",
        1,
        3,
        "viabilidade",
        "Missão 1.9 — Avaliar a viabilidade comercial e operacional",
        30,
        "Uma estratégia brilhante morre se a operação for financeiramente insustentável ou se estourar a capacidade do empreendedor. Vamos calcular a viabilidade inicial de {marca}: ticket, custos diretos, capacidade máxima e riscos operacionais.",
        [
            "Confira a relação entre ticket médio ({ticket}) e custos diretos (ferramentas, insumos, impostos, equipe).",
            "Estime o tempo real em horas que a entrega de cada unidade da oferta consome do negócio.",
            "Calcule a capacidade operacional máxima de atendimento simultâneo sem colapso de prazo ou qualidade.",
            "Mapeie os 2 principais riscos comerciais (sazonalidade, dependência de canal único ou inadimplência).",
        ],
        "Diagnóstico Inicial de Viabilidade Comercial e Operacional (Template M1.9)",
        "DIAGNÓSTICO DE VIABILIDADE INICIAL ({marca}):\\n\\n"
        "1. ECONOMIA UNITÁRIA ESTIMADA:\\n- Preço de Venda / Ticket Médio: {ticket}\\n- Custos Diretos Variáveis por entrega: R$ ___\\n- Margem de Contribuição Unitária: R$ ___ (___%)\\n\\n"
        "2. CAPACIDADE OPERACIONAL MÁXIMA:\\n- Horas dedicadas por entrega: ___ horas\\n- Clientes atendidos com folga operacional: ___ clientes/mês\\n- Clientes atendidos no limite máximo (teto): ___ clientes/mês\\n\\n"
        "3. LIMITES E GARGALOS IDENTIFICADOS:\\n- Gargalo 1: Dependência direta do tempo do fundador para a entrega técnica.\\n- Gargalo 2: Fluxo de caixa vulnerável a atrasos ou cancelamentos pontuais.\\n\\n"
        "4. LEITURA DE VIABILIDADE DO MARCO ZERO:\\n- Modelo Atual: Viável e sustentável para crescimento até a meta de {meta}.\\n- Recomendação: Proteger o tempo do fundador padronizando a entrega na Semana 4.",
        "Ficha de viabilidade preenchida com economia unitária, capacidade operacional máxima e riscos documentados.",
        "Diagnóstico Inicial de Viabilidade Comercial e Operacional registrado (Ativo M1.9).",
        mission_role="campo",
        intensity_tier="essencial",
        why_now="Crescer sem saber a capacidade real de entrega gera entregas atrasadas e clientes descontentes. O crescimento seguro exige economia sob controle.",
        what_to_do="Estimar a margem unitária e o limite real de clientes que o negócio suporta atender com qualidade.",
        how_to_do="Divida as horas úteis da semana pelo tempo que um cliente médio exige. Seja realista com tempo de descanso e gestão.",
        deliverable="Diagnóstico Inicial de Viabilidade Comercial e Operacional (Ativo M1.9).",
        next_step_unlocks="Fecha o marco da Semana 3 e abre a síntese de vantagem competitiva na Semana 4.",
        implementation_intention="Definirei o teto máximo de clientes ativos mensais para garantir padrão premium sem exaustão.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),

    # ---------------- SEMANA 4 (GLOBAL WEEK 4): VANTAGEM & EXECUÇÃO ----------------
    _m(
        "m01.m1_10",
        1,
        4,
        "estrategia",
        "Missão 1.10 — Construir o Mapa de Oportunidades Competitivas",
        30,
        "Esta missão é o ponto alto da inteligência do Mês 1. Vamos cruzar as dores da voz pública e as falhas dos concorrentes com as forças reais de {marca}, classificando as oportunidades em: Priorizar Imediatamente, Investigar no Mês 2 ou Descartar.",
        [
            "Cruze as 3 brechas deixadas pelos concorrentes com a Situação de Compra Prioritária.",
            "Identifique onde {marca} tem condições operacionais de ser incontestavelmente superior.",
            "Preencha a Matriz de Oportunidades categorizando cada espaço competitivo.",
            "Eleja a Oportunidade Campeã número 1 que servirá de âncora para a vantagem estratégica.",
        ],
        "Matriz de Oportunidades Competitivas do Negócio (Template M1.10)",
        "MATRIZ DE OPORTUNIDADES COMPETITIVAS ({marca}):\\n\\n"
        "| Oportunidade de Mercado | Evidência na Voz Pública | Capacidade de Entrega da {marca} | Decisão Estratégica |\\n"
        "| 1. Clareza cirúrgica de escopo | Dúvida em 70% dos compradores de concorrentes | Alta (processo pode ser documentado hoje) | PRIORIZAR AGORA |\\n"
        "| 2. Atendimento rápido e consultivo | Queixa nº 1 no Reclame Aqui contra concorrentes | Média (depende de roteiro de WhatsApp) | PRIORIZAR AGORA |\\n"
        "| 3. Pacote mensal de acompanhamento | Desejo de continuidade após a entrega | Média (exige estrutura) | INVESTIGAR NO MÊS 2 |\\n"
        "| 4. Disputar por menor preço da praça | Concorrentes apelam para descontos predatórios | Baixa (destrói margem do negócio) | DESCARTAR |\\n\\n"
        "OPORTUNIDADE CAMPEÃ SELECIONADA:\\n"
        "- Diferenciação por transparência absoluta de escopo e tempo de resposta qualificado, tirando o cliente da guerra de preços.",
        "Matriz de oportunidades preenchida com ao menos 4 oportunidades avaliadas e 1 oportunidade campeã selecionada.",
        "Matriz de Oportunidades Competitivas estruturada (Ativo M1.10).",
        mission_role="principal",
        intensity_tier="essencial",
        why_now="Tentar agarrar todas as oportunidades ao mesmo tempo dispersa foco e dinheiro. Escolher onde NÃO competir é tão importante quanto escolher onde competir.",
        what_to_do="Filtrar os espaços de mercado onde o negócio pode vencer a concorrência sem depender de baixar preço.",
        how_to_do="Escolha uma oportunidade que resolva a maior frustração dos clientes de concorrentes e que seja viável de entregar hoje.",
        deliverable="Matriz de Oportunidades Competitivas (Ativo M1.10).",
        next_step_unlocks="Desbloqueia a formulação da arquitetura de vantagem e comunicação na Missão 1.11.",
        implementation_intention="Descartarei explicitamente qualquer iniciativa de competir por preço baixo neste ciclo.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_11",
        1,
        4,
        "estrategia",
        "Missão 1.11 — Construir a primeira arquitetura de vantagem e comunicação",
        35,
        "{nome}, transformaremos toda a investigação do mês em uma direção estratégica preliminar: o Mapa Estratégico v0.1. Ele unifica público, situação de compra, proposta de valor, diferencial demonstrável, provas e o argumento-guia de comunicação de {marca}.",
        [
            "Defina em uma frase clara para qual público e situação de compra {marca} é a melhor opção.",
            "Formule a Proposta de Valor preliminar explicando o benefício concreto e o mecanismo de entrega.",
            "Destaque os 2 diferenciais demonstráveis que afastam a empresa da concorrência tradicional ({diferencial}).",
            "Redija a mensagem comercial central que guiará todas as conversas, postagens e pontos de contato.",
        ],
        "Arquitetura de Vantagem e Mapa Estratégico v0.1 (Template M1.11)",
        "MAPA ESTRATÉGICO v0.1 ({marca}):\\n\\n"
        "1. PÚBLICO & SITUAÇÃO PRIORITÁRIA:\\n- Para quem: {publico}\\n- Em qual momento: Quando enfrentam a situação crítica identificada na M1.7\\n\\n"
        "2. PROPOSTA DE VALOR PRELIMINAR:\\n- {marca} entrega {oferta_curta} com método estruturado, garantindo clareza total de escopo e suporte direto sem intermediários.\\n\\n"
        "3. DIFERENCIAL DEMONSTRÁVEL:\\n- Enquanto os concorrentes oferecem pacotes vagos e atendimento lento, nós garantimos entregáveis fechados em contrato e canal direto em até 2h.\\n\\n"
        "4. PROVAS QUE SUSTENTAM A MENSAGEM:\\n- Casos de sucesso reais, tempo de experiência ({diferencial}) e protocolo de entrega homologado.\\n\\n"
        "5. ARGUMENTO CENTRAL DE COMUNICAÇÃO:\\n- 'Você não precisa passar pelo desgaste de soluções improvisadas: com {marca}, você sabe exatamente o que está contratando e acompanha cada etapa.'",
        "Arquitetura de vantagem concluída com proposta de valor, diferencial e argumento central documentados.",
        "Arquitetura de Vantagem e Mapa Estratégico v0.1 registrado no Cockpit (Ativo M1.11).",
        mission_role="construcao",
        intensity_tier="essencial",
        why_now="Sem um argumento central bem estruturado, cada conversa comercial soa diferente e o time de atendimento fica perdido.",
        what_to_do="Consolidar o posicionamento preliminar do negócio em um documento executivo de uma página.",
        how_to_do="Use a fórmula ao lado. Mantenha as frases curtas e diretas, sem usar jargões corporativos vazios.",
        deliverable="Arquitetura de Vantagem e Mapa Estratégico v0.1 (Ativo M1.11).",
        next_step_unlocks="Prepara a execução da intervenção prática e emissão do Dossiê de Vantagem na Missão 1.12.",
        implementation_intention="Adotarei esta proposta de valor como o novo padrão em todas as minhas respostas comerciais.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
    _m(
        "m01.m1_12",
        1,
        4,
        "intervencao",
        "Missão 1.12 — Executar a primeira intervenção e apresentar o Plano de Fundação",
        45,
        "O Marco Zero não termina o primeiro mês com relatórios de gaveta. Vamos selecionar uma intervenção prática imediata no negócio com base na nova vantagem, formalizar o status de sua página com a equipe técnica e emitir o Dossiê de Vantagem completo com o Plano de Fundação (60-90 dias).",
        [
            "Escolha e execute uma intervenção prática prioritária no negócio (ex: reformular mensagem da bio, roteiro de vendas ou FAQ comercial).",
            "Defina o fluxo de sua página: se possui link ativo, atualize com a nova mensagem; se não possui, encaminhe a solicitação de produção manual para a equipe técnica conforme seu plano.",
            "Consolide o Dossiê de Vantagem nos 7 capítulos executivos e nas 10 seções estratégicas de patrimônio intelectual.",
            "Aprove o Plano de Fundação para os próximos 60 a 90 dias e realize a transição direta para a validação em campo no Mês 02.",
        ],
        "Intervenção Prática Realizada & Dossiê de Vantagem (Template M1.12)",
        "REGISTRO DA PRIMEIRA INTERVENÇÃO & DOSSIÊ DE VANTAGEM ({marca}):\\n\\n"
        "1. INTERVENÇÃO PRÁTICA EXECUTADA:\\n- Tipo de Intervenção: [Roteiro de Atendimento no WhatsApp / Atualização de Ponto de Contato / Descrição da Oferta / FAQ Comercial]\\n- Antes: Mensagem genérica sem diferenciação clara.\\n- Depois: Mensagem alinhada ao Mapa Estratégico v0.1 destacando a Oportunidade Campeã.\\n- Resultado Imediato Observado: Contatos mais objetivos e menos objeções sobre o valor da oferta.\\n\\n"
        "2. STATUS DE SUA PÁGINA:\\n- Status: [Link ativo conferido / Briefing encaminhado para a equipe técnica de desenvolvimento manual]\\n*(Nota: O cliente não precisa programar ou editar códigos; a equipe técnica desenvolve sob demanda)*\\n\\n"
        "3. ENTREGA DO DOSSIÊ DE VANTAGEM (7 Capítulos Executivos):\\n- Abertura: O que encontramos no seu mercado\\n- Cap. 1: Seu negócio por dentro (Raio-X 360°)\\n- Cap. 2: O mercado em que você compete (Panorama e dinâmica)\\n- Cap. 3: O que os concorrentes estão fazendo (Benchmark de 5 a 8 competidores)\\n- Cap. 4: O que os compradores estão dizendo (Voz pública e PVE)\\n- Cap. 5: Onde estão as oportunidades (Matriz competitiva)\\n- Cap. 6: Como sua empresa pode competir (Vantagem estratégica)\\n- Cap. 7: Seu plano de fundação (Prioridades dos próximos 60-90 dias)\\n\\n"
        "4. TRANSIÇÃO PARA O MÊS 02:\\n- O Mês 01 construiu a inteligência secundária e as hipóteses fundamentais.\\n- O Mês 02 levará essas hipóteses a campo para validação direta com compradores (entrevistas, JTBD e Matriz ERRC).",
        "Intervenção prática executada, status de sua página definido e Dossiê de Vantagem completo homologado.",
        "Primeira Intervenção Comercial Realizada & Dossiê de Vantagem (7 Capítulos) + Plano de Fundação (Ativo M1.12).",
        mission_role="campo",
        intensity_tier="essencial",
        why_now="A inteligência só gera resultado financeiro quando toca a realidade comercial da empresa. Encerrar o Mês 1 aplicando o conhecimento na prática consolida a primeira grande vitória.",
        what_to_do="Colocar uma melhoria no ar, emitir o Dossiê de Vantagem e alinhar a passagem para o Mês 02.",
        how_to_do="Altere o texto do seu primeiro contato com clientes no WhatsApp ou seu perfil usando o argumento criado na M1.11.",
        deliverable="Primeira Intervenção Comercial Realizada & Dossiê de Vantagem (7 Capítulos) + Plano de Fundação (Ativo M1.12).",
        next_step_unlocks="Conclui o Mês 01 com maestria e destrava o Mês 02 — Voz do Cliente e Posicionamento Validado.",
        implementation_intention="Colocarei a nova mensagem em teste imediato no primeiro lead que me chamar na semana.",
        business_type_adaptations=MONTH_01_META["adaptations_by_model"],
    ),
]
'''

with open('scratch/month_01_code.py', 'w', encoding='utf-8') as f:
    f.write(month_01_py)

print("Generated scratch/month_01_code.py successfully!")
