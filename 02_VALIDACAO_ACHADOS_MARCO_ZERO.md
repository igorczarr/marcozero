# 02 — Auditoria Técnica: Verificação Dirigida dos Achados (Marco Zero / VRTICE)

- **Projeto:** Marco Zero / VRTICE (`orion-social-suite`)
- **Referência:** [01_INVENTARIO_TECNICO_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/01_INVENTARIO_TECNICO_MARCO_ZERO.md)
- **Estado do Repositório:** Branch `main`, commit `9ec6038`, `654` entradas em `git status --short` (verificadas via `git status --short` nesta etapa; nenhuma alteração feita pela auditoria).
- **Regime da Auditoria:** **Modo Somente Leitura Estático.** Nenhuma alteração, migração, seed, cobrança, disparo externo ou teste contra contas reais foi executado.
- **Legenda de Classificação:**
  - **Confirmado em código:** comprovado diretamente na leitura de código-fonte e AST nesta auditoria.
  - **Confirmado em runtime:** comprovado em execução de navegador/API em ambiente isolado (ver Seção 4 — não aplicável nesta etapa por ausência de banco isolado).
  - **Hipótese não confirmada / Nuanceada / Refutada:** ponto que exigiu correção de interpretação em relação à Auditoria 01 ou que depende de runtime isolado.

---

## 1. Sumário Executivo

As 7 investigações dirigidas confirmaram a maior parte dos riscos arquiteturais levantados na Auditoria 01 e revelaram **5 novos achados críticos** que não estavam explícitos anteriormente:

1. **Bloqueio de 6 rotas públicas confirmado em código (P0):** `RootLayout` (`frontend/app/layout.tsx:87`) envolve todas as rotas com `TenantProvider`, cuja lista `isPublicRoute` (`frontend/contexts/TenantContext.tsx:32-43`) omite `/raio-x`, `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]` e `/termos`. Sem `orion_token`, o `TenantProvider` suprime a renderização de `children` durante `isLoading` e redireciona via `router.replace("/login")` na hidratação.
2. **Novo achado (P0) — Bug em `AccessContext.is_consulting` + ausência de guarda de billing em `consultoria.py`:** Em `modules/billing/access.py:126-136`, a propriedade `is_consulting` checa `or self.tier in {"consultoria", "consultoria_anual", ...}`. Quando um cliente anual está `suspended` ou `canceled`, `self.features` é zerado, mas `self.tier` permanece verdadeiro. Como `routers/consultoria.py` não aplica `require_active_access` nem `_check_block`, assinantes suspensos continuam acessando slides, dossiês e agendamento.
3. **Fragmentação Multi-Tenant e novo "Split-Brain" em `/dashboard/conteudo` (P1):** Dos 13 componentes auditados (mais `/dashboard/conteudo`), apenas 4 consomem `useActiveClient()` (`ActiveClientContext`, `GlobalClientSelector`, `TopBar`, `BatchProductionView`). Os outros 9 ignoram a troca de cliente na barra superior. **Refutação importante:** nos 9 componentes, isso **não** vaza dados de terceiros porque os endpoints backend consultados filtram por `Tenant.owner_id == current_user.id`; o problema é **dessincronização de contexto na UI** (a tela fica presa no tenant próprio do usuário). Porém, em `frontend/app/dashboard/conteudo/page.tsx:219,919,1926`, existe um estado próprio `selectedTenantId` isolado do `ActiveClientContext`, enquanto seu componente filho `BatchProductionView.tsx:100,705` lê `activeTenantId` do `ActiveClientContext` — criando divergência real entre o `planId` selecionado na página e o `tenantId` enviado ao `OlavoStudioPanel`.
4. **Cobertura assimétrica de Billing e Planos nos 13 roteadores (P0/P1):**
   - **Nuance importante (Refutação parcial da Auditoria 01):** `POST /api/prisma/studies` e `POST /api/prisma/studies/delta` usam `Depends(require_feature("persona_study"))`, e `require_feature` (`modules/billing/access.py:309-320`) **chama internamente `_check_block(ctx, user)`** (402 quando suspenso com `BILLING_ENFORCE=true`, e sempre bloqueia `trial`). Da mesma forma, todos os endpoints de `studio_extras.py` em `agency_router` passam por `Depends(require_active_access)` no `APIRouter` e aplicam RBAC interno via `modules/studio/agency.py`.
   - **Lacunas confirmadas:** `community.py`, `consultoria.py`, `conversion.py`, `projects.py`, `radar.py`, `scale.py`, `integrations.py` e `branding.py` não aplicam `require_active_access` nem `_check_block`. Em particular, `scale.py` permite exportação white-label (`POST /api/scale/partner/workspaces/{tenant_id}/white-label-export`) e benchmarks sem checar plano/feature, e `radar.py` permite coleta externa e geração Gemini (`/api/radar/scout/script`) para contas `trial` ou `suspended`. Em `business_memory.py`, apesar de ter `require_active_access`, 13 de 15 endpoints filtram apenas por `Tenant.owner_id == current_user.id` (sem `resolve_authorized_tenant`).
5. **Endpoints quebrados, mocks e falsos sucessos (P1):**
   - `StrategyHub.tsx:111` chama `GET /api/funnel/Blueprint` (inexistente em `routers/funnel.py`, que está desativado e só tem 4 rotas `410 Gone`), gerando `404` silencioso; linha `585` mantém `https://wa.me/5511999999999`.
   - `/dashboard/integracoes` (`frontend/app/dashboard/integracoes/page.tsx:68-85`) usa `setTimeout(400)` e grava apenas em `localStorage("marco_zero_integrations_v2")`, **armazenando `instagramToken` em texto puro no `localStorage`** e mantendo `apifyConnected: true` hardcoded, ignorando `routers/integrations.py`.
   - **Novo achado (P1) — Falso sucesso em `/dashboard/configuracoes`:** Em `frontend/app/dashboard/configuracoes/page.tsx:313-343`, quando `PUT /api/business-memory/business-profile` falha (`!res.ok`), é lançado `Error`, pulando o bloco de `localStorage.setItem` (`L318-337`), e o bloco `catch` exibe mensagem verde `"Salvo localmente com sucesso."` mesmo sem ter persistido em nenhum lugar.
6. **Tratamento de erros frágil (P1):** `frontend/lib/api.ts:46-74` faz `await response.json()` antes de verificar `!response.ok` e reexecuta `retries = 3` inclusive em erros `4xx/500`. Em toda a pasta `frontend/`, existem **0 timeouts com `AbortController`** (apenas cancelamento de validação de e-mail em `login/page.tsx:90,343`). Componentes com `fetch` bruto não disparam o evento `marco_zero_billing_suspended` em HTTP `402`.
7. **Órfãos confirmados e código morto em cascata (P1):** Todos os 14 órfãos citados na Auditoria 01 têm 0 referências externas em `frontend/` (e `StrategicMap` tem 0 referências no frontend, aparecendo apenas como modelo Python em `tests/`). Além disso, `JourneyTrail.tsx` (2.180 L) e `ExecutiveOpportunitiesHome.tsx` (295 L) puxam outros **11 componentes filhos que nunca são montados** — totalizando **25 componentes inalcançáveis (18.042 linhas)**, além de `/dashboard/pagina` e `/dashboard/estrategia` serem 100% duplicados.

---

## 2. Verificação Individual dos Achados (Investigações 01 a 07)

### Investigação 01 — Rotas Públicas

- **Veredito:** **Confirmado em código.** (Não validado em runtime por ausência de ambiente isolado.)
- **Arquitetura do bloqueio:**
  - `RootLayout` (`frontend/app/layout.tsx:51-94`, linha `87`) envolve `{children}` com `<TenantProvider>`, atingindo 100% das rotas do App Router.
  - Em `frontend/contexts/TenantContext.tsx:26`, `isLoading` inicia como `true`.
  - No JSX de retorno (`TenantContext.tsx:90-99`), enquanto `isLoading === true`, `TenantProvider` **não renderiza `{children}`**, exibindo uma tela cheia escura `"Sincronizando Motor Lógico..."` (`L91-95`).
  - No `useEffect` (`TenantContext.tsx:30-87`), `isPublicRoute` (`L32-43`) aceita exclusivamente: `/`, `/login`, `/login/sso-callback*`, `/trial`, `/ativar`, `/reset-password` *(rota inexistente em `frontend/app/`)*, `/seguranca`, `/changelog`, `/privacidade` e `/p/*`.
  - Se `!isPublicRoute` e não houver `orion_token` em `sessionStorage` ou `localStorage` (`L51-64`), executa limpeza do token (`L56-59`), `setTenantInfo(null)`, `setIsLoading(false)` e `router.replace("/login")` (`L62`).
- **Verificação individual das 6 rotas-alvo:**

| Rota | Arquivo em `frontend/app` | Em `isPublicRoute`? | Redirect Server-Side (`next.config.ts` / page)? | Efeito no Código (Confirmado em Código) |
|---|---|---|---|---|
| `/raio-x` | `frontend/app/raio-x/page.tsx` | **Não** (`TenantContext.tsx:32-43`) | Não | Suprime `children` durante `isLoading` e redireciona para `/login` na hidratação sem token. |
| `/r/[token]` | `frontend/app/r/[token]/page.tsx` | **Não** (`TenantContext.tsx:32-43`) | Não | Suprime `children` durante `isLoading` e redireciona para `/login` na hidratação sem token. |
| `/aprovacao/[token]` | `frontend/app/aprovacao/[token]/page.tsx` | **Não** (`TenantContext.tsx:32-43`) | Não | Suprime `children` durante `isLoading` e redireciona para `/login` na hidratação sem token. |
| `/mercado` | `frontend/app/mercado/page.tsx` | **Não** (`TenantContext.tsx:32-43`) | Não | Suprime `children` durante `isLoading` e redireciona para `/login` na hidratação sem token. |
| `/mercado/[slug]` | `frontend/app/mercado/[slug]/page.tsx` | **Não** (`TenantContext.tsx:32-43`) | Não | Suprime `children` durante `isLoading` e redireciona para `/login` na hidratação sem token. |
| `/termos` | `frontend/app/termos/page.tsx` | **Não** (`TenantContext.tsx:32-43`) | Não | Como Server Component, recebe HTML SSR inicial, mas na hidratação `TenantProvider` oculta `children` com o preloader e redireciona para `/login`. |

- **Outras rotas públicas omitidas de `isPublicRoute`:**
  - `/checkup`, `/checkup/como-calculamos`, `/orion` e `/teste` também não constam em `isPublicRoute`, porém `frontend/next.config.ts:4-32` define `redirects()` server-side (`permanent: false`) enviando `/checkup`, `/checkup/:path*`, `/orion`, `/teste` e `/privacidade` para `/`.
  - `/privacidade` está em `isPublicRoute` (`TenantContext.tsx:41`), mas também possui regra em `next.config.ts:27-30` redirecionando para `/`.
- **A proteção afeta renderização ou somente navegação?** **Ambos.** Durante `isLoading = true` (`L91-95`), `{children}` sequer é montado na árvore React; após a checagem sem token, dispara `router.replace("/login")` (`L62`).
- **Formas alternativas de acesso:**
  - `/raio-x`: existe versão embutida na página inicial `/` (`InlineMarketXRay` na landing), que está em `isPublicRoute`.
  - `/p/[slug]`: permitido por `pathname.startsWith("/p/")` (`TenantContext.tsx:42`).
  - `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]` e `/termos`: não há rota pública alternativa no cliente (apenas se o navegador possuir um `orion_token` residual ou, no caso SSR `/termos`, com JavaScript desabilitado).

### Investigação 02 — Seletor Global de Clientes

- **Veredito:** **Confirmado em código** com nuance crítica no backend e novo achado grave em `/dashboard/conteudo`.
- **Mecanismo do seletor:** `DashboardLayout` (`frontend/app/dashboard/layout.tsx:19`) envolve o painel com `<ActiveClientProvider>`. O `ActiveClientContext` (`frontend/contexts/ActiveClientContext.tsx:38-88`) consulta `GET /api/instagram/portfolio-profiles`, persiste `marco_zero_active_tenant_id` no `localStorage` e emite o evento customizado `marco_zero_active_client_changed`. O `GlobalClientSelector` (`frontend/components/dashboard/GlobalClientSelector.tsx:10-89`) chama `selectClient(prof.tenant_id)`.
- **Constatação principal:** Apenas `TopBar.tsx`, `BatchProductionView.tsx` (além de `MarcoZeroBipolarView`, `PrismaCompleteHub` e `StudyFormModal`) leem `useActiveClient()`. Os demais componentes listados (`MeuNegocioTabs`, `StrategyHub`, `PrismaStudyPanel`, `ConversionLoopHub`, `configuracoes`, `projetos`, `mapa`, `biblioteca`, `radar`/`ContentScout`, além de `conteudo/page.tsx`) **não** consomem `useActiveClient()` nem escutam `marco_zero_active_client_changed`.
- **Não há vazamento cross-tenant no backend:** Nos componentes que ignoram `ActiveClientContext`, as rotas chamadas no backend (`business_memory.py`, `conversion.py`, `projects.py`, `radar.py`, `central.py`, `client_portal.py`) resolvem o tenant por `Tenant.owner_id == current_user.id` extraído do JWT. Logo, não há exposição de dados de outro dono de conta; o defeito é **dessincronização multi-workspace** (em contas agência/piloto com múltiplos clientes sob o mesmo `owner_id`, trocar o cliente no `TopBar` não muda o contexto da tela, que permanece presa no primeiro tenant `.first()` do usuário).
- **Novo achado crítico ("Split-Brain" em `/dashboard/conteudo`):** `frontend/app/dashboard/conteudo/page.tsx:219,386-403,919` mantém um seletor local paralelo (`selectedTenantId`, alimentado por `/api/studio/agency/workspaces`). Já seu filho `BatchProductionView` (`frontend/components/dashboard/estudio-v3/BatchProductionView.tsx:100,705`) usa `const { activeTenantId } = useActiveClient()` e passa `tenantId={activeTenantId}` para `<OlavoStudioPanel />`. Trocar de cliente no `TopBar` não altera o plano carregado em `/dashboard/conteudo`, e trocar no seletor interno de `/dashboard/conteudo` não altera o `activeTenantId` do `OlavoStudioPanel`.
- *(Ver matriz completa na Seção 6.)*

### Investigação 03 — Permissões e Billing

- **Veredito:** **Parcialmente confirmado com refutação/nuances importantes** sobre `require_feature` e `studio_extras.py`, além de **novo bug confirmado em `AccessContext.is_consulting`**.
- **Comportamento real de `modules/billing/access.py`:**
  1. `require_active_access` (`L298-306`): aceita token opcional (`auto_error=False`; rotas sem token passam direto quando usadas por endpoints públicos), resolve `AccessContext` via banco (com cache em memória `_CACHE_TTL = 20.0`, `L222`) e chama `_check_block(ctx, user)`.
  2. `require_feature(feature)` (`L309-322`): **chama `_check_block(ctx, user)` na linha 317** antes de checar `ctx.has(feature)` (403 `FEATURE_LOCKED`). Portanto, qualquer endpoint decorado com `require_feature(...)` **bloqueia inadimplentes/suspensos (`402`) e usuários `trial` (`403` ou `402` se expirado)** — refutando a hipótese de que `POST /api/prisma/studies` e `POST /api/prisma/studies/delta` estariam desprotegidos contra suspensão.
  3. **Modo Sombra (`BILLING_ENFORCE`) em `L209-210`:** Para `tier == "trial"`, `enforced_block` é sempre `True` quando expirado. Para planos pagos, `enforced_block` só retorna `402` se `BILLING_ENFORCE` estiver ativo no ambiente ou `ent.manual_override == "block"`; caso contrário registra `[BILLING][SHADOW]` em log.
  4. **Bug confirmado em `AccessContext.is_consulting` (`L126-136`):**
     ```python
     return "consultoria_dossiers" in self.features or self.tier in {
         "consultoria", "consultoria_anual", "studio", "annual", "partner", "staff", "legacy",
     }
     ```
     Quando uma conta paga desses tiers é suspensa ou cancelada (`status in BLOCKED_STATUSES`), `build_context` (`L207`) zera `features = frozenset()`, mas `self.tier` continua no conjunto acima, mantendo `is_consulting == True`.
- **Síntese por grupo de roteadores (detalhamento completo na Seção 5):**
  - `consultoria.py`: Não usa `require_active_access` nem `_check_block`. Por causa do bug de `is_consulting`, contas `consultoria_anual`/`partner`/`studio` suspensas ou canceladas continuam acessando `/overview`, `/presentation`, `/eixo/{eixo_id}` e `/meeting`. Além disso, `POST /api/consultoria/sync` (`L301-319`) sequer verifica `is_consulting` (qualquer usuário autenticado executa a sincronização dos dossiês do seu tenant). Endpoints `/admin/*` verificam `access.is_staff` corretamente.
  - `scale.py`: Não usa `require_active_access` nem `require_feature`. `POST /api/scale/partner/workspaces/{tenant_id}/white-label-export` (`L94-114`) não valida se o tier tem `white_label_export` nem se a assinatura está ativa (qualquer autenticado em `trial` ou `suspended` exporta o dossiê do próprio tenant). `GET /api/scale/benchmarks` (`L156-163`) não checa `niche_benchmarks` nem billing. `POST /api/scale/partner/workspaces` (`L61-90`) valida apenas limite numérico do tier em `modules/scale/partner_hub.py:87-93` (não bloqueia suspenso se `current_count < limit`). `POST /api/scale/partner/referrals/track` (`L181-190`) é público sem autenticação.
  - `radar.py`: 10/10 endpoints usam apenas `get_current_user` + `Tenant.owner_id == current_user.id`. Apesar de `ALL_FEATURES` prever `radar_scout`, ela não é verificada em lugar nenhum; inclusive `POST /api/radar/scout/script` (`L311-332`) aciona geração Gemini e `GET /scout` / `GET /feeds` / `POST /opportunities/sync` disparam coletas externas para contas `trial` ou `suspended`.
  - `community.py`: 11/11 endpoints sem `require_active_access` e sem `require_feature("community_write")`. Restringe publicação/exclusão de posts oficiais a `_is_privileged`, mas libera feed, reações, comentários, anúncios e propostas no Market para contas `trial` ou `suspended`.
  - `conversion.py`, `projects.py`, `integrations.py`, `branding.py`: Nenhum possui `require_active_access`, `require_feature` ou `_check_block`. Isolamento de tenant via `owner_id == current_user.id` é respeitado em todos, exceto `POST /api/conversion/true-fans` (`L162`, cálculo stateless sem acesso a banco).
  - `prisma_study.py`: 28 endpoints com `require_active_access` + `_tenant_for` (`resolve_authorized_tenant`); 2 (`POST /studies`, `POST /studies/delta`) com `require_feature("persona_study")` + `_tenant_for`; 2 endpoints de metadados públicos (`GET /schema`, `GET /taxonomy`); e **3 endpoints autenticados sem `require_active_access`** (`GET /taxonomy/pre-study`, `GET /briefing/integrity`, `GET /studies/diff`).
  - `business_memory.py`: Router declara `dependencies=[Depends(require_active_access)]`, porém **13 de 15 endpoints** ignoram `resolve_authorized_tenant` e filtram por `Tenant.owner_id == current_user.id` (apenas `GET/PUT /study-draft` em `L1406,1429` usam `resolve_authorized_tenant`).
  - `studio_plans.py`, `studio_production.py`, `studio_extras.py`: Todos os routers autenticados declaram `require_active_access` e aplicam `resolve_authorized_tenant` ou RBAC interno de `modules/studio/agency.py:110-160` (`require_agency_mode`, `role_for`, `ensure_permission`). Apenas `public_router` (`/api/public/studio/approval/{token}*`) é intencionalmente público via token.

### Investigação 04 — Integrações e Endpoints

- **Veredito:** **Confirmado em código**, com descoberta adicional de credencial salva em texto puro no `localStorage` e falso sucesso em `/dashboard/configuracoes`.
- **Achados confirmados:**
  1. `StrategyHub.tsx:111`: dispara `fetch("${API_URL}/api/funnel/Blueprint")` dentro de `Promise.allSettled`. Em `routers/funnel.py:1-29`, os únicos endpoints existentes são `/diagnostic`, `/track-action`, `/diagnostic/{lead_uuid}` e `/admin/leads` (todos retornando `410 Gone`), e o router inteiro está desligado por padrão em `main.py:328-334` (`ENABLE_LEGACY_ROUTERS=false`). Resultado: **sempre retorna 404** (mesmo se legado fosse ligado, `/Blueprint` não existe).
  2. `StrategyHub.tsx:585`: CTA de upgrade aponta para `https://wa.me/5511999999999?text=...` (número placeholder).
  3. `/dashboard/integracoes` (`frontend/app/dashboard/integracoes/page.tsx`):
     - Inicializa `apifyConnected: true` (`L27`) e exibe `<Badge tone="gold">Conectado</Badge>` estático (`L194`).
     - `handleSaveInstagram` (`L68-85`) simula salvamento com `setTimeout(..., 400)` e escreve apenas em `localStorage.setItem("marco_zero_integrations_v2", ...)` — **sem nenhuma chamada ao backend**.
     - O formulário inclui campo `<input type="password" value={state.instagramToken} ...>` (`L153-161`) que é serializado em **texto puro dentro do `localStorage`** em `L77-80`.
     - Enquanto isso, o router real `routers/integrations.py:24-169` (montado em `main.py:355`, com `GET /api/integrations`, `POST /api/integrations/{provider}/connect` e `DELETE /api/integrations/{provider}/disconnect`) tem **0 chamadores no frontend**.
  4. `/dashboard/configuracoes` (`frontend/app/dashboard/configuracoes/page.tsx:313-343`): em `handleSaveAll`, se `PUT /api/business-memory/business-profile` falha (`!res.ok`), a linha `314` lança exceção antes do bloco `localStorage.setItem` (`L318-337`). O `catch` (`L341-343`) define `setSavedSuccess("Salvo localmente com sucesso.")` **sem ter salvo nem no backend nem no `localStorage`**.
  5. `frontend/lib/api.ts:80-227` (`OrionAPI`): contém ~20 métodos apontando para rotas inexistentes ou desativadas em `main.py:328-334` (`/api/oracle`, `/api/showrunner`, `/api/copy-chief`, `/api/tessera`, `/api/content-forge`, `/api/ai/generate-briefing`, `/api/gamification/dashboard`, `/api/reports/dossier`). Porém, apenas `OrionAPI.getTenants()` (`TenantContext.tsx:75`) é invocado no projeto.

### Investigação 05 — Tratamento de Erros

- **Veredito:** **Confirmado em código.**
- **Comparativo estrutural:**
  - `frontend/components/dashboard/marco-zero/api.ts` (`apiFetch` + `ApiError` + `useApi`): implementa tratamento consistente de `401` (limpa token e redireciona para `/`), `402` (dispara evento `marco_zero_billing_suspended` lido por `BillingGate.tsx:261-267`), parser robusto de `detail` (string, array Pydantic `422`, e objeto estruturado com `missing_labels` e `study_id` para `409`). Não implementa timeout/`AbortController`.
  - `frontend/lib/api.ts` (`fetchAPI`): implementa `401` e `402`, mas executa `const data = await response.json()` **antes** de verificar `if (!response.ok)` (`L46-65`), dentro de um loop com `retries = 3` (`L33,69-74`). Se o servidor responder `500/502/504` em HTML ou corpo vazio, `response.json()` falha com `SyntaxError` e o cliente retenta até erros determinísticos `400/403/422/500`.
  - **Callers reais:** Apenas `StudyFormModal.tsx` (`8` chamadas) e `MeuNegocioTabs.tsx` (`4` chamadas de checklist/complete) e `PrismaStudyPanel.tsx` importam `apiFetch`. A maioria esmagadora das telas (`PrismaCompleteHub.tsx`, `conteudo/page.tsx`, `configuracoes/page.tsx`, `plano/page.tsx`, `projetos/page.tsx`, `comunidade/page.tsx`, `ConversionLoopHub.tsx`, `ConsultoriaHub.tsx`, `StrategyHub.tsx`) chama `fetch()` diretamente, perdendo tratamento padronizado de `401`/`402`/`422`.
  - **Timeouts:** Busca em todo `frontend/` retornou `AbortController` apenas em `frontend/app/login/page.tsx:90,343` (cancelamento de checagem de e-mail em digitação). **Não há `timeout` nem `AbortSignal.timeout` em nenhuma chamada HTTP.**
- *(Ver matriz completa na Seção 8.)*

### Investigação 06 — Redundância e Componentes Órfãos

- **Veredito:** **Confirmado em código**, com descoberta adicional de **11 componentes órfãos transitivos** puxados pelos órfãos diretos.
- **Busca por carregamentos dinâmicos e registries:** Varredura completa por `next/dynamic`, `React.lazy`, `lazy(` e `import(` em `frontend/` encontrou apenas `await import("html2pdf.js")` em `frontend/lib/exportContentPdf.ts:247,317`. Não há registry dinâmico carregando os componentes candidatos.
- **Mapeamento das 4 redundâncias solicitadas:**
  1. **`/dashboard/pagina` vs `/dashboard/estrategia`:** Ambos (`frontend/app/dashboard/pagina/page.tsx:1-14` e `frontend/app/dashboard/estrategia/page.tsx:1-14`) renderizam exclusivamente `<StrategyHub />`. Sobreposição de **100%**.
  2. **`/dashboard/prisma` vs `/dashboard/persona`:** `/dashboard/prisma/page.tsx:1-47` renderiza `<PrismaCompleteHub />` (visão nova em 6 módulos, integrada a `useActiveClient`); `/dashboard/persona/page.tsx:1-159` renderiza `<PrismaStudyPanel />` (visão anterior em 4 frentes, **sem** `useActiveClient`, incluindo um botão `"Abrir Nova Visão 6 Módulos"` em `L85-91` apontando para `/dashboard/prisma`).
  3. **`Meu Negócio` vs `Configurações`:** `MeuNegocioTabs.tsx` (`2.446 L`) e `configuracoes/page.tsx` (`1.526 L`) editam/exibem ambos os dados de `/api/business-memory/business-profile`, perfil do Instagram, taxonomia de nicho e `<PrismaSuggestionsBanner />`, nenhum dos dois usando `useActiveClient`.
  4. **`Estúdio` vs `Plano 30 dias` vs `Projetos`:** Três modelos independentes de plano/execução: `/dashboard/conteudo` (`studio_plans` em 4 horizontes e esteira em lote v3), `/dashboard/plano` (`GET /api/central/plan` em 4 semanas + marcos, UI dark `#0B101E` antiga com `if (!data) return null`) e `/dashboard/projetos` (`GET /api/projects/tasks` Kanban de `ClientMission`).
- **Órfãos confirmados (14 diretos + 11 transitivos = 25 componentes sem caminho de renderização em `app/`):**
  - Os 14 componentes reportados na Auditoria 01 (`CentralDashboard`, `CopywriterChatStage`, `LiveContextDrawer`, `ThreadSidebar`, `ExecutiveOpportunitiesHome`, `CycleRibbon`, `JourneyTrail`, `MissionCenter`, `ResultsPanel`, `SidePanels`, `StrategicMap`, `StrategicXRayPanel`, `ClientOnboarding`, `LinkpageSetup`) têm **0 referências** em `frontend/app/`, `frontend/components/`, `frontend/contexts/` e `frontend/lib/`.
  - **Nota sobre `StrategicMap`:** A string `StrategicMap` aparece em `tests/test_fase5_flow.py` e `tests/test_prisma_s0..s8*.py` exclusivamente como nome do modelo SQLAlchemy Python (`database.models.StrategicMap`), sem qualquer vínculo com `frontend/components/dashboard/marco-zero/StrategicMap.tsx`.
  - **Órfãos transitivos descobertos:** `JourneyTrail.tsx` (`2.180 L`) importa 10 painéis grandes (`DossieVantagemPanel`, `DiscoveryMap`, `ConversionMap`, `TrustPanel`, `OpportunitiesPipeline`, `OfferLabPanel`, `RelationshipCyclePanel`, `AcquisitionExperimentPanel`, `OptimizationHubPanel`, `AnnualRetrospectivePanel`) e `ExecutiveOpportunitiesHome.tsx` (`295 L`) importa `NorthStarAndDiffPanel.tsx` (`152 L`), sendo esses **11 componentes** referenciados exclusivamente por componentes já órfãos em `frontend/`. No total, são **6.650 linhas** nos 14 órfãos diretos + **11.392 linhas** nos 11 órfãos transitivos = **18.042 linhas** de componentes inalcançáveis em `frontend/components/`.
- *(Ver tabelas e classificações completas na Seção 9.)*

### Investigação 07 — Estados de Interface (Prioridade nas 5 Telas-Alvo)

- **Veredito:** **Confirmado em código** em todas as 9 categorias de falha de estado:

| Categoria de Estado | Tela / Arquivo (Confirmado em Código) | Evidência e Comportamento |
|---|---|---|
| **Página vazia silenciosa** | `/dashboard/plano` (`frontend/app/dashboard/plano/page.tsx:22-43`) | Se `GET /api/central/plan` retornar `!res.ok` (ex.: `402`/`404`/`500`) ou falhar na rede, `data` fica `null` e a linha `43` executa `if (!data) return null;` — tela completamente vazia sem mensagem ou retry. |
| **Falha silenciosa (`catch {}` vazio)** | `/dashboard/conteudo` (`conteudo/page.tsx:340,399,557,880`), `/dashboard/meu-negocio` (`MeuNegocioTabs.tsx:414-454,806`), `/dashboard/configuracoes` (`configuracoes/page.tsx:215`), `/dashboard/projetos` (`projetos/page.tsx:106`), `ConversionLoopHub.tsx`, `ConsultoriaHub.tsx` | Chamadas críticas de bootstrap e atualização engolem exceções ou respostas `!res.ok` (ex.: `Promise.allSettled` em `MeuNegocioTabs.tsx:414-451` ignora endpoints rejeitados; `handleAddCustomCalendarDate` e `handleGeneratePlanFromWizard` em `conteudo/page.tsx:582-635` não tratam o bloco `else` de `!res.ok`). |
| **Falso sucesso sem backend** | `/dashboard/configuracoes` (`configuracoes/page.tsx:313-343`) e `/dashboard/integracoes` (`integracoes/page.tsx:68-85`) | Em `configuracoes`, erro HTTP no `PUT` pula o `localStorage.setItem` e o `catch` exibe `"Salvo localmente com sucesso."`. Em `integracoes`, `setTimeout(400)` exibe sucesso sem chamar API. |
| **Dados fictícios de fallback parecem reais** | `/dashboard/configuracoes` (`configuracoes/page.tsx:114-180`) | O estado `profile` inicia pré-preenchido com `INITIAL_PROFILE` (`"Presença Autoral"`, `"R$ 50.000 a R$ 100.000"`, etc.). Se o `GET /business-profile` falhar ou estiver sem token, o formulário exibe dados genéricos como se fossem do cliente. |
| **Loading infinito potencial** | Chamadas `fetch` sem timeout (`StudyFormModal.tsx`, `conteudo/page.tsx`, `PrismaCompleteHub.tsx`, `BillingGate.tsx`) | Nenhuma chamada de rede do painel possui `AbortController` com timeout; em queda silenciosa de TCP/proxy no Render, estados `loading` / `launching` / `saving` aguardam indefinidamente até o browser cancelar. |
| **Ausência de feedback / diálogo nativo** | `/dashboard/configuracoes` (`L353`), `conteudo/page.tsx:582-635` | `configuracoes` usa `window.alert(...)` para validação; ações em lote e de geração de plano em `conteudo/page.tsx` não informam causa do erro se `!res.ok`. |
| **Erro sem recuperação** | `plano/page.tsx:43`, `ContentScout.tsx:104`, `BillingGate.tsx:175` | `plano/page.tsx` não possui botão "Tentar novamente"; `BillingGate` falha silenciosamente no `catch` de `/api/billing/status`, mantendo `billing = null` e liberando a renderização da UI sem dados de plano. |
| **Formulário com campos repetidos** | `/dashboard/configuracoes` vs `MeuNegocioTabs.tsx` vs `StudyFormModal.tsx` | Nome da marca, nicho/subnicho, `@instagram`, dor central, falsa crença, mecanismo único e público-alvo são editáveis em 3 lugares diferentes com persistência híbrida (`ClientBriefing`, `Tenant`, `localStorage`). |
| **Ação destrutiva/irreversível sem confirmação** | `/dashboard/conteudo` (`conteudo/page.tsx` e `BatchProductionView.tsx`), `/dashboard/comunidade`, `/dashboard/projetos` | Varredura por `window.confirm` / `confirm(` retornou `0` ocorrências nos 13 arquivos inspecionados (ex.: geração/regeneração de planos e lote em `conteudo/page.tsx`, envio para revisão/produção em lote em `BatchProductionView.tsx`). *(Obs.: confirmar caso a caso na UI se há modais customizados de confirmação no render JSX de `comunidade/page.tsx` e `AgencyPortfolioView`.)* |
| **Dados antigos após troca de cliente** | `/dashboard/meu-negocio`, `/dashboard/configuracoes`, `/dashboard/conteudo`, `/dashboard/persona`, `/dashboard/estrategia`, `/dashboard/projetos`, `/dashboard/mapa`, `/dashboard/radar` | Ignoram `useActiveClient()`. Além disso, `configuracoes/page.tsx:233,319` lê e grava `localStorage["marco_zero_business_profile_v2"]` sem prefixar por `tenant_id`, contaminando o cache local quando o operador usa contas distintas no mesmo navegador. |

---

## 3. Evidências com Arquivos e Linhas (Índice Consolidado)

- **Investigação 01:** `frontend/app/layout.tsx:87`, `frontend/contexts/TenantContext.tsx:26,32-43,51-64,75,90-106`, `frontend/next.config.ts:4-32`.
- **Investigação 02:** `frontend/app/dashboard/layout.tsx:19`, `frontend/contexts/ActiveClientContext.tsx:31-118`, `frontend/components/dashboard/GlobalClientSelector.tsx:9-127`, `frontend/components/dashboard/TopBar.tsx:35-36,106`, `frontend/components/dashboard/estudio-v3/BatchProductionView.tsx:21,100,703-705`, `frontend/app/dashboard/conteudo/page.tsx:219,386-403,919,1926`, `frontend/components/dashboard/prisma-complete/PrismaCompleteHub.tsx:48,73,139`, `frontend/components/dashboard/marco-zero/StudyFormModal.tsx:274`.
- **Investigação 03:** `modules/billing/access.py:54-67,117-136,167-218,245-259,289-336`, `modules/scale/partner_hub.py:75-115`, `modules/studio/agency.py:110-160`, `routers/community.py:203-643`, `routers/consultoria.py:73-664`, `routers/conversion.py:76-240`, `routers/projects.py:42-298`, `routers/radar.py:54-355`, `routers/scale.py:52-191`, `routers/integrations.py:24-169`, `routers/branding.py:44-82`, `routers/prisma_study.py:155-1155`, `routers/business_memory.py:25,139-1459`, `routers/studio_plans.py:99-270`, `routers/studio_production.py:66-210`, `routers/studio_extras.py:78-646`.
- **Investigação 04:** `main.py:328-375`, `routers/funnel.py:1-29`, `frontend/components/dashboard/marco-zero/StrategyHub.tsx:111,585`, `frontend/app/dashboard/integracoes/page.tsx:23-85,153-162,194`, `frontend/app/dashboard/configuracoes/page.tsx:313-343`, `frontend/lib/api.ts:80-228`.
- **Investigação 05:** `frontend/components/dashboard/marco-zero/api.ts:8-148`, `frontend/lib/api.ts:14-76`, `frontend/components/dashboard/BillingGate.tsx:106-274`, `frontend/app/login/page.tsx:90,343`, `frontend/components/dashboard/marco-zero/StudyFormModal.tsx:294-308`, `frontend/components/dashboard/prisma-complete/PrismaCompleteHub.tsx:133-175`.
- **Investigação 06:** `frontend/app/dashboard/pagina/page.tsx:1-14`, `frontend/app/dashboard/estrategia/page.tsx:1-14`, `frontend/app/dashboard/prisma/page.tsx:1-47`, `frontend/app/dashboard/persona/page.tsx:1-159`, `frontend/lib/exportContentPdf.ts:247,317`, `frontend/components/central/CentralDashboard.tsx` (896 L), `frontend/components/dashboard/ExecutiveOpportunitiesHome.tsx` (295 L), `frontend/components/dashboard/marco-zero/JourneyTrail.tsx` (2.180 L), `frontend/components/onboarding/ClientOnboarding.tsx` (762 L), `frontend/components/onboarding/LinkpageSetup.tsx` (590 L).
- **Investigação 07:** `frontend/app/dashboard/plano/page.tsx:10-43,60`, `frontend/app/dashboard/configuracoes/page.tsx:114-174,233,313-355`, `frontend/app/dashboard/conteudo/page.tsx:340,399,557,582-635,880,919`, `frontend/components/dashboard/marco-zero/MeuNegocioTabs.tsx:414-457,802-875`.

---

## 4. Testes em Runtime Realizados, Quando Possíveis

**Nenhum teste em runtime no navegador foi executado nesta Auditoria 02.**

- **Motivo objetivo (Regras 4, 6, 9 e 10):** O ambiente local disponível (`127.0.0.1:8000` e `localhost:3000`) conecta-se diretamente ao banco de dados Neon PostgreSQL com workspaces e credenciais de clientes reais (incluindo o tenant `#7 Vrtice`). Não há um banco de dados isolado com dados fictícios pré-provisionado para rodar navegação anônima, simular assinaturas suspensas ou interceptar mutações em navegador sem risco ao estado vivo.
- **Consequência metodológica:** Todas as constatações desta entrega estão rigorosamente classificadas como **Confirmado em código** (via leitura direta de arquivos e análise AST), e os comportamentos que dependem de flags de ambiente (`BILLING_ENFORCE`, `ENABLE_LEGACY_ROUTERS`) ou renderização no navegador estão listados nas Seções 11 e 12 para validação em ambiente isolado.

---

## 5. Matriz de Permissões e Billing (13 Roteadores — Endpoint por Endpoint)

> **Notas técnicas da análise interna (`modules/billing/access.py`):**
> - `require_active_access` (`L298`): bloqueia com `402` se `ctx.enforced_block` (`trial` sempre bloqueia ao expirar; planos pagos bloqueiam se `BILLING_ENFORCE=true` ou `manual_override="block"`). Em modo sombra (`BILLING_ENFORCE=false`), loga `[BILLING][SHADOW]`.
> - `require_feature(feat)` (`L309`): chama `_check_block(ctx, user)` (`L317`, aplicando regra `402` idêntica a `require_active_access`) e depois checa a feature do tier (`403 FEATURE_LOCKED`).
> - `resolve_authorized_tenant` (`_tenant_for`): permite acesso ao próprio tenant (`owner_id`), membros convidados ativos (`WorkspaceMember`) e usuários `staff`.

| Roteador | Método & Rota | Autenticação | Autorização / Role | Validação de Tenant | Billing / Plano | Acessível se Suspenso? |
|---|---|---|---|---|---|---|
| `community.py` | `GET /api/community/feed` | `get_current_user` | Autenticado | Não (feed global; filtra `liked_by_me` por `user_id`) | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `POST /api/community/posts` | `get_current_user` | `_is_privileged(current_user)` (403 se não staff/admin/gestor) | Não (autor global) | **Nenhum** (`community_write` ignorada) | **Sim** para staff privilegiado |
| `community.py` | `DELETE /api/community/posts/{post_id}` | `get_current_user` | `_is_privileged(current_user)` (403) | Não | **Nenhum** | **Sim** para staff privilegiado |
| `community.py` | `POST /api/community/posts/{post_id}/react` | `get_current_user` | Autenticado | `user_id` na reação | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `POST /api/community/posts/{post_id}/comments` | `get_current_user` | Autenticado | `user_id` no comentário | **Nenhum** (`community_write` ignorada) | **Sim** (Confirmado) |
| `community.py` | `DELETE /api/community/comments/{comment_id}` | `get_current_user` | Autor do comentário ou `_is_privileged` (403) | `comment.user_id` | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `GET /api/community/market` | `get_current_user` | Autenticado | Filtra propostas próprias por `user_id` | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `POST /api/community/market` | `get_current_user` | Autenticado | `identity["tenant_id"]` por `owner_id` | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `DELETE /api/community/market/{listing_id}` | `get_current_user` | Dono do anúncio ou `_is_privileged` (403) | `listing.user_id` | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `POST /api/community/market/{listing_id}/inquire` | `get_current_user` | Autenticado | `sender_id = current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `community.py` | `PATCH /api/community/market/inquiries/{inquiry_id}` | `get_current_user` | Dono do anúncio ou `_is_privileged` (403) | `inquiry.listing.user_id` | **Nenhum** | **Sim** (Confirmado) |
| `consultoria.py` | `GET /api/consultoria/overview` | `get_current_user` | Autenticado (`is_staff` vê qualquer `tenant_id`) | `_resolve_target_tenant` (`owner_id` ou `is_staff`) | Lê `is_consulting` apenas p/ flag de UI; **não bloqueia** | **Sim** (Confirmado — bug `is_consulting` + sem `_check_block`) |
| `consultoria.py` | `GET /api/consultoria/presentation` | `get_current_user` | `_is_tenant_consulting` ou `is_staff` (403) | `_resolve_target_tenant` (`owner_id` ou `is_staff`) | Checa `is_consulting` **sem `_check_block`** | **Sim** se tier era de consultoria (`access.py:128`) |
| `consultoria.py` | `GET /api/consultoria/eixo/{eixo_id}` | `get_current_user` | `_is_tenant_consulting` ou `is_staff` (403) | `_resolve_target_tenant` (`owner_id` ou `is_staff`) | Checa `is_consulting` **sem `_check_block`** | **Sim** se tier era de consultoria |
| `consultoria.py` | `POST /api/consultoria/meeting` | `get_current_user` | `_is_tenant_consulting` ou `is_staff` (403) | `_resolve_target_tenant` (`payload.tenant_id` / `owner_id`) | Checa `is_consulting` **sem `_check_block`** | **Sim** se tier era de consultoria |
| `consultoria.py` | `POST /api/consultoria/sync` | `get_current_user` | Autenticado (nem `is_consulting` checa!) | `_resolve_target_tenant` (`owner_id` ou `is_staff`) | **Nenhum** | **Sim** (Confirmado para qualquer autenticado) |
| `consultoria.py` | `GET /api/consultoria/admin/clients` | `get_current_user` | `access.is_staff` (403) | Todos os tenants (admin) | N/A (operação staff) | N/A (staff bypass) |
| `consultoria.py` | `POST /api/consultoria/admin/clients/{tenant_id}/grant-consulting` | `get_current_user` | `access.is_staff` (403) | `Tenant.id == tenant_id` | Concede tier/vigência | N/A (staff) |
| `consultoria.py` | `GET /api/consultoria/admin/cohort` | `get_current_user` | `access.is_staff` (403) | Coorte global (admin) | N/A (staff) | N/A (staff) |
| `consultoria.py` | `POST /api/consultoria/admin/cohort/enroll` | `get_current_user` | `access.is_staff` (403) | Cria/reutiliza `Tenant` por e-mail | Provisiona entitlement | N/A (staff) |
| `consultoria.py` | `PATCH /api/consultoria/admin/cohort/{tenant_id}/milestones` | `get_current_user` | `access.is_staff` (403) | `tenant_id` na coorte | N/A (staff) | N/A (staff) |
| `conversion.py` | `GET /api/conversion/proofs` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `POST /api/conversion/proofs` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `PATCH /api/conversion/proofs/{proof_id}` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `DELETE /api/conversion/proofs/{proof_id}` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `POST /api/conversion/true-fans` | `get_current_user` | Autenticado | Não (cálculo puro) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `POST /api/conversion/dm-kit` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `POST /api/conversion/outcomes` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `GET /api/conversion/leaderboard` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `conversion.py` | `GET /api/conversion/weekly-report` | `get_current_user` | Autenticado | `_tenant_for_user` (`owner_id`) | **Nenhum** | **Sim** (Confirmado) |
| `projects.py` | `GET /api/projects/tasks` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `projects.py` | `POST /api/projects/tasks` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `projects.py` | `PATCH /api/projects/tasks/{task_id}` | `get_current_user` | Autenticado | `Tenant.owner_id` + `ClientMission.tenant_id` | **Nenhum** | **Sim** (Confirmado) |
| `projects.py` | `POST /api/projects/tasks/{task_id}/complete` | `get_current_user` | Autenticado | `Tenant.owner_id` + `ClientMission.tenant_id` | **Nenhum** | **Sim** (Confirmado) |
| `radar.py` | `GET /api/radar/opportunities` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** (`radar_scout` ignorada) | **Sim** (Confirmado) |
| `radar.py` | `POST /api/radar/opportunities/sync` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** (`radar_scout` ignorada) | **Sim** (Confirmado) |
| `radar.py` | `POST /api/radar/opportunities/{opportunity_id}/accept` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `radar.py` | `POST /api/radar/opportunities/{opportunity_id}/status` | `get_current_user` | Autenticado | `Tenant.owner_id` + `Opportunity.tenant_id` | **Nenhum** | **Sim** (Confirmado) |
| `radar.py` | `POST /api/radar/sources/manual` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `radar.py` | `GET /api/radar/feeds` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** (`radar_scout` ignorada) | **Sim** (Confirmado) |
| `radar.py` | `GET /api/radar/scout` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** (`radar_scout` ignorada) | **Sim** (Confirmado) |
| `radar.py` | `GET /api/radar/scout/history` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `radar.py` | `POST /api/radar/scout/script` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** (gera com Gemini sem billing guard!) | **Sim** (Confirmado) |
| `radar.py` | `GET /api/radar/summary` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `scale.py` | `GET /api/scale/partner/workspaces` | `get_current_user` | Autenticado | `Tenant.owner_id == user.id` em `partner_hub.py` | Lê `access.tier` apenas p/ cota | **Sim** (Confirmado) |
| `scale.py` | `POST /api/scale/partner/workspaces` | `get_current_user` | Autenticado | Cria com `owner_id=user.id` | Checa apenas `get_workspace_limit(access.tier)` (403 se exceder) | **Sim** se tier pago tiver cota > atual (sem `_check_block`) |
| `scale.py` | `POST /api/scale/partner/workspaces/{tenant_id}/white-label-export` | `get_current_user` | Autenticado | `Tenant.id == tenant_id, owner_id == user.id` | **Nenhum** (não checa `white_label_export`!) | **Sim** (Confirmado, inclusive em `trial`) |
| `scale.py` | `GET /api/scale/pmf/summary` | `get_current_user` | Autenticado | Global agregado | **Nenhum** | **Sim** (Confirmado) |
| `scale.py` | `POST /api/scale/pmf/respond` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `scale.py` | `GET /api/scale/benchmarks` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** (`niche_benchmarks` ignorada) | **Sim** (Confirmado) |
| `scale.py` | `GET /api/scale/partner/referrals` | `get_current_user` | Autenticado | Por `current_user` | **Nenhum** | **Sim** (Confirmado) |
| `scale.py` | `POST /api/scale/partner/referrals/track` | **Público** (sem token) | Público | N/A | N/A (endpoint de clique PLG) | **Sim** (Público) |
| `integrations.py` | `GET /api/integrations` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `integrations.py` | `POST /api/integrations/{provider}/connect` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `integrations.py` | `DELETE /api/integrations/{provider}/disconnect` | `get_current_user` | Autenticado | `Tenant.owner_id == current_user.id` | **Nenhum** | **Sim** (Confirmado) |
| `branding.py` | `GET /api/branding/{tenant_id}` | `get_current_user` | Autenticado | `Tenant.id == tenant_id, owner_id == user.id` (403) | **Nenhum** | **Sim** (Confirmado) |
| `branding.py` | `POST /api/branding/{tenant_id}` | `get_current_user` | Autenticado | `Tenant.id == tenant_id, owner_id == user.id` (403) | **Nenhum** | **Sim** (Confirmado) |
| `prisma_study.py` | `GET /api/prisma/schema` | **Público** | Público | N/A | N/A | **Sim** (Metadado público) |
| `prisma_study.py` | `GET /api/prisma/taxonomy` | **Público** | Público | N/A | N/A | **Sim** (Metadado público) |
| `prisma_study.py` | `GET /api/prisma/taxonomy/pre-study` | `get_current_user` | Autenticado | Não (taxonomia/pré-estudo) | **Nenhum** | **Sim** (Confirmado) |
| `prisma_study.py` | `GET /api/prisma/briefing/integrity` | `get_current_user` | Autenticado | `_tenant_for` (`resolve_authorized_tenant`) | **Nenhum** (sem `require_active_access`) | **Sim** (Confirmado) |
| `prisma_study.py` | `POST /api/prisma/studies` | `get_current_user` | Autenticado | `_tenant_for` (`resolve_authorized_tenant`) | `require_feature("persona_study")` -> `_check_block` (402/403) | **Não** (Bloqueado por `_check_block` quando enforced/trial) |
| `prisma_study.py` | `GET /api/prisma/studies/diff` | `get_current_user` | Autenticado | `_tenant_for` (`resolve_authorized_tenant`) | **Nenhum** (sem `require_active_access`) | **Sim** (Confirmado) |
| `prisma_study.py` | `POST /api/prisma/studies/delta` | `get_current_user` | Autenticado | `_tenant_for` (`resolve_authorized_tenant`) | `require_feature("persona_study")` -> `_check_block` (402/403) | **Não** (Bloqueado por `_check_block` quando enforced/trial) |
| `prisma_study.py` | `POST /api/prisma/annotations/{annotation_id}/review` e `GET /api/prisma/annotations/dataset` | `get_current_user` | `is_staff` / `role` interno + `require_active_access` | `_tenant_for` (`resolve_authorized_tenant`) | `require_active_access` | **Não** (se enforced) |
| `prisma_study.py` | Demais 20 endpoints (`/studies/latest`, `/collectors/health`, `/studies/{study_id}*`, `/deep-dossier/quota`, `/flags`, `/flywheel/*`) | `get_current_user` | Autenticado | `_tenant_for` (`resolve_authorized_tenant`) | `require_active_access` | **Não** (402 quando enforced ou `trial_expired`) |
| `business_memory.py` | `POST /api/business-memory/linkpage-briefing` | `get_current_user` | Autenticado | `Tenant.owner_id == user.id` (**sem `resolve_authorized_tenant`**) | Router `require_active_access` + `require_feature("linkpage")` | **Não** (402/403) |
| `business_memory.py` | `GET /study-draft` e `PUT /study-draft` | `get_current_user` | Autenticado | `resolve_authorized_tenant` | Router `require_active_access` | **Não** (402 quando enforced) |
| `business_memory.py` | Demais 12 endpoints (`GET/PUT ""`, `choose-positioning`, `analytics`, `sync-instagram`, `GET/PUT /business-profile`, `prisma-suggestions*`) | `get_current_user` | Autenticado | `Tenant.owner_id == user.id` (**sem `resolve_authorized_tenant`**) | Router `require_active_access` | **Não** (402 quando enforced) |
| `studio_plans.py` | Todos os 6 endpoints (`/context`, `POST /generate`, `GET ""`, `GET /{plan_id}`, `POST /{plan_id}/derive`, `PATCH /items/{item_id}`) | `get_current_user` | Autenticado | `resolve_authorized_tenant` | Router `require_active_access` | **Não** (402 quando enforced) |
| `studio_production.py` | Todos os 4 endpoints (`GET /plans/{plan_id}/queue`, `POST /batch-generate`, `PATCH /items/{item_id}/draft`, `POST /batch-status`) | `get_current_user` | Autenticado | `resolve_authorized_tenant` | Router `require_active_access` | **Não** (402 quando enforced) |
| `studio_extras.py` | `metrics_router` (3 endpoints: `/dashboard`, `/manual`, `/recalibrate`) | `get_current_user` | Autenticado | `resolve_authorized_tenant` | Router `require_active_access` | **Não** (402 quando enforced) |
| `studio_extras.py` | `approvals_router` (2 endpoints: `POST /send`, `GET /plans/{plan_id}`) | `get_current_user` | Autenticado (checa caps `external_approval_links` em `send`) | `resolve_authorized_tenant` | Router `require_active_access` | **Não** (402 quando enforced) |
| `studio_extras.py` | `public_router` (`GET /{token}`, `POST /{token}/items/{item_id}`) | **Público** (token da aprovação) | Portador do token | Token do `StudioApprovalRequest` | N/A (portal público externo) | **Sim** (Público por design) |
| `studio_extras.py` | `exports_router` (7 endpoints: `/capabilities`, `plan.html`, `dossier.html`, `dossier.pdf`, `evaluation.html`, `monthly-report`, `monthly-report.html`) | `get_current_user` | Autenticado (caps por tier) | `resolve_authorized_tenant` (exceto `/capabilities`) | Router `require_active_access` | **Não** (402 quando enforced) |
| `studio_extras.py` | `agency_router` (`/workspaces`, `/workspaces/{id}/instagram`, `/portfolio`, `/approval-queue*`, `/clients/{id}/team*`, `/templates*`) | `get_current_user` | `_agency_guard` + RBAC (`agency.py:110-160`) | `resolve_authorized_tenant` + `role_for`/`ensure_permission` em `agency.py` | Router `require_active_access` | **Não** (402 quando enforced) |

---

## 6. Matriz de Contexto Multi-Tenant (Seletor Global de Clientes)

| Componente | Usa `ActiveClientContext` | Fonte de `tenant_id` | Reage à troca | Situação |
|---|---|---|---|---|
| `ActiveClientContext.tsx` (`frontend/contexts/ActiveClientContext.tsx`) | Sim (Provider) | `GET /api/instagram/portfolio-profiles` + `localStorage("marco_zero_active_tenant_id")` | Sim (emite `marco_zero_active_client_changed`) | **Operacional** |
| `GlobalClientSelector.tsx` (`frontend/components/dashboard/GlobalClientSelector.tsx`) | Sim (`useActiveClient`) | `ActiveClientContext` (`profiles`, `activeTenantId`) | Sim (chama `selectClient`) | **Operacional** |
| `TopBar.tsx` (`frontend/components/dashboard/TopBar.tsx`) | Sim (`useActiveClient`) | `ActiveClientContext` (`activeClient`) + fallback `localStorage` | Sim | **Operacional** |
| `BatchProductionView.tsx` (`frontend/components/dashboard/estudio-v3/BatchProductionView.tsx`) | Sim (`useActiveClient`, L100) | `activeTenantId` passado ao `OlavoStudioPanel` (L705); fila usa `planId` do pai | **Parcial** (`planId` vem de `conteudo/page.tsx`) | **Dessincronizado com pai ("Split-Brain")** |
| `conteudo/page.tsx` (`frontend/app/dashboard/conteudo/page.tsx`) *(adicional)* | **Não** | Estado local `selectedTenantId` via `GET /api/studio/agency/workspaces` (L219, L386) | Não reage ao `TopBar`; tem seletor próprio (L919) | **Contexto Paralelo / Conflito com `BatchProductionView`** |
| `MeuNegocioTabs.tsx` (`frontend/components/dashboard/marco-zero/MeuNegocioTabs.tsx`) | **Não** | Backend resolve `Tenant.owner_id == current_user.id` via JWT (L416-421) | **Não** | **Preso ao tenant próprio** (sem vazamento cross-tenant) |
| `StrategyHub.tsx` (`frontend/components/dashboard/marco-zero/StrategyHub.tsx`) | **Não** | Backend resolve `Tenant.owner_id == current_user.id` via JWT (L106-110) | **Não** | **Preso ao tenant próprio** (sem vazamento cross-tenant) |
| `PrismaStudyPanel.tsx` (`frontend/components/dashboard/marco-zero/PrismaStudyPanel.tsx`) | **Não** | Endpoints `/api/prisma/studies/latest` sem `?tenant_id=`; backend cai no 1º tenant do usuário | **Não** | **Preso ao tenant próprio** (visão legada `/dashboard/persona`; visão nova `/dashboard/prisma` usa `useActiveClient`) |
| `ConversionLoopHub.tsx` (`frontend/components/dashboard/marco-zero/ConversionLoopHub.tsx`) | **Não** | Backend (`conversion.py`) usa `_tenant_for_user` (`owner_id == current_user.id`) (L86-89) | **Não** | **Preso ao tenant próprio** (sem vazamento cross-tenant) |
| `configuracoes/page.tsx` (`frontend/app/dashboard/configuracoes/page.tsx`) | **Não** | Backend (`business_memory.py`) usa `owner_id` + cache `localStorage` global sem ID (L233, L247) | **Não** | **Preso ao tenant próprio + cache local sem namespace** |
| `projetos/page.tsx` (`frontend/app/dashboard/projetos/page.tsx`) | **Não** | Backend (`projects.py`) usa `Tenant.owner_id == current_user.id` (L98) | **Não** | **Preso ao tenant próprio** (sem vazamento cross-tenant) |
| `mapa/page.tsx` (`frontend/app/dashboard/mapa/page.tsx`) | **Não** | Backend (`central.py`) resolve por `owner_id == current_user.id` | **Não** | **Preso ao tenant próprio** (sem vazamento cross-tenant) |
| `biblioteca/page.tsx` (`frontend/app/dashboard/biblioteca/page.tsx`) | **Não** | Acervo global (`GET /api/library/items`) sem filtro multi-cliente | **Não** (acervo global) | **Aceitável p/ acervo**, mas sem personalização por cliente selecionado |
| `radar/page.tsx` + `ContentScout.tsx` | **Não** | Backend (`radar.py`) usa `Tenant.owner_id == current_user.id` (`ContentScout.tsx:91,134`) | **Não** | **Preso ao tenant próprio** (sem vazamento cross-tenant) |

---

## 7. Chamadas Quebradas, Desativadas, Simulações e Falsos Sucessos

| Arquivo & Linha | Chamada / Ação | Estado Real no Backend / Código | Impacto Confirmado |
|---|---|---|---|
| `frontend/components/dashboard/marco-zero/StrategyHub.tsx:111` | `GET /api/funnel/Blueprint` | Endpoint **inexistente**; `routers/funnel.py` tem apenas 4 rotas `410 Gone` e está desligado (`ENABLE_LEGACY_ROUTERS=false` em `main.py:328-334`) | `404` silencioso em todo carregamento de `/dashboard/pagina` e `/dashboard/estrategia`. |
| `frontend/components/dashboard/marco-zero/StrategyHub.tsx:585` | `href="https://wa.me/5511999999999?..."` | Número de WhatsApp fictício/placeholder | CTA de upgrade para Plano Anual direciona para contato inválido. |
| `frontend/app/dashboard/integracoes/page.tsx:68-85` | `handleSaveInstagram` | Simulação pura com `setTimeout(400)` gravando em `localStorage("marco_zero_integrations_v2")`; nunca chama `POST /api/integrations/...` | Falso sucesso visual + **token `instagramToken` gravado em texto puro no `localStorage`** + perda ao trocar de dispositivo. |
| `frontend/app/dashboard/integracoes/page.tsx:27,194` | Badge `Conectado` do Motor de Oportunidades | `apifyConnected: true` e `<Badge tone="gold">Conectado</Badge>` hardcoded | Exibe status conectado independente do estado real do backend/Apify. |
| `routers/integrations.py:24-169` | `GET /api/integrations`, `POST /{provider}/connect`, `DELETE /{provider}/disconnect` | Montado em `main.py:355` e funcional com modelo `IntegrationStatus` | **Sem consumidor no frontend** (`/dashboard/integracoes` ignora este router). |
| `frontend/app/dashboard/configuracoes/page.tsx:313-343` | `handleSaveAll` (`PUT /api/business-memory/business-profile`) | Lança `Error` se `!res.ok` antes de executar `localStorage.setItem` (`L318`), e o `catch` exibe `"Salvo localmente com sucesso."` | **Falso sucesso total:** se o backend falhar, não salva nem no servidor nem no `localStorage`, mas confirma sucesso em verde ao usuário. |
| `frontend/lib/api.ts:80-227` | `OrionAPI` (`/api/oracle`, `/api/showrunner`, `/api/copy-chief`, `/api/tessera`, `/api/content-forge`, `/api/ai/generate-briefing`, etc.) | Roteadores desativados por padrão em `main.py:328-334` | Apenas `OrionAPI.getTenants()` (`L112`) tem chamador (`TenantContext.tsx:75`); demais métodos apontam para rotas desativadas. |
| `frontend/contexts/TenantContext.tsx:38` | `pathname === "/reset-password"` | Rota inexistente em `frontend/app/` | Regra morta na lista de rotas públicas. |

---

## 8. Tratamento de Erros (Comparativo de Clientes HTTP + Matriz por Status)

### Comparativo Arquitetural
- **`marco-zero/api.ts` (`apiFetch` / `useApi`):** Melhor cliente da base (`401` limpa token e vai para `/`; `402` emite `marco_zero_billing_suspended` lido por `BillingGate`; `409` extrai `studyId`; `422` junta `detail[].msg` e `missing_labels`). Porém é usado em apenas **3 arquivos** (`StudyFormModal.tsx`, `PrismaStudyPanel.tsx` e parcialmente `MeuNegocioTabs.tsx`), e **não possui timeout**.
- **`frontend/lib/api.ts` (`fetchAPI`):** Quase inativo (apenas `TenantContext.tsx` via `OrionAPI.getTenants()`). Contém defeito estrutural na linha `46`: executa `await response.json()` antes de checar `!response.ok`, e faz 3 retentativas (`L33,69-74`) inclusive em erros `4xx/500`.
- **`fetch()` bruto (maioria das telas):** `PrismaCompleteHub.tsx`, `conteudo/page.tsx`, `configuracoes/page.tsx`, `plano/page.tsx`, `projetos/page.tsx`, `comunidade/page.tsx`, `ConversionLoopHub.tsx`, `ConsultoriaHub.tsx`, `StrategyHub.tsx` e `BillingGate.tsx` não compartilham parser de `401`, `402` ou `422`.

### Matriz de Resposta a Erros

| Cenário / HTTP | `marco-zero/api.ts` (`apiFetch`) | `frontend/lib/api.ts` (`fetchAPI`) | Telas com `fetch()` Bruto (Maioria do Dashboard) | Orientação & Recuperação ao Usuário |
|---|---|---|---|---|
| **401 Unauthorized** | Limpa `orion_token` e redireciona `window.location.href = "/"` (`L39-46`). | Limpa `orion_token` e redireciona `window.location.href = "/"` (`L37-44`). | **Não tratado na maioria:** cada componente trata como `!res.ok` genérico ou cai em estado vazio (`plano/page.tsx` retorna `null`; `projetos/page.tsx` deixa lista vazia). | Boa via `apiFetch`; ausente/confusa nas telas de `fetch` bruto. |
| **402 Payment Required** | Dispara evento `marco_zero_billing_suspended` (`L55-67`) -> `BillingGate` abre modal bloqueante (`BillingGate.tsx:261`). | Dispara `marco_zero_billing_suspended` (`L48-61`) se o body for JSON válido e lança `Error`. | **Não dispara `marco_zero_billing_suspended`** (exceto `BillingGate` no boot em `/api/billing/status`). Em `PrismaCompleteHub`, `conteudo` ou `configuracoes`, a tela exibe erro genérico ou silencia sem abrir o paywall. | Quebrada durante a sessão nas telas sem `apiFetch`. |
| **403 Forbidden** | Lança `ApiError` com `detail.message` (se objeto) ou string (`L69-94`). | Tenta `data.detail`, mas sofre até `3` retries desnecessários (`L63-74`). | `ConsultoriaHub` exibe mensagem para não-consultoria; maioria apenas ignora `!res.ok` em `GET` (deixando painel vazio) ou exibe alerta genérico. | Recuperação depende do componente; `useApi` expõe `error` + `reload`. |
| **409 Conflict** | Extrai `studyId` do JSON para `ApiError.studyId` (`L84-86`); `StudyFormModal.tsx:294-305` reconecta ao estudo ativo. | Lança `Error(data.detail)` genérico após 3 retries. | `PrismaCompleteHub.tsx:144-150` recarrega o estudo em andamento e informa ao usuário. Demais telas tratam como falha genérica. | **Bem resolvido no fluxo PRISMA**; não padronizado fora dele. |
| **422 Unprocessable** | Junta array Pydantic `detail[].msg` e `missing_labels` (`L75-83`). | `L64` passa array/objeto bruto no `new Error(data.detail)` (pode virar `[object Object]`), após 3 retries. | `PrismaCompleteHub.tsx:151-173` formata `missing_labels`. Em `conteudo`, `projetos`, `ConversionLoopHub` ou `configuracoes`, frequentemente é engolido ou mostra mensagem vaga. | Compreensível no PRISMA (`StudyFormModal` + `PrismaCompleteHub`); opaca nos demais. |
| **500 Internal Error** | Lança `ApiError` com fallback `"Falha na requisição (500)"`. | Se o proxy/backend devolver HTML ou texto, `await response.json()` (`L46`) lança `SyntaxError`, mascarando o `500` e retentando 3x. | `plano/page.tsx:22-43` renderiza tela vazia (`null`); `conteudo/page.tsx:582-635` ignora `!res.ok`; `configuracoes` dá falso sucesso. | Frequentemente silenciosa ou sem botão de retry. |
| **Timeout** | **Inexistente** (sem `AbortController`/timeout). | **Inexistente** (sem `AbortController`/timeout). | **Inexistente** em toda a interface (`AbortController` existe só em `login/page.tsx:90,343` p/ debounce). | **Sem proteção:** spinner ou botão `saving` pode travar indefinidamente. |
| **Falha de Rede** | Promise rejeita com `TypeError`; `useApi` popula `error`. | Tenta 3x com backoff (`500ms, 1000ms, 1500ms`, `L73`) e depois rejeita. | Blocos `catch {}` vazios em `conteudo/page.tsx` (`4` ocorrências), `MeuNegocioTabs.tsx` (`L452,806`), `configuracoes/page.tsx` (`L215`), `projetos/page.tsx` (`L106`), `integracoes/page.tsx` (`L61`) engolem o erro. | Alta incidência de falhas silenciosas sem mensagem nem botão de recuperação. |

---

## 9. Componentes Efetivamente Órfãos e Redundâncias Funcionais

### 9.1 Redundâncias Funcionais Confirmadas

| Superfícies Comparadas | Relação Confirmada | Classificação |
|---|---|---|
| `/dashboard/pagina` vs `/dashboard/estrategia` | Ambos renderizam exatamente `<StrategyHub />` (`pagina/page.tsx:11`, `estrategia/page.tsx:11`). | **Sobrepostos funcionalmente (100% idênticos)** |
| `/dashboard/prisma` vs `/dashboard/persona` | `/prisma` renderiza `<PrismaCompleteHub />` (6 módulos, usa `useActiveClient`); `/persona` renderiza `<PrismaStudyPanel />` (4 pilares antigos, sem `useActiveClient`, com link `"Abrir Nova Visão 6 Módulos"` em `persona/page.tsx:86`). | **Legado + Sobreposto funcionalmente** |
| `/dashboard/meu-negocio` vs `/dashboard/configuracoes` | `MeuNegocioTabs.tsx` (2.446 L) e `configuracoes/page.tsx` (1.526 L) duplicam perfil `/api/business-memory/business-profile`, taxonomia, Instagram e `<PrismaSuggestionsBanner />`. | **Sobrepostos funcionalmente** |
| `/dashboard/conteudo` vs `/dashboard/plano` vs `/dashboard/projetos` | 3 sistemas distintos de planejamento/execução (`studio_plans` v3 vs `/api/central/plan` vs `/api/projects/tasks`). `/dashboard/plano` ainda usa layout dark `#0B101E` antigo. | **Sobrepostos funcionalmente** (`plano` também parcialmente **Legado**) |

### 9.2 Os 14 Componentes Órfãos Diretos (0 importadores em `frontend/` e `tests/`)

| # | Componente | Linhas | Classificação Formal |
|---|---|---|---|
| 1 | `frontend/components/central/CentralDashboard.tsx` | 896 | **Sem utilização identificada / Legado** |
| 2 | `frontend/components/dashboard/copywriter/CopywriterChatStage.tsx` | 422 | **Legado** (da antiga aba isolada `/dashboard/copywriter`, hoje redirect para `/dashboard/conteudo`) |
| 3 | `frontend/components/dashboard/copywriter/LiveContextDrawer.tsx` | 139 | **Legado** |
| 4 | `frontend/components/dashboard/copywriter/ThreadSidebar.tsx` | 201 | **Legado** |
| 5 | `frontend/components/dashboard/ExecutiveOpportunitiesHome.tsx` | 295 | **Sem utilização identificada / Legado** |
| 6 | `frontend/components/dashboard/marco-zero/CycleRibbon.tsx` | 119 | **Sem utilização identificada / Legado** |
| 7 | `frontend/components/dashboard/marco-zero/JourneyTrail.tsx` | 2.180 | **Legado / Sobreposto** (antiga trilha de 12 meses) |
| 8 | `frontend/components/dashboard/marco-zero/MissionCenter.tsx` | 179 | **Sem utilização identificada / Legado** |
| 9 | `frontend/components/dashboard/marco-zero/ResultsPanel.tsx` | 297 | **Sem utilização identificada / Legado** |
| 10 | `frontend/components/dashboard/marco-zero/SidePanels.tsx` | 140 | **Sem utilização identificada / Legado** |
| 11 | `frontend/components/dashboard/marco-zero/StrategicMap.tsx` | 120 | **Sem utilização identificada / Legado** *(não confundir com `StrategicMap` de `tests/*.py`, que é o modelo ORM Python)* |
| 12 | `frontend/components/dashboard/marco-zero/StrategicXRayPanel.tsx` | 310 | **Sem utilização identificada / Legado** |
| 13 | `frontend/components/onboarding/ClientOnboarding.tsx` | 762 | **Sem utilização identificada / Legado** |
| 14 | `frontend/components/onboarding/LinkpageSetup.tsx` | 590 | **Sem utilização identificada / Legado** |

### 9.3 Novos Órfãos Transitivos Confirmados (Importados APENAS pelos órfãos acima)

| # | Componente | Linhas | Único Importador (Órfão) | Classificação Formal |
|---|---|---|---|---|
| 15 | `frontend/components/dashboard/NorthStarAndDiffPanel.tsx` | 152 | `ExecutiveOpportunitiesHome.tsx:15` | **Sem utilização identificada / Legado** |
| 16 | `frontend/components/dashboard/marco-zero/DiscoveryMap.tsx` | 467 | `JourneyTrail.tsx:41` | **Legado** |
| 17 | `frontend/components/dashboard/marco-zero/ConversionMap.tsx` | 746 | `JourneyTrail.tsx:42` | **Legado** |
| 18 | `frontend/components/dashboard/marco-zero/TrustPanel.tsx` | 827 | `JourneyTrail.tsx:43` | **Legado** |
| 19 | `frontend/components/dashboard/marco-zero/OpportunitiesPipeline.tsx` | 1.357 | `JourneyTrail.tsx:44` | **Legado** |
| 20 | `frontend/components/dashboard/marco-zero/OfferLabPanel.tsx` | 1.071 | `JourneyTrail.tsx:45` | **Legado** |
| 21 | `frontend/components/dashboard/marco-zero/RelationshipCyclePanel.tsx` | 1.185 | `JourneyTrail.tsx:46` | **Legado** |
| 22 | `frontend/components/dashboard/marco-zero/AcquisitionExperimentPanel.tsx` | 1.045 | `JourneyTrail.tsx:47` | **Legado** |
| 23 | `frontend/components/dashboard/marco-zero/OptimizationHubPanel.tsx` | 955 | `JourneyTrail.tsx:48` | **Legado** |
| 24 | `frontend/components/dashboard/marco-zero/AnnualRetrospectivePanel.tsx` | 1.112 | `JourneyTrail.tsx:49` | **Legado** |
| 25 | `frontend/components/dashboard/marco-zero/DossieVantagemPanel.tsx` | 2.475 | `JourneyTrail.tsx:40` *(único importador encontrado em `frontend/`)* | **Legado** |

- **Estado de `useTenant` e `OrionAPI`:** `useTenant` (`TenantContext.tsx:103`) possui **0 importadores** em todo o projeto (**Sem utilização identificada**). `OrionAPI` (`lib/api.ts:80`) possui **1 único método em utilização** (`OrionAPI.getTenants()` em `TenantContext.tsx:75`); os outros ~19 métodos não têm chamadores.

---

## 10. Riscos Confirmados (Classificados)

- **P0 — Bloqueio de 6 rotas públicas pelo `TenantContext`:** Visitantes sem token em `/raio-x`, `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]` e `/termos` são interceptados por `TenantProvider` e redirecionados para `/login`, inviabilizando o fluxo de aprovação externa sem login e as páginas públicas de aquisição/pesquisa.
- **P0 — Bug em `AccessContext.is_consulting` + ausência de guarda de billing em `consultoria.py`:** Clientes de consultoria com status `suspended` ou `canceled` retêm `is_consulting == True` (`access.py:126-136`) e continuam acessando slides, dossiês e agendamento; `POST /api/consultoria/sync` ainda permite acesso a qualquer usuário autenticado sem checar `is_consulting`.
- **P0 — Recursos pagos acessíveis por contas `trial` ou `suspended` sem billing guard:** `radar.py` (coletas externas e geração Gemini em `/scout/script`), `scale.py` (`white-label-export` e `benchmarks`), `community.py` (`feed`, comentários, Market), `conversion.py`, `projects.py`, `integrations.py` e `branding.py` não aplicam `require_active_access` nem `_check_block`.
- **P1 — Split-Brain multi-cliente em `/dashboard/conteudo` e dessincronização global em 9 telas:** `conteudo/page.tsx` usa `selectedTenantId` próprio enquanto `BatchProductionView` usa `useActiveClient().activeTenantId`, podendo enviar o `tenantId` errado para o `OlavoStudioPanel`; outras 9 telas do painel ignoram `ActiveClientContext` e ficam presas ao primeiro tenant do usuário.
- **P1 — Credencial em texto puro no `localStorage` + falso sucesso em `/dashboard/integracoes` e `/dashboard/configuracoes`:** `integracoes/page.tsx` grava `instagramToken` sem criptografia no `localStorage` via mock `setTimeout(400)` e mantém `routers/integrations.py` ocioso; `configuracoes/page.tsx:313-343` afirma `"Salvo localmente com sucesso."` mesmo quando o `PUT` falha antes de gravar o `localStorage`.
- **P1 — Endpoint quebrado + placeholder em `StrategyHub.tsx`:** `GET /api/funnel/Blueprint` retorna `404` constante e CTA usa `wa.me/5511999999999`.
- **P1 — Telas brancas, `catch {}` silenciosos e ausência total de timeout HTTP:** `plano/page.tsx` retorna `null` em erro; `api.ts` (`lib/api.ts:46`) quebra em respostas não-JSON; `fetch` bruto pula o Paywall `402` do `BillingGate`.
- **P2 — Peso de manutenção com 18.042 linhas de componentes órfãos + 4 áreas duplicadas:** 25 componentes inalcançáveis (14 diretos + 11 transitivos) e 4 rotas/hubs sobrepostos aumentam o risco de edições em código morto durante qualquer redesign.

---

## 11. Hipóteses Não Confirmadas / Nuanceadas / Refutadas

1. **Refutada — Suspeita de vazamento cross-tenant pela ausência de `useActiveClient` nas 9 telas:** A inspeção dos endpoints consumidos por `MeuNegocioTabs`, `StrategyHub`, `ConversionLoopHub`, `configuracoes`, `projetos`, `mapa`, `radar` e `PrismaStudyPanel` comprovou que o backend resolve o tenant via `Tenant.owner_id == current_user.id` no JWT. Não há exposição de dados de outros usuários — o defeito confirmado é usabilidade/consistência multi-workspace na mesma conta.
2. **Refutada/Nuanceada — Suspeita de `POST /api/prisma/studies` e `/delta` desprotegidos contra assinatura suspensa:** Embora esses dois endpoints não usem `Depends(require_active_access)`, ambos usam `Depends(require_feature("persona_study"))`, e `require_feature` (`modules/billing/access.py:317`) chama internamente `_check_block(ctx, user)`. Logo, estão protegidos de forma equivalente.
3. **Nuanceada — Ausência de `resolve_authorized_tenant` em `studio_extras.py` (`agency_router`):** Embora vários decorators em `agency_router` não chamem `resolve_authorized_tenant`, as funções chamadas em `modules/studio/agency.py` executam `require_agency_mode`, `role_for` e `ensure_permission`, mitigando acessos indevidos dentro da camada de serviço. Já em `business_memory.py`, a ausência de `resolve_authorized_tenant` em 13 de 15 rotas não é vazamento, mas sim bloqueio operacional que impede acesso multi-cliente de staff/agência.
4. **Não confirmada em runtime — Comportamento efetivo de bloqueio `402` em produção:** Depende da variável de ambiente `BILLING_ENFORCE` (`modules/billing/access.py:210`). Em modo sombra (`false`), apenas `trial_expired` bloqueia de fato (`enforced_block=True`).
5. **Não confirmada em runtime — Renderização SSR flash antes do redirect em `/termos` e comportamento de cache/cookies Clerk em sessão anônima:** Exige validação em browser isolado.

---

## 12. Limitações e Próximas Verificações

- **Limitações desta auditoria:**
  - Não foi possível executar testes automatizados ou de navegador contra servidores ativos devido ao acoplamento do ambiente local com o banco Neon PostgreSQL de produção (Regra 6 e Regra 10).
  - Não foram lidas variáveis `.env` reais (Regra 7), mantendo como variável operacional a confirmação de `BILLING_ENFORCE` e `ENABLE_LEGACY_ROUTERS` nos ambientes de staging/produção.
  - Em `comunidade/page.tsx` e `AgencyPortfolioView`, a ausência de `window.confirm` foi confirmada estaticamente; confirmações visuais via modais customizados em cada botão destrutivo podem ser checadas na etapa de inspeção visual.
- **Próximas verificações recomendadas (em ambiente isolado / Stage 3):**
  1. Subir instância local apontando para **banco de teste isolado e vazio/fictício** (nunca produção) e validar em contexto anônimo todas as 6 rotas públicas (`/raio-x`, `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]`, `/termos`).
  2. Testar em runtime isolado um usuário com `tier="consultoria_anual"` e `billing_status="suspended"` (com `BILLING_ENFORCE=true`) para confirmar o bypass prático de `consultoria.py`, `scale.py`, `radar.py` e `community.py`.
  3. Inspecionar visualmente em ambiente isolado a troca de cliente entre `GlobalClientSelector` (`TopBar`) e o seletor interno de `/dashboard/conteudo` (`BatchProductionView` + `OlavoStudioPanel`), além dos estados vazios de `/dashboard/plano` e `/dashboard/integracoes`.
