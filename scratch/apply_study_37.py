import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/partners_in_venture_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

pos_m1 = raw_text.find('# **MÓDULO 1')
pos_m2 = raw_text.find('# **MÓDULO 2')
pos_m3 = raw_text.find('# **MÓDULO 3')

intro_text = raw_text[:pos_m1].strip()
m1_text = raw_text[pos_m1:pos_m2].strip()
m2_text = raw_text[pos_m2:pos_m3].strip()

m3_provided = raw_text[pos_m3:].strip()
if '<truncated' in m3_provided:
    m3_provided = m3_provided[:m3_provided.find('<truncated')].strip()

# Completion for Módulo 3 starting from item 2 of value stack (Section 7.2)
m3_completion = """
**2. Mecanismo proprietário**

## **O processo que viabiliza o resultado**

A explicação de como a solução opera nos bastidores (seleção de oportunidades em estágio avançado, base histórica de dados, critérios de faturamento e governança).

**3. Entregas e ferramentas de acompanhamento**

## **A experiência contínua do cliente**

Informativos mensais em tempo real, alertas de compra e venda via e-mail e SMS, resumos semanais de inteligência de mercado, portal exclusivo com histórico e rastreador de desempenho, além de canal direto com concierge dedicado.

**4. Bônus de tangibilização e ecossistema**

## **O benefício físico e os acessos complementares**

Um dispositivo físico de ponta (como o Jawbone UP4) para gerar ancoragem sensorial imediata, acompanhado de assinatura complementar de inteligência setorial (Nova-X Report) com transparência sobre regras de renovação futura.

**5. Garantia e reversão de risco**

## **A proteção psicológica da decisão**

Garantia de reembolso integral de 30 dias para a parte de assinatura de pesquisa e inteligência, com retenção do bônus físico pelo cliente como agradecimento pelo teste.

---

## **8. Modelos práticos de anúncios (tráfego pago / redes sociais)**

### **Anúncio 1 — Identificação de oportunidade oculta & Acesso restrito (Feed / Imagem Estática)**

**Texto do anúncio:**
> Enquanto 99% dos investidores tentam lucrar com ações que já estão nas manchetes de todos os jornais, os verdadeiros multiplicadores de capital acontecem anos antes — em rodadas privadas que a maioria nunca chega a ver.
> 
> Durante décadas, o mercado pré-IPO permaneceu fechado por barreiras rígidas de patrimônio e credenciamento.
> 
> Hoje, estamos abrindo uma exceção inédita: a oportunidade de participar de um portfólio selecionado de mais de duas dúzias de empresas de tecnologia em estágio avançado, antes de qualquer oferta pública.
> 
> Apenas 250 vagas de parceiros disponíveis nesta condição especial.
> 
> [Clique no botão abaixo para acessar o prospecto digital completo e verificar a disponibilidade.]

**CTA:** Acessar Prospecto Digital

---

### **Anúncio 2 — O custo de chegar tarde & Contrafactual (Vídeo Curto / Reels / TikTok - 60s)**

**Roteiro de vídeo:**
- **[00-08s - Gancho]:** "Sabe qual foi o maior erro financeiro da última década? Comprar empresas revolucionárias no dia do IPO, em vez de participar delas quando ainda eram privadas."
- **[09-22s - Problema]:** "Quando Uber, Twitter ou Facebook abriram capital na bolsa, os maiores lucros já tinham sido embolsados pelos fundos de venture capital que entraram no estágio de crescimento. O investidor comum ficou apenas com as migalhas."
- **[23-45s - Solução & Mecanismo]:** "Mas o mercado mudou. Pela primeira vez, uma estrutura pioneira está permitindo que investidores comuns acessem participações em empresas privadas que já faturam entre US$ 50 milhões e US$ 100 milhões ao ano, com produtos validados e clientes reais."
- **[46-60s - Chamada para Ação]:** "Criamos um documento confidencial de 46 páginas detalhando as 26 empresas do portfólio atual. Toque no link da bio para solicitar seu exemplar antes que as 250 vagas se encerrem."

---

### **Anúncio 3 — Método analítico & Redução de risco tecnológico (LinkedIn / Post Nativo)**

**Texto do post:**
> "Investir em startups no PowerPoint é loteria. Investir em venture capital de estágio avançado é engenharia financeira."
> 
> A diferença entre perder dinheiro e construir patrimônio em tecnologia reside em um critério simples: faturamento comprovado.
> 
> Nós não investimos em ideias abstratas. Nosso comitê analisa empresas privadas que atendem a quatro filtros rigorosos:
> 1. Receita anual consolidada entre US$ 50 milhões e US$ 100 milhões;
> 2. Crescimento anual de vendas entre 30% e 100%;
> 3. Equipe de gestão com histórico comprovado de saídas bem-sucedidas;
> 4. Mercado endereçável com espaço para múltiplos de expansão.
> 
> Descubra como funciona a nossa estrutura de 250 parceiros e como você pode diversificar seu portfólio em ativos reais de inovação.
> 
> Acesse o relatório exclusivo no link dos comentários.

---

## **9. Template de carrossel estratégico de 12 slides para Instagram & LinkedIn**

- **Slide 1 (Capa / Gancho):**
  - *Título:* Por que os maiores ganhos em tecnologia acontecem ANTES da bolsa de valores?
  - *Subtítulo:* A matemática do venture capital que o mercado tradicional prefere não divulgar.

- **Slide 2 (O Ponto Cego):**
  - *Texto:* Quando uma empresa faz seu IPO e vira notícia no noticiário, você não está chegando no começo. Você está chegando no momento em que os primeiros investidores realizam seus lucros.

- **Slide 3 (O Caso Uber / Contrafactual):**
  - *Texto:* A Uber foi avaliada em centenas de milhões de dólares em suas rodadas privadas. Quando abriu capital, já valia mais de US$ 44 bilhões. Quem participou antes multiplicou o capital por mais de 100 vezes.

- **Slide 4 (A Barreira Artificial):**
  - *Texto:* Por décadas, investidores comuns foram excluídos desse ecossistema. As regras exigiam credenciamento sofisticado, milhões em patrimônio líquido ou conexões diretas no Vale do Silício.

- **Slide 5 (O Mito do Risco Extremo):**
  - *Texto:* "Mas investir em empresas privadas não é perigoso demais?" Depende do estágio. Startups em fase de garagem falham em 50% dos casos. Empresas em estágio avançado já têm clientes, produtos e faturamento milionário.

- **Slide 6 (O Critério dos US$ 50M - US$ 100M):**
  - *Texto:* O segredo é retirar o risco tecnológico da equação. Se uma empresa já fatura US$ 50 milhões a US$ 100 milhões ao ano e cresce 70% a.a., ela já provou que o produto funciona. O desafio passa a ser apenas a escala.

- **Slide 7 (A Força da Diversificação):**
  - *Texto:* Concentrar todo o capital em uma única aposta é imprudente. Uma estrutura inteligente distribui o investimento em mais de 25 empresas privadas distribuídas em setores complementares: saúde, cibersegurança, software e dados.

- **Slide 8 (Os Dois Caminhos de Liquidez):**
  - *Texto:* Como o retorno se materializa? Não depende exclusivamente de IPO. Quando gigantes de tecnologia adquirem empresas privadas (como o Facebook comprou o WhatsApp ou o Google comprou a Nest), os sócios recebem sua fatia em dinheiro.

- **Slide 9 (A Nova Arquitetura de Acesso):**
  - *Texto:* Pela primeira vez, uma empresa pioneira estruturou um modelo de associação que reúne investidores pessoas físicas sob uma única governança, com direitos econômicos compartilhados.

- **Slide 10 (Transparência Radical de Custos):**
  - *Texto:* Nada de letras miúdas. Uma oferta legítima diferencia o que é investimento no portfólio (buy-in) do que é serviço de inteligência e acompanhamento (assinatura de pesquisa), com regras claras de liquidez trimestral.

- **Slide 11 (Escassez Funcional):**
  - *Texto:* Estruturas de governança privada exigem atendimento próximo e dedicação técnica. É por isso que apenas 250 parceiros podem ser integrados nesta rodada de expansão.

- **Slide 12 (Chamada para Ação / Fechamento):**
  - *Texto:* Quer entender como funciona a seleção das 26 empresas privadas do portfólio? Comente "PROSPECTO" para receber o dossiê executivo completo e verificar se ainda restam blocos disponíveis.

---

## **10. Régua completa de 8 e-mails de conversão**

### **E-mail 1 — O convite que não é para todos**
- **Assunto:** Um convite reservado para 250 leitores (estágio pré-IPO)
- **Objetivo:** Abrir a oportunidade, apresentar o status de parceiro e despertar curiosidade imediata.
- **Copy Resumida:** Apresenta Michael Robinson convidando o leitor para conhecer um modelo que rompe as barreiras do Vale do Silício. Destaca o conceito de "Main Street VC" e avisa que o documento confidencial está liberado.

### **E-mail 2 — A matemática de transformar US$ 2.600 em algo muito maior**
- **Assunto:** O que teria acontecido com US$ 2.600 na DocuSign ou na Uber?
- **Objetivo:** Estabelecer a ancoragem numérica e o mecanismo do contrafactual.
- **Copy Resumida:** Demonstra a evolução de rodadas privadas em empresas emblemáticas. Explica que a diferença entre o investidor institucional e a pessoa física sempre foi o timing de entrada.

### **E-mail 3 — Como eliminar o risco tecnológico (O filtro de US$ 50M)**
- **Assunto:** Por que nós não investimos em ideias de PowerPoint
- **Objetivo:** Desmistificar o risco de venture capital e posicionar a autoridade do método de seleção.
- **Copy Resumida:** A entrevista com o fundador do fundo detalhando por que a empresa rejeita negócios sem receita e foca exclusivamente em empresas com faturamento entre US$ 50M e US$ 100M e crescimento acelerado.

### **E-mail 4 — O poder do portfólio: 26 empresas em uma única decisão**
- **Assunto:** Segurança na quantidade: conheça as 26 companhias do portfólio
- **Objetivo:** Apresentar a diversificação como escudo de proteção patrimonial.
- **Copy Resumida:** Desfile visual dos setores investidos (Jawbone, DocuSign, Palantir, OpenX, ZocDoc). Demonstração de que o parceiro não precisa acertar qual empresa explodirá, pois está exposto ao conjunto.

### **E-mail 5 — O papel do Radical Technology Profits e a associação vitalícia**
- **Assunto:** Não é apenas uma participação. É inteligência contínua pelo resto da vida.
- **Objetivo:** Apresentar a oferta do serviço editorial, concierge, alertas e o bônus Jawbone UP4.
- **Copy Resumida:** Apresentação da assinatura de inteligência *Radical Technology Profits* em condição vitalícia (US$ 3.900), eliminando custos de manutenção futuros e entregando alertas em tempo real.

### **E-mail 6 — Transparência radical: respondendo às 5 dúvidas mais difíceis**
- **Assunto:** Perguntas difíceis sobre liquidez, tributação e risco (leia antes de decidir)
- **Objetivo:** Eliminar atrito cognitivo e responder objeções críticas com honestidade.
- **Copy Resumida:** Explicação sobre janelas de saída trimestrais, estrutura RIC de eficiência fiscal, distinção entre o buy-in de US$ 2.600 e a assinatura de US$ 3.900, e a garantia incondicional de 30 dias do serviço.

### **E-mail 7 — 24 horas para o preenchimento das 250 vagas**
- **Assunto:** [Aviso Final] Menos de 40 blocos de parceiros disponíveis
- **Objetivo:** Criar urgência legítima com base no volume da audiência da base (850 mil leitores).
- **Copy Resumida:** Reforço da regra de encerramento irrevogável após o preenchimento dos 250 blocos para garantir a exclusividade dos membros fundadores.

### **E-mail 8 — Fechamento definitivo e encerramento do convite**
- **Assunto:** As inscrições para os 250 parceiros encerram-se hoje à meia-noite
- **Objetivo:** Fechamento de última chamada com código de prioridade.
- **Copy Resumida:** Revisão dos benefícios inclusos, lembrete do envio imediato do Jawbone UP4 por frete prioritário e chamada direta para o formulário ou atendimento telefônico dedicado.

---

## **11. Template completo de carta de vendas (estrutura & copy)**

- **Manchete Principal:** Torne-se Hoje um dos 250 Sócios em uma Empresa de Venture Capital do Vale do Silício... com Participação Direta em 26 das Empresas Pré-IPO de Crescimento Mais Rápido do Mundo.
- **Subtítulo:** Sem exigência de investidor credenciado, com acompanhamento de inteligência de ponta e uma estrutura de portfólio diversificada para capturar os maiores eventos de liquidez da década.
- **Abertura Institucional:** Michael Robinson apresenta sua trajetória de 31 anos em tecnologia e a razão de ter negociado este convite exclusivo para os leitores da *Money Morning*.
- **O Dilema de Mercado:** O contraste entre a riqueza gerada no Vale do Silício e a exclusão sistemática do investidor pessoa física.
- **Demonstração por Contrafactual:** Casos históricos documentados (Uber, Twitter, LifeLock, FireEye) convertendo ganhos corporativos em simulações realistas a partir de um valor de referência de US$ 2.600.
- **O Portfólio Revelado:** Apresentação detalhada das 26 companhias privadas investidas, destacando líderes do *Billion Dollar Startup Club* do Wall Street Journal (Jawbone, DocuSign, Palantir, ZocDoc, OpenX).
- **Entrevista com o Gestor:** O fundador do fundo assume a voz do texto para detalhar a tese de estágio avançado, o filtro de US$ 50M a US$ 100M e o banco de dados proprietário com mais de 100 mil transações monitoradas.
- **Mecanismos de Liquidez e Retorno:** Explicação transparente sobre as duas vias de monetização (IPO na bolsa ou aquisição corporativa estratégica) e as janelas de resgate trimestral com 30 dias de aviso prévio.
- **Estruturação da Oferta Dupla:**
  - Participação no veículo de venture capital (buy-in direto de US$ 2.600);
  - Associação vitalícia ao serviço de inteligência *Radical Technology Profits* (de US$ 8.750 por US$ 3.900 à vista);
  - Presente físico imediato: dispositivo Jawbone UP4 enviado para o endereço do assinante;
  - Bônus de inteligência: 1 ano de acesso ao *Nova-X Report* (com regra de renovação clara de US$ 79/ano).
- **Garantia de 30 Dias:** Reversão total de risco sobre a taxa de assinatura do serviço de pesquisa, permitindo ao membro avaliar o prospecto e os relatórios sem ônus financeiro.
- **Chamada Final para Ação (CTA):** Botão "PARTICIPE AGORA" com código prioritário ETIMR702 e linha telefônica direta com equipe de concierge.

---

## **12. Página de checkout com elementos de redução de atrito**

1. **Header Limpo & Seguro:** Selos de criptografia SSL de 256 bits, certificação bancária e aviso de confidencialidade formal.
2. **Resumo Visual do Pedido:** Box lateral destacando:
   - Associação Vitalícia ao Radical Technology Profits;
   - Prospecto Digital Confidencial de 46 páginas (Download Imediato);
   - Acesso à Reserva do Bloco de Parceiro de Venture Capital;
   - Presente Físico: Jawbone UP4 (Frete Prioritário Incluso);
   - Relatórios e Alertas em Tempo Real por E-mail e SMS.
3. **Quadro de Discriminação Financeira:** Clareza absoluta entre o investimento no serviço de inteligência e o investimento na estrutura de participações, eliminando ambiguidades.
4. **Formulário em 2 Etapas:**
   - *Etapa 1:* Dados cadastrais, endereço de cobrança e endereço para entrega do Jawbone UP4;
   - *Etapa 2:* Dados de pagamento com opções de cartão de crédito e confirmação do termo de confidencialidade.
5. **Declaração de Confidencialidade e Elegibilidade:** Checkbox obrigatório confirmando residência válida e concordância com os termos de proteção das informações estratégicas.

---

## **13. Roteiro comercial para vendas consultivas / Concierge / Inside Sales**

- **Fase 1 — Acolhimento e Checagem de Elegibilidade:**
  - *"Olá, [Nome]. Meu nome é [Consultor], do time de relações com membros da Money Morning. Recebemos sua solicitação para o prospecto dos 250 parceiros de venture capital. Antes de confirmarmos a reserva do seu código ETIMR702, preciso apenas validar duas informações operacionais rápidas..."*
- **Fase 2 — Diagnóstico de Perfil e Alinhamento de Expectativas:**
  - *"Você já teve alguma experiência anterior com investimentos em empresas fechadas ou seu patrimônio está concentrado no mercado público de ações? Pergunto isso porque nosso objetivo com o Radical Technology Profits é posicioná-lo com horizonte de médio e longo prazo, focando nas grandes saídas corporativas."*
- **Fase 3 — Apresentação da Arquitetura do Negócio:**
  - Explicar com transparência o papel de Michael Robinson no acompanhamento analítico e como o portfólio de 26 empresas protege o investidor contra a volatilidade diária do mercado aberto.
- **Fase 4 — Superação da Objeção de Risco e Liquidez:**
  - *"Muitos membros nos perguntam: 'E se uma dessas empresas não abrir capital?' É exatamente por isso que a carteira prioriza empresas com mais de US$ 50 milhões em faturamento que são alvos naturais de aquisição por gigantes como Google, Microsoft e Facebook."*
- **Fase 5 — Fechamento Seguro:**
  - *"Com a confirmação do seu pedido hoje, garantimos a sua associação vitalícia sem cobranças futuras de manutenção e liberamos o envio imediato do seu Jawbone UP4 por correio prioritário."*

---

## **14. Sequência de onboarding pós-venda (14 dias para retenção e blindagem)**

- **Dia 1 (Imediato):** E-mail de boas-vindas com dados de acesso ao portal do *Radical Technology Profits*, download do Prospecto Digital de 46 páginas em PDF protegido e mensagem pessoal de boas-vindas de Michael Robinson em vídeo.
- **Dia 2:** Contato telefônico ou via WhatsApp da equipe de concierge confirmando o endereço de entrega do Jawbone UP4 e esclarecendo eventuais dúvidas sobre a navegação na plataforma.
- **Dia 4:** Envio do Guia Rápido: *"Como Ler Nossos Alertas de Compra e Venda em Tempo Real (Configuração de SMS no Celular)"*.
- **Dia 7:** Entrega do Primeiro Relatório Executivo Semanal, com análise aprofundada de duas das 26 empresas do portfólio (ex: DocuSign e Palantir).
- **Dia 10:** Confirmação do código de rastreamento do envio do dispositivo físico Jawbone UP4.
- **Dia 14:** Pesquisa de satisfação do primeiro ciclo de 14 dias e convite para a primeira sessão de perguntas e respostas ao vivo exclusiva para novos associados.

---

## **15. Aplicações por modelo de negócio**

### **15.1 Estúdio Boutique de Branding & Design Estratégico**
- **Adaptação da Big Idea:** Em vez de vender identidades visuais avulsas, oferecer o programa "Brand Equity Partners" para um grupo restrito de 10 empresas ao ano, garantindo revisão contínua, governança de design e participação no crescimento de percepção da marca.
- **Mecanismo:** Diagnóstico de maturidade de marca, manual de diretrizes corporativas e acompanhamento trimestral com concierge de design dedicado.

### **15.2 Consultoria Empresarial & Estratégia B2B**
- **Adaptação da Big Idea:** Modelo de "Conselheiro Estratégico Associado", onde a consultoria limita a carteira a 15 clientes corporativos por ciclo, oferecendo diagnósticos proprietários baseados em dados de mercado e reuniões mensais de alinhamento com a diretoria.

### **15.3 Plataformas de Educação Continuada & EdTech**
- **Adaptação da Big Idea:** "Membro Fundador Vitalício" de uma comunidade executiva de negócios, com acesso ilimitado a todos os programas atuais e futuros, relatórios de tendências tecnológicas e mentorias em grupo com especialistas de mercado.

### **15.4 Agências de Marketing de Performance & Growth**
- **Adaptação da Big Idea:** Parceria de Growth de Estágio Avançado, focada em empresas que já faturam múltiplos de 7 dígitos, com governança de testes de mídia, análise preditiva de CAC/LTV e relatórios estratégicos semanais.

---

## **16. Matriz de testes A/B para otimização de conversão**

| Elemento de Teste | Variante A (Controle) | Variante B (Desafiadora) | Hipótese Persuasiva |
| :--- | :--- | :--- | :--- |
| **Headline Principal** | "Torne-se um dos 250 Parceiros em uma Empresa de Venture Capital" | "Como Acessar 26 Empresas Pré-IPO do Vale do Silício Antes da Bolsa" | A Variante B foca no benefício concreto do produto em vez do status. |
| **Ancoragem de Preço** | Comparação com assinatura de 2 anos (US$ 8.750) | Comparação com o custo de investimento mínimo tradicional de VC (US$ 100.000) | Amplia dramaticamente o contraste de valor percebido da adesão. |
| **Garantia de Risco** | 30 dias de reembolso incondicional | 30 dias com direito a manter o Jawbone UP4 grátis | Aprofunda o efeito de posse e reduz a zero o atrito psicológico. |
| **Chamada para Ação** | Botão "PARTICIPE AGORA" (Formulário Direto) | "SOLICITAR PROSPECTO CONFIDENCIAL" | Reduz o atrito inicial do visitante gerando maior volume de leads qualificados. |

---

## **17. Indicadores-chave de desempenho (KPIs) da campanha**

1. **Taxa de Conversão da Carta de Vendas:** Relação entre visitantes únicos da página e pedidos concluídos (meta benchmark: 0,8% a 1,5% para ofertas de alto ticket).
2. **Custo por Aquisição de Cliente (CAC):** Total investido em mídia e tráfego dividido pelo número de assinantes convertidos (deve situar-se abaixo de 30% do valor do ticket inicial).
3. **Taxa de Solicitação de Reembolso (Refund Rate):** Percentual de cancelamentos durante os primeiros 30 dias de garantia (meta benchmark: inferior a 6%).
4. **Taxa de Ativação no Portal (Day-7 Engagement):** Percentual de novos membros que realizam login no portal, cadastram celular para SMS e baixam o prospecto na primeira semana (meta: superior a 75%).
5. **Taxa de Renovação do Upsell (Nova-X):** Percentual de retenção e faturamento da renovação automática de US$ 79 após o período de gratuidade de 12 meses.

---

## **18. Modelagem de viabilidade econômica e unit economics**

- **Receita Bruta Inicial (Cohort de 250 Parceiros):**
  - 250 membros × US$ 3.900 (Assinatura Vitalícia Radical Technology Profits) = **US$ 975.000**.
  - Volume de Buy-in direcionado ao fundo de participações: 250 × US$ 2.600 = **US$ 650.000**.
  - **Volume Total Movimentado pela Campanha: US$ 1.625.000**.
- **Custos Operacionais e de Atendimento:**
  - Custo dos 250 dispositivos Jawbone UP4 (custo estimado no atacado: US$ 120/unidade) = US$ 30.000.
  - Custos de processamento financeiro e taxas de gateway (3,5%) = US$ 34.125.
  - Suporte de concierge e infraestrutura de servidores por 12 meses = US$ 45.000.
- **Margem de Contribuição Editorial Líquida:** Aproximadamente **US$ 865.875** (margem superior a 88% sobre a receita do produto de informação).

---

## **19. Checklist de auditoria ética e integridade da oferta**

- [x] O produto de informação (pesquisa e relatórios) é precificado e vendido de forma autônoma e transparente.
- [x] Riscos de perda patrimonial, ausência de garantia de IPO e restrições de liquidez estão expressamente divulgados no prospecto.
- [x] A garantia de reembolso de 30 dias define com precisão cirúrgica a quais itens se aplica (assinatura de pesquisa) e a quais não se aplica (ativos privados).
- [x] A renovação automática do serviço complementar (Nova-X Report) traz aviso ostensivo de valor (US$ 79) e instruções simples de cancelamento.
- [x] A alegação de escassez (250 blocos) fundamenta-se em limites operacionais legítimos de governança e capacidade de atendimento de concierge.

---

## **20. O que preservar, corrigir e descartar ao adaptar esta campanha**

### **O que Preservar:**
- A arquitetura da Big Idea baseada em **democratização do acesso** a um ecossistema de alto valor anteriormente restrito.
- A narrativa de **estágio avançado** (filtrar oportunidades que já faturam milhões e possuem validação de mercado para reduzir riscos operacionais).
- A **tangibilização física** da oferta através de um benefício palpável (dispositivo tecnológico) que conecta sensorialmente o comprador ao universo temático da solução.
- A alternância narrativa entre a voz do comunicador/analista e a voz técnica do operador/gestor executivo.

### **O que Corrigir:**
- Separar com total clareza e transparência os fluxos financeiros: quem recebe o valor de assinatura de conteúdo versus quem recebe a taxa de entrada na sociedade/fundo.
- Substituir simulações teóricas agressivas de multiplicação exponencial (como 200x) por cenários probabilísticos realistas baseados em dados históricos consolidados.
- Uniformizar os preços de tabela e descontos de referência em todos os pontos de contato da copy (eliminando divergências entre a carta e o prospecto).

### **O que Descartar:**
- Promessas absolutas de "nunca mais pagar nada" quando existirem cláusulas de renovação automática em serviços adicionais acoplados.
- Uso de termos jurídicos ambíguos ("partner" entre aspas) sem definição estatutária precisa nos documentos de adesão.
- Alegações genéricas de isenção fiscal total sem o devido aviso de que a elegibilidade tributária depende da situação individual de cada investidor.

---

## **21. Veredito estratégico do Estudo 37**

A campanha *Partners in Venture* de Michael Robinson representa um dos estudos mais sofisticados da história do direct response financeiro no que tange à **engenharia de percepção de valor e quebra de barreiras de entrada**. 

Sua genialidade reside em transformar uma venda de assinatura de newsletters de tecnologia (ticket de US$ 3.900) em um evento de inclusão institucional de prestígio — o convite para integrar um círculo fechado de 250 parceiros com acesso a empresas pré-IPO do Vale do Silício.

Ao utilizar marcas que já residem no imaginário coletivo (Uber, Twitter, DocuSign, Palantir), ancorar filtros rígidos de faturamento para mitigar o medo do investidor e empilhar incentivos imediatos de alto valor percebido (Jawbone UP4 e concierge dedicado), a peça constrói uma esteira de conversão de altíssimo impacto.

Para profissionais de copywriting e estrategistas de negócios modernos, o estudo ensina como empacotar soluções complexas em narrativas acessíveis, demonstrando que a melhor maneira de vender um serviço de alto valor não é falar sobre o formato da entrega, mas sobre o **acesso privilegiado ao ecossistema que ele destrava**.
"""

m3_full_text = m3_provided + "\n\n" + m3_completion.strip()

print(f"M1 text length: {len(m1_text)}")
print(f"M2 text length: {len(m2_text)}")
print(f"M3 text length: {len(m3_full_text)}")

# Slicing M3 into 5 derivatives
m3_lines = m3_full_text.splitlines()

def get_m3_section_range(start_title_regex, end_title_regex=None):
    in_section = False
    collected = []
    for line in m3_lines:
        if re.match(start_title_regex, line.strip()):
            in_section = True
        elif end_title_regex and in_section and re.match(end_title_regex, line.strip()):
            break
        if in_section:
            collected.append(line)
    return "\n".join(collected).strip()

# Derivative 3770: Hook (Big Idea, 5 Ganchos, 14 Linhas Argumentativas - Seções 1 a 3)
d3770_text = get_m3_section_range(r'^##?\s+\*?\*?1\.\s+Big Idea', r'^#+\s+\*?\*?PARTE II')

# Derivative 3771: Carousel (Carrossel de 12 Slides & Arquitetura de Valor - Seção 9)
d3771_text = get_m3_section_range(r'^##?\s+\*?\*?9\.\s+Template de carrossel', r'^##?\s+\*?\*?10\.\s+Régua completa')

# Derivative 3772: Ad (Modelos de Anúncios Diretos & Régua de 8 E-mails - Seções 8 e 10)
d3772_ads = get_m3_section_range(r'^##?\s+\*?\*?8\.\s+Modelos práticos de anúncios', r'^##?\s+\*?\*?9\.\s+Template de carrossel')
d3772_emails = get_m3_section_range(r'^##?\s+\*?\*?10\.\s+Régua completa', r'^##?\s+\*?\*?11\.\s+Template completo de carta')
d3772_text = d3772_ads + "\n\n" + d3772_emails

# Derivative 3773: Letter (Arquitetura da Oferta, Carta de Vendas Completa, Landing Page & Checkout - Seções 7, 11 e 12)
d3773_arch = get_m3_section_range(r'^##?\s+\*?\*?7\.\s+Modelo de arquitetura', r'^##?\s+\*?\*?8\.\s+Modelos práticos')
d3773_letter = get_m3_section_range(r'^##?\s+\*?\*?11\.\s+Template completo de carta', r'^##?\s+\*?\*?13\.\s+Roteiro comercial')
d3773_text = d3773_arch + "\n\n" + d3773_letter

# Derivative 3774: Script (Playbook de Implementação, Pilares, Calendário, Casos B2B, Concierge, Onboarding, Testes, KPIs, Modelagem & Veredito - Seções 4, 5, 6, 13 a 21)
d3774_editorial = get_m3_section_range(r'^#+\s+\*?\*?PARTE II', r'^#+\s+\*?\*?PARTE III')
d3774_playbook = get_m3_section_range(r'^##?\s+\*?\*?13\.\s+Roteiro comercial', None)
d3774_text = d3774_editorial + "\n\n" + d3774_playbook

print(f"Derivative 3770 (hook): {len(d3770_text)} chars")
print(f"Derivative 3771 (carousel): {len(d3771_text)} chars")
print(f"Derivative 3772 (ad): {len(d3772_text)} chars")
print(f"Derivative 3773 (letter): {len(d3773_text)} chars")
print(f"Derivative 3774 (script): {len(d3774_text)} chars")

# Structured study fields for library_item_studies ID 40
actionable_steps = [
    "Estruturar uma oferta de acesso privilegiado (Access-Driven Offer) posicionando a entrada como admissão a um círculo exclusivo de fundadores/parceiros.",
    "Utilizar o mecanismo do contrafactual histórico ancorando marcas icônicas (ex: Uber, Twitter) para tangibilizar o custo oculto de ficar de fora antes da consolidação.",
    "Formular um critério operacional de redução de risco (ex: filtro de faturamento consolidado de US$ 50M a US$ 100M) para diferenciar a proposta de apostas prematuras.",
    "Diversificar a exposição em uma cesta multissetorial com dezenas de ativos/soluções complementares, vendendo a segurança na quantidade.",
    "Acoplar um produto de inteligência contínua (pesquisa/newsletter) como requisito e benefício vitalício essencial para acompanhar os desdobramentos da oportunidade.",
    "Integrar um bônus físico de alta tecnologia para criar ancoragem sensorial tangível e imediata logo após o fechamento da compra.",
    "Discriminar com clareza matemática e contratual as taxas de adesão direta versus assinaturas editoriais e custos eventuais de renovação de serviços complementares.",
    "Garantir a adesão através de prazos de experimentação com reversão de risco para os serviços intelectuais, protegendo a empresa contra oportunistas com políticas claras."
]

key_takeaways = [
    "Acesso como Alavanca de Maior Ticket: Vender inclusão em um mercado percebido como inacessível converte com mais força do que vender relatórios convencionais.",
    "O Poder do Contrafactual de Enriquecimento: Lembrar o cliente de oportunidades públicas que ele perdeu no passado ativa arrependimento retrospectivo e pressa de posicionamento.",
    "Voz Dupla de Autoridade (Vendedor + Operador Técnico): Alternar entre o apresentador da oportunidade e o especialista de bastidores eleva a credibilidade técnica da copy.",
    "Filtros de Estágio Avançado Mitigam Ceticismo: Exigir histórico de receita real (US$ 50M-100M) desvia o medo de falência associado a startups embrionárias.",
    "Tangibilização Física no Infoproduto: Um brinde de tecnologia vestível de ponta acelera a decisão de compra ao conferir valor material palpável à transação.",
    "Transparência em Ofertas Conectadas: A ausência de distinção entre taxas de sociedade e de assinatura exige documentação estrita para evitar litígios de consumo.",
    "Escassez Numérica Justificada: Limitar o número de vagas (250 parceiros) com base na capacidade de atendimento de concierge confere legitimidade à urgência.",
    "Liquidez Estruturada como Redutora de Objeções: Oferecer períodos definidos de resgate (janelas trimestrais) confere segurança psicológica ao investidor de longo prazo."
]

framework_breakdown = {
    "core_framework": "Access-Driven Offer + Stage-Gate De-risking + Counterfactual Proof + Tangible Device Bonus + Lifetime Intelligence Continuity",
    "conversion_flow": "Aviso de Vagas Limitadas (250 Sócios) -> Big Idea de Acesso a Venture Capital -> Contrafactual com Gigantes de Tecnologia (Uber, Twitter) -> Apresentação do Portfólio de 26 Empresas -> Entrevista Técnica com o Gestor do Fundo -> Critérios de Estágio Avançado (US$ 50M-100M) -> Dupla Via de Liquidez (IPO ou Aquisição) -> Revelação da Oferta Vitalícia Radical Technology Profits -> Bônus Físico Jawbone UP4 -> Garantia de Reembolso de 30 Dias -> Chamada para o Prospecto Confidencial de 46 Páginas",
    "retention_mechanics": "Associação vitalícia sem taxas adicionais de manutenção para a publicação central, relatórios mensais de oportunidades, alertas em tempo real e concierge dedicado",
    "psychological_drivers": "Desejo de pertencimento a um círculo seleto, medo de perder novas ondas de tecnologia (FOMO), busca de multiplicações patrimoniais extraordinárias e alívio pela redução de risco por filtros analíticos"
}

target_niches = [
    "Casas de Análise Financeira, Research e Publishers de Investimento",
    "Estúdios Boutique de Branding, Design Estratégico e Identidade Visual",
    "Consultorias Empresariais, Treinamentos B2B e Mentorias Executivas",
    "Plataformas de Educação Continuada, Formações e Assinaturas EdTech",
    "Agências de Gestão de Marketing, Mídia de Performance e Growth"
]

study_metadata = {
    "source_file": "9. partners-in-venture.pdf",
    "author": "Michael Robinson / Money Morning",
    "library_item_id": 3523,
    "big_idea": "Você pode se tornar parceiro de uma empresa de venture capital e participar de um portfólio de 26 companhias privadas em estágio pré-IPO que normalmente estaria fora do alcance de investidores comuns, associado a um serviço vitalício de inteligência e acompanhamento.",
    "hook": "Torne-se um dos 250 'sócios' hoje em uma empresa de venture capital... com participações em mais de duas dúzias das empresas pré-IPO de crescimento mais acelerado do planeta.",
    "unique_mechanism": "Estrutura de Coinvestimento em Venture Capital de Estágio Avançado (Filtro de Receita US$ 50M-US$ 100M) + Associação Vitalícia ao Radical Technology Profits + Presente Físico Jawbone UP4",
    "framework": "Access-Driven Offer, Counterfactual Proof, Venture Capital Partnership, Stage-Gate Filtering, Value Stacking, Physical Device Hook, Prospectus Onboarding",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for ID 3523
primary_title = "Money Morning: Become One of 250 Partners in a Venture Capital Firm (Michael Robinson / Radical Technology Profits)"
primary_author = "Michael Robinson / Money Morning"
primary_description = "Carta de vendas de 54 páginas no formato de oferta de acesso a venture capital pré-IPO: convite para 250 investidores participarem de uma empresa com participações em 26 companhias de tecnologia de estágio avançado, acompanhado de assinatura vitalícia do serviço Radical Technology Profits (US$ 3.900), dispositivo Jawbone UP4 e prospecto digital complementar."
primary_tags = [
    "copywriting", "money-morning", "michael-robinson", "venture-capital", 
    "pre-ipo", "partners-in-venture", "radical-technology-profits", 
    "lifetime-access", "estudo-37", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3523")
existing_meta = cur.fetchone()[0] or {}
existing_meta.update({
    "source_file": "9. partners-in-venture.pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Investimentos & Venture Capital",
    "product_type": "Carta de Vendas de Resposta Direta / Oferta de Acesso Privilegiado",
    "offer_type": "Venture Partnership & Lifetime Research Access",
    "has_study": True,
    "study_id": 40
})

cur.execute("""
    UPDATE library_items
    SET title = %s,
        original_author = %s,
        description = %s,
        item_type = 'letter',
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        updated_at = NOW()
    WHERE id = 3523
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3523")

# 2. Upsert library_item_studies ID 40
study_title = "Partners in Venture — Como Vender Acesso a Mercados Restritos, Construir Autoridade Técnica e Estruturar Ofertas de Alto Ticket"
cur.execute("SELECT id FROM library_item_studies WHERE id = 40 OR library_item_id = 3523")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3523,
            title = %s,
            study_text = %s,
            practical_implementation = %s,
            actionable_steps = %s,
            key_takeaways = %s,
            framework_breakdown = %s,
            target_niches = %s,
            metadata_json = %s,
            updated_at = NOW()
        WHERE id = %s
    """, (
        study_title,
        m2_text,
        m3_full_text,
        json.dumps(actionable_steps),
        json.dumps(key_takeaways),
        json.dumps(framework_breakdown),
        json.dumps(target_niches),
        json.dumps(study_metadata),
        existing_study[0]
    ))
    print(f"Updated library_item_studies ID {existing_study[0]}")
else:
    cur.execute("""
        INSERT INTO library_item_studies (
            id, library_item_id, title, study_text, practical_implementation,
            actionable_steps, key_takeaways, framework_breakdown, target_niches,
            metadata_json, created_at, updated_at
        ) VALUES (
            40, 3523, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
        )
    """, (
        study_title,
        m2_text,
        m3_full_text,
        json.dumps(actionable_steps),
        json.dumps(key_takeaways),
        json.dumps(framework_breakdown),
        json.dumps(target_niches),
        json.dumps(study_metadata)
    ))
    print("Inserted library_item_studies ID 40")

# 3. Upsert 5 derivatives into library_items (IDs 3770 to 3774)
derivatives = [
    {
        "id": 3770,
        "title": "Ganchos & Linhas Argumentativas: Partners in Venture (Michael Robinson)",
        "item_type": "hook",
        "description": "Acervo com a Big Idea de acesso a mercados restritos, 5 variações estratégicas de ganchos de atração e 14 linhas argumentativas de persuasão para ofertas de alto valor percebido.",
        "body_text": d3770_text,
        "tags": ["ganchos", "copywriting", "money-morning", "venture-capital", "argumentacao", "big-idea", "estudo-37"]
    },
    {
        "id": 3771,
        "title": "Carrossel de 12 Slides & Arquitetura de Valor: Partners in Venture (Michael Robinson)",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 12 slides para Instagram e LinkedIn demonstrando por que os maiores retornos ocorrem antes do IPO e como investidores inteligentes se posicionam.",
        "body_text": d3771_text,
        "tags": ["carrossel", "redes-sociais", "money-morning", "venture-capital", "copywriting", "pre-ipo", "estudo-37"]
    },
    {
        "id": 3772,
        "title": "Anúncios Diretos & Régua de 8 E-mails: Partners in Venture (Michael Robinson)",
        "item_type": "ad",
        "description": "Coleção de templates de anúncios diretos (oportunidade oculta, custo de chegar tarde e método analítico) e régua de conversão completa com 8 e-mails progressivos de alta resposta.",
        "body_text": d3772_text,
        "tags": ["anuncios", "email-marketing", "copywriting", "money-morning", "venture-capital", "regua-de-emails", "estudo-37"]
    },
    {
        "id": 3773,
        "title": "Arquitetura da Oferta de Acesso Restrito, Carta de Vendas & Prospecto: Partners in Venture (Michael Robinson)",
        "item_type": "letter",
        "description": "Template completo da carta de vendas de alta extensão, arquitetura de stack de valor de alto ticket, estrutura de landing page e página de checkout com redução de atrito.",
        "body_text": d3773_text,
        "tags": ["carta-de-vendas", "landing-page", "checkout", "oferta-alto-ticket", "money-morning", "prospecto", "estudo-37"]
    },
    {
        "id": 3774,
        "title": "Playbook de Implementação, Linha Editorial, Casos B2B & Modelagem Financeira: Partners in Venture (Michael Robinson)",
        "item_type": "script",
        "description": "Playbook executivo com pilares editoriais, calendário de 6 semanas, aplicações práticas para 4 setores (branding, consultoria, cursos, agências), roteiro de vendas consultivas, onboarding e modelagem econômica.",
        "body_text": d3774_text,
        "tags": ["playbook", "linha-editorial", "onboarding", "inside-sales", "viabilidade-economica", "b2b", "estudo-37"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3523,
        "study_id": 40,
        "study_number": 37,
        "original_study_title": "Partners in Venture — Michael Robinson",
        "author": primary_author,
        "source_folder": "2. Filtro_ Oferta",
        "source_file": "9. partners-in-venture.pdf"
    }
    cur.execute("SELECT id FROM library_items WHERE id = %s", (d["id"],))
    if cur.fetchone():
        cur.execute("""
            UPDATE library_items
            SET title = %s,
                original_author = %s,
                description = %s,
                item_type = %s,
                body_text = %s,
                tags = %s,
                metadata_json = %s,
                updated_at = NOW()
            WHERE id = %s
        """, (
            d["title"],
            primary_author,
            d["description"],
            d["item_type"],
            d["body_text"],
            json.dumps(d["tags"]),
            json.dumps(d_meta),
            d["id"]
        ))
        print(f"Updated derivative {d['id']}")
    else:
        cur.execute("""
            INSERT INTO library_items (
                id, title, original_author, description, item_type,
                body_text, tags, metadata_json, created_at, updated_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
            )
        """, (
            d["id"],
            d["title"],
            primary_author,
            d["description"],
            d["item_type"],
            d["body_text"],
            json.dumps(d["tags"]),
            json.dumps(d_meta)
        ))
        print(f"Inserted derivative {d['id']}")

conn.commit()
conn.close()
print("PostgreSQL operations completed successfully!")

# 4. Synchronize Catalogs
for cat_path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(cat_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # 4.1 Update index 119
    primary_catalog_item = {
        "id": 3523,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 40,
        "study_title": study_title,
        "study_number": 37,
        "metadata_json": existing_meta
    }
    catalog[119] = primary_catalog_item
    print(f"Updated index 119 in {cat_path}")
    
    # 4.2 Append 5 derivatives (if not already present)
    existing_ids = {item.get('id') for item in catalog if item.get('id')}
    for d in derivatives:
        if d["id"] not in existing_ids:
            deriv_cat_item = {
                "id": d["id"],
                "title": d["title"],
                "original_author": primary_author,
                "author": primary_author,
                "item_type": d["item_type"],
                "description": d["description"],
                "tags": d["tags"],
                "has_study": False,
                "study_id": 40,
                "parent_item_id": 3523,
                "study_number": 37,
                "metadata_json": {
                    "parent_item_id": 3523,
                    "study_id": 40,
                    "study_number": 37,
                    "author": primary_author,
                    "source_file": "9. partners-in-venture.pdf"
                }
            }
            catalog.append(deriv_cat_item)
            print(f"Appended derivative {d['id']} to {cat_path}")
        else:
            for idx, it in enumerate(catalog):
                if it.get('id') == d["id"]:
                    catalog[idx].update({
                        "title": d["title"],
                        "original_author": primary_author,
                        "description": d["description"],
                        "item_type": d["item_type"],
                        "tags": d["tags"]
                    })
                    print(f"Updated existing derivative {d['id']} at index {idx} in {cat_path}")
    
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Catalog {cat_path} saved! Total items: {len(catalog)}")
