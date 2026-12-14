# EXPERIENCE BLUEPRINT — MARCO ZERO 2.0 (Entrega 02)

- **Produto:** Marco Zero — um produto oficial **VRTICE** (`orion-social-suite`)
- **Papel & Escopo:** Documento diretor de Experiência & Arquitetura de Informação — **Entrega 02 de 4** (`Product Strategy` [Aprovada] → **Blueprint de Experiência** → `PRD Master` → `Roadmap Técnico`)
- **Status:** **Para Aprovação** *(gate obrigatório antes da Entrega 03 — PRD Master; zero alteração de código de telas 2.0 ou de `.agents/memory/LONG.md` nesta etapa)*
- **Linha de Base Técnica:** `HEAD: 182aae6` *(commits locais `0cf52e8` → `9ec6038` → `182aae6` Trilha 0 P0 validada, ainda sem `git push`)*
- **Documentos Fundacionais:**
  - [PRODUCT_STRATEGY_VISION_MARCO_ZERO_2_0.md](file:///C:/Users/igorc/.gemini/antigravity/brain/7824b534-1a86-4507-90e5-d3b4c04e4dc0/PRODUCT_STRATEGY_VISION_MARCO_ZERO_2_0.md) *(Entrega 01 — Aprovada)*
  - [01_INVENTARIO_TECNICO_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/01_INVENTARIO_TECNICO_MARCO_ZERO.md) · [02_VALIDACAO_ACHADOS_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/02_VALIDACAO_ACHADOS_MARCO_ZERO.md)
  - [03_ATLAS_VISUAL_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/7824b534-1a86-4507-90e5-d3b4c04e4dc0/03_ATLAS_VISUAL_MARCO_ZERO.md) · [03_MATRIZ_UX_UI_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/7824b534-1a86-4507-90e5-d3b4c04e4dc0/03_MATRIZ_UX_UI_MARCO_ZERO.md)

> [!IMPORTANT]
> **Governança de ADRs (`LONG.md`):** Conforme definido na Entrega 01 aprovada, [LONG.md](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/.agents/memory/LONG.md) permanece intacto. As propostas **ADR-08 (6 áreas)**, **ADR-07 (`@instagram` recomendado e não bloqueante no onboarding, mantendo 100% Zero Métricas Fake)** e **ADR-05 (Olavo 50/50 sob demanda)** são detalhadas neste Blueprint para serem testadas empiricamente nas **Fases 01–02** antes da revisão formal dos ADRs.

---

## 1. Arquitetura de Informação das 6 Áreas & Camadas Transversais

### 1.1 Modelo de Shell Responsivo (Substituindo o Dock Flutuante)
A Auditoria 03 comprovou que o `BottomNavDock` flutuante atual sobrepõe conteúdo inferior em 5 rotas (`prisma`, `meu-negocio`, `conteudo`, `resultados`, `consultoria`), que **20/20 rotas do painel estouram a largura de tablet (`768×1024`)** e que o `GlobalClientSelector` desaparece em viewports estreitos (`390×844`). O Marco Zero 2.0 adota um shell único e previsível:

- **Desktop (`>= 1024px`):**
  - **Sidebar esquerda fixa e colapsável** (`240px` aberta / `72px` compacta) contendo exclusivamente as **6 áreas da marca**, separadas por divisor sutil das camadas condicionais (**Escala / Consultoria**, exibidas apenas se o papel/plano exigir) e de **Conta e Configurações**.
  - **Área de conteúdo (`<main className="min-w-0 flex-1">`)** sem dock flutuante no rodapé.
- **Tablet (`768px–1023px`) e Mobile (`390px–767px`):**
  - Sidebar recolhida para **Barra Inferior Segura fixa** (`h-16` + `env(safe-area-inset-bottom)`) com `5` destinos de acesso rápido (`Visão geral`, `Minha Marca`, `Mercado`, `Execução`, `Mais`) + gaveta `Mais` abrindo `Estratégia`, `Resultados`, `Conta` e camadas condicionais.
  - Todo container `<main>` reserva `pb-24` em viewports `< 1024px`, garantindo zero colisão com cards ou botões inferiores.
- **TopBar Enxuta e Universal (todos os 4 viewports):**
  1. **Breadcrumb contextual da área + subtela ativa** (corrigindo desvios como `/biblioteca` exibindo `Copywriter`).
  2. **`GlobalClientSelector` sempre visível e clicável inclusive em `390px` e `768px`** (exibindo marca ativa, `@handle` ou nicho e estado de troca única via `ActiveClientContext`).
  3. **Acesso rápido `Ctrl+K` (`Spotlight`) higienizado:** indexa apenas rotas canônicas do 2.0 (remove rotas redirecionadas/legadas como `/copywriter`, `/pagina`, `/persona`).
  4. **Trigger do Copilot Contextual** (painel lateral retrátil no desktop / sheet no mobile) + menu **Conta e Configurações**.

```mermaid
flowchart TD
    Shell["Shell Marco Zero 2.0 (TopBar + ActiveClientContext Unico)"] --> Nav{"Navegacao Principal (6 Areas)"}
    Shell --> Copilot["Copilot Contextual (Previa -> Autorizacao -> Execucao)"]
    Shell --> Account["Conta e Configuracoes (Equipe, Integracoes, Plano, Seguranca)"]

    Nav --> A1["01. Visao geral (Next Best Action, Alertas <= 3, Progresso)"]
    Nav --> A2["02. Minha Marca (Brand Memory: 8 Blocos + 4 Origens)"]
    Nav --> A3["03. Mercado (PRISMA Sintese/6 Modulos, Concorrencia, Radar)"]
    Nav --> A4["04. Estrategia (Decisoes, Justificativa, Metas, Iniciativas)"]
    Nav --> A5["05. Execucao (Plano, Calendario, Olavo 50/50, Biblioteca, Aprovacao)"]
    Nav --> A6["06. Resultados (Brand Health, Retorno Comercial, Aprendizado)"]

    Shell -.->|"Condicional por Perfil / Plano"| Scale["Camadas de Escala, Consultoria & Suporte (Carteira Agencia, Slides/Reuniao, Comunicacao, Comunidade*)"]
```

### 1.2 Contrato Funcional das 6 Áreas + Transversais

| Área / Camada | Pergunta Central | Blocos no 1º Nível (Simplicidade) | Aprofundamento Sob Demanda (2º Nível) | O que Sai Desta Área |
|---|---|---|---|---|
| **01. Visão geral** | *O que está acontecendo e o que faço agora?* | **1 Next Best Action** explicada; resumo de evolução por dimensão; **até 3 alertas** acionáveis; trabalho em andamento (`Execução`) e próximos passos da marca. | Histórico de decisões recentes e status detalhado de coletas/sincronizações em curso. | Formulários extensos de briefing, edição de DNA, listas de 135 tarefas soltas. |
| **02. Minha Marca** | *Quem somos e como devemos nos apresentar?* | Visão consolidada dos **8 blocos da Brand Memory** (Essência, Identidade, Posicionamento, Público, Oferta, Comunicação, Provas LGPD, Canais/Linkpage) com badge de origem e confiança. | Histórico de versões, fila de descobertas do PRISMA para aprovar/descartar, gestão completa do Cofre de Provas LGPD e prévia do `/p/[slug]`. | Configurações de cobrança, integrações técnicas de API, senha/2FA e equipe. |
| **03. Mercado** | *O que acontece no nosso mercado?* | Síntese executiva em linguagem clara: **Público** (dores/objeções/léxico), **Concorrência & Territórios** (Brand Benchmark com amostra e limites), **Oportunidades do Radar** com botão `Transformar em decisão` e feedback (`relevante / não relevante`). | Estudo PRISMA Completo (**6 módulos** e citações rastreáveis `[E0xx]`), `O que mudou no seu mercado` (temporal diff), modal/fluxo de atualização do estudo e export editorial PDF/HTML VRTICE. | Edição da conta ou calendário editorial; termos proibidos (`"dossiê"`). |
| **04. Estratégia** | *O que devemos fazer e por quê?* | **Decisões ativas da marca**, cada uma com objetivo, justificativa, evidências `[E0xx]` vinculadas, responsável, critério de sucesso e data de revisão; metas Dual-Horizon (60/40 como referência adaptável). | Mapa estratégico de hipóteses/territórios, comparação de cenários e histórico de decisões arquivadas ou revisadas. | Chamada morta `/api/funnel/Blueprint` e CTA placeholder de WhatsApp. |
| **05. Execução** | *Como colocamos isso em prática?* | **Visão unificada de Fluxo**: Plano por horizonte, Calendário visual, Fila de produção & Tarefas priorizadas ligadas a decisões estratégicas (substituindo `Plano 30d` + `Projetos` 135 itens + `Estúdio` separado). | **Olavo** embutido na peça (`50/50` sob demanda — proposta ADR-05), **Biblioteca/Swipe File** contextual para modelagem, prévia fiel por formato, exportação e envio para **Aprovação Externa** (`/aprovacao/[token]`). | Seletor paralelo `CLIENTE EM OPERAÇÃO`, sub-rotas redundantes (`/copywriter`). |
| **06. Resultados** | *O que funcionou e o que precisamos mudar?* | **Brand Health em 7 dimensões** (sem nota única opaca), desempenho por objetivo (marca, relacionamento, ativação comercial), distinção visual obrigatória entre **Integrado** / **Manual** / **Estimado** e registro rápido de retorno comercial. | Leaderboard de formatos/ângulos do Swipe File, relatório semanal/mensal, métricas reais do Instagram (zero fake) e ciclo de aprendizado que alimenta `Estratégia` e `Minha Marca`. | Promessas sem amostra ou mistura silenciosa de estimativa com dado sincronizado. |
| **Copilot Contextual** | *Como decido ou executo mais rápido aqui?* | Drawer contextual ciente da marca ativa e da área atual; responde dúvidas com citações `[E0xx]` e sugere comandos práticos. | **Fluxo seguro obrigatório:** gera **Prévia da Operação** (ex.: criar iniciativa, ajustar tom, abrir pauta) e só grava após **Autorização Explícita** do usuário. | Mutação silenciosa no banco sem confirmação ou alteração de peças já publicadas. |
| **Conta e Configurações** | *Quem acessa e o que está conectado?* | **4 abas administrativas limpas:** `Equipe & Papéis (RBAC)`, `Integrações` (estado real `/api/integrations`, zero token em browser), `Plano & Assinatura` (`BillingGate`/faturas), `Segurança & Preferências` (2FA/TOTP, tema). | Logs de auditoria e políticas de acesso da agência/workspace. | Dados estratégicos da marca (Essência, Persona, Oferta — exclusivos de `Minha Marca`). |

---

## 2. Mapa Completo de Consolidação & Redirects (39 Rotas + `/api/diagnostic`)

Todas as **39 páginas + 1 Route Handler** inventariadas na Auditoria 01 têm destino explícito abaixo. Links compartilhados e URLs antigas preservam **redirect automático** para não quebrar favoritos ou bookmarks de clientes durante a migração (Fase 09).

### 2.1 Rotas Públicas, Aquisição PLG & Portais Externos (1–20)

| # | Rota Atual | Destino no Marco Zero 2.0 | Política / Mudança na Experiência |
|---|---|---|---|
| 1 | `/` | `/` *(Mantida)* | Landing VRTICE com entrada direta para Raio-X, login e trial. |
| 2 | `/raio-x` | `/raio-x` *(Mantida — Trilha 0 desbloqueada)* | Experiência PLG autônoma sem login; resultado gera `/r/[token]`. |
| 3 | `/r/[token]` | `/r/[token]` *(Mantida — Trilha 0 desbloqueada)* | Enriquecer com resumo visual, limites da amostra e CTA claro para ativar workspace (MZ-P4-01). |
| 4 | `/mercado` | `/mercado` *(Mantida — Trilha 0 desbloqueada)* | Hub SEO público de segmentos com filtros claros. |
| 5 | `/mercado/[slug]` | `/mercado/[slug]` *(Mantida — Trilha 0 desbloqueada)* | Corrigir overflow em tablet `768×1024` e destacar nota LGPD k-anonimato. |
| 6 | `/p/[slug]` | `/p/[slug]` *(Mantida)* | Linkpage pública gerenciada a partir de `02. Minha Marca → Canais`. |
| 7 | `/aprovacao/[token]` | `/aprovacao/[token]` *(Mantida — Trilha 0 desbloqueada)* | Prévia fiel da peça para cliente externo sem login; corrigir badge duplicado `Swipe File: Swipe File` (MZ-P4-01). |
| 8 | `/trial` | `/trial` *(Mantida)* | Entrada direta para onboarding progressivo após criação da conta. |
| 9 | `/ativar` | `/ativar` *(Mantida)* | Ativação por token guiada até o passo 1 de `Minha Marca`. |
| 10 | `/login` | `/login` *(Mantida)* | Auth + 2FA/TOTP para staff sem alterações de fluxo seguro. |
| 11 | `/login/sso-callback` | `/login/sso-callback` *(Mantida)* | Handshake OAuth Clerk. |
| 12 | `/termos` | `/termos` *(Mantida — Trilha 0 desbloqueada)* | Termos de uso e cancelamento acessíveis a qualquer visitante. |
| 13 | `/seguranca` | `/seguranca` *(Mantida)* | Página institucional de LGPD e fontes verificáveis. |
| 14 | `/changelog` | `/changelog` *(Mantida)* | Registro de evolução pública da plataforma. |
| 15–19 | `/checkup`, `/checkup/como-calculamos`, `/orion`, `/privacidade`, `/teste` | `redirect("/")` *(Mantidos)* | Preservar redirects server-side existentes. |
| 20 | `/api/diagnostic` | `410 Gone` *(Mantido)* | Manter resposta `410` para clientes antigos. |

### 2.2 Rotas Autenticadas do Painel (21–40) — Consolidação nas 6 Áreas

| # | Rota Atual | Destino Canônico 2.0 | Decisão de Consolidação & Redundância Eliminada |
|---|---|---|---|
| 21 | `/dashboard` | `/dashboard` (**01. Visão geral**) | Evolui de cartões soltos + `+ + Novo Cliente` duplicado para Cockpit de Decisões (`Next Best Action`, evolução, <= 3 alertas). |
| 22 | `/dashboard/meu-negocio` | `/dashboard/marca` (**02. Minha Marca**) | Unifica `Meu Negócio` (`2.447 L`), `brand_dna`, Linkpage, Cofre de Provas e dados da marca hoje duplicados em `/configuracoes`. |
| 23 | `/dashboard/pagina` | **Redirect →** `/dashboard/marca?secao=canais` ou `/dashboard/estrategia` | Elimina duplicação 100% com `/estrategia` (`StrategyHub`) e remove chamada morta `/api/funnel/Blueprint`. |
| 24 | `/dashboard/estrategia` | `/dashboard/estrategia` (**04. Estratégia**) | Torna-se a área canônica de decisões registradas, metas e iniciativas conectadas a `[E0xx]`. |
| 25 | `/dashboard/mapa` | **Integrada em** `/dashboard/estrategia?visao=mapa` *(redirect mantido)* | Elimina tela isolada que ficava em branco em erro `500 /api/central/map`; passa a ser visão secundária dentro de `Estratégia`. |
| 26 | `/dashboard/prisma` | `/dashboard/mercado` (**03. Mercado**) | Ambiente unificado de descoberta com síntese executiva no 1º nível + os **6 módulos** do PRISMA e `[E0xx]` sob demanda. |
| 27 | `/dashboard/persona` | **Redirect permanente →** `/dashboard/mercado` | Elimina versão legada de `"4 frentes"` e termo proibido `"DOSSIÊ PRISMA V3 PADRÃO"`. |
| 28 | `/dashboard/radar` | **Integrada em** `/dashboard/mercado?visao=radar` *(redirect mantido)* | Radar Proativo integrado ao ambiente de `Mercado` com feedback explícito e conversão direta em decisão/execução. |
| 29 | `/dashboard/conteudo` | `/dashboard/execucao` (**05. Execução**) | Consolida Estúdio v3 + Olavo (`50/50` sob demanda) + Fluxo de aprovação; já sincronizado com `ActiveClientContext` na Trilha 0. |
| 30 | `/dashboard/biblioteca` | **Integrada em** `/dashboard/execucao?visao=biblioteca` *(redirect mantido)* | Swipe File contextualizado na execução (corrige breadcrumb errado `Copywriter`). |
| 31 | `/dashboard/projetos` | **Integrada em** `/dashboard/execucao?visao=tarefas` *(redirect mantido)* | Unifica os 3 sistemas de tarefas; substitui caixa de entrada inchada de 135 itens por ações ligadas a decisões ativas. |
| 32 | `/dashboard/plano` | **Redirect permanente →** `/dashboard/execucao` | Elimina tela legada escura `#0B101E` com `H1` branco sobre creme e `return null` em erro `500`. |
| 33 | `/dashboard/copywriter` | **Redirect permanente →** `/dashboard/execucao` | Mantém redirect existente; **removido do `Ctrl+K`** e de links internos. |
| 34 | `/dashboard/resultados` | `/dashboard/resultados` (**06. Resultados**) | Evolui com **Brand Health em 7 dimensões** e separação explícita `Integrado / Manual / Estimado`. |
| 35 | `/dashboard/partner` | `/dashboard/carteira` *(Camada Agência)* | Visível apenas para tiers `studio`/`partner`/`staff`; corrige overflow de `Exportar White-Label` e termo `"dossiê"`. |
| 36 | `/dashboard/consultoria` | `/dashboard/consultoria` *(Camada Consultoria)* | Visível apenas para `is_consulting` ativo ou `staff`; substitui `"4 Dossiês"` por `"4 Estudos Estratégicos"`. |
| 37 | `/dashboard/configuracoes` | `/dashboard/conta` (**Conta e Configurações**) | Retém apenas Equipe, Plano, Segurança/2FA e Preferências; dados estratégicos da marca migram para `02. Minha Marca`. |
| 38 | `/dashboard/integracoes` | **Integrada em** `/dashboard/conta?aba=integracoes` *(redirect mantido)* | Mantém o contrato real da Trilha 0 (`/api/integrations`, zero segredo no browser). |
| 39 | `/dashboard/comunicacao` | `/dashboard/suporte` *(Camada Suporte)* | Atualiza marca legada `"Equipe Estratégica Orion"` → `"Equipe Estratégica Marco Zero · VRTICE"`. |
| 40 | `/dashboard/comunidade` | `/dashboard/comunidade` *(Em validação na Fase 01)* | Mantida em camada secundária até validação de demanda recorrente; se baixa adoção, adiada/descontinuada conforme Princípio 10. |

---

## 3. Brand Memory Governada (`02. Minha Marca`)

Na versão atual, o cliente preenche os mesmos atributos em `Meu Negócio` (`2.447 L`), `Configurações` (`1.526 L`) e `StudyFormModal` (`703 L`), sem saber qual fonte prevalece. No Marco Zero 2.0, **`02. Minha Marca`** é a **única fonte canônica da marca**.

### 3.1 Estrutura em 8 Blocos da Marca
1. **Essência & Propósito:** nome, segmento (Macro-Nicho → Subnicho), tese, valores e limites regulatórios (`CFM`, `CFO`, `OAB`, `CRP`, `CFC`, `CONAR`).
2. **Identidade & Voz:** tom de voz, vocabulário próprio, blacklist de clichês e âncoras sensoriais (`BrandIdentity`).
3. **Posicionamento & Diferenciação:** proposta de valor, inimigo comum / quebra de mito, mecanismo único e Category POV.
4. **Público & Dores:** perfis compradores, dores viscerais, objeções reais e linguagem literal do cliente.
5. **Oferta & Conversão:** produtos/serviços prioritários, promessa, CTA principal e destinos comerciais (WhatsApp/Linkpage).
6. **Comunicação & Territórios:** pilares editoriais, linhas narrativas e regras de consistência.
7. **Provas Reais (Cofre LGPD):** depoimentos, estudos de caso e métricas verificadas com status de consentimento (`autorizado_nominal`, `anonimizado`, `pendente`).
8. **Canais & Presença:** `@instagram` (quando conectado), site, Linkpage pública (`/p/[slug]`) e canais ativos.

### 3.2 As 4 Origens Obrigatórias & Ciclo de Governança

| Origem | Cor / Badge Semântico | Como Entra na Brand Memory | Pode Alimentar Olavo Automaticamente? |
|---|---|---|---|
| **Declarada** | Neutro / Preto (`#090909`) | Preenchida diretamente pelo dono da marca ou consultor no onboarding / edição manual. | Sim — fonte prioritária de voz e oferta. |
| **Observada** | Azul VRTICE (`#131E34`) | Coletada de sinais verificados (`[E0xx]` no PRISMA, métricas reais do Instagram ou resultados comerciais). | Sim — como lastro factual citável. |
| **Inferida** | Dourado (`#C7A86F`) | Gerada por síntese analítica do PRISMA (*"O PRISMA descobriu"*, sugestões com % de confiança). | Apenas como **sugestão destacada** até aprovação humana (ou leitura explícita de hipótese). |
| **Aprovada** | Dourado Sólido / Verificado | Atributo `Inferido` ou rascunho revisado e confirmado explicitamente pelo usuário (`Aceitar na Brand Memory`). | Sim — promovida a verdade canônica com registro de data e autor. |

**Regras inegociáveis de governança da Brand Memory:**
- **Zero sobrescrita silenciosa:** novas execuções do PRISMA nunca apagam um campo `Declarado` ou `Aprovado`; entram como proposta comparável (`Atual` vs `Descoberta [E0xx]`).
- **Imutabilidade retroativa:** atualizar um bloco da Brand Memory gera nova revisão no histórico e orienta **futuras** criações do Olavo, **nunca** alterando peças já `Aprovadas`, `Programadas` ou `Publicadas`.
- **Separação administrativa:** plano, faturas, chaves/integrações e usuários da equipe não moram na Brand Memory; moram exclusivamente em `Conta e Configurações`.

---

## 4. Onboarding Progressivo & Divulgação Progressiva por Perfil

### 4.1 Onboarding Progressivo (< 3 Minutos até o 1º Valor)
Substitui o preenchimento antecipado de dezenas de campos antes de ver qualquer utilidade:
1. **Passo 1 — Identidade Essencial (3 campos):** Nome da marca, Macro-Nicho/Subnicho e principal objetivo nos próximos 90 dias.
2. **Passo 2 — Contexto Rápido (Opcional e Assíncrono):**
   - Informar site, PDF institucional ou `@instagram` (recomendado para enriquecer a leitura, **não bloqueante** *(proposta 2.0 condicionada à validação de ADR-07 na Fase 01)*).
   - Se o usuário pular ou não tiver `@instagram`, a plataforma gera valor imediato via leitura de mercado e exibe estado honesto de canal desconectado (**Zero Métricas Fake**).
3. **Passo 3 — Primeiro Valor Imediato:** o sistema pré-popula `02. Minha Marca` (marcando origem `Declarada` vs `Inferida`), abre `01. Visão geral` com a **1ª Next Best Action** clara e libera a geração do primeiro diagnóstico em `03. Mercado` ou da primeira peça guiada em `05. Execução`.

### 4.2 Divulgação Progressiva por Perfil Operacional

| Perfil | 1º Nível Padrão (Sem Jargão) | 2º Nível (Sob Demanda) | Camadas Ocultas por Padrão |
|---|---|---|---|
| **Empreendedor individual** | `Visão geral` guiada, `Minha Marca` resumida, síntese do `Mercado`, `Execução` por intenção e `Resultados` simples. | 6 módulos detalhados do PRISMA, citações `[E0xx]`, variação temporal e ajustes finos do Olavo. | Carteira Multi-Cliente (`partner`), RBAC de equipe e Exportação White-Label. |
| **Pequena empresa (PME)** | Foco em oferta, diferenciação, consistência editorial e registro semanal de leads/vendas. | Brand Benchmark entre concorrentes, Cofre de Provas LGPD e histórico da Brand Memory. | Carteira de Agência. |
| **Profissional de marketing** | Acesso rápido a `Mercado` + filtros de estratégia + `Execução` (Calendário/Produção/Swipe File) + atribuição em `Resultados`. | Comparativo entre versões do PRISMA (`studies/diff`), fórmulas do Olavo (`olavo_formula_snapshot`) e lotes. | Gestão comercial White-Label (exceto se tier `partner`). |
| **Agência (`partner` / `studio`)** | `GlobalClientSelector` fixo no topo, visão de Carteira (`Carteira`), fila multi-cliente de revisão e links de `/aprovacao/[token]`. | Matriz de permissões por papel (`RBAC`), `Exportar White-Label` limpo e benchmarks de nicho. | Nenhuma — painel completo com troca única de contexto. |
| **Consultor (`is_consulting` / `staff`)** | Modo Apresentação ao vivo, 4 Estudos Estratégicos, agenda de reunião e camada completa `[E0xx]`. | Console do Estrategista, marcos de coorte e sincronização editorial sob medida. | Nenhuma — alterna entre visão consultor e cliente sem split-brain. |

---

## 5. Blueprint das 5 Jornadas End-to-End

### Jornada 1 — Aquisição PLG & Portais Externos sem Login
*Objetivo: garantir conversão e confiança para visitantes anônimos e clientes aprovadores (fronteira já desbloqueada na Trilha 0 via `publicRoutes.ts`).*

```mermaid
flowchart LR
    Visit["Visitante Anonimo"] -->|"Landing / ou /raio-x"| XRay["Raio-X em 30s"]
    XRay -->|"Gera token"| Report["/r/[token] (Resumo + Limites da Amostra + CTA)"]
    Visit -->|"SEO"| Mercado["/mercado -> /mercado/[slug]"]
    Report --> Trial["/trial ou /ativar -> Onboarding 3 Passos"]
    Agency["Agencia em 05. Execucao"] -->|"Envia link"| Approve["/aprovacao/[token] (Previa Fiel sem Login)"]
    Approve -->|"Aprovar / Solicitar Ajuste"| StudioSync["Atualiza Estado Real na Fila de Execucao"]
```

### Jornada 2 — Do Onboarding à Primeira Decisão (`Visão geral` → `Minha Marca` → `Mercado` → `Estratégia`)
*Objetivo: transformar descoberta de mercado em decisão aprovada com lastro verificável, sem obrigar o leigo a entender a taxonomia interna antes da hora.*

```mermaid
flowchart LR
    Home["01. Visao geral (Next Best Action)"] -->|"Completar essencia"| Brand["02. Minha Marca (Declarada)"]
    Home -->|"Investigar mercado"| Market["03. Mercado (Sintese Executiva)"]
    Market -->|"Aprofundar"| Prisma6["6 Modulos PRISMA + Evidencias [E0xx]"]
    Market -->|"Sugestao Inferida"| Review["Promover para Minha Marca (Aprovada) ou Descartar"]
    Market -->|"Transformar oportunidade"| Strategy["04. Estrategia (Decisao + Justificativa + Criterio + Data)"]
    Strategy -->|"Desdobrar"| Exec["05. Execucao (Iniciativas Vinculadas)"]
```

- **Separação epistêmica obrigatória em `03. Mercado`:** toda tela distingue visualmente **Fato / Observação** (com código `[E0xx]`, fonte e período), **Interpretação** (padrão identificado) e **Hipótese / Recomendação** (o que testar na `Estratégia`).

### Jornada 3 — Da Estratégia à Peça Aprovada (`Estratégia` → `Execução` + Olavo + Aprovação)
*Objetivo: eliminar a divisão entre `Plano 30d`, `Projetos` (135 tarefas) e `Estúdio` + `Biblioteca`, mantendo cada peça ligada a uma decisão estratégica.*

```mermaid
flowchart LR
    Start["Iniciar em 05. Execucao"] --> Intent{"Escolha por Intencao"}
    Intent -->|"Oportunidade do Radar / Mercado"| Draft["Pre-carrega Evidencia [E0xx] + Decisao"]
    Intent -->|"Objetivo ou Campanha"| Draft
    Intent -->|"Ideia Propria / Swipe File"| Draft
    Draft --> Olavo["Olavo Embutido (50/50 Sob Demanda + StyleMemory)"]
    Olavo -->|"Pede contribuicao humana apenas se necessario"| Preview["Previa Fiel do Formato (Carrossel / Reels / Texto)"]
    Preview -->|"Revisao Interna ou /aprovacao/[token]"| Approved["Estado: Aprovado -> Programado -> Publicado"]
```

- **Olavo `50/50` sob demanda *(proposta ADR-05 para validação na Fase 02)*:** em vez de inserir marcadores vazios obrigatórios `[SUA PROVA REAL]` em 100% dos blocos mesmo quando a marca já tem prova aprovada no Cofre LGPD ou quando o formato dispensa, o Olavo aproveita provas `Aprovadas` da Brand Memory e solicita contribuição autoral do usuário **apenas nos pontos em que a experiência humana é indispensável** para veracidade.

### Jornada 4 — Resultados, Brand Health & Copilot Contextual
*Objetivo: fechar o ciclo de aprendizado contínuo sem métricas de vaidade nem caixa-preta.*

```mermaid
flowchart LR
    Pub["Peca Publicada (05. Execucao)"] -->|"Captura auto ou manual"| Results["06. Resultados (Integrado vs Manual vs Estimado)"]
    Results --> Health["Brand Health (7 Dimensoes Explicaveis)"]
    Results -->|"Feedback do que converteu"| Loop["Aprendizado -> Radar Proativo & StyleMemory"]
    AnyArea["Qualquer Area (01-06)"] -->|"Duvida ou comando"| Copilot["Copilot Contextual"]
    Copilot -->|"Prepara mutacao"| PreviewOp["Previa da Acao + Impacto"]
    PreviewOp -->|"Autorizacao Explicita"| CommitOp["Executa e Confirma com Estado Real"]
```

- **7 Dimensões do Brand Health (sem nota única opaca):** `Posicionamento`, `Identidade`, `Coerência Verbal`, `Diferenciação`, `Alinhamento Editorial`, `Aderência ao Público` e `Resultados`. Cada dimensão mostra estado atual, evidência que sustenta e ação recomendada se estiver fraca.
- **Selo obrigatório de origem da métrica:** todo número em `06. Resultados` exibe etiqueta visual distinta para **Integrado** (API oficial conectada), **Manual** (registrado pelo usuário) ou **Estimado** (projeção com premissas visíveis).

### Jornada 5 — Agência & Consultoria Multi-Marca (Zero Split-Brain)
*Objetivo: garantir isolamento total entre marcas na UI e no backend.*

```mermaid
flowchart LR
    Selector["TopBar: GlobalClientSelector (ActiveClientContext)"] -->|"Troca atomica de tenant_id"| Reload["Recarrega 100% da Area Ativa + Limpa Estado Local Anterior"]
    Reload --> Guard["Backend: resolve_authorized_tenant + RBAC"]
    Guard -->|"Permissao validada"| AgencyOps["Carteira Multi-Marca / Fila Revisao / Export White-Label Limpo"]
```

- **Contrato pós-Trilha 0 (para conclusão transversal na Fase 03):** `/dashboard/conteudo` já foi sincronizado na Trilha 0; na Fase 03, as 9 áreas restantes (`Meu Negócio`, `Conta`, `Estratégia`, `Mercado/Radar`, `Projetos`, `Resultados`, `PrismaStudyPanel`) passam a ler exclusivamente `ActiveClientContext` e o backend `business_memory.py` passa a exigir `resolve_authorized_tenant`.

---

## 6. Sistema de Estados Obrigatórios, Linguagem Humana & Resiliência

### 6.1 Linguagem Humana dos Estados de Conteúdo (`05. Execução`)

| Código Técnico | Rótulo Obrigatório na UI 2.0 | Significado Operacional Claro | Próxima Ação Natural |
|---|---|---|---|
| `planned` | **Planejado** | Pauta vinculada a uma decisão ou data do calendário, ainda sem roteiro. | *Produzir com Olavo* / *Editar* |
| `drafting` | **Em produção** | Roteiro, legenda ou direção visual em elaboração. | *Concluir e enviar para revisão* |
| `in_review` | **Aguardando revisão** | Peça pronta aguardando aprovação interna ou externa via `/aprovacao/[token]`. | *Aprovar* / *Solicitar ajustes* |
| `approved` | **Aprovado** | Conteúdo validado e pronto para agendamento/publicação. | *Programar* / *Copiar para publicar* |
| `scheduled` | **Programado** | Data e canal definidos; pronto para publicação automática ou assistida. | *Acompanhar publicação* |
| `ready_monitoring` | **Aguardando publicação ou monitoramento** | Peça liberada fora de publicação automática, aguardando confirmação ou leitura de métricas. | *Marcar como publicado* / *Registrar resultado* |
| `published` | **Publicado** | Peça no ar alimentando `06. Resultados` e `StyleMemory`. | *Registrar impacto comercial* |

### 6.2 Os 7 Estados Obrigatórios de Interface (Zero Telas Mudas / Zero Falsos Sucessos)

| Estado de UI | Regra Obrigatória | Defeito da Auditoria 03 Eliminado |
|---|---|---|
| **Carregando** | Skeleton proporcional ou spinner explicando *o que* está sendo buscado/processado (com timeout `AbortController` via `apiFetch`). | Loading infinito sem timeout e skeleton opaco em `/dashboard`. |
| **Vazio** | Explica *por que* ainda não há dados e oferece **1 ação primária clara** para começar (sem dados fictícios pré-preenchidos). | `INITIAL_PROFILE` fake em `/configuracoes` parecendo dado real do cliente. |
| **Concluído** | Confirmação verde/dourada **exclusivamente** após resposta `2xx` persistida no servidor. | Falso sucesso `"Salvo localmente com sucesso."` após `PUT 500` em `/configuracoes`. |
| **Erro** | Mensagem em português claro traduzindo o erro real (`401`, `402`, `403`, `409`, `422`, `500`, `Timeout`), sem `window.alert`. | Telas em branco (`if (!data) return null;`) em `/plano` e `/mapa`, e `window.alert`. |
| **Recuperação** | Todo estado de erro inclui botão `Tentar novamente` (ou ação corretiva como completar campos obrigatórios no `409`). | Ausência de botão de retry em `/plano`, `ContentScout` e `BillingGate`. |
| **Bloqueado** | Explica qual regra/plano bloqueou (`FEATURE_LOCKED` / `BILLING_SUSPENDED` / pré-requisito PRISMA) e o caminho exato de desbloqueio. | Erro genérico `403`/`402` engolido por `fetch()` bruto sem acionar `BillingGate`. |
| **Desatualizado** | Exibe timestamp da última leitura/sincronização (`Última atualização: DD/MM HH:mm`) com botão explícito para re-sincronizar. | Usuário sem saber se os números do Instagram ou do Radar são de hoje ou de semanas atrás. |

---

## 7. Diretrizes do Design System VRTICE Responsivo & Conformidade `ADR-04`

### 7.1 Identidade Editorial VRTICE (Inegociável)
- **Paleta oficial única (5 cores + branco):** `#090909` (Preto Principal), `#131E34` (Blue Estrutural), `#3E2B1D` (Marrom Editorial), `#C7A86F` (Dourado Acento — `#8A6832` em texto sobre fundo claro para garantir contraste), `#EFEBE0` (Creme Base) e `#FFFFFF` (Superfícies Elevadas).
- **Proibições permanentes:** **zero** tons rosados; **zero** fotos genéricas de capa; **zero** ocorrência da palavra `"dossiê"` (substituir por `"Estudo"`, `"Análise"` ou `"Plano"` em `/persona`, `/consultoria` e `/partner`); **zero** ocorrência do nome antigo `"Orion"` na UI voltada ao usuário (substituir em `/comunicacao`).
- **Contraste WCAG AA (`>= 4.5:1` texto normal, `>= 3:1` títulos grandes):** eliminar o tema legado `#0B101E` com texto branco sobre fundo creme (`/plano`). O tema claro **Sovereign** (`#EFEBE0` / `#FFFFFF` / `#090909`) é o padrão oficial; suporte a tema escuro (`obsidian`) só entra na v2.0 se 100% das superfícies, bordas e contrastes usarem tokens CSS semânticos validados.

### 7.2 Contrato Responsivo (Zero Overflow nos 4 Viewports)
Para eliminar os estouros de `768×1024` (`20/20` telas entre `946–1028px`) e `390×844` (`/meu-negocio` `1010px`, `/persona` `771px`, `/biblioteca` `647px`, `/conteudo` `436px`, `/comunidade` `412px`) e o vazamento do botão `Exportar White-Label` em `/partner`:
1. Todo container flex/grid de coluna ou card aplica obrigatoriamente `min-w-0` e `max-w-full`.
2. Nenhum `<select>`, tabela larga, breadcrumb ou grupo de pills de sub-navegação pode exceder a largura pai — sub-abas usam `overflow-x-auto` **contido dentro de `w-full min-w-0`** com quebra ou menu compacto no mobile.
3. Botões de ação em cards (`Exportar White-Label`, `Sincronizar`, `Enviar`) usam `flex-wrap` e `w-full sm:w-auto` em cards estreitos.
4. Meta objetiva de CI/Playwright para todas as rotas do 2.0: `document.documentElement.scrollWidth <= window.innerWidth` em **`1440×900`**, **`1366×768`**, **`768×1024`** e **`390×844`**.

---

## 8. Protocolo de Validação Empírica (Fases 01–02) & Gate para a Entrega 03

> [!NOTE]
> **Transparência metodológica:** Conforme registrado na Entrega 01, ainda não há entrevistas nem testes quantitativos com usuários externos concluídos. Este Blueprint será confrontado empiricamente nas **Fases 01–02** antes da codificação das novas telas 2.0 e antes de atualizar [LONG.md](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/.agents/memory/LONG.md).

### Testes Obrigatórios Antes de Alterar `LONG.md` / Iniciar UI 2.0
1. **Teste de Compreensão das 6 Áreas (Tree Testing / Card Sorting — `ADR-08`):** testar com representantes dos 5 perfis onde eles esperam encontrar *Brand Memory*, *PRISMA*, *Calendário*, *Olavo*, *Aprovação* e *Resultados*. Meta: **taxa de acerto >= 85%** antes de consolidar o `ADR-08`.
2. **Teste de Onboarding sem `@instagram` Obrigatório (`ADR-07`):** validar na Fase 01 com usuários sem perfil ativo ou recém-criados se o onboarding em 3 passos eleva a conclusão sem perda de qualidade nas recomendações (mantendo Zero Métricas Fake).
3. **Teste do Olavo `50/50` Sob Demanda (`ADR-05`):** comparar em protótipo clicável a taxa de peças aprovadas e a percepção de autenticidade entre blocos fixos vs solicitação autoral sob demanda.
4. **Avaliação de Demanda da `Comunidade` (Princípio 10):** confirmar uso e retenção real para decidir entre manter como camada secundária ou adiar/remover.
5. **Teste de Protótipo das 5 Jornadas (SUS + NASA-TLX):** medir sucesso nas tarefas críticas (`>= 85%`), hesitações observadas e carga cognitiva percebida.

### Gate de Aprovação Desta Entrega 02 → Entrega 03 (`PRD Master`)
Ao aprovar este **Blueprint de Experiência (Entrega 02)**, avançaremos para a **Entrega 03 — PRD Master**, especificando os requisitos funcionais detalhados, contratos de API/dados, regras de negócio, critérios de aceite por área e escopo exato da **Fase 03 (Fundação & Remoção dos 25 Órfãos)**.
