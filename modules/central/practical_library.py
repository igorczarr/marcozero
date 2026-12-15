"""
Biblioteca de Recursos Práticos do Orion (Spec §5.5, §9, §19)

Coleção curada de modelos, swipe files, templates de copy, roteiros e checklists
desenhados para micro e pequenos negócios, especialistas e prestadores de serviços.
Cada recurso é acionável em menos de 15 minutos e vinculado ao catálogo de missões.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from database.models import PracticalResource

DEFAULT_RESOURCES = [
    {
        "code": "fundacao.bio_autoridade_modelo",
        "title": "Template de 4 Linhas para Bio de Alta Conversão",
        "pillar": "fundacao",
        "resource_type": "template",
        "summary": "Estrutura direta de 4 linhas para transformar visitantes casuais do perfil em contatos qualificados.",
        "content": (
            "### Estrutura de Bio Autoral em 4 Linhas\n\n"
            "**Linha 1 — A quem você ajuda & O problema principal:**\n"
            "[Ajudo X a alcançar Y sem Z]\n"
            "*Exemplo:* Ajudo autônomos e consultores a fechar contratos de alto valor sem depender de indicações.\n\n"
            "**Linha 2 — Diferencial ou Mecanismo Único:**\n"
            "[Método/Abordagem específica]\n"
            "*Exemplo:* Método de Posicionamento Direto validado em +120 empresas.\n\n"
            "**Linha 3 — Prova Concreta ou Credencial:**\n"
            "[Número real, tempo de mercado ou autoridade demonstrável]\n"
            "*Exemplo:* +R$ 2M gerados para clientes | 10 anos de mercado.\n\n"
            "**Linha 4 — Chamada para Ação com Direcionamento:**\n"
            "[Benefício claro + link abaixo]\n"
            "*Exemplo:* Agende um diagnóstico gratuito no link abaixo 👇"
        ),
        "recommended_mission_code": "fundacao.bio_clareza"
    },
    {
        "code": "fundacao.posicionamento_1frase",
        "title": "Fórmula de Posicionamento em Uma Frase",
        "pillar": "fundacao",
        "resource_type": "template",
        "summary": "Fórmula para explicar exatamente o que seu negócio faz sem gerar confusão ou parecer genérico.",
        "content": (
            "### Fórmula de Posicionamento Descomplicado\n\n"
            "```text\n"
            "\"Eu ajudo [Público Específico] que sofrem com [Problema Real e Urgente] \n"
            "a conquistar [Transformação Desejada] através de [Seu Mecanismo/Método], \n"
            "mesmo que [Maior Objeção ou Dificuldade Atual].\"\n"
            "```\n\n"
            "#### Exemplos de Aplicação:\n"
            "- **Nutricionista Clínica:** *\"Ajudo mulheres com rotina corrida a recuperarem energia e disposição através de planejamento alimentar prático, mesmo sem tempo para cozinhar todo dia.\"*\n"
            "- **Designer & Estrategista:** *\"Ajudo profissionais liberais a transmitirem autoridade visual através de páginas autorais de alta conversão, sem depender de plataformas engessadas.\"*"
        ),
        "recommended_mission_code": "oferta.proposta_valor"
    },
    {
        "code": "oferta.estrutura_pacote_irresistivel",
        "title": "Blueprint de Estruturação de Pacotes em 3 Níveis",
        "pillar": "oferta",
        "resource_type": "guide",
        "summary": "Como apresentar sua oferta em formato Essencial, Profissional e Completo para facilitar a tomada de decisão do cliente.",
        "content": (
            "### Estrutura de Pacotes de Serviço em 3 Níveis\n\n"
            "1. **Nível 1: Entrada / Essencial (Para quem precisa resolver o sintoma imediato)**\n"
            "   - Escopo: Solução pontual e rápida.\n"
            "   - Prazo: Entrega em 48h a 5 dias.\n"
            "   - Ancoragem: Preço acessível para gerar a primeira vitória.\n\n"
            "2. **Nível 2: Recomendado / Principal (A melhor relação valor/transformação)**\n"
            "   - Escopo: Diagnóstico completo + Implementação guiada + Acompanhamento.\n"
            "   - Destaque: Deve ser a opção visualmente enfatizada na sua sua página.\n"
            "   - Garantia: Condições claras de entrega.\n\n"
            "3. **Nível 3: Premium / Completo (Para clientes que querem terceirização total)**\n"
            "   - Escopo: Acompanhamento individual + Suporte prioritário + Customização total.\n"
            "   - Ancoragem: Estabelece o teto de valor e valoriza o pacote intermediário."
        ),
        "recommended_mission_code": "oferta.diferencial_demonstravel"
    },
    {
        "code": "oferta.garantia_e_reversao_risco",
        "title": "Modelos de Garantia e Reversão de Risco",
        "pillar": "oferta",
        "resource_type": "swipe_file",
        "summary": "Roteiros de garantias condicionais e incondicionais que eliminam o receio do comprador sem expor seu negócio a abusos.",
        "content": (
            "### Modelos de Reversão de Risco para Prestadores de Serviço\n\n"
            "#### Modelo A: Garantia de Alinhamento (Incondicional — Primeiros 7 dias)\n"
            "> *\"Se durante a nossa primeira sessão de alinhamento ou nos primeiros 7 dias você sentir que este método não é para o seu momento de negócio, nós encerramos o contrato e devolvemos 100% do valor pago, sem burocracia.\"*\n\n"
            "#### Modelo B: Garantia Condicional de Execução (Foco em Parceria)\n"
            "> *\"Se você aplicar todos os passos do plano aprovado durante 30 dias e não observar aumento nos seus contatos qualificados, nossa equipe continuará trabalhando com você sem custo adicional até alcançarmos o marco estabelecido.\"*"
        ),
        "recommended_mission_code": "oferta.provas"
    },
    {
        "code": "persona.guia_entrevista_cliente_real",
        "title": "Roteiro de 7 Perguntas para Entrevista de Cliente Real",
        "pillar": "persona",
        "resource_type": "script",
        "summary": "Roteiro curto de conversa para fazer com seus 3 melhores clientes e extrair as palavras exatas para seus anúncios e página.",
        "content": (
            "### Roteiro de Entrevista Rápida (15 minutos)\n\n"
            "1. *\"O que estava acontecendo no seu negócio ou vida no exato dia em que você decidiu buscar nossa ajuda?\"*\n"
            "2. *\"O que você já tinha tentado antes para resolver isso e que acabou não funcionando?\"*\n"
            "3. *\"Qual foi a maior dúvida ou receio que você teve antes de fechar conosco?\"*\n"
            "4. *\"Se você tivesse que explicar o que nós fazemos para um amigo da sua área em uma frase, o que diria?\"*\n"
            "5. *\"Qual foi a primeira mudança visível que você percebeu depois que começamos?\"*\n"
            "6. *\"Qual termo ou jargão você mais ouve no mercado que te parece falso ou exagerado?\"*\n"
            "7. *\"Qual é o próximo objetivo mais importante que você quer alcançar nos próximos 6 meses?\"*"
        ),
        "recommended_mission_code": "persona.mapear_objecoes"
    },
    {
        "code": "copy.headline_quebra_padrao",
        "title": "15 Modelos de Headlines com Quebra de Padrão",
        "pillar": "copy",
        "resource_type": "swipe_file",
        "summary": "Títulos testados para publicações, vídeos curtos e páginas que prendem a atenção nos primeiros 3 segundos.",
        "content": (
            "### 15 Títulos de Alto Impacto para Redes e Páginas\n\n"
            "1. **O paradoxo:** *\"Por que [Ação Comum] está na verdade afastando seus melhores clientes?\"*\n"
            "2. **A verdade incômoda:** *\"O que ninguém te conta sobre [Tópico Desejado] no seu primeiro ano.\"*\n"
            "3. **Sem o obstáculo:** *\"Como conquistar [Benefício] sem precisar de [Obstáculo Temido].\"*\n"
            "4. **O erro silencioso:** *\"3 pequenos erros na sua bio que fazem clientes irem direto para o concorrente.\"*\n"
            "5. **Comparação direta:** *\"[Método Antigo] vs [Abordagem Direta]: onde você está perdendo tempo?\"*\n"
            "6. **Caso real:** *\"Como este profissional aumentou em 3x as mensagens no WhatsApp sem gastar R$ 1 em anúncio.\"*\n"
            "7. **O teste rápido:** *\"Faça este teste de 2 minutos para descobrir se sua oferta é clara para quem chega.\"*"
        ),
        "recommended_mission_code": "copy.cta_revisao"
    },
    {
        "code": "copy.script_video_60s",
        "title": "Roteiro Estruturado de Vídeo de 60 Segundos",
        "pillar": "copy",
        "resource_type": "script",
        "summary": "Roteiro em 4 blocos para gravar vídeos curtos e reels com objetivo claro de encaminhamento para a sua página.",
        "content": (
            "### Roteiro de 60 Segundos (Fórmula G-P-S-A)\n\n"
            "**00s a 05s — Gancho (Interrompa o feed):**\n"
            "> *\"Se você é [Público] e passa semanas sem receber uma mensagem de cliente qualificado, preste atenção nisso.\"*\n\n"
            "**05s a 25s — Problema Real (Empatia e diagnóstico):**\n"
            "> *\"O erro mais comum é achar que você precisa postar todo dia. O problema real é que quando alguém chega no seu perfil, não entende em 5 segundos o que você faz e como te contratar.\"*\n\n"
            "**25s a 45s — Solução/Mecanismo (Uma ideia prática):**\n"
            "> *\"Em vez de links soltos e confusos, você precisa de uma presença autoral com uma promessa clara e um caminho direto de contato.\"*\n\n"
            "**45s a 60s — Chamada para Ação (CTA):**\n"
            "> *\"Eu montei uma página com meu método completo e o formulário de diagnóstico. Toque no link da minha bio e confira agora.\"*"
        ),
        "recommended_mission_code": "copy.responder_objecoes"
    },
    {
        "code": "copy.respostas_objecao_preco",
        "title": "Scripts de Resposta para a Objeção \"Achei Caro\"",
        "pillar": "copy",
        "resource_type": "swipe_file",
        "summary": "Respostas elegantes e profissionais no WhatsApp para proteger seu preço e redirecionar a conversa para o valor.",
        "content": (
            "### Como Responder \"Achei Caro\" sem Conceder Desconto\n\n"
            "#### Resposta 1 — Reancoragem no Custo da Inação:\n"
            "> *\"Entendo perfeitamente, [Nome]. Quando olhamos apenas para o valor pontual, pode parecer um investimento considerável. Mas me diz uma coisa: quanto custa para o seu negócio continuar mais 3 meses perdendo clientes para quem tem uma presença mais estruturada? Nosso trabalho foi desenhado para se pagar já nos primeiros contratos.\"*\n\n"
            "#### Resposta 2 — Opção de Escopo Adequado:\n"
            "> *\"Com certeza, [Nome]. Nosso compromisso é entregar resultado. Se o pacote completo não cabe no seu orçamento deste mês, podemos começar pela etapa essencial de [Serviço Base], que já resolve o seu gargalo principal. Faz sentido para você?\"*"
        ),
        "recommended_mission_code": "copy.responder_objecoes"
    },
    {
        "code": "editorial.calendario_semanal_enxuto",
        "title": "Matriz Editorial de 3 Publicações por Semana",
        "pillar": "editorial",
        "resource_type": "template",
        "summary": "Planejamento sustentável de conteúdo sem sobrecarga: um post de autoridade, um de conexão e um de conversão.",
        "content": (
            "### Matriz Semanal de 3 Publicações Estratégicas\n\n"
            "| Dia | Pilar do Post | Objetivo | Formato Sugerido | CTA Final |\n"
            "|---|---|---|---|---|\n"
            "| **Terça** | **Autoridade / Técnica** | Desconstruir um erro comum da área | Carrossel de 4 a 6 telas | \"Salve este post para consultar\" |\n"
            "| **Quinta** | **Conexão / Bastidores** | Mostrar o dia a dia, caso real ou princípio | Foto real + Texto reflexivo | \"Comente sua opinião\" |\n"
            "| **Sábado** | **Conversão Direta** | Apresentar a oferta e convidar para contato | Vídeo curto de 45-60s | \"Toque no link da bio para agendar\" |\n\n"
            "**Regra de Ouro:** Nunca encerre um post sem um direcionamento explícito para sua página ou mensagem direta."
        ),
        "recommended_mission_code": "editorial.pautas_duvidas"
    },
    {
        "code": "ativacao.script_whatsapp_1a1",
        "title": "Script de Abordagem 1-a-1 no WhatsApp",
        "pillar": "ativacao",
        "resource_type": "script",
        "summary": "Como iniciar uma conversa comercial com contatos mornos sem parecer invasivo ou vendedor desesperado.",
        "content": (
            "### Abordagem Respeitosa e de Alto Valor\n\n"
            "> *\"Olá [Nome], tudo bem? Lembrei de você hoje porque estávamos organizando aqui uma melhoria na presença digital de alguns parceiros da área de [Nicho do Contato]. Vi que você tem atuado bastante com [Assunto].\n\n"
            "Preparei uma página nova explicando um formato rápido de diagnóstico que estamos rodando este mês. Se tiver 2 minutos, posso te mandar o link aqui para você dar uma olhada e me dizer o que achou? Abraço!\"*"
        ),
        "recommended_mission_code": "ativacao.repescagem_contatos"
    },
    {
        "code": "ativacao.repescagem_base_clientes",
        "title": "Mensagem de Repescagem para Clientes Inativos",
        "pillar": "ativacao",
        "resource_type": "swipe_file",
        "summary": "Mensagem para reativar clientes que compraram há mais de 6 meses e gerar receita rápida de caixa.",
        "content": (
            "### Roteiro de Retomada de Clientes Anteriores\n\n"
            "> *\"Oi [Nome]! Espero que esteja tudo ótimo por aí.\n\n"
            "Estava revisando os projetos que fizemos no ano passado e lembrei da nossa parceria. Estamos abrindo nesta semana 3 vagas exclusivas para um acompanhamento focado em [Nova Etapa/Resultado], pensado exatamente para negócios que já têm a base que nós construímos juntos.\n\n"
            "Como você já foi nosso cliente, queria te dar prioridade antes de abrir no perfil. Quer que eu te envie os detalhes aqui?\"*"
        ),
        "recommended_mission_code": "ativacao.repescagem_contatos"
    },
    {
        "code": "fundacao.checklist_presenca_minima",
        "title": "Checklist de Integridade da Presença Digital Autoral",
        "pillar": "fundacao",
        "resource_type": "checklist",
        "summary": "Checklist de 10 pontos para garantir que sua presença digital passa confiança imediata a qualquer novo visitante.",
        "content": (
            "### Checklist de 10 Pontos de Integridade\n\n"
            "- [ ] Nome do perfil limpo e legível (sem caracteres especiais confusos).\n"
            "- [ ] Foto de perfil profissional com bom contraste e iluminação.\n"
            "- [ ] Bio com promessa clara e sem jargões indecifráveis.\n"
            "- [ ] Link da bio apontando para sua sua página Orion (nunca link quebrado).\n"
            "- [ ] Pelo menos 3 posts fixados no topo: Quem sou eu, Como funciona o serviço, Prova real.\n"
            "- [ ] Botão de WhatsApp funcionando com mensagem inicial configurada.\n"
            "- [ ] Destaques organizados com títulos claros (Sobre, Clientes, Dúvidas).\n"
            "- [ ] Nenhum erro de digitação nos números de contato ou links.\n"
            "- [ ] Contraste visual adequado para leitura em telas pequenas.\n"
            "- [ ] Tempo de resposta de mensagens monitorado diariamente."
        ),
        "recommended_mission_code": "fundacao.bio_clareza"
    }
]


def seed_practical_resources(db: Session) -> int:
    """Insere ou atualiza os recursos padrão de forma idempotente."""
    count = 0
    for res_data in DEFAULT_RESOURCES:
        existing = db.query(PracticalResource).filter(PracticalResource.code == res_data["code"]).first()
        if not existing:
            new_res = PracticalResource(
                code=res_data["code"],
                title=res_data["title"],
                pillar=res_data["pillar"],
                resource_type=res_data["resource_type"],
                summary=res_data["summary"],
                content=res_data["content"],
                recommended_mission_code=res_data.get("recommended_mission_code"),
                is_active=True
            )
            db.add(new_res)
            count += 1
        else:
            existing.title = res_data["title"]
            existing.pillar = res_data["pillar"]
            existing.resource_type = res_data["resource_type"]
            existing.summary = res_data["summary"]
            existing.content = res_data["content"]
            existing.recommended_mission_code = res_data.get("recommended_mission_code")
    db.commit()
    return count


def get_practical_resources(
    db: Session,
    pillar: Optional[str] = None,
    resource_type: Optional[str] = None,
    search: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Consulta os recursos com filtros opcionais de pilar, tipo e busca textual."""
    # Garante que os recursos existam no banco
    if db.query(PracticalResource).count() == 0:
        seed_practical_resources(db)

    query = db.query(PracticalResource).filter(PracticalResource.is_active.is_(True))
    if pillar:
        query = query.filter(PracticalResource.pillar == pillar.lower().strip())
    if resource_type:
        query = query.filter(PracticalResource.resource_type == resource_type.lower().strip())

    items = query.order_by(PracticalResource.pillar, PracticalResource.id).all()

    if search:
        search_lower = search.lower().strip()
        items = [
            it for it in items
            if search_lower in it.title.lower() or search_lower in it.summary.lower() or search_lower in it.content.lower()
        ]

    return [
        {
            "id": it.id,
            "code": it.code,
            "title": it.title,
            "pillar": it.pillar,
            "resource_type": it.resource_type,
            "summary": it.summary,
            "content": it.content,
            "recommended_mission_code": it.recommended_mission_code,
            "created_at": it.created_at.isoformat() if it.created_at else None
        }
        for it in items
    ]
