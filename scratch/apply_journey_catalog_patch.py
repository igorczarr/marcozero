import sys

with open('modules/central/journey_catalog.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update PHASES[0]
old_phase_0 = '''    {
        "month": 1,
        "name": "Estrutura\u00e7\u00e3o inicial",
        "focus": "Conta, perfil do neg\u00f3cio, diagn\u00f3stico, oferta priorit\u00e1ria, p\u00e1gina/CTA e primeira medi\u00e7\u00e3o",
        "goal": "Neg\u00f3cio organizado, oferta inicial e primeiro caminho de a\u00e7\u00e3o em opera\u00e7\u00e3o.",
        "readiness_gate": "Perfil preenchido, p\u00e1gina ou CTA ativo e primeira pe\u00e7a publicada.",
    },'''

new_phase_0 = '''    {
        "month": 1,
        "name": "Fundação Estratégica e Inteligência de Mercado",
        "focus": "Imersão no negócio, diagnóstico 360°, arena competitiva, inteligência de mercado, voz pública, oferta e viabilidade",
        "goal": "Compreender profundamente a realidade comercial e o mercado, gerando o Dossiê de Vantagem e o Plano de Fundação.",
        "readiness_gate": "Perfil estratégico preenchido, diagnóstico concluído, 5 a 8 concorrentes mapeados e Dossiê de Vantagem emitido.",
    },'''

# 2. Read new MONTH_01_META and MONTH_01_MISSIONS
with open('scratch/month_01_code.py', 'r', encoding='utf-8') as f:
    month_01_code = f.read()

pos_m01 = content.find('MONTH_01_META =')
pos_m02 = content.find('MONTH_02_META =')

new_m01_meta = '''MONTH_01_META = {
    "month": 1,
    "theme": "Fundação Estratégica e Inteligência de Mercado",
    "subtitle": "Compreender profundamente a realidade comercial, o mercado, a concorrência, o público e a oferta para construir uma vantagem competitiva sustentável.",
    "central_objective": [
        "Reunir o contexto do negócio em uma imersão estruturada sem formulários intermináveis.",
        "Construir o Raio-X Empresarial 360° em 6 dimensões (mercado, público, oferta, comercial, operação, economia).",
        "Mapear a arena competitiva completa: concorrentes diretos, indiretos, substitutos, alternativas informais e inércia.",
        "Entregar o Primeiro Valor Estratégico (PVE) nos primeiros 7 dias com a Primeira Leitura de Mercado.",
        "Realizar análise competitiva aprofundada de 5 a 8 concorrentes reais e mapear a voz pública de compradores.",
        "Identificar segmentos e situações prioritárias de compra e auditar a arquitetura da oferta atual.",
        "Avaliar a viabilidade comercial e operacional inicial do modelo.",
        "Cruzar as lacunas de mercado com as capacidades da empresa na Matriz de Oportunidades Competitivas.",
        "Construir a primeira arquitetura de vantagem e comunicação (Mapa Estratégico v0.1).",
        "Executar uma intervenção prática prioritária e consolidar o Dossiê de Vantagem com o Plano de Fundação (60-90 dias).",
    ],
    "decision_question": "O que precisamos saber sobre este negócio e seu mercado para identificar onde existe uma oportunidade real de crescimento?",
    "main_experiment": "Cruzar as lacunas reais do mercado com as capacidades do negócio para construir uma vantagem competitiva defensável e executar a primeira intervenção prioritária.",
    "primary_indicator": "Primeiro Valor Estratégico (PVE): tempo entre ativação e entrega da primeira inteligência personalizada de mercado (meta: até 7 dias).",
    "auxiliary_indicators": [
        "Entrega do Dossiê de Vantagem (Diagnóstico Estratégico do Negócio com 7 capítulos e 10 seções).",
        "Mapeamento de 5 a 8 concorrentes com promessas, provas, canais e diferenciais.",
        "Identificação de sinais da voz pública (dúvidas recorrentes, dores e queixas reais de compradores).",
        "Execução da primeira intervenção prática comercial baseada nas evidências.",
        "Status de sua página: fluxo de produção manual pela equipe técnica ativado sob demanda, sem pressão de edição pelo cliente.",
    ],
    "weekly_milestones": [
        {
            "week": 1,
            "global_week": 1,
            "name": "Imersão & Arena",
            "title": "Imersão e Diagnóstico Profundo do Negócio",
            "marco": "Raio-X empresarial concluído e Mapa Inicial da Arena Competitiva estabelecido",
        },
        {
            "week": 2,
            "global_week": 2,
            "name": "Inteligência & Mercado",
            "title": "Inteligência de Mercado e Concorrência",
            "marco": "Dossiê Competitivo (5-8 concorrentes), Voz Pública mapeada e Primeiro Valor Estratégico (PVE) entregue",
        },
        {
            "week": 3,
            "global_week": 3,
            "name": "Público & Oferta",
            "title": "Público, Oferta e Viabilidade",
            "marco": "Segmentos e situações de compra priorizados, oferta auditada e viabilidade estimada",
        },
        {
            "week": 4,
            "global_week": 4,
            "name": "Vantagem & Execução",
            "title": "Vantagem Estratégica e Início da Execução",
            "marco": "Dossiê de Vantagem consolidado, Mapa Estratégico v0.1 e Primeira Intervenção executada",
        },
    ],
    "before_after": [
        {
            "dimension": "Compreensão do Negócio",
            "before": "Visão isolada e tarefas operacionais prematuras em links ou redes sociais",
            "after": "Raio-X empresarial 360° com distinção rigorosa entre declarado, observado e interpretado",
        },
        {
            "dimension": "Ambiente Competitivo",
            "before": "Lembrança de 2 ou 3 concorrentes conhecidos pessoalmente sem saber como disputam clientes",
            "after": "Arena competitiva mapeada com concorrentes diretos, indiretos, substitutos e inércia analisados em 5 dimensões",
        },
        {
            "dimension": "Voz do Comprador",
            "before": "Suposições internas sobre o que o cliente quer",
            "after": "Voz pública investigada em fontes reais com dores, dúvidas e linguagem factual dos compradores",
        },
        {
            "dimension": "Oferta e Vantagem",
            "before": "Oferta genérica disputando no mesmo espaço saturado do mercado",
            "after": "Oferta auditada e Mapa de Oportunidades alinhando capacidades únicas a lacunas reais da categoria",
        },
        {
            "dimension": "Sua Página",
            "before": "Obrigar o empreendedor a mexer em código/botões de uma página antes de ter estratégia",
            "after": "Sua página tratada como ativo técnico desenvolvido manualmente pela equipe quando contratada",
        },
    ],
    "transfer_to_month_2": [
        "O Mês 01 constrói a inteligência secundária, pesquisa pública e formula as hipóteses estratégicas fundamentais.",
        "O Dossiê de Vantagem serve de patrimônio e ponto de partida imediato para o Mês 02, evitando qualquer reinício de pesquisa.",
        "O Mês 02 pega essas hipóteses de público, dores e diferenciação e vai a campo para validação direta com compradores (entrevistas, JTBD, CEP e matriz ERRC).",
        "A primeira intervenção executada no Mês 01 fornece os primeiros sinais reais de resposta para calibrar o posicionamento no Mês 02.",
    ],
    "adaptations_by_model": {
        "prestador_local": "Mapear concorrentes do raio geográfico, reputação em avaliações locais (Google/Reclame Aqui) e tempo de resposta.",
        "especialista": "Mapear posicionamentos dos pares da área, nível de autoridade percebida, clareza da tese técnica e atritos no contato inicial.",
        "saude": "Mapear conveniência, acolhimento, barreiras éticas/regulatórias e reputação pública de atendimento.",
        "ecommerce": "Mapear sortimento, políticas de frete, clareza das fotos, objeções de entrega e políticas de troca no nicho.",
        "evento": "Mapear calendário de eventos concorrentes, lote de entrada, argumentos de transformação e canais de atração.",
        "criador": "Mapear ecossistema de conteúdo, nível de engajamento da comunidade, produtos concorrentes e modelos de monetização.",
    },
}


'''

# Replace MONTH_01_META
content = content[:pos_m01] + new_m01_meta + content[pos_m02:]

# Replace PHASES[0]
# Use regex or find to replace the first dictionary in PHASES
import re
phases_match = re.search(r'PHASES\s*=\s*\[\s*\{[^}]+\}', content)
if phases_match:
    content = content[:phases_match.start()] + 'PHASES = [\n' + new_phase_0 + content[phases_match.end()+1:]

# Now place MONTH_01_MISSIONS right before JOURNEY_MISSIONS = [
jour_pos = content.find('JOURNEY_MISSIONS = [')
content = content[:jour_pos] + month_01_code + '\nJOURNEY_MISSIONS = MONTH_01_MISSIONS + [\n' + content[jour_pos + len('JOURNEY_MISSIONS = ['):]

with open('modules/central/journey_catalog.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated modules/central/journey_catalog.py successfully!")
