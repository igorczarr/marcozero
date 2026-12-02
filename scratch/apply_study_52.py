import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 24
with open('scratch/carta_24_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
mod2_pos = text.find("MÓDULO 2 — DEBRIEFING ESTRATÉGICO")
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

# 2. Update library_items ID 3533
primary_title = "Empiricus Serious Trader: Contrarian Trader — A Rentabilidade de 5 Anos na Bolsa em Apenas Uma Operação (Sérgio Oba)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (31 páginas) para a série Serious Trader — Tática Contrarian, "
    "conduzida por Sérgio Oba. Estruturada sobre a desconstrução metódica de 4 grandes mitos da Bolsa (Longo Prazo, Tempo, "
    "Capital Mínimo e Complexidade), a peça introduz operações táticas de curto prazo na contramão do consenso (compradas e "
    "vendidas), com acompanhamento de alertas em tempo real por SMS/e-mail, controle de risco por stop loss, bônus 'Mindset Trader' "
    "com traders institucionais e a 'Cláusula de Retorno' garantindo acesso vitalício caso não sejam entregues pelo menos 16 trades "
    "positivos em 12 meses."
)

primary_tags = [
    "Empiricus",
    "Sérgio Oba",
    "Serious Trader",
    "Contrarian Trader",
    "4 Mitos",
    "Trading de Curto Prazo",
    "Stop Loss",
    "Garantia Condicional",
    "Mindset Trader",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 55,
    "source_file": "9. Contrarian _ Empiricus.pdf",
    "pages": 31,
    "product": "Empiricus Serious Trader — Tática Contrarian",
    "expert": "Sérgio Oba",
    "original_author": "Sérgio Oba / Empiricus",
    "niche": "Finanças / Investimentos / Renda Variável",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Us vs Them / Myth Buster / Contrarian",
    "primary_emotion": "Ambição / Esperança com Alívio Operacional",
    "big_idea": "O investidor comum foi condicionado a acreditar em quatro barreiras fictícias — prazo longo, tempo excessivo, capital elevado e complexidade. Com um método de trading contrário ao consenso, pesquisa especializada e alertas operacionais, é possível buscar oportunidades de curto prazo sem acompanhar o pregão continuamente.",
    "unique_mechanism": "Contrarian Trader (Edição 4 Mitos) — Exploração tática de anomalias estatísticas contra o consenso do mercado, com operações compradas e vendidas, stop loss milimétrico e alertas em tempo real.",
    "hook": "Declaração Chocante / Quebra de 4 Mitos Fundamentais",
    "pricing": {
        "promotional": "12x R$ 240 (R$ 2.880)",
        "regular": "12x R$ 290 (R$ 3.480)",
        "savings": "R$ 880 (considerando desconto à vista anunciado na peça)",
        "cash_discount": "10% de redução no cartão"
    },
    "guarantee": {
        "type": "Garantia Condicional por Entregável",
        "clause_name": "Cláusula de Retorno",
        "condition": "Se não receber pelo menos 16 operações vencedoras em 12 meses",
        "compensation": "Acesso vitalício gratuito à série Serious Trader e a todos os seus bônus"
    },
    "deliverables": [
        "Alertas de Compra e Venda em Tempo Real (SMS e E-mail)",
        "Publicação Periódica às segundas-feiras com o racional de cada operação",
        "Encontro das Respostas online (plantão de dúvidas em vídeo com Sérgio Oba e David Har-Zahav)",
        "Bônus 1: Guia de Análise Gráfica (Cinco passos para se tornar um trader profissional)",
        "Bônus 2: Planilha Serious Trader (controle e cálculo de rentabilidade)",
        "Bônus 3: Mindset Trader (evento online de 45 min com 4 tubarões do mercado)"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Sérgio Oba / Empiricus',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3533;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3533 successfully!")

# 3. Insert or update library_item_studies ID 55
study_title = "Estudo 52 — Empiricus: Contrarian Trader — Desconstrução dos 4 Mitos da Bolsa, Arquitetura de Sinais e Cláusula de Retorno"

key_takeaways = [
    "Estruturação Arquitetônica por 4 Mitos / Objeções Centrais: A espinha dorsal da carta demoliu sequencialmente as quatro maiores desculpas do cliente (necessidade de anos, falta de tempo diário, falta de capital vultoso e excesso de complexidade técnica), abrindo caminho para a aceitação imediata da oferta.",
    "Contraste Brutal de Horizontes e Provas Retrospectivas: A peça compara períodos longos decepcionantes em gigantes consolidadas (BRF, Petrobras, Vale) com janelas cirúrgicas de 42 dias a 7 meses em papéis dinâmicos (Alupar, Meals, BR Properties), ressaltando a agilidade do trade de curto prazo.",
    "Redução Drástica do Custo Cognitivo (Apenas 5 Minutos por Semana): O leitor é desonerado da obrigação de acompanhar telas, telas de cotação e notícias diárias; a equipe de pesquisa faz a triagem de mais de 400 ativos e entrega comandos prontos de compra e venda via SMS e e-mail.",
    "Bônus Estratégicos que Elevam a Sofisticação da Oferta: Além de relatórios, o pacote inclui a ferramenta operacional (Planilha Serious Trader), a cartilha educacional (Guia de Análise Gráfica) e a imersão de autoridade fechada (Mindset Trader com tubarões institucionais).",
    "Garantia de Continuidade Baseada em Volume de Vitórias (16 Trades Positivos): A inovadora 'Cláusula de Retorno' vincula o compromisso comercial ao número de operações vencedoras, mitigando o ceticismo do comprador com acesso vitalício sem custos caso o volume não seja alcançado."
]

actionable_steps = [
    "Identificar e Estruturar a Campanha em Torno dos 4 Maiores Mitos do Nicho: Mapeie as 4 crenças limitantes mais comuns do seu público-alvo e dedique blocos sequenciais da sua copy para desarmar cada uma delas com dados, fatos e demonstrações lógicas.",
    "Criar Contraste Visual de Horizontes e Esforço: Compare o custo da inércia ou da espera passiva de anos com a agilidade de decisões táticas executadas com precisão metodológica.",
    "Isolar o Tempo de Execução do Tempo de Análise: Deixe claro para o cliente que a complexidade e as horas de estudo pertencem ao especialista, cabendo ao comprador apenas alguns minutos para colocar o direcionamento em prática.",
    "Compor Stack de Bônus em 3 Esferas (Técnica, Ferramental e Mentalidade): Enriqueça a oferta com um guia de fundamentos, uma ferramenta pronta de acompanhamento e uma experiência exclusiva de acesso a bastidores de alto nível.",
    "Implementar Garantia Condicional por Contagem de Sucessos: Defina um indicador objetivo de performance operacional mínima e ofereça extensão gratuita vitalícia da solução caso o marco não seja plenamente cumprido.",
    "Distribuir Linha Editorial Balanceada em 8 Pilares: Alimente seus canais de aquisição alternando desmistificação de crenças, teses contrárias ao consenso, bastidores de análise, gestão de risco e estudos de caso de operações reais."
]

framework_breakdown = {
    "hook": "Promessa de obter em uma única operação a rentabilidade de 5 anos da bolsa, revelando os 4 mitos que impedem 99,7% das pessoas de enriquecer.",
    "antagonist": "Os 4 dogmas do mercado tradicional: crença cega no longo prazo, mito de que bolsa exige horas diárias, crença de que é preciso ser rico e ideia de que investir é excessivamente complicado.",
    "authority": "Sérgio Oba (Administração FAAP, ex-Santander, ex-gestor de Family Office e Albatroz Capital, 2 anos de Empiricus, rede de contatos com tesourarias e bancos).",
    "mechanism": "Contrarian Trader — sistema que identifica distorções de curto prazo contra o consenso, combinando análise técnica, macro e fundamentalista com travas rigorosas de stop loss.",
    "offer_stack": "Alertas SMS/E-mail + Publicação Semanal + Encontro das Respostas + Bônus Guia Gráfico + Bônus Planilha + Bônus Mindset Trader + Cláusula de Retorno.",
    "risk_reversal": "Cláusula de Retorno: entrega de pelo menos 16 trades positivos em 12 meses sob pena de concessão de acesso vitalício gratuito à série."
}

target_niches = [
    "Serviços de Assinatura, Relatórios e Alertas Operacionais de Mercado",
    "Consultorias de Investimentos, Gestão de Portfólio e Finanças Pessoais",
    "Agências de Tráfego Pago, Otimização de Performance e Mídia de Performance",
    "Consultorias Empresariais, Eficiência Operacional e Gestão de Margem",
    "Programas de Mentoria Executiva, Imersões de Negócios e Educação B2B"
]

study_metadata = {
    "study_number": 52,
    "letter_number": 24,
    "library_item_id": 3533,
    "author": "Sérgio Oba / Empiricus",
    "product": "Empiricus Serious Trader — Tática Contrarian",
    "pages": 31,
    "framework": "Myth Buster & Contrarian Signal Execution",
    "source_pdf": "9. Contrarian _ Empiricus.pdf"
}

# Delete study 55 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 55;")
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
    55,
    3533,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 55 successfully!")

# 4. Derivatives 3845 to 3849
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3845 AND 3849;")

# Derivado 1: Hook (3845)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: QUEBRA DOS 4 MITOS, LEITURA CONTRARIAN E OPORTUNIDADES OCULTAS
**Item Derivado de Estudo — Estudo 52 / Carta 24 (Sérgio Oba / Contrarian Trader — 31 Páginas)**
*Coleção Estruturada para Aberturas de Vídeos, E-mails de Resposta Direta e Anúncios de Aquisição*

---

### GANCHO 1 — Quebra de Consenso (A Regra que Bloqueia Ganhos)
- **Headline / Hook:** *"E se a regra que todo mundo repete cegamente no seu mercado estiver fazendo você deixar passar as oportunidades mais lucrativas do ano?"*
- **Mecanismo Subjacente:** Confrontação direta a dogmas populares de consenso.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Inquietação analítica e curiosidade desafiadora.
- **Aplicação Prática:** Serviços de assessoria financeira, consultorias de crescimento empresarial e agências de diferenciação de marca.
- **Variação para Abertura de Vídeo:** *"Todo mundo diz que para construir resultado na Bolsa você é obrigado a comprar três ou quatro ações grandes e esperar dez anos. Deixa eu te mostrar o gráfico de quem fez exatamente isso na última década e como uma única operação contrária mudou esse jogo em 42 dias."*

---

### GANCHO 2 — O Custo da Inércia (Contraste entre Espera e Agilidade)
- **Headline / Hook:** *"Quanto tempo você ainda está disposto a esperar pelo resultado de uma estratégia que simplesmente parou de funcionar?"*
- **Mecanismo Subjacente:** Evidenciação do custo de oportunidade e desgaste da paciência improdutiva.
- **Nível de Consciência:** Consciência de Problema e Solução.
- **Emoção Primária:** Urgência pragmática e alívio do apego.
- **Aplicação Prática:** Reposicionamento de campanhas de tráfego estagnadas, reestruturação societária e auditorias de processos.
- **Variação para E-mail:** *"Ficar cinco anos esperando uma ação empatar depois de uma queda não é prudência; é negligência com o seu patrimônio. Existe uma forma de capturar ganhos recorrentes aproveitando as oscilações do mercado sem casar com nenhum ativo."*

---

### GANCHO 3 — Decisão com Critérios (Processo Contra o Achismo)
- **Headline / Hook:** *"O segredo de quem tem retornos consistentes não está em agir mais rápido nem em arriscar mais. Está em saber exatamente por que entrar, o que monitorar e a hora exata de parar."*
- **Mecanismo Subjacente:** Substituição do palpite por metodologia proprietária em etapas claras.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Segurança metódica e admiração por disciplina.
- **Aplicação Prática:** Formação executiva, consultorias de gestão de riscos e mentorias de negócios.

---

### GANCHO 4 — Simplicidade Operacional (Redução Radical de Fricção)
- **Headline / Hook:** *"Você não precisa passar o dia inteiro na frente de computadores para tomar decisões profissionais — você só precisa de critérios claros para não agir no escuro."*
- **Mecanismo Subjacente:** Separação entre o esforço analítico da equipe e o esforço de execução do cliente (5 minutos por semana).
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Alívio da sobrecarga de tempo e conveniência executiva.
- **Aplicação Prática:** Aplicativos de investimento, serviços de inteligência, newsletters de curadoria e ferramentas de automação.

---

### GANCHO 5 — A Oportunidade na Direção Oposta (A Lógica Contrarian)
- **Headline / Hook:** *"Quando todo o mercado está olhando para a mesma direção, a pergunta mais valiosa que você pode fazer é: o que todo mundo está deixando de enxergar?"*
- **Mecanismo Subjacente:** A essência do investidor Contrarian: comprar no pânico irracional, vender na euforia e lucrar com distorções temporárias de preço.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Ambição sofisticada e sensação de vantagem competitiva."""

# Derivado 2: Carousel (3846)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: A REGRA DOMINANTE QUE FAZ VOCÊ PERDER OPORTUNIDADES
**Item Derivado de Estudo — Estudo 52 / Carta 24 (Sérgio Oba / Contrarian Trader — 31 Páginas)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### DIREÇÃO VISUAL E IDENTIDADE DE ARTE
- **Paleta de Cores:** Fundo grafite profundo (#18181B), tipografia em branco (#FAFAFA), destaques em vermelho vibrante (#EF4444) para desconstruir os 4 mitos e verde esmeralda (#10B981) para evidenciar assimetrias de curto prazo e vitórias operacionais.
- **Estilo:** Diagramação limpa, forte apelo gráfico e editorial, contrastando a inércia do consenso com a precisão de um sistema de sinais.

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Paradigma e Curiosidade)**
- *Texto Principal:* E SE A REGRA QUE TODOS SEGUEM ESTIVER FAZENDO VOCÊ PERDER AS MELHORES OPORTUNIDADES DA BOLSA?
- *Subtexto:* Os 4 mitos que impedem 99,7% dos investidores de ganharem dinheiro com agilidade.
- *Visual:* Grafismo de um labirinto com uma linha verde encontrando uma rota direta de saída na contramão do fluxo cinza.

**SLIDE 2 — MITO 1: "É MELHOR INVESTIR NO LONGO PRAZO"**
- *Texto Principal:* O Mito do Tempo Infinito.
- *Corpo:* Fomos ensinados que comprar boas empresas e esperar 5 ou 10 anos é garantia de riqueza. Mas o mercado não avisa quando os fundamentos mudam.
- *Dados:* Petrobras (-53,2%), Vale (-24,9%) e BRF (-51,9%) em períodos históricos de 5 a 10 anos.
- *Visual:* Gráficos descendentes em vermelho ilustrando perdas em gigantes tradicionais.

**SLIDE 3 — A RESPOSTA CONTRARIAN**
- *Texto Principal:* Ganhos de 5 anos em uma fração do tempo.
- *Corpo:* Enquanto o investidor passivo amargava anos de espera negativa, operações táticas na contramão capturaram +31,8% em 7 meses (Alupar) e +32,9% somando dois trades de 42 dias (BR Properties).
- *Visual:* Comparativo lado a lado de prazos e percentuais.

**SLIDE 4 — MITO 2: "INVESTIR NA BOLSA EXIGE TEMPO DEMAIS"**
- *Texto Principal:* Você não precisa passar o pregão colado na tela.
- *Corpo:* Achar que trading exige 8 horas diárias de dedicação é o segundo grande mito. Quando existe uma equipe profissional filtrando os dados, seu tempo de execução cai drasticamente.
- *Destaque:* Apenas 5 minutos por semana são suficientes para digitar a ordem na corretora.
- *Visual:* Ilustração de relógio marcando 5 minutos com check verde.

**SLIDE 5 — MITO 3: "BOLSA É APENAS PARA QUEM JÁ É RICO"**
- *Texto Principal:* A barreira do capital é ilusória.
- *Corpo:* Você não precisa de milhões para começar. No Brasil e no mundo, a maioria dos investidores em ações começou com pequenos lotes de R$ 1.000 a R$ 5.000.
- *Destaque:* Com menos de R$ 1.500 já é possível negociar lotes de empresas sólidas.
- *Visual:* Ícone de lote de ações acessível e crescimento progressivo.

**SLIDE 6 — MITO 4: "INVESTIR EM AÇÕES É COMPLICADO"**
- *Texto Principal:* A burocracia cabe em 4 passos simples:
  1. Escolher uma corretora independente.
  2. Abrir a conta online com CPF.
  3. Transferir recursos do seu banco.
  4. Executar compras e vendas pelo celular.
- *Visual:* Fluxograma linear intuitivo em 4 etapas numeradas.

**SLIDE 7 — O MECANISMO ÚNICO: CONTRARIAN TRADER**
- *Texto Principal:* Como a equipe opera na contramão:
  - Monitoramos mais de 400 ativos em busca de distorções e exageros do mercado.
  - Alinhamos análise técnica, fundamentos e macroeconomia.
  - Indicamos operações compradas (na alta) e vendidas (para lucrar na queda).
- *Visual:* Radar de mercado mapeando anomalias e emitindo sinais.

**SLIDE 8 — O CONTROLE RIGOROSO DE RISCO**
- *Texto Principal:* Stop Loss & O Banquinho de 24 Pernas.
- *Corpo:* Nenhuma estratégia acerta 100% das vezes. A diferença está em manter perdas rigorosamente limitadas pelo stop loss e diluir as apostas em cerca de 24 operações anuais.
- *Visual:* Metáfora gráfica comparando a fragilidade de um banco de 3 pernas com a estabilidade de um banco de 24 pernas.

**SLIDE 9 — COMO A INFORMAÇÃO CHEGA ATÉ VOCÊ**
- *Texto Principal:* Do alerta ao bolso:
  - Notificação instantânea por SMS e E-mail com ticker, preço e trava de stop.
  - Publicação semanal às segundas-feiras com o racional técnico completo.
  - Encontro das Respostas para esclarecer dúvidas em vídeo.
- *Visual:* Mockups elegantes de telas de smartphone recebendo alertas operacionais.

**SLIDE 10 — O PACOTE DE BÔNUS EXCLUSIVOS**
- *Texto Principal:* Ecossistema de aceleração:
  - **Bônus 1:** Guia de Análise Gráfica (5 passos para dominar os gráficos).
  - **Bônus 2:** Planilha Serious Trader para rastrear rentabilidade.
  - **Bônus 3:** Mindset Trader (imersão em vídeo com traders institucionais).
- *Visual:* Composição visual estilizada dos 3 materiais de suporte.

**SLIDE 11 — A CLÁUSULA DE RETORNO (GARANTIA REAL)**
- *Texto Principal:* Compromisso formal de entrega:
  - Se você não receber **pelo menos 16 operações vencedoras em 12 meses**, você ganha **acesso vitalício** à série Serious Trader e a todos os bônus, sem pagar nada a mais.
- *Visual:* Selo de garantia destacando o marco de 16 trades positivos.

**SLIDE 12 — CTA FINAL**
- *Texto Principal:* Pare de seguir o rebanho e comece a operar com método.
- *Corpo:* Salve este post para rever sempre que sentir medo da volatilidade e comente **CONTRARIAN** para conhecer as condições de entrada no Serious Trader.
- *Visual:* Botão de ação destacado e indicação para salvar e compartilhar."""

# Derivado 3: Ad (3847)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: CONTRARIE O CONSENSO COM MÉTODO E CRITÉRIOS
**Item Derivado de Estudo — Estudo 52 / Carta 24 (Sérgio Oba / Contrarian Trader — 31 Páginas)**
*Copy Modular para Mídia Paga (Meta Ads, Google Discovery, YouTube Ads e Native Ads)*

---

### HEADLINE PRINCIPAL
**E se a regra que todo mundo repete sobre investimentos estiver fazendo você perder as maiores oportunidades do mercado?**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Gancho e Quebra do Consenso
A maioria das pessoas entra na Bolsa de Valores acreditando em uma cartilha pré-fabricada: compre ações conhecidas, esqueça que o dinheiro existe e espere 5 a 10 anos. Mas o que ninguém te conta é que essa crença passiva já fez milhares de investidores perderem metade do patrimônio em empresas tidas como inabaláveis.

#### Bloco 2 — A Revelação dos 4 Mitos
O mercado financeiro tradicional se sustenta sobre 4 grandes mitos que impedem 99,7% das pessoas de ganharem dinheiro rápido:
1. O mito de que o longo prazo é sempre melhor;
2. O mito de que a Bolsa exige horas diárias na frente da tela;
3. O mito de que é preciso ser milionário para investir em ações;
4. O mito de que a mecânica de compra e venda é complicada demais.

#### Bloco 3 — O Contraste de Horizontes
Enquanto investidores passivos viram seus recursos derreterem -53% na Petrobras ou -51% na BRF ao longo de anos, uma abordagem ágil e na contramão destravou ganhos como +31,88% em 7 meses com Alupar, +16,77% em 42 dias e +16,13% em outros 42 dias com BR Properties — capturando retornos equivalentes a anos em pouquíssimas semanas.

#### Bloco 4 — O Mecanismo Único (Contrarian Trader)
Nossa metodologia rastreia mais de 400 ativos para identificar anomalias estatísticas onde o consenso exagerou na euforia ou no pessimismo. Operamos comprados quando o mercado está irracionalmente barato e vendidos para lucrar quando as ações desabam — sempre com uma trava de proteção milimétrica (Stop Loss).

#### Bloco 5 — Simplicidade de Execução (5 Minutos por Semana)
A parte pesada da análise fundamentalista, macroeconômica e gráfica é feita por nossa equipe de especialistas liderada por Sérgio Oba. Você só precisa de 1 a 5 minutos na semana para ler a notificação por SMS e e-mail, colocar a ordem na sua corretora e voltar para o seu trabalho.

#### Bloco 6 — Autoridade e Histórico Institucional
Sérgio Oba acumula passagens como trader no Banco Santander de Investimentos, gestor de recursos em family office e fundador da asset Albatroz Capital, com mais de 25 mil horas de pesquisa aplicada ao lado de um time focado exclusivamente em operações táticas de curto prazo.

#### Bloco 7 — Stack da Oferta e Bônus Inéditos
Ao assinar o **Empiricus Serious Trader**, você recebe:
- Alertas de Compra e Venda em tempo real (SMS e E-mail);
- Publicação Semanal com o racional de cada oportunidade;
- Encontro das Respostas online para tirar dúvidas em vídeo;
- **Bônus 1:** Guia de Análise Gráfica em 5 passos;
- **Bônus 2:** Planilha Oficial Serious Trader para acompanhar seus lucros;
- **Bônus 3:** Mindset Trader (bate-papo exclusivo de 45 min com 4 tubarões do mercado).

#### Bloco 8 — Condições Comerciais e Economia
Tudo isso por apenas **12 parcelas de R$ 240** por um ano inteiro de acompanhamento (o equivalente a cerca de R$ 8 por dia, menos do que o custo de um suco), com **10% de desconto adicional para pagamento no cartão**.

#### Bloco 9 — A Cláusula de Retorno (Compromisso por Entregável)
Nós alinhamos nossa remuneração à entrega: se a série não entregar **pelo menos 16 operações vencedoras nos seus primeiros 12 meses**, você poderá solicitar **acesso vitalício** a todas as recomendações e bônus, sem desembolsar nenhum centavo a mais.

#### Bloco 10 — Chamada para Ação (CTA)
As vagas para essa turma especial com bônus e cláusula de retorno são limitadas.
👉 **Clique no botão abaixo, quebre os mitos do mercado e comece a operar na contramão agora mesmo.**"""

# Derivado 4: Letter (3848)
letter_body = """# ARQUITETURA DE CARTA DE RESPOSTA DIRETA EM 4 OBJEÇÕES E GARANTIA POR CONTINUIDADE
**Item Derivado de Estudo — Estudo 52 / Carta 24 (Sérgio Oba / Contrarian Trader — 31 Páginas)**
*Framework Completo de Copywriting para Venda de Assinaturas, Curadorias Técnicas e Serviços Especializados*

---

### MAPA ESTRUTURAL DA CARTA DE VENDAS

```
1. PRE-HEAD & HEADLINE DE CONTRASTE RADICAL ("A rentabilidade de 5 anos em apenas uma operação...")
2. ALERTA FIDUCIÁRIO E QUEBRA DE AMBIENTE INSTITUCIONAL
3. INTRODUÇÃO DOS 4 MITOS COMO COLUNA VERTEBRAL NARRATIVA
4. APRESENTAÇÃO DO ESPECIALISTA (Credenciais, Horas de Tela, Santander, Albatroz)
5. DESMONTAGEM DO MITO 1: LONGO PRAZO PASSIVO (Casos BRF, Petrobras, Vale vs. Alupar, Meals, BRPR)
6. TRANSIÇÃO: OPERAÇÕES COMPRADAS E VENDIDAS (Lucrar na alta e na queda)
7. DESMONTAGEM DO MITO 2: FALTA DE TEMPO (A promessa dos 5 minutos por semana e o caso BRPR3)
8. DESMONTAGEM DO MITO 3: BOLSA É PARA RICOS (Lotes fracionários, Itaú SA e estatísticas de PF)
9. DESMONTAGEM DO MITO 4: INVESTIR É COMPLICADO (O guia de 4 passos burocráticos)
10. APRESENTAÇÃO FORMAL DA SÉRIE SERIOUS TRADER E PLURALIDADE EDITORIAL
11. OS 4 PILARES TÁTICOS (Oportunidades, Preservação, Condições Adversas e Hedge Assimétrico)
12. PROJEÇÃO HIPOTÉTICA DE RESULTADOS (Soma aritmética de operações e capitalização)
13. GESTÃO DE RISCO: O STOP LOSS E A METÁFORA DO BANQUINHO DE 24 PERNAS
14. PROVAS SOCIAIS DE ASSINANTES (E-mails e prints de rentabilidade)
15. AUTORIDADE ACADÊMICA EXTERNA (Artigo de Eugene Soltes de Harvard sobre barreiras de informação)
16. STACK COMPLETO DA OFERTA + 3 BÔNUS EXCLUSIVOS (Guia Gráfico, Planilha, Mindset Trader)
17. ANCORAGEM DE PREÇO, COMPARAÇÃO DIÁRIA (Custo de um suco) E DESCONTO NO CARTÃO
18. CLÁUSULA DE RETORNO: 16 TRADES POSITIVOS OU ACESSO VITALÍCIO
19. DELIMITAÇÃO OPERACIONAL E CASO REAL ADICIONAL (M. Dias Branco)
20. FECHAMENTO COM CTA MÚLTIPLO, ASSINATURA E AVISO LEGAL RIGOROSO
```

---

### MODELO REUTILIZÁVEL: SERVIÇO DE ASSESSORIA EM MARKETING DE PERFORMANCE RECORRENTE

#### 1. Abertura: Desafiando a Cartilha Tradicional
*"Se você conversar com dez agências convencionais, vai ouvir as mesmas quatro desculpas: que branding leva anos para dar retorno, que otimizar anúncios exige equipes gigantescas, que você precisa de milhões de reais em verba e que a tecnologia de dados é complexa demais para sua empresa."*

#### 2. A Desconstrução dos 4 Mitos
- *Mito 1 (Tempo):* Mostre que campanhas com hipóteses cirúrgicas de 14 dias geram mais aprendizado e retorno líquido do que planejamentos anuais engessados.
- *Mito 2 (Dedicação):* Demonstre que seu time analisa os dados nos bastidores e envia apenas as decisões acionáveis semanais para o gestor aprovar em 10 minutos.
- *Mito 3 (Orçamento):* Evidencie que testes controlados de orçamento pequeno validam canais antes de escalar recursos vultosos.
- *Mito 4 (Complexidade):* Entregue um dashboard intuitivo que resume toda a engenharia de tráfego em 3 métricas de decisão executiva.

#### 3. A Estrutura da Garantia de Entrega
> *"Nosso compromisso é com a validação rigorosa: se a nossa assessoria não entregar pelo menos 16 experimentos validados com métricas de conversão documentadas em 12 meses, você receberá acompanhamento gratuito vitalício até que o patamar contratado seja consolidado."*

Esse arranjo elimina a resistência do contratante, transforma ceticismo em curiosidade e posiciona seu serviço como uma categoria única no mercado."""

# Derivado 5: Script (3849)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL CONTRARIAN
**Item Derivado de Estudo — Estudo 52 / Carta 24 (Sérgio Oba / Contrarian Trader — 31 Páginas)**
*Planejamento Estratégico de Conteúdo e Roteiro Audiovisual Completo para Gravação*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — Mitos e Crenças do Mercado:** Desafiar ideias estabelecidas (longo prazo compulsório, barreira de tempo, capital excessivo, complexidade burocrática).
2. **Pilar 2 — Leitura Contrarian e Sentimento:** Educar o público para identificar exageros emocionais do mercado, distinguindo pessimismo irracional de risco real.
3. **Pilar 3 — Método e Critérios Operacionais:** Revelar como a equipe combina análise técnica, dados macroeconômicos e fundamentos em um protocolo replicável.
4. **Pilar 4 — Gestão de Risco e Travas de Segurança:** Explicar o funcionamento do stop loss, a importância do dimensionamento e a diluição em múltiplos trades.
5. **Pilar 5 — Estudos de Caso com Transparência:** Analisar operações reais (ganhos expressivos e saídas defensivas), destacando o contexto e o racional.
6. **Pilar 6 — Educação e Desmistificação Burocrática:** Guiar o investidor iniciante da abertura de conta ao primeiro envio de ordem no Home Broker.
7. **Pilar 7 — Bastidores e Mentes Institucionais:** Compartilhar insights de conversas com gestores, tesourarias e participantes do bônus Mindset Trader.
8. **Pilar 8 — Oferta e Risco Reverso:** Apresentar a série Serious Trader, os 3 bônus e a mecânica transparente da Cláusula de Retorno (16 trades positivos).

---

### CALENDÁRIO EDITORIAL — 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Headline Sugerida | Formato de Post |
| :--- | :--- | :--- | :--- |
| **D1** | Mitos | *O mito do longo prazo: por que esperar 10 anos pode destruir seu capital.* | Carrossel de Quebra de Padrão |
| **D2** | Contrarian | *O que acontece quando você decide operar na contramão da manada.* | Vídeo Curto / Reels |
| **D3** | Método | *Como filtramos mais de 400 ações para encontrar 2 ou 3 oportunidades no mês.* | Post Gráfico em Diagrama |
| **D4** | Risco | *Stop Loss: a trava de segurança que o investidor iniciante costuma esquecer.* | Infográfico Educativo |
| **D5** | Casos | *Caso Alupar: como capturamos o retorno de 5 anos em apenas 7 meses.* | Estudo de Caso Narrativo |
| **D6** | Educação | *Passo a passo: como comprar sua primeira ação em menos de 2 dias úteis.* | Carrossel Tutorial |
| **D7** | Bastidores | *O que aprendi negociando ações 12 horas por dia em mesa de operações.* | Post de Autoridade e História |
| **D8** | Oferta | *Como funciona a série Serious Trader e o fluxo de alertas no seu celular.* | Vídeo Tour / Demonstração |
| **D9** | Mitos | *Você realmente precisa passar o dia inteiro na frente da tela para lucrar?* | Post Comparativo Visual |
| **D10** | Contrarian | *Como lucrar com a queda de uma ação quando o mercado entra em pânico.* | Vídeo Explicativo |
| **D11** | Método | *A tríade analítica: unindo gráficos, fundamentos e cenário macro.* | Carrossel Conceitual |
| **D12** | Risco | *O banquinho de 24 pernas: por que a diversificação em trades protege a carteira.* | Diagrama de Balanço |
| **D13** | Casos | *Caso BR Properties: dois trades de 42 dias que superaram a inércia do mercado.* | Análise de Trade com Gráfico |
| **D14** | Educação | *Lotes de ações: a prova matemática de que a Bolsa não é exclusividade dos ricos.* | Tabela de Valores e Lotes |
| **D15** | Bastidores | *Por dentro do Mindset Trader: o que os tubarões institucionais fazem no pregão.* | Pílula de Conteúdo / Stories |
| **D16** | Oferta | *Nossa Cláusula de Retorno: por que garantimos 16 operações vencedoras em 12 meses.* | Post de Transparência e Garantia |
| **D17** | Mitos | *As maiores armadilhas que os filmes de Hollywood criaram sobre a Bolsa.* | Vídeo Dinâmico e Descontraído |
| **D18** | Contrarian | *Por que as melhores compras acontecem nos dias em que todo mundo quer vender.* | Reflexão Filosófica de Mercado |
| **D19** | Método | *Alerta de compra e alerta de venda: como nossa equipe emite sinais em tempo real.* | Mockup de Notificação SMS |
| **D20** | Risco | *Taxa de acerto vs. assimetria: por que perdas pequenas garantem lucros gigantes.* | Carrossel Técnico |
| **D21** | Casos | *Caso M. Dias Branco: quando a paciência tática destrava mais de 20% de ganho.* | Relatório de Desempenho |
| **D22** | Educação | *Como utilizar nossa planilha para calcular sua rentabilidade com precisão.* | Download Gratuito / Isca |
| **D23** | Bastidores | *Debate com editores: o que acontece quando duas estratégias da casa divergem.* | Post Institucional de Pluralidade |
| **D24** | Oferta | *Condição especial de fechamento: garanta sua vaga com 3 bônus exclusivos.* | Convite Direto para Assinatura |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / MANIFESTO CONTRARIAN)

**[CENA 1 — PLANO MÉDIO / ESPECIALISTA CAMINHANDO COM CONVICÇÃO]**
- *Cenário:* Ambiente moderno de inteligência financeira, com iluminação quente contrastada e telas com gráficos desfocados ao fundo.
- *Especialista (olhando diretamente para a câmera):*
  "Se você quiser ter resultados exatamente iguais aos da média, o caminho é muito simples: basta continuar fazendo rigorosamente o que todo mundo faz.
  Mas se você busca uma rentabilidade fora da curva, precisa aceitar uma verdade desconfortável: ninguém na história alcançou o topo repetindo a cartilha do senso comum. Nem Senna nas pistas, nem Chaplin no cinema, nem os grandes investidores na Bolsa."

**[CENA 2 — O DIAGNÓSTICO DOS 4 MITOS / CORTE PARA PLANO FECHADO]**
- *Especialista:*
  "Meu nome é Sérgio Oba. Passei anos na mesa de operações do Santander e gerenciei carteiras na Albatroz Capital. Quando cheguei à Empiricus, recebi uma missão clara: quebrar os quatro grandes mitos que impedem 99,7% dos brasileiros de ganharem dinheiro rápido na Bolsa.
  Disseram a você que é preciso esperar dez anos para lucrar. Disseram que você precisa passar o dia inteiro grudado em telas. Disseram que precisa de milhões de reais e que a operação é complexa demais.
  Eu estou aqui para provar que tudo isso é uma ilusão."

**[CENA 3 — PROVAS REAIS E A LÓGICA DE CURTO PRAZO]**
- *Especialista:*
  "Enquanto quem comprou e segurou ações tradicionais por anos viu seu patrimônio derreter mais de 50%, a nossa Tática Contrarian capturou lucros de 16%, 20% e até 32% em prazos de dias e semanas.
  E você não precisa ser um gênio da matemática nem largar o seu emprego. Nossa equipe monitora mais de 400 ativos nos bastidores. Quando encontramos uma distorção com risco milimetricamente controlado por stop loss, enviamos um alerta direto no seu celular. Você só precisa de cinco minutos para executar."

**[CENA 4 — APRESENTAÇÃO DA OFERTA E BÔNUS INSTITUCIONAIS]**
- *Especialista:*
  "Ao entrar hoje no Empiricus Serious Trader, você recebe nossos alertas em tempo real, publicação semanal explicando todo o racional, plantão de dúvidas em vídeo e três bônus imperdíveis: o Guia de Análise Gráfica, a Planilha oficial de controle e o acesso exclusivo ao Mindset Trader, uma conversa franca com grandes operadores institucionais do país."

**[CENA 5 — A CLÁUSULA DE RETORNO E O FECHAMENTO]**
- *Especialista:*
  "E para que você tenha total segurança no nosso trabalho, nós estabelecemos a Cláusula de Retorno: se durante os próximos 12 meses você não receber pelo menos 16 operações vencedoras, seu acesso à série se torna vitalício, sem nenhum custo adicional.
  O risco é zero para o seu lado.
  Clique no link abaixo, junte-se aos investidores que operam com inteligência na contramão do mercado e receba a próxima oportunidade agora mesmo."
- *(Grafismo final elegante com os logotipos da série, resumo dos bônus e botão de inscrição).*"""

derivatives_data = [
    (3845, "hook", "Ganchos & Linhas Argumentativas: Quebra dos 4 Mitos, Leitura Contrarian e Oportunidades Ocultas",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3846, "carousel", "Carrossel Estratégico de 12 Slides: A Regra Dominante que Faz Você Perder Oportunidades",
     "Roteiro visual slide a slide (1 a 12) com direção de arte, paleta de impacto, desconstrução dos 4 mitos e copy de conversão para redes sociais.", carousel_body),
    (3847, "ad", "Template de Anúncio de Resposta Direta: Contrarie o Consenso com Método e Critérios",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando autoridade, simplicidade de 5 minutos e risco reverso por entregáveis.", ad_body),
    (3848, "letter", "Arquitetura de Carta de Resposta Direta em 4 Objeções e Garantia por Continuidade",
     "Framework de carta de vendas com 20 seções persuasivas, modelando a desconstrução metódica de crenças, bônus operacionais e garantia vitalícia condicional.", letter_body),
    (3849, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual Contrarian",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/manifesto institucional com rubricas de cena e teleprompter.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Sérgio Oba", "Serious Trader", "Contrarian Trader", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3533,
        "study_id": 55,
        "derivative_type": d_type,
        "source_letter": "Carta 24 — Contrarian Trader: A rentabilidade de 5 anos na Bolsa em apenas uma operação (Sérgio Oba)",
        "source_study": "Estudo 52"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Sérgio Oba', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 52 Completed Successfully!")
