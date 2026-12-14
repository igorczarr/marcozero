# PRODUCT STRATEGY & VISION — MARCO ZERO 2.0 (Entrega 01)

- **Produto:** Marco Zero — um produto oficial **VRTICE** (`orion-social-suite`)
- **Papel & Escopo:** Documento diretor de Produto (Product Manager / Product Director) — **Entrega 01 de 4** (Product Strategy → Blueprint de Experiência → PRD Master → Roadmap Técnico)
- **Status:** **Para Aprovação** *(gate obrigatório antes da Entrega 02 — Blueprint de Experiência; zero alteração de código ou de `.agents/memory/LONG.md` nesta etapa)*
- **Linha de Base Empírica:**
  - [01_INVENTARIO_TECNICO_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/01_INVENTARIO_TECNICO_MARCO_ZERO.md) (inventário estático de 39 páginas + API)
  - [02_VALIDACAO_ACHADOS_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/02_VALIDACAO_ACHADOS_MARCO_ZERO.md) (auditoria AST de 13 roteadores, multi-tenant, erros e órfãos)
  - [03_ATLAS_VISUAL_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/7824b534-1a86-4507-90e5-d3b4c04e4dc0/03_ATLAS_VISUAL_MARCO_ZERO.md) & [03_MATRIZ_UX_UI_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/7824b534-1a86-4507-90e5-d3b4c04e4dc0/03_MATRIZ_UX_UI_MARCO_ZERO.md) (inspeção visual e de runtime isolado em **39 / 39 rotas × 4 resoluções** via Opção B SQLite + firewall)

---

## 1. Visão, Tese & Promessa Central

### A Mudança de Categoria
O Marco Zero **não** deve ser percebido nem operado como um software de análise de Instagram, gerador isolado de copy com IA, calendário editorial genérico ou catálogo solto de ferramentas de marketing. Essas são capacidades parciais.

### Nova Tese do Produto
> **MARCO ZERO · BRAND MANAGEMENT & GROWTH PLATFORM**  
> *Entenda sua marca. Descubra oportunidades. Tome decisões melhores. Evolua continuamente.*

Uma plataforma que transforma dados de mercado em inteligência estratégica, inteligência em decisões aprovadas e decisões em ações concretas de crescimento — conectadas em um ciclo contínuo:

$$\text{Inteligência de mercado} \rightarrow \text{Gestão de marca} \rightarrow \text{Execução estratégica} \rightarrow \text{Aprendizado contínuo}$$

### Promessa Central
Ajudar qualquer empresa a compreender sua marca, identificar onde pode se diferenciar, definir uma direção estratégica sustentada por evidências e executar essa direção com consistência — sem exigir que o usuário domine a arquitetura interna dos motores.

---

## 2. Diagnóstico Empírico Consolidado (Auditorias 01–03)

> [!NOTE]
> **Atualização da premissa de diagnóstico:** Diferente da premissa preliminar anterior à Fase 0 (quando havia 0/39 capturas visuais), a Auditoria 03 concluiu a inspeção visual e de runtime isolado (Opção B) nas **39 / 39 rotas × 4 resoluções** e nas **10 jornadas**. O que permanece **pendente de evidência empírica externa** (objeto da Fase 01) são entrevistas qualitativas, testes com usuários reais e telemetria real de analytics em produção.

### O que já temos de valor real (Ativo Comprovado)
1. **Motores de inteligência profundos:** PRISMA Completo em 6 módulos com citações rastreáveis `[E0xx]`, sugestões não destrutivas (`O PRISMA descobriu`), Estúdio v3 em 4 horizontes, Olavo + `StyleMemory`, Conversion Loop + Cofre de Provas LGPD, Radar de Mercado, Linkpage e Portal de Aprovação Externa com token.
2. **Linguagem visual editorial distintiva (VRTICE):** Quando livre de sobreposições legadas, a estética `#EFEBE0` / `#090909` / `#C7A86F` transmite autoridade e clareza (ex.: `/`, `/dashboard`, `/dashboard/prisma`, `/dashboard/resultados`).

### O que hoje impede o produto de cumprir a tese (Evidências Comprovadas)
1. **Fronteira pública e comercial rompida (P0):** 6 rotas públicas (`/raio-x`, `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]`, `/termos`) redirecionam anônimos para `/login` em runtime (`TenantContext.tsx:32-64`); `is_consulting` ignora status suspenso (`access.py:126-136`) e 8 roteadores operam sem guarda de billing; `/dashboard/integracoes` nunca chama `routers/integrations.py` e grava `instagramToken` em texto puro no `localStorage`.
2. **Split-brain e fragmentação de contexto (P1):** Comprovado em runtime (`04_switch_beta_conteudo.png`), `/dashboard/conteudo` exibe um cliente na `TopBar` e outro diferente em `CLIENTE EM OPERAÇÃO`, enquanto `9` áreas do painel ignoram `ActiveClientContext`.
3. **Mentiras de estado e falhas silenciosas (P1):** `/dashboard/configuracoes` exibe toast verde `"Salvo localmente com sucesso."` após `PUT 500`; `/dashboard/plano` vira tela vazia em `500` e renderiza `H1` branco ilegível sobre fundo creme; `/dashboard/mapa` fica em branco em `500`; `/dashboard/estrategia` e `/dashboard/pagina` duplicam-se e disparam `404 /api/funnel/Blueprint`; não há timeouts `AbortController`.
4. **Arquitetura orientada a tecnologia, não à vida da marca (P2):** O usuário navega entre redundâncias (`/pagina` === `/estrategia`, `/persona` vs `/prisma`, `Meu Negócio` vs `Configurações`, `3` sistemas de tarefas com 135 itens no Kanban), `25` componentes órfãos (`18.042` linhas mortas), overflow horizontal em `20/20` telas no tablet (`768×1024`) e em `6` rotas no mobile (`390×844`).

---

## 3. Posicionamento Competitivo & Matriz de Referências

> *Nota metodológica:* Esta análise competitiva é uma **leitura estratégica inicial** baseada em posicionamento público de categoria e deve ser confrontada com clientes reais na Fase 01 (Discovery).

### Espaço Competitivo Perseguido

| Categoria | Referência | Foco Predominante | Onde o Marco Zero Ocupa Espaço Próprio |
|---|---|---|---|
| **Identidade & Ativos** | Frontify / Canva Brand Kit | Guidelines, ativos e consistência visual | Conecta a memória viva da marca diretamente à pesquisa de mercado e à execução diária |
| **Inteligência de Mercado** | Brandwatch | Social listening e inteligência competitiva | Transforma evidências em decisões acionáveis sem exigir analista dedicado |
| **Conteúdo & Canais** | Sprout Social | Calendário, publicação e monitoramento | Gera e revisa peças ancoradas em posicionamento, provas reais e objeções do público |
| **Relacionamento & Negócio** | HubSpot | Dados de cliente, marketing e receita | Fecha o ciclo de atribuição comercial para PMEs, consultores e agências sem dezenas de módulos |

### As 10 Referências de Experiência: Incorporar vs. Não Copiar

| # | Referência | Mecanismo a Incorporar | O que **Não** Copiar |
|---|---|---|---|
| 1 | **Apple** | Uma finalidade clara por tela, hierarquia rigorosa e feedback previsível | Minimalismo que esconda fontes, evidências ou estados críticos |
| 2 | **Airbnb** | Descoberta contextual com filtros úteis e explicação do *porquê* da recomendação | Recomendações opacas sem lastro verificável |
| 3 | **Duolingo** | Metas menores, progresso visível e entregas recorrentes de valor | Gamificação excessiva, XP e dependência de *streaks* |
| 4 | **Uber** | Transparência operacional: estado atual claro e próximo passo imediato | Simplificação que esconda decisões estratégicas relevantes |
| 5 | **iFood** | Cockpit operacional único reunindo pendências, desempenho e execução | Poluição visual ou excesso de alertas simultâneos |
| 6 | **TikTok** | Radar que aprende relevância com sinais explícitos de interesse do usuário | Feed infinito que estimula consumo sem finalidade |
| 7 | **Instagram** | Linguagem nativa de formatos, prévia fiel e contexto de distribuição | Métricas de vaidade como indicador principal de progresso |
| 8 | **Canva** | Democratização da marca: ativos, voz e diretrizes acessíveis a leigos | Transformar o Marco Zero em editor de design gráfico |
| 9 | **Linear** | Prioridades visíveis, velocidade operacional e atalhos (`Ctrl+K` coerente) | Densidade e fluxos exclusivos para usuários técnicos avançados |
| 10 | **HubSpot** | Continuidade de contexto: marca → mercado → estratégia → execução → resultados | Fragmentação em dezenas de módulos comerciais pesados |

---

## 4. Públicos-Alvo, Perfis Operacionais & Mapa de Jobs to Be Done (JTBD)

O mesmo núcleo de produto atende cinco perfis com **divulgação progressiva de profundidade**:

| Perfil | Necessidade Central | Profundidade Padrão na Interface |
|---|---|---|
| **Empreendedor individual** | Fortalecer sua marca e vender com consistência sem jargão técnico | Visão guiada, próxima melhor ação e execução assistida simples |
| **Pequena empresa (PME)** | Organizar marketing, diferenciar oferta e alinhar comunicação ao negócio | Memória da marca governada, estratégia clara e acompanhamento comercial |
| **Profissional de marketing** | Planejar, produzir peças alinhadas à estratégia e comprovar retorno | Acesso rápido a evidências, filtros de estratégia, Estúdio e resultados |
| **Agência** | Gerenciar carteira de marcas sem split-brain nem retrabalho | Troca única de workspace, visão consolidada de carteira, aprovação externa e white-label |
| **Consultor** | Diagnosticar, apresentar direção estratégica e acompanhar evolução de clientes | Modo apresentação, camadas de evidência `[E0xx]`, metodologia PRISMA e governança |

### Jobs to Be Done (Exemplos Âncora para Validação na Fase 01)
1. **Diferenciação e Direção:** *"Quando percebo que minha empresa está estagnada ou competindo por preço, quero entender o que meus clientes realmente valorizam e onde os concorrentes falham para definir um posicionamento claro e comunicá-lo com consistência."*
2. **Da Estratégia à Peça Real:** *"Quando preciso publicar conteúdo com regularidade, quero transformar oportunidades reais de mercado e provas do meu negócio em peças prontas para revisão sem preencher formulários técnicos nem soar genérico."*
3. **Escala Multi-Marca (Agência/Consultor):** *"Quando opero múltiplas contas, quero alternar de marca com garantia absoluta de isolamento de contexto, aprovar pautas com clientes sem exigir login e demonstrar evolução concreta de resultados."*

---

## 5. Fundamentos Científicos de UX & 10 Princípios Inegociáveis

As decisões da Experiência 2.0 não seguirão gosto pessoal; serão validadas contra **6 fundamentos científicos**:
1. **Teoria da Carga Cognitiva:** reduzir conceitos simultâneos por tela, dividir fluxos em etapas menores e preservar contexto (validado por revisão recente de 87 estudos experimentais sobre medição de carga cognitiva em usabilidade).
2. **Divulgação Progressiva (NN/g & Apple HIG):** apresentar primeiro a síntese executiva e a decisão; manter metodologia técnica, 6 módulos do PRISMA e evidências brutas acessíveis sob demanda.
3. **Reconhecimento em vez de Memorização (NN/g):** marca ativa sempre inequívoca, histórico visível, próxima ação clara e reaproveitamento automático dos dados já declarados.
4. **Sobrecarga de Escolhas (Meta-análise JCP, 99 observações / 7.202 participantes):** organizar escolhas pela intenção da tarefa (ex.: iniciar peça por *oportunidade*, *objetivo*, *campanha* ou *ideia própria*), postergando parâmetros avançados.
5. **Ajuda Contextual vs. Tutoriais Invasivos (NN/g):** eliminar cursos/modais introdutórios longos; oferecer explicação no momento exato da decisão.
6. **Progressão com Propósito:** substituir contagem de cliques ou dias seguidos por marcos reais de evolução da marca (oportunidade → decisão → iniciativa → aprendizado).

### Os 10 Princípios Inegociáveis do Marco Zero 2.0
1. O Marco Zero é uma plataforma de gestão de marca, **não** um catálogo de ferramentas.
2. O usuário comum (não especialista em marketing) é o principal teste de qualidade da interface.
3. Os motores de inteligência permanecem sofisticados nos bastidores.
4. A complexidade metodológica é apresentada progressivamente.
5. Toda informação de negócio possui **origem identificável** (`Declarada`, `Observada`, `Inferida`, `Aprovada`).
6. Toda recomendação estratégica importante precisa ser **explicável** (por quê, evidência, esforço, impacto).
7. Toda operação na interface deve retornar um **resultado verdadeiro** (zero falsos sucessos ou telas mudas).
8. Uma **única marca ativa** deve ser respeitada de ponta a ponta em todas as áreas.
9. A execução de conteúdo e campanhas deve estar conectada a uma decisão estratégica.
10. Toda funcionalidade precisa comprovar valor recorrente para quem assina (sem recursos de vitrine sem uso).

---

## 6. Arquitetura Conceitual 2.0 em 3 Níveis & Patrimônio Preservado

### Estrutura de 3 Níveis
- **Nível 1 — Experiência do Cliente (6 Áreas + Assistência + Conta):**

| Área / Camada | Pergunta que Responde ao Usuário | Papel Funcional |
|---|---|---|
| **01. Visão geral** *(Home)* | *O que está acontecendo e o que faço agora?* | Central de decisões: Next Best Action, evolução por dimensão, até 3 alertas, trabalho em andamento e histórico (adaptado à maturidade da conta) |
| **02. Minha Marca** | *Quem somos e como devemos nos apresentar?* | Fonte única canônica: Essência, Identidade, Posicionamento, Público, Oferta, Comunicação, Provas, Canais + **Brand Memory** versionada |
| **03. Mercado** | *O que acontece no nosso mercado?* | PRISMA como ambiente de descoberta: Público, Concorrência, Oportunidades e Evidências (separando observação de interpretação e hipótese) |
| **04. Estratégia** | *O que devemos fazer e por quê?* | Decisões registradas com objetivo, justificativa, evidências, responsável, iniciativas, critério de sucesso e data de revisão (Dual-Horizon 60/40 como referência adaptável, nunca fórmula rígida) |
| **05. Execução** | *Como colocamos isso em prática?* | Ambiente único integrando plano, calendário, Olavo (50/50 sob demanda), biblioteca contextual, tarefas e prévia fiel para aprovação interna/externa |
| **06. Resultados** | *O que funcionou e o que precisamos mudar?* | Construção de marca, relacionamento, ativação comercial e aprendizado — distinguindo visualmente métrica integrada vs. manual vs. estimada |
| **Copilot Contextual** | *Ajuda e execução assistida em qualquer área* | Compreende a marca ativa e prepara operações reais mediante prévia e autorização explícita do usuário |
| **Conta e Configurações** | *Equipe, integrações, plano e preferências* | Separa gestão administrativa da conta dos dados estratégicos da marca |

- **Nível 2 — Orquestração Inteligente (6 Capacidades Diferenciadoras):**
  1. **Next Best Action (Prioridade máxima):** uma ação principal priorizada por impacto, urgência, esforço, confiança e dependências, com justificativa clara.
  2. **Brand Memory (Memória Viva Governada):** todo atributo carrega origem explícita (`Declarada`, `Observada`, `Inferida`, `Aprovada`), histórico de alterações e propagação para futuras criações sem reescrever peças já aprovadas/publicadas.
  3. **Brand Health Explicável:** avaliação contínua por dimensão (posicionamento, identidade, coerência verbal, diferenciação, alinhamento editorial, aderência ao público, resultados) — sem nota única opaca de 0 a 100.
  4. **Radar Proativo:** detecção contínua de objeções, movimentos competitivos e sazonalidade com controle de relevância pelo usuário.
  5. **Brand Benchmark:** comparação qualitativa e de territórios entre concorrentes com período, amostra e limitações explícitas.
  6. **Copilot Contextual (Prioridade alta):** transforma perguntas em operações preparadas com prévia e confirmação antes de executar.
- **Nível 3 — Motores Especializados Preservados + Fundação:** PRISMA (6 motores e `[E0xx]`), Olavo, `StyleMemory`, Data Lake, Instagram Analytics, Estúdio v3, Conversion Loop, Swipe File, Linkpage, Aprovação Pública por token e Billing/Entitlements — **sem reconstruir motores que já entregam inteligência**, reconstruindo a camada de orquestração e interface.

### Linguagem Humana Obrigatória de Estados & Operações
- **Estados operacionais de conteúdo (UI 2.0):** `planned` → *Planejado* · `drafting` → *Em produção* · `in_review` → *Aguardando revisão* · `approved` → *Aprovado* · `scheduled` → *Programado* · `ready_monitoring` → *Aguardando publicação ou monitoramento* · `published` → *Publicado*.
- **Estados obrigatórios de interface:** `Carregando` (explicando o processo), `Vazio` (como começar), `Concluído` (apenas após persistência real), `Erro`, `Recuperação` (tentar novamente), `Bloqueado` (regra e caminho de resolução) e `Desatualizado` (timestamp da última leitura).

### Mapa Preliminar de Consolidação das 39 Rotas
- **Autenticadas → 6 Áreas + Conta + Especialistas:** `/dashboard` → *Visão geral* · `/meu-negocio` + `/pagina` + parte de `/configuracoes` → *Minha Marca* · `/prisma` + `/persona` + `/radar` → *Mercado* · `/estrategia` + `/mapa` → *Estratégia* · `/conteudo` + `/biblioteca` + `/projetos` + `/plano` + `/copywriter` → *Execução* · `/resultados` → *Resultados* · `/integracoes` + conta de `/configuracoes` → *Conta e Configurações* · `/consultoria`, `/partner`, `/comunidade` (sujeita à validação de adoção) e `/comunicacao` → *Camadas de Escala, Consultoria e Suporte*.
- **Públicas preservadas (com desbloqueio na Trilha 0):** `/`, `/raio-x`, `/r/[token]`, `/mercado`, `/mercado/[slug]`, `/p/[slug]`, `/aprovacao/[token]`, `/trial`, `/ativar`, `/login`, `/termos`, `/seguranca`, `/changelog` — mantendo redirects legados ativos para não quebrar links compartilhados.

---

## 7. Reconciliação de Governança com ADRs Atuais (`LONG.md`)

> [!IMPORTANT]
> **Regra de Governança:** O arquivo [LONG.md](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/.agents/memory/LONG.md) **não** foi alterado nesta entrega. As evoluções abaixo ficam registradas como **propostas estratégicas 2.0**, condicionadas à validação nas Fases 01–02 antes da atualização formal dos ADRs.

| ADR em `LONG.md` | Direção Vigente | Proposta Estratégica Marco Zero 2.0 | Condição de Validação antes de Atualizar `LONG.md` |
|---|---|---|---|
| **ADR-04** *(Identidade VRTICE)* | Paleta oficial de 5 cores (`#090909`, `#131E34`, `#3E2B1D`, `#C7A86F`, `#EFEBE0` + `#FFFFFF`), sem tons rosados e **proibição da palavra "dossiê"** | **Preservado 100% integralmente** — e ampliado para corrigir os desvios ainda presentes em `/persona`, `/consultoria` e `/partner` encontrados na Auditoria 03 | N/A — regra inegociável já ativa |
| **ADR-05** *(Estúdio 50/50 Autoral)* | 50% evidências + 50% blocos abertos obrigatórios `[SUA PROVA REAL]` em roteiros | Preservar o princípio autoral 50/50, solicitando contribuição humana **sob demanda** quando necessária para veracidade/autenticidade, sem impor blocos vazios em toda peça | Validar em protótipo/teste de usabilidade (Fase 02) se a autenticidade e taxa de aprovação se mantêm sem blocos fixos |
| **ADR-07** *(`@instagram` & Zero Fake)* | `@instagram` obrigatório em todo workspace cliente | Manter **Zero Métricas Fake** integralmente; tornar a conexão do `@instagram` **recomendada e não bloqueante** no onboarding básico da marca | Validar na Fase 01 se usuários sem Instagram ativo ou ainda estruturando marca abandonam o cadastro pela trava atual |
| **ADR-08** *(4 Pilares de Navegação)* | UX consolidada em 4 pilares (`Início`, `PRISMA`, `Plano & Calendário`, `Resultados`) | Evoluir para **6 áreas orientadas à vida da marca** (`Visão geral`, `Minha Marca`, `Mercado`, `Estratégia`, `Execução`, `Resultados`) + Copilot contextual | Validar compreensão dos rótulos (Card Sorting / Tree Testing / protótipo navegável na Fase 02) com taxa de sucesso ≥ 85% |

---

## 8. Arquitetura de Métricas & Qualidade

### North Star Metric (Proposta)
> **Ciclos de evolução de marca concluídos / mês**  
> Quantidade de marcas que completam, em uma janela mensal, o ciclo completo: **oportunidade/evidência identificada → decisão estratégica aprovada → iniciativa executada → resultado/aprendizado revisado**.

### Indicadores Complementares & Carga Cognitiva
- **Dimensões operacionais:** conversão Raio-X → cadastro (Aquisição), tempo até 1º valor percebido (Ativação), conclusão do cadastro essencial (Onboarding), % de conclusão e tempo por tarefa (Usabilidade/Eficiência), iniciativas concluídas (Execução), recomendações aceitas como úteis (Inteligência), evolução de métricas reais (Resultados), retenção mensal de marcas e satisfação (**SUS** + **NASA-TLX** nas tarefas complexas, complementados por observação de hesitações e erros).
- **Critérios de Saída para Liberação Beta (Metas Propostas — não observadas ainda):**
  1. `>= 85%` de sucesso nas tarefas essenciais em testes com novos usuários.
  2. `0` problemas P0 abertos e `0` falsos sucessos em operações de salvamento.
  3. `0` divergências de workspace ativo (`split-brain`) nas jornadas principais.
  4. `100%` das operações críticas com estados de carregando, vazio, erro e recuperação + timeouts HTTP.
  5. Recomendações estratégicas com evidência/justificativa acessível e métricas reais separadas de manuais/estimativas.

---

## 9. Roadmap Diretor Ajustado (Trilha 0 + Fases 01–09) & Governança

Para não deixar o funil PLG bloqueado nem brechas de billing/token abertas enquanto o Discovery e a Prototipação ocorrem, o roadmap incorpora uma **Trilha 0 de estabilização cirúrgica** paralela à Fase 01:

| Trilha / Fase | Escopo Principal | Entregável / Saída |
|---|---|---|
| **Trilha 0 — Hotfix P0 (paralela à Fase 01)** | **Sem redesenho de UI:** liberar as 6 rotas públicas no `TenantContext`, corrigir `AccessContext.is_consulting` + aplicar guards de billing nos 8 roteadores (e 3 rotas PRISMA), eliminar `instagramToken` em texto puro conectando `/dashboard/integracoes` ao backend (e subir commits locais `0cf52e8`/`9ec6038` após testes) | Produção segura e funil PLG + portal de aprovação desbloqueados |
| **Fase 01 — Product Discovery** | Entrevistas (usuários ativos e desistentes), análise de tickets/eventos, teste de vocabulário atual, consolidação de personas e JTBD | Product Strategy validada, JTBD e PRD base |
| **Fase 02 — UX, Prototipação & Design System VRTICE** | Arquitetura de Informação das 6 áreas, fluxos de onboarding e 3 jornadas (iniciante, avançado, agência), Design System VRTICE (5 cores, contraste AA, tablet/mobile sem overflow) e testes de usabilidade | Protótipo navegável validado + Design System |
| **Fase 03 — Fundação & Confiabilidade (P1/P2)** | Única fonte de verdade (`ActiveClientContext` sem split-brain + `resolve_authorized_tenant`), `apiFetch` único com `AbortController` timeout, fim dos falsos sucessos/telas vazias, remoção dos 25 órfãos (`18.042` L) e consolidação de rotas | Fundação técnica 2.0 pronta e testada |
| **Fase 04 — Minha Marca & Onboarding** | Onboarding progressivo (com extração opcional de site/PDF sem travar no `@instagram`), Brand Memory com 4 origens e histórico | Ambiente `Minha Marca` v1 completo |
| **Fase 05 — Mercado & Estratégia** | PRISMA como ambiente de descoberta (síntese + aprofundamento), transformação direta de descoberta em decisão/iniciativa | Ciclo `Mercado → Estratégia` operacional |
| **Fase 06 — Execução & Olavo** | Ambiente único (`Plano + Calendário + Produção + Biblioteca + Olavo 50/50 sob demanda + Prévia de aprovação`) | Fluxo completo da estratégia à peça aprovada |
| **Fase 07 — Resultados & Inteligência Proativa** | `Brand Health` por dimensão, `Next Best Action`, `Radar Proativo` com feedback e `Copilot Contextual` com prévia/autorização | Ciclo fechado de aprendizado contínuo |
| **Fase 08 — Agências, Times & Consultoria** | Carteira multi-workspace, RBAC por papel, consultoria integrada, `Brand Benchmark` e exportações white-label corrigidas | Escala multi-cliente sem poluir o usuário solo |
| **Fase 09 — Beta, Lançamento & Otimização** | Liberação interna → coorte piloto → validação SUS/NASA-TLX → migração gradual mantendo redirects legados | Marco Zero 2.0 em produção |

### Fluxo Obrigatório de Governança de Produto
Nenhuma funcionalidade entra direto em código de programador para programador. Fluxo obrigatório:  
**Problema identificado → Evidências → Solução mínima de maior retorno → Especificação funcional → Design/Protótipo → Desenvolvimento → Testes (funcional, usabilidade, acessibilidade, segurança, regressão) → Liberação gradual**.  
Priorização por **Impacto × Alcance × Frequência × Confiança × Esforço × Risco**.

---

## 10. Hipóteses Abertas & Gate para a Entrega 02 (Blueprint de Experiência)

### Hipóteses a Validar na Fase 01 (Sem Evidência Empírica de Usuário Ainda)
1. Usuários iniciantes compreendem espontaneamente a divisão em 6 áreas (`Visão geral`, `Minha Marca`, `Mercado`, `Estratégia`, `Execução`, `Resultados`) melhor do que os 4 pilares atuais.
2. Exigir `@instagram` no primeiro acesso gera atrito real de ativação antes do primeiro valor percebido.
3. O equilíbrio de conteúdo 60/40 e o formato 50/50 sob demanda elevam a taxa de peças aprovadas e publicadas.
4. A área `Comunidade` tem demanda real que justifique manutenção no núcleo 2.0 ou deve ir para validação/adiamento.

### Próximo Passo Imediato (Após Sua Aprovação)
Uma vez aprovado este documento diretor, avançaremos para a **Entrega 02 — Blueprint de Experiência (Information Architecture & User Journeys)** e, em paralelo caso deseje, abriremos um plano dedicado para executar a **Trilha 0 (Hotfix P0)** no repositório.
