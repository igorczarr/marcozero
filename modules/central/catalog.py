"""
CENTRAL ORION - Catálogo de missões do Mês 1 (Fundação Estratégica e Inteligência de Mercado).
Integrado ao PRISMA e ao Playbook do Marco Zero.
"""
from modules.central.journey_catalog import MONTH_01_MISSIONS

CATALOG_VERSION = "3"


LEGACY_CATALOG = [

    # ==================================================================
    # SEMANA 1 — FUNDACAO & CAMINHO CLARO
    # ==================================================================
    {
        "code": "fundacao.confirmar_pagina",
        "area": "fundacao",
        "week": 1,
        "priority": 10,
        "title": "Confira como a {marca} aparece hoje",
        "summary": "Uma volta rápida pela sua página para garantir que tudo o que o visitante vê está correto.",
        "estimated_minutes": 5,
        "context": "{nome}, antes de ajustar qualquer coisa, precisamos ter certeza de que o que a {marca} mostra hoje está certo. Uma informação errada na página custa contatos que você nunca saberá que perdeu.",
        "instructions": [
            "Abra a sua página no celular, exatamente como um cliente abriria.",
            "Confira o nome, a descrição, a foto e o tom da apresentação.",
            "Toque em cada botão e veja se ele leva ao destino certo.",
            "Marque no checklist abaixo cada item conferido.",
        ],
        "resource": {
            "type": "checklist",
            "title": "Checklist de conferência",
            "body": "[ ] Nome da {marca} correto\n[ ] Descrição fala de {nicho} com clareza\n[ ] Foto ou logo nítidos\n[ ] Todos os botões abrem o destino certo\n[ ] Nenhum link quebrado",
        },
        "completion_criteria": "Você tocou em cada botão e confirmou que a página funciona sem erros no celular.",
        "expected_result": "Base da página conferida e em pleno funcionamento.",
        "evidence_type": "checklist",
        "result_window_days": 7,
        "recommendation_ref": "mapa.fundacao",
        "prerequisites": [],
        "help": {
            "example": "Exemplo de conferência: conferir se o botão WhatsApp abre o número certo e se a bio resume sua atividade.",
            "tips": [
                "Faça a conferência pelo celular: é por onde a maioria das pessoas vai chegar.",
                "Se algo estiver errado, anote e corrija na página antes de marcar concluído."
            ],
        },
        "next_code": "fundacao.acao_principal",
        "trigger": {"always": True},
    },
    {
        "code": "fundacao.acao_principal",
        "area": "fundacao",
        "week": 1,
        "priority": 20,
        "title": "Escolha a única ação que a página deve provocar",
        "summary": "Uma página que pede tudo ao visitante não consegue nada. Defina o caminho principal.",
        "estimated_minutes": 10,
        "context": "Sua meta para os próximos meses é: \"{meta}\". Para chegar lá, a página da {marca} precisa conduzir cada visitante para uma ação principal. Quando há várias opções competindo pelo clique, o visitante escolhe nenhuma.",
        "instructions": [
            "Escolha uma única ação: chamar no WhatsApp, agendar avaliação ou solicitar orçamento.",
            "Escreva essa ação em uma frase que comece com verbo no imperativo ou benefício direto.",
            "Coloque o botão dessa ação no topo com o maior destaque visual da página.",
            "Registre abaixo a frase escolhida como seu ativo de chamada principal.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Fórmula da ação principal",
            "body": "Verbo de ação + benefício claro + tempo ou facilidade.\n\nExemplos para {nicho}:\n• 'Agende sua avaliação inicial em 2 minutos'\n• 'Peça seu orçamento personalizado no WhatsApp'\n• 'Fale direto com a equipe da {marca}'",
        },
        "completion_criteria": "A ação principal está definida, escrita e publicada como o botão prioritário da página.",
        "expected_result": "Um caminho principal claro e desobstruído para o visitante.",
        "indicator": {"metric": "clicks_primary", "label": "Cliques na ação principal", "requires": "analytics"},
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.fundacao",
        "prerequisites": ["fundacao.confirmar_pagina"],
        "help": {
            "example": "Para serviços de {ticket}, iniciar uma conversa no WhatsApp converte até 4x mais do que formulários frios.",
            "tips": [
                "Se estiver em dúvida entre duas ações, priorize a que abre conversa direta.",
                "A página pode ter links complementares, mas apenas um botão recebe o destaque de contraste."
            ],
        },
        "next_code": "fundacao.whatsapp_cta",
        "trigger": {"always": True},
    },
    {
        "code": "fundacao.whatsapp_cta",
        "area": "fundacao",
        "week": 1,
        "priority": 30,
        "title": "Coloque o WhatsApp na página com mensagem pré-escrita",
        "summary": "Seus clientes compram por conversa. A página precisa abrir essa conversa em um toque.",
        "estimated_minutes": 8,
        "context": "O WhatsApp é o canal central de conversão no Brasil. Quem visita a página da {marca} quer agilidade: se precisar digitar tudo do zero ou procurar o número, muitos abandonam.",
        "instructions": [
            "Defina o número oficial de atendimento da {marca}.",
            "Escreva uma mensagem inicial cordial informando de onde o cliente veio e seu interesse.",
            "Configure o link wa.me direto com a mensagem codificada.",
            "Teste o botão pelo seu próprio celular para validar se abre a conversa instantaneamente.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Mensagem pré-pronta",
            "body": "Olá! Vim pela página da {marca} e gostaria de mais informações sobre {oferta_curta}.",
        },
        "completion_criteria": "O link de WhatsApp com mensagem personalizada foi configurado e testado com sucesso.",
        "expected_result": "Canal de conversão direta em funcionamento.",
        "indicator": {"metric": "clicks_whatsapp", "label": "Cliques no WhatsApp", "requires": "analytics"},
        "evidence_type": "link",
        "result_window_days": 7,
        "recommendation_ref": "mapa.fundacao",
        "prerequisites": ["fundacao.acao_principal"],
        "help": {
            "example": "A mensagem pronta permite identificar imediatamente os contatos originados da sua página.",
            "tips": [
                "Utilize um número com atendimento ativo nos horários comerciais informados.",
                "Mantenha a mensagem objetiva e receptiva."
            ],
        },
        "next_code": "fundacao.bio_clareza",
        "trigger": {"always": True},
    },
    {
        "code": "fundacao.bio_clareza",
        "area": "fundacao",
        "week": 1,
        "priority": 35,
        "title": "Alinhe a bio do seu Instagram com a promessa da página",
        "summary": "Sua biografia precisa responder em 3 segundos o que você faz, para quem e para onde ir.",
        "estimated_minutes": 10,
        "context": "O perfil nas redes sociais é a vitrine de descoberta para a {marca}. Quando a bio promete algo diferente do que a página entrega, o seguidor estranha e não clica no link.",
        "instructions": [
            "Estruture a bio em 3 linhas: nicho/transformação, diferencial concreto e chamada para o link.",
            "Insira o link oficial da sua sua página Orion no campo de link da bio.",
            "Cole abaixo o texto final atualizado da sua bio.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Estrutura de Bio Autoral",
            "body": "Linha 1: [O que você faz e quem atende em {nicho}]\nLinha 2: [Diferencial ou método demonstrável]\nLinha 3: 👇 [Chamada para a ação principal] + link",
        },
        "completion_criteria": "A biografia do perfil foi atualizada e direciona para a sua página.",
        "expected_result": "Perfil e página falando a mesma língua para o público.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.branding",
        "prerequisites": ["fundacao.whatsapp_cta"],
        "help": {
            "example": "Exemplo: 'Ajudamos famílias a proteger seu patrimônio em {cidade}. Atendimento personalizado e direto. 👇 Agende sua consulta inicial'",
            "tips": [
                "Evite emojis excessivos ou termos em inglês que o cliente local não compreenda.",
                "Não use mais de 150 caracteres para não truncar."
            ],
        },
        "next_code": "fundacao.teste_celular",
        "trigger": {"always": True},
    },
    {
        "code": "fundacao.teste_celular",
        "area": "fundacao",
        "week": 1,
        "priority": 40,
        "title": "Percorra a jornada completa como se fosse seu cliente",
        "summary": "Do primeiro toque no perfil até a conversa com você. Sem pular nenhuma etapa.",
        "estimated_minutes": 10,
        "context": "A jornada só funciona quando um estranho consegue percorrê-la sem tropeçar. Vamos testar a experiência real em um celular, medindo tempo e clareza.",
        "instructions": [
            "Abra a página pelo celular fora do modo de edição.",
            "Navegue como alguém que acabou de conhecer a {marca}.",
            "Cronometre se o carregamento é fluido e se os botões são fáceis de tocar.",
            "Preencha o checklist de verificação.",
        ],
        "resource": {
            "type": "checklist",
            "title": "Teste de 60 segundos",
            "body": "[ ] Carrega em menos de 3 segundos\n[ ] Proposta entendida sem rolar a tela\n[ ] Botão de contato visível de imediato\n[ ] Texto legível no celular\n[ ] Chega à conversa em 1 toque",
        },
        "completion_criteria": "Você percorreu a jornada completa no celular e marcou todos os itens de usabilidade.",
        "expected_result": "Jornada testada e validada para tráfego real.",
        "evidence_type": "checklist",
        "result_window_days": 7,
        "recommendation_ref": "mapa.fundacao",
        "prerequisites": ["fundacao.bio_clareza"],
        "help": {
            "example": "Se você demorar mais de 3 segundos para encontrar o botão de contato, aumente o destaque dele.",
            "tips": [
                "Se puder, peça a uma pessoa próxima para testar na sua frente sem instruções.",
                "Onde a pessoa hesitar é exatamente onde clientes reais desistiriam."
            ],
        },
        "next_code": "oferta.proposta_valor",
        "trigger": {"always": True},
    },

    # ==================================================================
    # SEMANA 2 — OFERTA, DIFERENCIAIS E PROVAS
    # ==================================================================
    {
        "code": "oferta.proposta_valor",
        "area": "copy",
        "week": 2,
        "priority": 10,
        "volume_ref": "vol4",
        "title": "Deixe sua oferta principal impossível de confundir",
        "summary": "Defina o que o visitante precisa entender primeiro e coloque isso em destaque.",
        "estimated_minutes": 10,
        "context": "A oferta da {marca} precisa se destacar imediatamente no mercado de {nicho}. Quem chega à sua página precisa entender o que é, para quem é e o benefício concreto.",
        "instructions": [
            "Selecione a oferta comercial prioritária que você mais deseja vender neste mês.",
            "Preencha a fórmula de proposta de valor com base no público ({publico}) e no resultado ({resultado}).",
            "Grave o texto finalizado no campo de evidência para criar seu Ativo de Oferta.",
            "Atualize o texto na sua sua página.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Fórmula da Proposta de Valor",
            "body": "Ajudamos {publico} a alcançar [resultado tangível] sem [maior incômodo ou objeção], por meio de [método ou processo exclusivo da {marca}].",
        },
        "completion_criteria": "A proposta de valor foi formulada e registrada como ativo da sua marca.",
        "expected_result": "Posicionamento claro e comercialmente atraente.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.copy",
        "prerequisites": ["fundacao.acao_principal"],
        "help": {
            "example": "Em vez de 'consultoria financeira', prefira: 'Ajudamos pequenos empresários a organizar o caixa e eliminar juros em 60 dias sem planilhas complexas.'",
            "tips": [
                "Evite clichês como 'qualidade garantida' ou 'atendimento personalizado'.",
                "Foque na transformação que o cliente percebe na rotina dele."
            ],
        },
        "next_code": "oferta.diferencial_demonstravel",
        "trigger": {"always": True},
    },
    {
        "code": "oferta.diferencial_demonstravel",
        "area": "mercado",
        "week": 2,
        "priority": 20,
        "volume_ref": "vol3",
        "title": "Transforme seu diferencial em algo que o cliente possa verificar",
        "summary": "Troque adjetivos vagos por fatos concretos que podem ser demonstrados.",
        "estimated_minutes": 12,
        "context": "Diferenciais declarados sem prova são ignorados pelo público. Para a {marca} se destacar dos concorrentes de {nicho}, precisamos de um fato verificável: um processo, um prazo, uma metodologia ou uma garantia.",
        "instructions": [
            "Analise seu modo de trabalho e encontre o detalhe que você executa melhor que a média.",
            "Transforme esse aspecto em uma métrica ou compromisso explícito.",
            "Escreva a declaração demonstrável e registre-a abaixo.",
        ],
        "resource": {
            "type": "modelo",
            "title": "De adjetivo para fato",
            "body": "Adjetivo vago: 'Atendimento rápido e dedicado.'\nFato verificável: 'Retorno com diagnóstico inicial em até 4 horas úteis.'\n\nAdjetivo vago: 'Alta experiência no setor.'\nFato verificável: 'Mais de 150 projetos entregues com metodologia própria revisada.'",
        },
        "completion_criteria": "O diferencial foi formulado como fato verificável e salvo como ativo.",
        "expected_result": "Diferencial competitivo sólido.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.mercado",
        "prerequisites": ["oferta.proposta_valor"],
        "help": {
            "example": "'Metodologia em 4 passos com acompanhamento semanal documentado em relatório.'",
            "tips": [
                "O que pode ser medido transmite segurança imediata.",
                "Nunca prometa o que sua operação não consegue cumprir com folga."
            ],
        },
        "next_code": "oferta.provas",
        "trigger": {"always": True},
    },
    {
        "code": "oferta.provas",
        "area": "copy",
        "week": 2,
        "priority": 30,
        "volume_ref": "vol4",
        "title": "Reúna as provas reais que você já possui",
        "summary": "Depoimentos, fotos de bastidores e mensagens que reduzem a desconfiança de quem está decidindo.",
        "estimated_minutes": 15,
        "context": "Quem chega pela primeira vez na {marca} hesita antes de contratar. Provas sociais legítimas desmontam o medo de errar na escolha. Você já tem essas provas nas mensagens de clientes satisfeitos.",
        "instructions": [
            "Localize 2 a 3 prints de mensagens recebidas elogiando seu trabalho ou resultado.",
            "Solicite autorização de uso (ocultando sobrenomes ou dados sensíveis).",
            "Selecione o trecho mais específico e insira-o no conteúdo da página.",
            "Cole abaixo o texto do depoimento principal aprovado.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Pedido de Autorização",
            "body": "Olá, [Nome]! Ficamos muito felizes com seu retorno sobre o projeto. Podemos compartilhar esse trecho na página oficial da {marca} (preservando sua privacidade e sem expor dados pessoais)?",
        },
        "completion_criteria": "Você reuniu e registrou pelo menos uma prova real autorizada na página.",
        "expected_result": "Redução do atrito de desconfiança na decisão de compra.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.copy",
        "prerequisites": ["oferta.proposta_valor"],
        "help": {
            "example": "O depoimento mais persuasivo menciona a situação antes e o alívio depois de contratar a {marca}.",
            "tips": [
                "Nunca utilize depoimentos falsos ou inventados; autenticidade é inegociável.",
                "Respeite regras do conselho de classe da sua profissão se houver."
            ],
        },
        "next_code": "persona.mapear_objecoes",
        "trigger": {"always": True},
    },
    {
        "code": "persona.mapear_objecoes",
        "area": "persona",
        "week": 2,
        "priority": 40,
        "volume_ref": "vol1",
        "title": "Descubra o que faz os clientes hesitarem antes de fechar",
        "summary": "Liste as dúvidas e receios reais que travam a conversa antes do pagamento.",
        "estimated_minutes": 12,
        "context": "Quando um cliente em potencial de {nicho} não fecha, ele tem um motivo: preço, falta de tempo, medo de não funcionar para ele ou receio de complexidade. Mapear isso permite neutralizar a trava antes que ela surja.",
        "instructions": [
            "Revise as últimas 5 conversas comerciais onde a pessoa parou de responder.",
            "Identifique a razão oculta por trás do 'vou pensar' ou 'está caro'.",
            "Selecione as 2 principais objeções e anote com as palavras exatas do cliente.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Mapeamento de Travas Comerciais",
            "body": "1. Preço/Prioridade: 'Achei acima do planejado no momento.'\n2. Tempo/Esforço: 'Tenho medo de não conseguir acompanhar agora.'\n3. Confiança/Resultado: 'Já tentei algo parecido antes e não deu certo.'",
        },
        "completion_criteria": "As duas principais objeções reais do seu negócio foram mapeadas.",
        "expected_result": "Clareza das travas para orientar a resposta de vendas.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.persona",
        "prerequisites": [],
        "help": {
            "example": "Se a principal objeção for '{objecao}', vamos preparar a resposta exata para a página.",
            "tips": [
                "Escute o que o cliente diz sem ficar na defensiva.",
                "A objeção é uma oportunidade de demonstrar profissionalismo."
            ],
        },
        "next_code": "copy.responder_objecoes",
        "trigger": {"always": True},
    },
    {
        "code": "copy.responder_objecoes",
        "area": "copy",
        "week": 2,
        "priority": 45,
        "volume_ref": "vol4",
        "title": "Responda na página à dúvida que mais trava as vendas",
        "summary": "Antecipe a resposta para a objeção mais comum em um bloco claro de perguntas frequentes.",
        "estimated_minutes": 12,
        "context": "Seus clientes costumam pensar: \"{objecao}\". Se eles tiverem que perguntar isso no WhatsApp, metade desiste antes. Responder isso com clareza na página constrói autoridade instantânea.",
        "instructions": [
            "Escreva a objeção como uma pergunta sincera de FAQ.",
            "Elabore uma resposta honesta de 2 a 3 frases explicando o processo ou a garantia.",
            "Publique esse bloco de FAQ na sua página da {marca}.",
            "Registre abaixo a resposta formulada.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Modelo de Resposta Anti-Objeção",
            "body": "Pergunta: 'Como sei se a {oferta_curta} funciona para o meu caso específico?'\nResposta: 'Antes de qualquer compromisso, fazemos uma avaliação inicial para entender seu momento. Se não formos a melhor solução, indicamos o caminho adequado sem custos.'",
        },
        "completion_criteria": "A resposta para a principal objeção foi escrita e incorporada à página.",
        "expected_result": "Menos atrito e mais leads qualificados entrando em contato.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.copy",
        "prerequisites": ["persona.mapear_objecoes"],
        "help": {
            "example": "Respostas transparentes convertem mais do que empurrar vendas a qualquer custo.",
            "tips": [
                "Não justifique o preço com desculpas; justifique com valor e entrega.",
                "Coloque o botão de contato logo abaixo do bloco de dúvidas."
            ],
        },
        "next_code": "copy.cta_revisao",
        "trigger": {"always": True},
    },
    {
        "code": "copy.cta_revisao",
        "area": "copy",
        "week": 2,
        "priority": 50,
        "volume_ref": "vol4",
        "title": "Revise todas as chamadas para ação da sua presença digital",
        "summary": "Garanta que cada botão explique exatamente o que acontece quando o cliente clica.",
        "estimated_minutes": 8,
        "context": "Textos genéricos como 'Saiba mais' geram desinteresse. O cliente quer saber para onde está indo e o que vai receber em troca da atenção dele.",
        "instructions": [
            "Examine todos os botões da página e links das redes da {marca}.",
            "Substitua palavras passivas por verbos de ação orientados ao benefício.",
            "Registre a lista das chamadas revisadas como seu novo ativo de CTAs.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Guia de CTAs de Alta Clareza",
            "body": "Em vez de: 'Clique aqui' → Use: 'Ver detalhes da {oferta_curta}'\nEm vez de: 'Contato' → Use: 'Conversar com um especialista no WhatsApp'\nEm vez de: 'Enviar' → Use: 'Solicitar minha proposta personalizada'",
        },
        "completion_criteria": "Todas as chamadas para ação foram revisadas com linguagem ativa.",
        "expected_result": "Taxa de clique superior em todos os pontos de contato.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.copy",
        "prerequisites": ["oferta.proposta_valor"],
        "help": {
            "example": "'Fale com a {marca} agora' transmite prontidão e confiança.",
            "tips": [
                "Limite o texto do botão a no máximo 5 ou 6 palavras.",
                "Mantenha consistência entre a página e as postagens."
            ],
        },
        "next_code": "persona.perguntas_recorrentes",
        "trigger": {"always": True},
    },

    # ==================================================================
    # SEMANA 3 — CONTEÚDO, AUTORIDADE E ATIVAÇÃO
    # ==================================================================
    {
        "code": "persona.perguntas_recorrentes",
        "area": "persona",
        "week": 3,
        "priority": 10,
        "volume_ref": "vol1",
        "title": "Registre as 3 perguntas que seus clientes mais repetem",
        "summary": "As dúvidas repetidas são o melhor roteiro de conteúdo que o seu negócio pode ter.",
        "estimated_minutes": 10,
        "context": "Em {nicho}, as pessoas têm dúvidas semelhantes. A pergunta mais comum relatada é: \"{pergunta}\". Transformar essas dúvidas em respostas públicas atrai exatamente quem tem intenção de compra.",
        "instructions": [
            "Liste as 3 perguntas que você mais responde no WhatsApp ou nas DMs.",
            "Anote com o linguajar exato que as pessoas usam.",
            "Salve a lista como ativo do seu banco de pautas.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Quadro das 3 Dúvidas de Ouro",
            "body": "1. [Dúvida sobre preço, prazo ou processo]\n2. [Dúvida sobre quem pode contratar ou perfil]\n3. [Dúvida sobre como funciona o início]",
        },
        "completion_criteria": "Três dúvidas reais foram registradas no banco de pautas.",
        "expected_result": "Matéria-prima de alta relevância para publicações.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.persona",
        "prerequisites": [],
        "help": {
            "example": "Se perguntam muito 'quanto tempo demora?', essa é uma pauta prioritária de autoridade.",
            "tips": [
                "Não invente perguntas teóricas; use apenas o que clientes reais já perguntaram.",
                "Quanto mais comum a dúvida, maior o engajamento."
            ],
        },
        "next_code": "editorial.pautas_duvidas",
        "trigger": {"always": True},
    },
    {
        "code": "editorial.pautas_duvidas",
        "area": "editorial",
        "week": 3,
        "priority": 20,
        "volume_ref": "vol5",
        "title": "Transforme as dúvidas reais em 3 pautas com destino",
        "summary": "Chega de publicar por publicar. Cada postagem precisa ter uma resposta e um próximo passo.",
        "estimated_minutes": 15,
        "context": "Publicação sem destino gera apenas visualização sem venda. Para a {marca}, cada postagem deve terminar com um convite natural para a sua página ou WhatsApp.",
        "instructions": [
            "Pegue as 3 perguntas mapeadas na missão anterior.",
            "Crie um título instigante para cada uma.",
            "Defina o CTA de encerramento apontando para a sua página.",
            "Registre as pautas estruturadas.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Roteiro de Pauta Estratégica",
            "body": "Pauta 1:\n• Gancho: 'Recebo muito essa dúvida: [pergunta]...'\n• Resposta: [explicação prática em 3 pontos]\n• CTA: 'Para ver detalhes do nosso atendimento em {cidade}, acesse o link da bio.'",
        },
        "completion_criteria": "Três pautas completas foram elaboradas com chamadas para ação.",
        "expected_result": "Linha editorial focada em geração de demanda.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.editorial",
        "prerequisites": ["persona.perguntas_recorrentes"],
        "help": {
            "example": "Post que educa e direciona converte seguidores em contatos de vendas.",
            "tips": [
                "Mantenha a linguagem direta e amigável.",
                "Não tente vender no texto todo; entregue valor primeiro e convide no final."
            ],
        },
        "next_code": "editorial.publicacao_com_cta",
        "trigger": {"always": True},
    },
    {
        "code": "editorial.publicacao_com_cta",
        "area": "editorial",
        "week": 3,
        "priority": 30,
        "volume_ref": "vol5",
        "title": "Publique a primeira peça com link direto para sua página",
        "summary": "Coloque a pauta no ar e conduza o leitor para o seu canal oficial.",
        "estimated_minutes": 15,
        "context": "Hora de colocar a máquina para rodar. Vamos publicar um conteúdo que convida seu público a conhecer a nova presença digital da {marca}.",
        "instructions": [
            "Escreva a legenda ou grave o vídeo com base na Pauta 1.",
            "Publique no seu canal principal (Instagram, LinkedIn ou lista).",
            "Garanta que o link da bio ou post leve à sua página.",
            "Cole abaixo o link da publicação realizada.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Checklist de Publicação",
            "body": "[ ] Gancho forte na primeira frase\n[ ] Resposta prática e sincera\n[ ] Menção ao link na bio para saber mais\n[ ] Link testado e funcionando",
        },
        "completion_criteria": "A publicação foi realizada e o link foi compartilhado.",
        "expected_result": "Tráfego qualificado direcionado para a sua página.",
        "indicator": {"metric": "visits_from_social", "label": "Visitas vindas das redes", "requires": "analytics"},
        "evidence_type": "link",
        "result_window_days": 7,
        "recommendation_ref": "mapa.editorial",
        "prerequisites": ["editorial.pautas_duvidas"],
        "help": {
            "example": "Exemplo de post com CTA: 'Quer saber como a {marca} pode ajudar você com {oferta_curta}? O link completo está na bio.'",
            "tips": [
                "Responda a todos os comentários da primeira hora para aumentar a distribuição.",
                "Fixe nos comentários a menção ao link oficial."
            ],
        },
        "next_code": "branding.alinhar_perfil_pagina",
        "trigger": {"always": True},
    },
    {
        "code": "branding.alinhar_perfil_pagina",
        "area": "branding",
        "week": 3,
        "priority": 40,
        "volume_ref": "vol2",
        "title": "Alinhe a identidade visual entre perfil e página",
        "summary": "Sua marca precisa transmitir a mesma maturidade e solidez em todos os pontos.",
        "estimated_minutes": 15,
        "context": "Você quer que a {marca} seja reconhecida como: \"{adjetivos}\". Se o perfil parece caseiro e a página parece corporativa (ou o inverso), o cliente estranha. O alinhamento transmite profissionalismo imediato.",
        "instructions": [
            "Confira se a foto de perfil nas redes e a foto da página são as mesmas ou seguem o mesmo padrão.",
            "Utilize a paleta de cores consistente da marca.",
            "Marque no checklist a conclusão das verificações.",
        ],
        "resource": {
            "type": "checklist",
            "title": "Auditoria de Consistência Visual",
            "body": "[ ] Mesma foto ou logotipo atualizado\n[ ] Nome comercial idêntico nos perfis\n[ ] Tom de voz sóbrio e condizente com {adjetivos}\n[ ] Destaques do Instagram organizados com capas limpas",
        },
        "completion_criteria": "A auditoria visual foi concluída e os ajustes foram aplicados.",
        "expected_result": "Identidade corporativa consistente e respeitável.",
        "evidence_type": "checklist",
        "result_window_days": 7,
        "recommendation_ref": "mapa.branding",
        "prerequisites": ["fundacao.confirmar_pagina"],
        "help": {
            "example": "Uma foto com boa iluminação e fundo neutro eleva a percepção de valor do seu serviço.",
            "tips": [
                "Evite logos com baixa resolução ou cortados nos cantos.",
                "Menos elementos visuais transmitem mais sofisticação."
            ],
        },
        "next_code": "mercado.comparar_alternativas",
        "trigger": {"always": True},
    },
    {
        "code": "mercado.comparar_alternativas",
        "area": "mercado",
        "week": 3,
        "priority": 50,
        "volume_ref": "vol3",
        "title": "Compare seu posicionamento com as alternativas do mercado",
        "summary": "Descubra o que seus clientes encontram quando pesquisam concorrentes.",
        "estimated_minutes": 15,
        "context": "Concorrentes citados no seu alinhamento: {concorrentes}. Compreender o que eles deixam a desejar mostra onde a {marca} pode ganhar a preferência.",
        "instructions": [
            "Visite o perfil ou página de 2 concorrentes principais em {nicho}.",
            "Observe o que eles comunicam bem e o que deixam confuso.",
            "Escreva 2 linhas destacando onde a {marca} atende com maior transparência.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Comparativo de Valor",
            "body": "Concorrentes em {nicho}: costumam demorar para responder e esconder a forma de trabalho.\nDiferencial da {marca}: processo transparente em etapas com contato direto no WhatsApp.",
        },
        "completion_criteria": "O comparativo foi elaborado e registrado para reforçar seu diferencial.",
        "expected_result": "Posicionamento competitivo consciente.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.mercado",
        "prerequisites": [],
        "help": {
            "example": "Não é falar mal dos concorrentes; é ressaltar seus próprios pontos fortes comprováveis.",
            "tips": [
                "Concorrente não é só quem faz o mesmo: o cliente 'fazer sozinho' também compete.",
                "Foque na comodidade e segurança que você oferece."
            ],
        },
        "next_code": "medicao.registrar_contatos",
        "trigger": {"always": True},
    },

    # ==================================================================
    # SEMANA 4 — MEDIÇÃO, SINAIS REAIS E PRÓXIMO PASSO
    # ==================================================================
    {
        "code": "medicao.registrar_contatos",
        "area": "medicao",
        "week": 4,
        "priority": 10,
        "title": "Registre a origem dos seus contatos desta semana",
        "summary": "Antes de confiar em métricas automáticas, anote a realidade das conversas.",
        "estimated_minutes": 10,
        "context": "Decidir no escuro custa caro. Nesta semana, a {marca} vai registrar de onde vieram as pessoas que chamaram no WhatsApp ou pediram informações. Saber se vieram da página, indicação ou busca direciona os próximos investimentos.",
        "instructions": [
            "Pergunte a cada novo contato: 'Como você conheceu a {marca}?'.",
            "Anote a resposta em uma planilha simples ou bloco de notas.",
            "Preencha o checklist ao final de 5 dias de observação.",
        ],
        "resource": {
            "type": "checklist",
            "title": "Acompanhamento de Origem",
            "body": "[ ] Perguntei a origem de pelo menos 3 contatos\n[ ] Anotei quantos vieram da nova sua página\n[ ] Identifiquei o principal interesse de cada um",
        },
        "completion_criteria": "Você acompanhou e anotou a origem dos contatos recebidos na semana.",
        "expected_result": "Primeiros sinais de conversão empírica documentados.",
        "evidence_type": "checklist",
        "result_window_days": 7,
        "recommendation_ref": "mapa.medicao",
        "prerequisites": [],
        "help": {
            "example": "'Vim pelo link da sua bio' = tráfego da sua página.",
            "tips": [
                "Faça a pergunta de forma calorosa no início da conversa.",
                "Mesmo quem não compra ensina muito sobre o que atraiu a atenção."
            ],
        },
        "next_code": "medicao.conferir_eventos",
        "trigger": {"always": True},
    },
    {
        "code": "medicao.conferir_eventos",
        "area": "medicao",
        "week": 4,
        "priority": 15,
        "title": "Confira os acessos e cliques no painel da sua página",
        "summary": "Analise os números reais de visualização da sua presença digital.",
        "estimated_minutes": 8,
        "context": "Sua sua página registra visualizações e cliques nos botões de contato. Vamos conferir se o tráfego está se convertendo em cliques no botão principal e no WhatsApp.",
        "instructions": [
            "Acesse a aba de Resultados na Central Orion.",
            "Observe o número total de visitantes e cliques no WhatsApp.",
            "Calcule mentalmente a taxa: a cada 10 visitas, quantas tocam para falar com você?",
            "Marque a conferência no checklist.",
        ],
        "resource": {
            "type": "checklist",
            "title": "Conferência de Métricas",
            "body": "[ ] Painel de resultados acessado\n[ ] Cliques nos botões conferidos\n[ ] Identificado qual botão recebeu maior interesse",
        },
        "completion_criteria": "Você conferiu os números de interação na sua página.",
        "expected_result": "Compreensão dos sinais reais de engajamento.",
        "indicator": {"metric": "page_views", "label": "Visualizações da página", "requires": "analytics"},
        "evidence_type": "checklist",
        "result_window_days": 7,
        "recommendation_ref": "mapa.medicao",
        "prerequisites": ["medicao.registrar_contatos"],
        "help": {
            "example": "Uma média saudável em micro e pequenos negócios é entre 5% a 15% de cliques para início de conversa.",
            "tips": [
                "Se as visitas forem baixas, o foco é distribuição nas redes.",
                "Se as visitas forem altas e os cliques baixos, o foco é clareza da proposta de valor."
            ],
        },
        "next_code": "ativacao.repescagem_contatos",
        "trigger": {"always": True},
    },
    {
        "code": "ativacao.repescagem_contatos",
        "area": "copy",
        "week": 4,
        "priority": 18,
        "volume_ref": "vol4",
        "title": "Envie uma mensagem de retomada para conversas pausadas",
        "summary": "Recupere contatos de clientes que demonstraram interesse anterior mas não fecharam.",
        "estimated_minutes": 15,
        "context": "Muitos clientes não compraram apenas porque foram interrompidos pela rotina. Um contato cordial com novidade ou pergunta genuína reativa vendas sem custo de novos anúncios.",
        "instructions": [
            "Selecione 3 pessoas que conversaram com a {marca} nas últimas semanas e pausaram.",
            "Envie a mensagem de retomada sem tom de cobrança.",
            "Registre o envio como evidência.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Script de Retomada Amigável",
            "body": "Olá, [Nome]! Lembrei da nossa conversa sobre [necessidade do cliente]. Atualizamos nosso atendimento e formato de projeto da {marca}. Caso ainda faça sentido para você, me avise para retomarmos de onde paramos!",
        },
        "completion_criteria": "Mensagens de retomada enviadas para pelo menos 3 contatos anteriores.",
        "expected_result": "Reativação de oportunidades de vendas adormecidas.",
        "evidence_type": "text",
        "result_window_days": 7,
        "recommendation_ref": "mapa.copy",
        "prerequisites": ["medicao.registrar_contatos"],
        "help": {
            "example": "Retomadas respeitosas costumam gerar vendas imediatas para quem já estava inclinado a fechar.",
            "tips": [
                "Nunca culpe o cliente pelo sumiço.",
                "Ofereça uma atualização de valor ou novo momento."
            ],
        },
        "next_code": "medicao.primeiro_ciclo",
        "trigger": {"always": True},
    },
    {
        "code": "medicao.primeiro_ciclo",
        "area": "medicao",
        "week": 4,
        "priority": 20,
        "title": "Feche seu primeiro ciclo de 30 dias e defina a próxima vitória",
        "summary": "Revise o que foi implementado, o que os números mostraram e escolha o próximo foco.",
        "estimated_minutes": 15,
        "context": "{nome}, ao longo deste ciclo a {marca} construiu uma sua página profissional, definiu a oferta, mapeou objeções, publicou com destino e acompanhou os sinais reais. Agora é hora de consolidar o aprendizado.",
        "instructions": [
            "Analise os ativos criados: página, proposta, diferencial, FAQ e CTAs.",
            "Avalie o principal aprendizado sobre as preferências do seu cliente.",
            "Escreva a meta única do próximo ciclo de execução.",
            "Registre a síntese abaixo como ativo do seu ciclo comercial.",
        ],
        "resource": {
            "type": "modelo",
            "title": "Síntese do Ciclo 1",
            "body": "1. O que mais gerou contato: [ ]\n2. Principal dúvida observada: [ ]\n3. Melhoria prioritária para os próximos 30 dias: [ ]",
        },
        "completion_criteria": "A síntese do primeiro ciclo foi preenchida e a próxima hipótese definida.",
        "expected_result": "Ciclo de fundação concluído com sucesso e direção clara.",
        "evidence_type": "text",
        "result_window_days": 14,
        "recommendation_ref": "mapa.medicao",
        "prerequisites": ["medicao.registrar_contatos"],
        "help": {
            "example": "Próxima hipótese: 'Vou intensificar postagens respondendo a objeção de tempo para aumentar cliques no WhatsApp.'",
            "tips": [
                "Celebre o progresso: sua presença digital agora tem método e execução guiada.",
                "Mantenha a consistência das rotinas."
            ],
        },
        "next_code": None,
        "trigger": {"always": True},
    },
]


# Atualiza itens legados para não competirem no plano ativo do Mês 1
for _item in LEGACY_CATALOG:
    _item["active"] = False
    _item["week"] = 99

CATALOG = MONTH_01_MISSIONS + LEGACY_CATALOG
