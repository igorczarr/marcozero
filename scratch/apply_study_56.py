import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 28
with open('scratch/carta_28_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
mod2_pos = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
mod3_pos = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")

header_text = text[:mod1_pos].strip()
mod1_text = text[mod1_pos:mod2_pos].strip()
mod2_text = text[mod2_pos:mod3_pos].strip()
mod3_text = text[mod3_pos:].strip()

print(f"Header length: {len(header_text)}")
print(f"Módulo 1 length: {len(mod1_text)}")
print(f"Módulo 2 length: {len(mod2_text)}")
print(f"Módulo 3 length: {len(mod3_text)}")

# Connect to database
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 2. Update library_items ID 3541
primary_title = "Empiricus: Seu Patrimônio de Uma Vida Merece Uma Consultoria Pessoal (Walter Poladian)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (13 páginas) apresentando a Consultoria Pessoal com Walter Poladian, CFP®. "
    "A narrativa inicia com um convite intimista para visitar o escritório, desligar o celular e tratar o patrimônio de uma vida com rigor técnico. "
    "Desconstrói o modelo bancário tradicional ('gerente que empurra VGBL e bate meta'), introduz a metodologia dos 5 passos (Benefícios, "
    "Diagnóstico, Análise Integrada com Especialistas, Recomendações e Execução Transparente), combate custos ocultos na 'Vacina contra a Pobreza' "
    "e oferece garantia de satisfação de 7 dias com reembolso integral e escassez operacional de agenda."
)

primary_tags = [
    "Empiricus",
    "Walter Poladian",
    "Consultoria Pessoal",
    "Planejamento Financeiro",
    "Serviço Premium",
    "Método 5 Passos",
    "CFP",
    "Vacina Contra a Pobreza",
    "Custos Ocultos",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 59,
    "source_file": "13. Seu patrimônio de uma vida merece uma consultoria pessoal _ Empiricus.pdf",
    "pages": 13,
    "product": "Consultoria Pessoal Empiricus",
    "expert": "Walter Poladian, CFP®",
    "original_author": "Walter Poladian / Empiricus",
    "niche": "Finanças / Planejamento Patrimonial / Consultoria Premium",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Personal Invitation / Professional Diagnostic / 5-Step Process",
    "primary_emotion": "Dignidade / Confiança / Indignação com Interesses Bancários",
    "big_idea": "O patrimônio construído ao longo de uma vida inteira merece um tratamento profissional, individualizado e sem conflito de interesses; uma carteira sólida não deve ser montada por fórmulas prontas de gerentes com metas bancárias, mas através de um processo estruturado em 5 passos que conecta diagnóstico, análise multidisciplinar, recomendações justificadas e execução eficiente.",
    "unique_mechanism": "Consultoria Pessoal em 5 Passos — Processo de alinhamento de benefícios, diagnóstico clínico detalhado, análise colegiada multidisciplinar, recomendações justificadas e suporte à execução com blindagem contra custos ocultos bancários.",
    "hook": "O Convite Mais Pessoal / Desligue Seu Celular / Seu Patrimônio de Uma Vida",
    "pricing": {
        "promotional": "12x de R$ 291,67 (R$ 3.500,04 no ano)",
        "cash_discount": "15% de desconto no pagamento à vista (R$ 2.975,03)"
    },
    "guarantee": "Reembolso integral em até 7 dias após a visita/reunião caso não fique satisfeito com o serviço",
    "scarcity": "Capacidade estritamente limitada e não escalável pela agenda física de atendimentos individuais",
    "deliverables": [
        "Reunião presencial ou remota (Skype/telefone) de até 1h30 com Walter Poladian",
        "Relatório personalizado com estudo completo de perfil e alocação de ativos",
        "Canal direto para tirar dúvidas sobre o relatório e as recomendações",
        "Apoio Essencial: Assinatura anual gratuita de uma série essencial da Empiricus"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Walter Poladian / Empiricus',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3541;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3541 successfully!")

# 3. Insert or update library_item_studies ID 59
study_title = "Estudo 56 — Empiricus: Seu Patrimônio de Uma Vida Merece Uma Consultoria Pessoal — Metodologia dos 5 Passos, Vacina Contra Custos Ocultos e Serviço High-Ticket"

key_takeaways = [
    "Abertura Imersiva por Convite Pessoal e Ritual de Concentração: A carta rompe com o modelo transacional habitual convidando o leitor a sentar-se confortavelmente, desligar o celular e tratar do trabalho de uma vida inteira com a solenidade de um exame médico.",
    "A Metodologia Sequencial dos 5 Passos: A intangibilidade de um serviço consultivo é desfeita através de uma cadeia lógica inegociável: Benefícios e Regras -> Diagnóstico Clínico -> Análise Colegiada Integrada -> Recomendações Justificadas -> Execução sem Intermediação.",
    "A 'Vacina Contra a Pobreza' e a Revelação dos Custos Ocultos: Ao mapear taxas abusivas de fundos DI, spreads camuflados em LCIs/LCAs, travas em previdência privada (PGBL/VGBL) e comissões de agentes autônomos, o copy transforma a contratação da consultoria em uma proteção de caixa imediata.",
    "Escuta Ativa como Diferencial de Posicionamento ('Ouvir Quieto Antes de Falar'): A postura do consultor que começa em silêncio escutando as aspirações do cliente contrasta radicalmente com o gerente bancário que tenta empurrar produtos de prateleira para cumprir metas corporativas.",
    "Escassez Operacional Genuína e Apoio de Continuidade: A limitação de vagas é fundamentada na natureza não-escalável da agenda física de reuniões de 1h30, complementada pelo bônus de um ano de uma série essencial para garantir acompanhamento perene."
]

actionable_steps = [
    "Iniciar a Narrativa com um Ritual de Presença e Valorização: Em serviços consultivos high-ticket, comece estabelecendo um ambiente de concentração total (ex: 'desligue o celular, feche as abas'), valorizando o esforço histórico que o cliente fez para chegar até ali.",
    "Estruturar a Entrega em Etapas Numeradas com Começo, Meio e Fim: Não venda 'horas de conversa'. Venda um processo fechado de 5 passos onde cada etapa tem um propósito claro e o cliente compreende o que acontecerá antes, durante e depois do encontro.",
    "Desmascarar os Custos Invisíveis que Drenam o Resultado do Cliente: Mapeie as perdas ocultas que o mercado tradicional ignora (taxas, retrabalho, ineficiências de processos) e mostre como a sua orientação atua como uma vacina contra esses vazamentos financeiros.",
    "Explicar a Massa Crítica de Análise Antes da Prescrição: Mostre os bastidores do trabalho intelectual. Evidencie que sua equipe investiga dados, cruza especialidades e debate opções antes de emitir qualquer recomendação definitiva.",
    "Justificar a Escassez Pela Capacidade Física de Atendimento: Em serviços personalizados, utilize o teto real de horas da sua agenda como justificativa legítima de urgência, evitando contadores falsos e fortalecendo a exclusividade da oferta.",
    "Alimentar Linha Editorial em 8 Pilares de Inteligência Consultiva: Distribua conteúdos cobrindo problemas invisíveis, a importância do diagnóstico prévio, custos ocultos do setor, metodologia de 5 passos, bastidores e estudos de caso com antes/depois."
]

framework_breakdown = {
    "hook": "O convite mais pessoal: desligue o telefone e dê ao patrimônio que você se esforçou para acumular durante toda a vida o tratamento profissional que ele merece.",
    "antagonist": "A indústria bancária tradicional, os gerentes movidos a comissões e metas corporativas, e as taxas ocultas de private banking.",
    "authority": "Walter Poladian, CFP® (Certified Financial Planner), equipe multidisciplinar de analistas da Empiricus e credenciamento formal na CVM.",
    "mechanism": "Consultoria Pessoal em 5 Passos (Benefícios -> Diagnóstico -> Análise -> Recomendações -> Execução) + Vacina contra a Pobreza.",
    "offer_stack": "Reunião individual de até 1h30 + Relatório de alocação personalizado + Suporte para dúvidas + Bônus Assinatura Anual Essencial.",
    "risk_reversal": "Garantia de 7 dias com reembolso integral após a reunião presencial ou remota caso o cliente não fique satisfeito."
}

target_niches = [
    "Consultorias de Planejamento Patrimonial, Gestão de Fortuna e Family Offices",
    "Estúdios de Branding, Posicionamento e Redesenho Estratégico de Marca",
    "Consultorias de Eficiência Operacional, Gestão Financeira e Processos B2B",
    "Serviços Jurídicos Especializados, Planejamento Tributário e Sucessório",
    "Programas de Mentoria Executiva Individual e Conselhos Estratégicos High-Ticket"
]

study_metadata = {
    "study_number": 56,
    "letter_number": 28,
    "library_item_id": 3541,
    "author": "Walter Poladian / Empiricus",
    "product": "Consultoria Pessoal Empiricus",
    "pages": 13,
    "framework": "High-Ticket Advisory & 5-Step Diagnostic Protocol",
    "source_pdf": "13. Seu patrimônio de uma vida merece uma consultoria pessoal _ Empiricus.pdf"
}

# Delete study 59 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 59;")
cur.execute("""
    INSERT INTO library_item_studies (
        id,
        library_item_id,
        title,
        study_text,
        practical_implementation,
        key_takeaways,
        actionable_steps,
        framework_breakdown,
        target_niches,
        metadata_json
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
""", (
    59,
    3541,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 59 successfully!")

# 4. Derivatives 3865 to 3869
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3865 AND 3869;")

# Derivado 1: Hook (3865)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: O CONVITE PESSOAL, VISÃO INTEGRADA E DESCONSTRUÇÃO DE CUSTOS OCULTOS
**Item Derivado de Estudo — Estudo 56 / Carta 28 (Walter Poladian / Consultoria Pessoal)**
*Coleção Estruturada para Aberturas de Vídeos, E-mails de Resposta Direta e Anúncios de Aquisição High-Ticket*

---

### GANCHO 1 — O Problema Que Não Aparece (Visão Integrada vs. Decisões Fragmentadas)
- **Headline / Hook:** *"Você pode estar tomando excelentes decisões isoladas no seu negócio ou nas suas finanças e, ainda assim, construindo um resultado completamente incoerente no conjunto."*
- **Mecanismo Subjacente:** Exposição do custo da fragmentação: decisões que parecem certas sozinhas mas anulam o resultado geral.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Inquietação analítica e desejo de alinhamento estratégico.
- **Aplicação Prática:** Consultorias de gestão empresarial, planejamento financeiro e branding corporativo.
- **Variação para Abertura de Vídeo:** *"A maioria dos empresários cuida do marketing de um lado, das finanças de outro e das operações no meio. Cada área parece estar fazendo o certo, mas no final do mês o lucro não aparece. O problema não é o esforço; é a falta de uma visão que conecte todas as pontas."*

---

### GANCHO 2 — A Diferença Entre Informação e Orientação Pessoal
- **Headline / Hook:** *"Ter acesso a centenas de relatórios e dados na internet não significa saber exatamente como aplicar aquilo à sua realidade. O excesso de conselhos genéricos paralisa mais do que ajuda."*
- **Mecanismo Subjacente:** Valorização do diagnóstico individual em contraste com fórmulas de prateleira da internet.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Alívio da paralisia analítica e busca por clareza personalizada.
- **Aplicação Prática:** Assessorias de investimentos, mentorias executivas e consultorias tributárias.
- **Variação para E-mail:** *"Você não precisa de mais um e-book com dicas para economizar no cafezinho. Seu patrimônio foi construído com anos de trabalho árduo e merece uma análise individualizada feita por quem realmente senta para te escutar."*

---

### GANCHO 3 — Antes de Recomendar, Compreender (O Diagnóstico Clínico)
- **Headline / Hook:** *"O que você acharia de um médico que prescreve um remédio forte antes mesmo de examinar seus exames e ouvir onde dói? Então por que você aceita recomendações financeiras de quem mal sabe os seus objetivos?"*
- **Mecanismo Subjacente:** Analogia médica: a legitimidade da recomendação depende da profundidade prévia do diagnóstico.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Indignação com o amadorismo e respeito pelo método técnico.
- **Aplicação Prática:** Serviços de saúde, consultorias de governança e diagnósticos organizacionais.

---

### GANCHO 4 — O Custo Invisível da Decisão Inadequada
- **Headline / Hook:** *"O custo de uma recomendação empurrada por interesse comercial quase nunca aparece no extrato de forma clara. Ele corrói seu patrimônio silenciosamente através de taxas, spreads e ineficiências."*
- **Mecanismo Subjacente:** 'Vacina contra a Pobreza' — conscientização sobre custos ocultos e conflitos de agência.
- **Nível de Consciência:** Consciência de Problema e Solução.
- **Emoção Primária:** Proteção do patrimônio acumulado e aversão à perda.
- **Aplicação Prática:** Auditorias fiscais, consultorias de compras corporativas e renegociação de dívidas.

---

### GANCHO 5 — O Ritual do Convite Pessoal (Desligue o Celular)
- **Headline / Hook:** *"Este é o convite mais pessoal que eu poderia te fazer: desligue o telefone, sente-se confortavelmente e vamos dedicar os próximos noventa minutos exclusivamente ao que você levou uma vida inteira para construir."*
- **Mecanismo Subjacente:** Transição solene de ritmo e construção de intimidade fiduciária de alto valor.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Dignidade, exclusividade e respeito pelo próprio legado."""

# Derivado 2: Carousel (3866)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: O QUE UMA ANÁLISE ESPECIALIZADA PODE REVELAR SOBRE SUAS DECISÕES
**Item Derivado de Estudo — Estudo 56 / Carta 28 (Walter Poladian / Consultoria Pessoal)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### DIREÇÃO VISUAL E IDENTIDADE DE ARTE
- **Paleta de Cores:** Fundo cinza chumbo executivo (#1E293B), tipografia em branco marfim (#F8FAFC), contrastes em azul cobalto refinado (#2563EB) e toques em dourado discreto (#EAB308) para simbolizar solidez e patrimônio.
- **Estilo:** Visual sóbrio, elegante, focado em espaços em branco generosos, transmitindo a serenidade de uma sala de reunião privada na Faria Lima.

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Padrão e Atenção Solene)**
- *Texto Principal:* O QUE UMA ANÁLISE PROFISSIONAL PODE REVELAR SOBRE AS SUAS DECISÕES QUE VOCÊ AINDA NÃO PERCEBEU?
- *Subtexto:* Por que o patrimônio construído ao longo de uma vida inteira merece um tratamento individual.
- *Visual:* Grafismo sutil de uma porta de sala de reuniões com placa de metal fosco e foco na iluminação ambiente.

**SLIDE 2 — O ESFORÇO DE UMA VIDA**
- *Texto Principal:* Você trabalhou duro para chegar até aqui.
- *Corpo:* Cada real do seu patrimônio representa anos de dedicação, noites de trabalho e renúncias pessoais. É o fruto da sua inteligência e da sua história.
- *Visual:* Linha do tempo minimalista mostrando a trajetória de acumulação patrimonial.

**SLIDE 3 — O PARADOXO DO ACONSELHAMENTO COMUM**
- *Texto Principal:* Como o mercado tradicional trata o seu dinheiro?
- *Corpo:* Quando você vai ao banco, quase sempre encontra a mesma cena: gerentes pressionados por metas corporativas, tentando empurrar produtos de prateleira que geram ótimas comissões... para o banco.
- *Visual:* Ilustração estilizada de papéis padronizados carimbados em série com "meta do mês".

**SLIDE 4 — A ILUSÃO DO PACOTE PRONTO**
- *Texto Principal:* Não existe fórmula mágica.
- *Corpo:* Olhar apenas para a sua idade e para a sua renda não é suficiente para montar uma carteira. Fórmulas de bolo e cartilhas básicas que ensinam a economizar no cafezinho ignoram a complexidade real da sua vida.
- *Visual:* Ícone de receita de bolo riscada com traço fino em vermelho.

**SLIDE 5 — O PRIMEIRO PASSO: ESCUTAR EM SILÊNCIO**
- *Texto Principal:* Um verdadeiro diagnóstico começa calado.
- *Corpo:* Antes de sugerir qualquer investimento, um consultor profissional precisa ouvir. Entender seus objetivos, seus medos, seus prazos e suas restrições familiares.
- *Visual:* Ícone minimalista de escuta ativa e bloco de notas executivo.

**SLIDE 6 — O MÉTODO DOS 5 PASSOS**
- *Texto Principal:* Como funciona a Consultoria Pessoal:
  1. **Seus Benefícios:** Alinhamento de regras e total soberania do cliente.
  2. **Seu Diagnóstico:** Mapeamento clínico detalhado do seu patrimônio.
  3. **Nossa Análise:** Estudo integrado unindo especialistas de cada mercado.
  4. **Nossas Recomendações:** Direcionamento justificado classe por classe.
  5. **A Execução:** Orientação transparente para evitar taxas e intermediários.
- *Visual:* Diagrama vertical elegante com as 5 etapas conectadas.

**SLIDE 7 — A VACINA CONTRA A POBREZA (CUSTOS OCULTOS)**
- *Texto Principal:* Onde o seu dinheiro vaza sem você notar:
  - Fundos DI comuns com taxas de administração que corroem o rendimento.
  - Spreads pesados em títulos que se dizem "isentos de taxas".
  - Planos de previdência travados com taxas de carregamento abusivas.
- *Visual:* Tabela de raio-X financeiro destacando os custos invisíveis de intermediários.

**SLIDE 8 — DEPOIMENTO REAL: A SENSAÇÃO DE SER OUVIDO**
- *Texto Principal:* A experiência de quem já participou:
- *Citação:* "Gostei mesmo do atendimento. Acho que pela primeira vez, em 57 anos, falei de finanças com um profissional que realmente estava lá para me escutar." — João Paulo C., assinante.
- *Visual:* Caixa de citação refinada com tipografia itálica e selo de autenticidade.

**SLIDE 9 — AUTORIDADE E CREDENCIAIS: WALTER POLADIAN, CFP®**
- *Texto Principal:* Condução técnica e certificada.
- *Corpo:* Planejador financeiro certificado (CFP®), à frente de uma equipe multidisciplinar e sustentado por uma casa 100% independente que não recebe comissões de produtos.
- *Visual:* Selo institucional CFP® e apresentação do especialista.

**SLIDE 10 — O QUE VOCÊ LEVA DA CONSULTORIA**
- *Texto Principal:* O pacote de entregas completas:
  - Reunião presencial ou remota de até 1h30.
  - Relatório personalizado com o mapa exato de alocação.
  - Canal direto para esclarecer dúvidas sobre o estudo.
  - 1 ano de assinatura gratuita de uma série essencial da Empiricus.
- *Visual:* Composição elegante com mockup do relatório impresso e tablet.

**SLIDE 11 — CAPACIDADE LIMITADA E GARANTIA DE 7 DIAS**
- *Texto Principal:* Escassez real por limites de agenda.
- *Corpo:* Como o serviço exige dedicação pessoal de 1h30 e análise individual de cada caso, as vagas dependem da agenda física. Se após o encontro você não ficar plenamente satisfeito, tem 7 dias para pedir reembolso integral.
- *Visual:* Medidor de capacidade e selo de garantia de satisfação de 7 dias.

**SLIDE 12 — CTA FINAL**
- *Texto Principal:* Dê ao seu patrimônio o tratamento que ele merece.
- *Corpo:* Salve este post e comente **CONSULTORIA** para verificar a disponibilidade de horários e agendar a sua sessão com a equipe de Walter Poladian.
- *Visual:* Botão de ação discreto e refinado com indicação para salvar e compartilhar."""

# Derivado 3: Ad (3867)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: SEU ESFORÇO DE UMA VIDA MERECE UM DIAGNÓSTICO PROFISSIONAL
**Item Derivado de Estudo — Estudo 56 / Carta 28 (Walter Poladian / Consultoria Pessoal)**
*Copy Modular para Mídia Paga (Meta Ads, Google Discovery, YouTube Ads e Native Ads)*

---

### HEADLINE PRINCIPAL
**Você se esforçou a vida inteira para construir seu patrimônio. Mas quem realmente está cuidando das suas decisões financeiras hoje?**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Gancho e Reconhecimento do Legado
Cada centavo que você acumulou até hoje é fruto de muito trabalho, inteligência e disciplina. Mas quando chega a hora de investir, a maioria das pessoas se depara com um sistema bancário que não está nem um pouco preocupado com o seu enriquecimento — apenas com metas comerciais e comissões da instituição.

#### Bloco 2 — O Problema dos Pacotes Padronizados
Gerentes que empurram o mesmo VGBL para todo mundo, fundos de renda fixa que cobram taxas abusivas para entregar menos que a inflação e corretoras que faturam em cima de spreads ocultos. A verdade é dura: enquanto você tenta construir seu futuro, o mercado tradicional cria vazamentos invisíveis no seu bolso.

#### Bloco 3 — A Nova Perspectiva: O Método dos 5 Passos
Seu patrimônio merece o mesmo tratamento que a sua saúde: um diagnóstico clínico individualizado, conduzido por quem não vende remédios por comissão. A nossa **Consultoria Pessoal** segue uma metodologia rigorosa em 5 etapas:
1. Alinhamento de benefícios e soberania do cliente;
2. Diagnóstico aprofundado ouvindo suas reais prioridades;
3. Análise integrada com especialistas multidisciplinares;
4. Recomendações justificadas sem fórmulas prontas;
5. Suporte transparente para a execução sem custos ocultos.

#### Bloco 4 — Autoridade Certificada e Independente
O atendimento é conduzido por **Walter Poladian, planejador financeiro certificado (CFP®)**, com o respaldo de analistas dedicados da Empiricus — uma casa de análise que não recebe tarifas de corretagem, não ganha comissões de bancos e atua com independência fiduciária.

#### Bloco 5 — Prova de Experiência e Escuta Real
Não é conversa superficial para sugerir porcentagens aleatórias. Nossos clientes relatam que, pela primeira vez em décadas, conversaram de finanças com profissionais que estavam ali verdadeiramente para escutá-los e blindar suas carteiras contra erros que custariam caro no futuro.

#### Bloco 6 — A Vacina Contra Custos Ocultos
Durante a consultoria, passamos um pente-fino nas taxas que você paga hoje sem saber: classes de fundos DI caras, spreads em renda fixa e taxas de carregamento de previdência. Muitas vezes, a economia imediata gerada na primeira revisão já cobre com folga os honorários do serviço.

#### Bloco 7 — O Que Está Incluso no Atendimento
Ao reservar seu horário, você recebe:
- Reunião individual de até 1h30 (presencial no escritório em São Paulo ou remota por vídeo/telefone);
- Relatório personalizado completo com o mapa de alocação dos seus recursos;
- Canal direto para sanar qualquer dúvida sobre as recomendações;
- **Bônus Especial:** Um ano inteiro gratuito de uma das séries essenciais da Empiricus para manter o acompanhamento contínuo.

#### Bloco 8 — Preço e Condições
O valor de tabela da consultoria completa é de **12 parcelas de R$ 291,67**, com **15% de desconto adicional para pagamento à vista**.

#### Bloco 9 — Garantia de Satisfação de 7 Dias
Você faz a reunião, recebe o relatório e avalia todo o direcionamento. Se dentro de até 7 dias após o encontro você entender que o serviço não superou suas expectativas, basta solicitar o reembolso para receber 100% do seu dinheiro de volta.

#### Bloco 10 — Chamada para Ação com Escassez Real (CTA)
Como cada sessão exige a presença física e dedicação exclusiva de Walter Poladian e sua equipe, as vagas são estritamente limitadas pela capacidade da agenda.
👉 **Clique no botão abaixo, reserve seu horário e dê ao seu patrimônio o tratamento profissional que ele merece.**"""

# Derivado 4: Letter (3868)
letter_body = """# ARQUITETURA DE CARTA DE VENDAS HIGH-TICKET BASEADA NO MÉTODO DOS 5 PASSOS E ESCASSEZ OPERACIONAL
**Item Derivado de Estudo — Estudo 56 / Carta 28 (Walter Poladian / Consultoria Pessoal)**
*Framework Completo de Copywriting para Venda de Consultorias Estratégicas, Planejamento Patrimonial e Assessorias Executivas*

---

### ANATOMIA ESTRUTURAL DA CARTA MODELAR

```
1. PRE-HEAD E HEADLINE DE CONVITE SOLENE ("Seu patrimônio de uma vida merece uma consultoria pessoal")
2. SUBTÍTULO DE ALIANÇA ("Queremos você continuamente mais rico e prontos para protegê-lo de quem o empobrece")
3. O RITUAL DE CONCENTRAÇÃO INICIAL (O pedido para desligar o celular e sentar confortavelmente)
4. A VALORIZAÇÃO DO LEGADO HISTÓRICO DO CLIENTE (O esforço de uma vida inteira)
5. ANTAGONISMO ESTRUTURAL DA INDÚSTRIA (A hierarquia de interesses do gerente de banco)
6. O DESAFIO DO SERVIÇO COMPLETO (A promessa dos 5 passos inegociáveis)
7. PROVAS SOCIAIS DE ESCUTA E DIGNIDADE (Depoimentos de João Paulo, Cristovam e Célio)
8. CREDENCIAIS HISTÓRICAS E INDEPENDÊNCIA FIDUCIÁRIA (CFP®, CVM, ausência de taxas de intermediação)
9. PASSO 1: SEUS BENEFÍCIOS (Alinhamento de soberania e regras do jogo)
10. PASSO 2: SEU DIAGNÓSTICO (Analogia médica: ouvir quieto antes de falar)
11. PASSO 3: NOSSA ANÁLISE (A integração da equipe multidisciplinar e a massa crítica)
12. PASSO 4: NOSSAS RECOMENDAÇÕES (Aversão ao clichê: nada de economizar no café, foco em alocação)
13. PASSO 5: A EXECUÇÃO (Aferição de taxas e custos transacionais das corretoras)
14. A VACINA CONTRA A POBREZA (Exposição didática dos 4 maiores ralos bancários invisíveis)
15. O STACK DOS 4 ENTREGÁVEIS (Reunião 1h30 + Estudo Personalizado + Suporte + Série Essencial Bônus)
16. PREÇO NOMINAL E CONDIÇÃO À VISTA (12x de R$ 291,67 ou 15% off)
17. A CLÁUSULA DE SATISFAÇÃO GARANTIDA DE 7 DIAS
18. A ESCASSEZ OPERACIONAL REAL (Serviço não-escalável baseado em horas de agenda)
19. CHAMADA FINAL E AVISO LEGAL RIGOROSO
```

---

### MODELO DE APLICAÇÃO: CONSULTORIA DE REESTRUTURAÇÃO DE PROCESSOS E MARGEM B2B

#### 1. Abertura: A Pausa Estratégica Necessária
*"Este é o convite mais sério que posso fazer para a sua empresa. Feche as portas da sua sala, silencie as notificações do celular e vamos dedicar os próximos minutos exclusivamente àquilo que você demorou anos para construir: a saúde financeira do seu negócio."*

#### 2. O Antagonista: As Fórmulas Rápidas de Internet
Mostre ao decisor que a maioria dos consultores amadores tenta aplicar templates prontos baixados da web sem entender a estrutura de custos real da empresa. O resultado é frustração, retrabalho e queima de caixa.

#### 3. O Método Clínico em 5 Etapas
- *Etapa 1 (Benefícios e Alinhamento):* Definição exata de escopo e total controle nas mãos dos sócios.
- *Etapa 2 (Diagnóstico Silencioso):* Entrevistas e auditoria das planilhas sem palpites precipitados.
- *Etapa 3 (Análise Multidisciplinar):* Cruzamento de dados contábeis, operacionais e de vendas.
- *Etapa 4 (Plano de Ação Justificado):* Priorização das 3 mudanças que destravam margem imediata.
- *Etapa 5 (Execução Acompanhada):* Suporte para implementar as mudanças sem atrito com os funcionários.

#### 4. A Garantia de Satisfação
> *"Se nos primeiros 7 dias após a entrega do diagnóstico você entender que o nosso mapa não revelou gargalos vitais na sua operação, devolvemos 100% do valor investido. O risco de conhecer o método é todo nosso."*

Essa estrutura confere autoridade irrefutável ao especialista e transforma honorários altos em um investimento seguro e altamente desejável."""

# Derivado 5: Script (3869)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL CONSULTORIA PESSOAL
**Item Derivado de Estudo — Estudo 56 / Carta 28 (Walter Poladian / Consultoria Pessoal)**
*Planejamento Estratégico de Conteúdo e Roteiro Audiovisual Completo para Gravação*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — Problemas Invisíveis do Patrimônio:** Revelar que decisões que parecem boas isoladamente podem gerar desequilíbrio e vulnerabilidade no conjunto.
2. **Pilar 2 — A Arte do Diagnóstico Prévia:** Ensinar que um aconselhamento profissional começa em silêncio, ouvindo a história e as prioridades do cliente.
3. **Pilar 3 — Custos Ocultos e a Vacina Contra a Pobreza:** Expor taxas de administração, spreads bancários e travas de previdência que drenam o rendimento líquido.
4. **Pilar 4 — O Método dos 5 Passos:** Explicar a lógica transparente de cada etapa da consultoria (Benefícios, Diagnóstico, Análise, Recomendações e Execução).
5. **Pilar 5 — Personalização vs. Fórmulas Prontas:** Combater o amadorismo de cartilhas básicas que ensinam a cortar o cafezinho em vez de otimizar alocação de ativos.
6. **Pilar 6 — Estudos de Caso com Antes e Depois:** Apresentar histórias reais de clientes que corrigiram exposições incorretas e recuperaram a tranquilidade financeira.
7. **Pilar 7 — Bastidores e Autoridade CFP®:** Compartilhar o dia a dia do planejador financeiro certificado, reuniões multidisciplinares e ética fiduciária.
8. **Pilar 8 — Oferta e Escassez de Agenda:** Descrever os entregáveis da consultoria, a garantia de satisfação de 7 dias e o limite físico de atendimentos.

---

### CALENDÁRIO EDITORIAL — 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Título do Conteúdo | Formato Sugerido |
| :--- | :--- | :--- | :--- |
| **D1** | Invisível | *5 sinais silenciosos de que o seu patrimônio está mal alocado.* | Carrossel de Quebra de Padrão |
| **D2** | Custos | *Onde o seu banco ganha dinheiro às custas do seu rendimento.* | Vídeo Curto / Reels |
| **D3** | Diagnóstico | *Por que o primeiro dever de um consultor financeiro é ficar em silêncio.* | Post de Posicionamento |
| **D4** | Método | *Os 5 passos indispensáveis para planejar o seu futuro financeiro.* | Infográfico Didático |
| **D5** | Personalização | *A ironia de pagar caro por consultoria para ouvir dicas de economizar no café.* | Vídeo Provocativo |
| **D6** | Casos | *Caso Célio: o dia em que um cliente descobriu que estava sem proteção em dólar.* | Estudo de Caso Narrativo |
| **D7** | Bastidores | *O que significa carregar a certificação CFP® e o compromisso ético fiduciário.* | Artigo Institucional |
| **D8** | Oferta | *Por dentro da Consultoria Pessoal: o que acontece em 1h30 de reunião.* | Vídeo Explicativo |
| **D9** | Custos | *A verdade sobre os planos de previdência que o seu gerente adora empurrar.* | Carrossel Raio-X |
| **D10** | Invisível | *Decisões desconexas: por que ter 10 investimentos diferentes não significa estar protegido.* | Post Analítico |
| **D11** | Método | *Massa crítica de análise: por que envolvemos múltiplos especialistas no seu caso.* | Foto de Bastidor + Copy |
| **D12** | Casos | *Depoimento João Paulo: 'Pela primeira vez em 57 anos, alguém me escutou'.* | Post de Prova Social |
| **D13** | Personalização | *Por que a estratégia que enriqueceu o seu amigo pode ser uma armadilha para você.* | Carrossel Comparativo |
| **D14** | Custos | *Spread oculto em títulos isentos: o custo que não aparece na sua nota de corretagem.* | Infográfico de Transparência |
| **D15** | Diagnóstico | *A analogia médica: por que prescrever sem examinar é puro amadorismo.* | Vídeo Curto / Reels |
| **D16** | Oferta | *Nossa Cláusula de Satisfação de 7 dias explicada em detalhes.* | Post de Garantia |
| **D17** | Método | *A etapa de execução: como ajudamos você a escolher a melhor corretora sem intermediar.* | Carrossel Metodológico |
| **D18** | Invisível | *Renda fixa não é só Tesouro Direto: desmistificando o que parece óbvio.* | Vídeo Educativo |
| **D19** | Bastidores | *Como preparamos o relatório personalizado antes de enviar para o cliente.* | Stories / Thread |
| **D20** | Casos | *Caso Cristovam: a tranquilidade de ter um 'cardiologista financeiro'.* | Post de Humanização |
| **D21** | Personalização | *O mito do enriquecimento rápido vs. o enriquecimento consistente de uma vida.* | Reflexão Pessoal |
| **D22** | Custos | *A hierarquia do gerente: meta do banco em primeiro, seus sonhos em terceiro.* | Carrossel Provocativo |
| **D23** | Oferta | *Apoio Essencial: por que oferecemos um ano de acompanhamento gratuito junto.* | Demonstração de Valor |
| **D24** | Escassez | *Vagas para a agenda deste mês: por que não conseguimos atender todo mundo.* | Convite com Prazo Fatal |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / APRESENTAÇÃO COM WALTER POLADIAN)

**[CENA 1 — PLANO MÉDIO / WALTER POLADIAN SENTADO EM SALA DE REUNIÃO ELEGANTE]**
- *Cenário:* Mesa de madeira maciça, iluminação acolhedora e intimista, sem ruídos visuais.
- *Walter Poladian (tom calmo, firme, acolhedor e seguro):*
  "Este é o convite mais pessoal que eu poderia fazer para você.
  Se você puder vir até o nosso escritório em São Paulo, ficarei muito feliz em recebê-lo.
  Mas ao passar por aquela porta, eu só te faço um pedido: desligue o seu celular. O meu já estará desligado.
  Porque nos noventa minutos seguintes, nós vamos precisar de concentração absoluta para falar daquilo que você levou uma vida inteira de esforço e renúncias para construir: o seu patrimônio."

**[CENA 2 — O CONTRASTE COM A INDÚSTRIA BANCÁRIA / CORTE PARA PLANO FECHADO]**
- *Walter Poladian:*
  "Você já percebeu como o sistema tradicional trata o seu dinheiro?
  Você vai até a sua agência bancária esperando um aconselhamento de alto nível e encontra um profissional simpático, mas preso a uma hierarquia complicada: em primeiro lugar vêm as metas de vendas do banco; em segundo lugar a comissão do gerente; e só em terceiro lugar as suas aspirações.
  O resultado? Pacotes padronizados, taxas de administração pesadas e planos de previdência que rendem muito bem... para a instituição."

**[CENA 3 — A APRESENTAÇÃO DA METODOLOGIA DOS 5 PASSOS]**
- *Walter Poladian:*
  "Nós fazemos exatamente o oposto. Na nossa Consultoria Pessoal, tudo começa em silêncio: o meu primeiro papel é ouvir atentamente a sua história, os seus objetivos e as suas preocupações.
  Nós seguimos um método rigoroso de cinco etapas: nós alinhamos os seus benefícios, traçamos um diagnóstico clínico, submetemos seus dados à equipe multidisciplinar de analistas da Empiricus, desenhamos recomendações justificadas ativo por ativo e, por fim, te orientamos na execução para blindar o seu bolso contra taxas e custos ocultos."

**[CENA 4 — A EXPERIÊNCIA E OS ENTREGÁVEIS]**
- *Walter Poladian:*
  "Você sai do nosso encontro com um relatório personalizado completo em mãos, sabendo exatamente quanto alocar em cada classe de ativos e com canal aberto para tirar qualquer dúvida.
  E para garantir que você continue plenamente amparado, você ainda recebe gratuitamente um ano inteiro de uma das nossas séries essenciais de investimento."

**[CENA 5 — GARANTIA DE SATISFAÇÃO E FECHAMENTO COM ESCASSEZ DE AGENDA]**
- *Walter Poladian:*
  "Como este é um serviço não escalável, que exige a minha presença física e dedicação exclusiva, as vagas na agenda são estritamente limitadas.
  E você tem uma garantia total de satisfação: se em até sete dias após o nosso encontro você entender que o serviço não superou as suas expectativas, nós devolvemos cem por cento do valor investido.
  O botão para solicitar o seu agendamento está logo abaixo. Será um prazer receber você."
- *(Grafismo final sofisticado com o selo CFP®, resumo das etapas da consultoria e botão de agendamento).*"""

derivatives_data = [
    (3865, "hook", "Ganchos & Linhas Argumentativas: O Convite Pessoal, Visão Integrada e Desconstrução de Custos Ocultos",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3866, "carousel", "Carrossel Estratégico de 12 Slides: O Que Uma Análise Especializada Pode Revelar Sobre Suas Decisões",
     "Roteiro visual slide a slide (1 a 12) com direção de arte executiva, método dos 5 passos e copy de conversão para redes sociais.", carousel_body),
    (3867, "ad", "Template de Anúncio de Resposta Direta: Seu Esforço de Uma Vida Merece Um Diagnóstico Profissional",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando autoridade CFP®, Vacina contra a Pobreza e garantia de 7 dias.", ad_body),
    (3868, "letter", "Arquitetura de Carta de Vendas High-Ticket Baseada no Método dos 5 Passos e Escassez Operacional",
     "Framework de carta de vendas com 19 seções persuasivas, modelando o ritual de atendimento intimista, desconstrução bancária e assessoria estratégica personalizada.", letter_body),
    (3869, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual Consultoria Pessoal",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/apresentação com rubricas de cena e teleprompter com Walter Poladian.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Walter Poladian", "Consultoria Pessoal", "Planejamento Financeiro", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3541,
        "study_id": 59,
        "derivative_type": d_type,
        "source_letter": "Carta 28 — Seu patrimônio de uma vida merece uma consultoria pessoal (Walter Poladian)",
        "source_study": "Estudo 56"
    }
    cur.execute("""
        INSERT INTO library_items (
            id,
            tenant_id,
            item_type,
            title,
            description,
            body_text,
            category,
            tags,
            original_author,
            is_active,
            created_at,
            updated_at,
            metadata_json
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Walter Poladian', TRUE, NOW(), NOW(), %s);
    """, (
        d_id,
        d_type,
        d_title,
        d_desc,
        d_body,
        json.dumps(d_tags, ensure_ascii=False),
        json.dumps(d_metadata, ensure_ascii=False)
    ))
    print(f"Inserted derivative {d_id} ({d_type}): {d_title[:45]}...")

conn.commit()
cur.close()
conn.close()
print("\nAll Database Operations for Study 56 Completed Successfully!")
