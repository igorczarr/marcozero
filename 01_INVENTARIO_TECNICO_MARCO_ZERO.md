# 01 — Inventário Técnico e Arquitetural · Marco Zero (VRTICE / `orion-social-suite`)

> **Etapa da Auditoria:** Etapa 1 — Levantamento Estrutural Estático (Somente Leitura)  
> **Data de Referência:** 2026-12-12  
> **Escopo:** Inventário de repositório, rotas Next.js App Router, componentes, providers/contexts, integrações REST, mapa de navegação, mapa funcional, riscos P0/P1/P2 e lacunas para inspeção visual.  
> **Nota Metodológica:** Este documento registra exclusivamente fatos observados diretamente no código-fonte e na árvore Git. Presença de rota ou endpoint **não** equivale a funcionamento comprovado em execução; constatações confirmadas em código são separadas de hipóteses.

---

## 1. Identificação e Estado do Repositório

### 1.1 Metadados Git (Somente Leitura)
- **Branch atual:** `main`
- **Commit `HEAD`:** `9ec6038103579df4d73f4c6857e87edcac112420` (`2026-12-12 21:34:03 -0300` — `fix(avatar): hash de versao deterministico, proxy no-store e re-sync no TopBar`)
- **Total de entradas em `git status --short`:** **653** itens pendentes no diretório de trabalho (todos fora do código de produção commitado, concentrados em dados locais, caches, scripts auxiliares e configuração do agente):
  - `557` deleções locais não commitadas em `data/` (`D data/...`)
  - `63` arquivos não rastreados em `storage/` (`?? storage/...`)
  - `8` deleções em `storage/` (`D storage/...`)
  - `6` arquivos não rastreados em `scripts/` (`?? scripts/...`)
  - `6` arquivos não rastreados em `data/` (`?? data/...`)
  - `4` modificações em `storage/` (`M storage/...`)
  - `2` em `scratch/`, `1` em `backup/`
  - `6` arquivos de governança/workspace na raiz (`AGENTS.md`, `.agents/`, `.agent/`, `.antigravityignore`, `BOAS_PRATICAS_ANTIGRAVITY.md`, `BOAS_PRATICAS_ANTIGRAVITY - Copia.md`).
- **Risco operacional do `git status`:** A existência de 557 deleções não commitadas em `data/` significa que qualquer `git add -A` acidental removeria dados rastreados historicamente no repositório.

### 1.2 Estrutura Geral (Frontend & Backend)

| Camada | Diretório / Arquivo | Composição Observada |
|---|---|---|
| **Frontend (`frontend/`)** | `frontend/app/` | 44 arquivos: **39 `page.tsx`**, **1 `route.ts`** (`api/diagnostic`), **2 `layout.tsx`** (`app/layout.tsx`, `app/dashboard/layout.tsx`), `globals.css` (412 L), `icon.png`. **Ausência** de `middleware.ts`, `loading.tsx`, `error.tsx`, `global-error.tsx` e `not-found.tsx`. |
| | `frontend/components/` | Subpastas `dashboard/` (com `marco-zero/`, `prisma-complete/`, `estudio-v3/`, `copywriter/`), `landing/`, `linkpage/`, `central/`, `onboarding/`. |
| | `frontend/contexts/` | `ActiveClientContext.tsx` (118 L) e `TenantContext.tsx` (107 L). |
| | `frontend/lib/` | `api.ts` (186 L), `avatar.ts` (42 L), `dailyQuotes.ts` (247 L), `exportContentPdf.ts` (332 L), `gtm.ts` (53 L), `swipe-manifest.ts` (7 L). |
| | `frontend/src/components/` | `DynamicTitleWatcher.tsx` (63 L), `funnel/ScoreGauge.tsx` (89 L), `funnel/VrticePreloader.tsx` (137 L). |
| **Backend (Raiz Python)** | Entrada & Workers | `main.py` (395 L / 21.337 bytes), `queue_worker.py` (4.546 bytes), `scheduler.py` (8.135 bytes), `alembic.ini` + `alembic/`. |
| | `api/` | `dependencies.py`, `schemas.py`, `utils.py`, `__init__.py`. |
| | `database/` | 12 módulos Python (`models.py`, `marco_zero_models.py`, `studio_v3_models.py`, `copywriter_models.py`, `billing_models.py`, `checkup_models.py`, `cost_models.py`, `growth_models.py`, `mission_models.py`, `connection.py`, `repository.py`, `alter_db.py`). |
| | `routers/` | **41 arquivos de roteamento FastAPI** (~399 endpoints declarados via decorators). |
| | `modules/` | **36 subpacotes** de domínio (`prisma_engine/` 35 `.py`, `persona_engine/` 27 `.py`, `workers/` 25 `.py`, `generation/` 22 `.py`, `swipefile/` 19 `.py`, `studio/` 13 `.py`, `prisma_ml/` 12 `.py`, `exports/` 10 `.py`, `scrapers/` 10 `.py`, `campaign_engine/` 9 `.py`, `billing/` 8 `.py`, `content_forge/` 8 `.py`, `prisma_intel/` 8 `.py`, `central/` 7 `.py`, `copywriter_agent/` 6 `.py`, `triangulation/` 6 `.py`, etc.). |
| | `tests/` | **47 arquivos `test_*.py`** + `conftest.py`. |

### 1.3 Frameworks e Versões Declaradas
- **Frontend (`frontend/package.json:11-31`):**
  - Runtime: `next@16.1.6`, `react@19.2.3`, `react-dom@19.2.3`, `@clerk/nextjs@^7.10.9`, `framer-motion@^12.38.0`, `lucide-react@^0.575.0`, `react-markdown@^10.1.0`, `html2pdf.js@^0.14.0`.
  - DevDependencies: `tailwindcss@^4.2.2`, `@tailwindcss/postcss@^4`, `autoprefixer@^10.4.27`, `postcss@^8.5.8`, `typescript@^5`, `@types/node@^20`, `@types/react@^19`, `@types/react-dom@^19`, `eslint@^9`, `eslint-config-next@16.1.6`.
- **Backend (`requirements.txt:1-57`):**
  - API & Servidor: `fastapi>=0.115.0`, `uvicorn>=0.30.6`, `gunicorn>=22.0.0`, `pydantic>=2.9.0`, `pydantic-settings>=2.5.0`.
  - Banco & Migrações: `SQLAlchemy>=2.0.30`, `psycopg2-binary>=2.9.9`, `alembic>=1.13.1`.
  - Segurança: `python-jose[cryptography]>=3.3.0`, `passlib[bcrypt]>=1.7.4`, `bcrypt>=4.0.1`, `pyotp>=2.9.0`, `qrcode>=7.4.2`, `cryptography>=42.0.0`.
  - IA, Lake & Vetores: `openai>=1.14.0`, `google-generativeai>=0.8.0`, `groq>=0.4.2`, `duckdb>=1.1.0`, `pyarrow>=15.0.0`, `chromadb>=0.4.24`, `scikit-learn>=1.4.0`, `pandas>=2.2.0`, `numpy>=1.26.0`.
  - Coleta, PDF & E-mail: `apify-client>=1.7.0`, `instaloader>=4.11`, `browser-cookie3>=0.19.1`, `youtube-transcript-api>=0.6.2`, `youtube-comment-downloader>=0.1.76`, `ddgs>=9.0.0`, `pytrends>=4.9.2`, `yt-dlp>=2024.1.0`, `pymupdf>=1.24.0`, `fpdf2>=2.7.0`, `Pillow>=10.0.0`, `resend>=2.0.0`, `APScheduler>=3.10.4`.
- **Divergência `pyproject.toml` vs `requirements.txt` (`pyproject.toml:10-34`):**
  - `pyproject.toml` declara `requires-python = ">=3.9"`, inclui `celery` e `redis` (não listados em `requirements.txt`), e omite `duckdb`, `pyarrow`, `chromadb`, `apify-client`, `fpdf2`, `scikit-learn`, `resend`, `google-generativeai`.
  - **Constatado:** Nenhum dos dois arquivos declara `playwright`, embora módulos em `modules/exports/` utilizem Playwright Chromium com fallback para `fpdf2`.

### 1.4 Scripts Disponíveis (Não Executados)
- **Frontend (`frontend/package.json:5-10`):**
  - `npm run dev` -> `next dev --webpack`
  - `npm run build` -> `next build --webpack`
  - `npm run start` -> `next start`
  - `npm run lint` -> `eslint`
- **Backend & Testes (`pyproject.toml:40-54`, raiz):**
  - API: `uvicorn main:app` (`main.py`)
  - Testes: `pytest` (configurado com `testpaths = ["tests"]` e `norecursedirs = [".git", ".venv", "venv", "node_modules", "frontend", "backup", "archive", "scratch", "storage", "data", "Galeria"]`)
  - Workers auxiliares: `queue_worker.py` (iniciado como subprocesso em `main.py:235-241`), `scheduler.py` (chamada em thread comentada em `main.py:218`).

---

## 2. Inventário Completo de Rotas (`frontend/app`) & Comparação com Relatório Anterior

### 2.1 Discrepância frente ao Relatório Anterior
O relatório anterior contabilizou **39 rotas** considerando apenas arquivos `page.tsx`. A inspeção direta de `frontend/app/` constata **40 pontos de roteamento Next.js**:
- **39 rotas de página (`page.tsx`)**
- **1 Route Handler API no Next.js (`frontend/app/api/diagnostic/route.ts` -> `/api/diagnostic`)**, que responde `410 Gone` em `GET` e `POST`.
- Além de 2 layouts (`app/layout.tsx`, `app/dashboard/layout.tsx`), `globals.css` e `icon.png`.

### 2.2 Classificação das 40 Rotas

> **Legenda `TenantContext` (`frontend/contexts/TenantContext.tsx:32-47`):** indica se a rota está explicitamente listada em `isPublicRoute`. Rotas **não** listadas em `isPublicRoute` acionam checagem de `orion_token` no cliente e redirecionam via `router.replace("/login")` quando o usuário não está autenticado (`TenantContext.tsx:55-64`).

| # | Rota | Arquivo (`frontend/app/...`) | Tipo | Classificação | Layout Herdado | `isPublicRoute` no `TenantContext` |
|---|---|---|---|---|---|---|
| 1 | `/` | `page.tsx` (1.945 L) | Client | Pública (Landing PLG) | `RootLayout` | **Sim** (`pathname === "/"`) |
| 2 | `/raio-x` | `raio-x/page.tsx` (116 L) | Client | Pública (Aquisição PLG) | `RootLayout` | **NÃO (Bloqueada sem login!)** |
| 3 | `/r/[token]` | `r/[token]/page.tsx` (356 L) | Client | Pública Dinâmica (Relatório) | `RootLayout` | **NÃO (Bloqueada sem login!)** |
| 4 | `/mercado` | `mercado/page.tsx` (104 L) | Client | Pública (Hub SEO Research) | `RootLayout` | **NÃO (Bloqueada sem login!)** |
| 5 | `/mercado/[slug]` | `mercado/[slug]/page.tsx` (201 L) | Client | Pública Dinâmica (Estudo SEO) | `RootLayout` | **NÃO (Bloqueada sem login!)** |
| 6 | `/p/[slug]` | `p/[slug]/page.tsx` (29 L) | Server | Pública Dinâmica (Linkpage) | `RootLayout` | **Sim** (`startsWith("/p/")`) |
| 7 | `/aprovacao/[token]` | `aprovacao/[token]/page.tsx` (387 L) | Client | Pública Dinâmica (Aprovação) | `RootLayout` | **NÃO (Bloqueada sem login!)** |
| 8 | `/trial` | `trial/page.tsx` (395 L) | Client | Pública (Trial/Checkout) | `RootLayout` | **Sim** (`pathname === "/trial"`) |
| 9 | `/ativar` | `ativar/page.tsx` (211 L) | Client | Pública (Ativação Token) | `RootLayout` | **Sim** (`pathname === "/ativar"`) |
| 10 | `/login` | `login/page.tsx` (1.879 L) | Client | Pública (Auth / 2FA) | `RootLayout` | **Sim** (`pathname === "/login"`) |
| 11 | `/login/sso-callback` | `login/sso-callback/page.tsx` (47 L) | Client | Pública (OAuth Callback) | `RootLayout` | **Sim** (`startsWith("/login/sso-callback")`) |
| 12 | `/termos` | `termos/page.tsx` (121 L) | Server | Pública (Jurídico) | `RootLayout` | **NÃO (Bloqueada sem login!)** |
| 13 | `/seguranca` | `seguranca/page.tsx` (106 L) | Server | Pública (Institucional/LGPD) | `RootLayout` | **Sim** (`pathname === "/seguranca"`) |
| 14 | `/changelog` | `changelog/page.tsx` (125 L) | Server | Pública (Changelog) | `RootLayout` | **Sim** (`pathname === "/changelog"`) |
| 15 | `/checkup` | `checkup/page.tsx` (4 L) | Server | Redirect Legado (`-> /`) | `RootLayout` | Redirect server-side |
| 16 | `/checkup/como-calculamos` | `checkup/como-calculamos/page.tsx` (4 L) | Server | Redirect Legado (`-> /`) | `RootLayout` | Redirect server-side |
| 17 | `/orion` | `orion/page.tsx` (4 L) | Server | Redirect Legado (`-> /`) | `RootLayout` | Redirect server-side |
| 18 | `/privacidade` | `privacidade/page.tsx` (4 L) | Server | Redirect Legado (`-> /`) | `RootLayout` | **Sim** (e redirect server) |
| 19 | `/teste` | `teste/page.tsx` (4 L) | Server | Redirect Legado (`-> /`) | `RootLayout` | Redirect server-side |
| 20 | `/api/diagnostic` | `api/diagnostic/route.ts` (13 L) | Route Handler | API Legada (`410 Gone`) | N/A | N/A (`GET`/`POST` -> 410) |
| 21 | `/dashboard` | `dashboard/page.tsx` (5 L) | Client | Autenticada (Pilar 1) | `Root` + `Dashboard` | Requer token |
| 22 | `/dashboard/prisma` | `dashboard/prisma/page.tsx` (43 L) | Client | Autenticada (Pilar 2) | `Root` + `Dashboard` | Requer token |
| 23 | `/dashboard/meu-negocio` | `dashboard/meu-negocio/page.tsx` (13 L) | Server | Autenticada (Pilar 2) | `Root` + `Dashboard` | Requer token (no layout) |
| 24 | `/dashboard/pagina` | `dashboard/pagina/page.tsx` (12 L) | Server | Autenticada (Pilar 2) | `Root` + `Dashboard` | Requer token (no layout) |
| 25 | `/dashboard/persona` | `dashboard/persona/page.tsx` (150 L) | Client | Autenticada (Legada/Técnica PRISMA) | `Root` + `Dashboard` | Requer token |
| 26 | `/dashboard/estrategia` | `dashboard/estrategia/page.tsx` (12 L) | Server | Autenticada (Compatibilidade) | `Root` + `Dashboard` | Requer token |
| 27 | `/dashboard/radar` | `dashboard/radar/page.tsx` (58 L) | Client | Autenticada (Satélite Radar) | `Root` + `Dashboard` | Requer token |
| 28 | `/dashboard/conteudo` | `dashboard/conteudo/page.tsx` (1.849 L) | Client | Autenticada (Pilar 3 — Estúdio v3) | `Root` + `Dashboard` | Requer token |
| 29 | `/dashboard/biblioteca` | `dashboard/biblioteca/page.tsx` (1.247 L) | Client | Autenticada (Pilar 3 — Swipe File) | `Root` + `Dashboard` | Requer token |
| 30 | `/dashboard/projetos` | `dashboard/projetos/page.tsx` (788 L) | Client | Autenticada (Pilar 3 — Kanban) | `Root` + `Dashboard` | Requer token |
| 31 | `/dashboard/copywriter` | `dashboard/copywriter/page.tsx` (14 L) | Client | Redirect Autenticado (`-> /dashboard/conteudo`) | `Root` + `Dashboard` | Requer token |
| 32 | `/dashboard/plano` | `dashboard/plano/page.tsx` (150 L) | Client | Autenticada (Legada Central 30d) | `Root` + `Dashboard` | Requer token |
| 33 | `/dashboard/mapa` | `dashboard/mapa/page.tsx` (513 L) | Client | Autenticada (Mapa Estratégico) | `Root` + `Dashboard` | Requer token |
| 34 | `/dashboard/resultados` | `dashboard/resultados/page.tsx` (13 L) | Server | Autenticada (Pilar 4) | `Root` + `Dashboard` | Requer token |
| 35 | `/dashboard/consultoria` | `dashboard/consultoria/page.tsx` (14 L) | Server | Autenticada (Pilar 4 + Admin Staff) | `Root` + `Dashboard` | Requer token |
| 36 | `/dashboard/comunidade` | `dashboard/comunidade/page.tsx` (1.478 L) | Client | Autenticada (Pilar 4) | `Root` + `Dashboard` | Requer token |
| 37 | `/dashboard/partner` | `dashboard/partner/page.tsx` (13 L) | Server | Autenticada (Partner/Agência) | `Root` + `Dashboard` | Requer token |
| 38 | `/dashboard/configuracoes` | `dashboard/configuracoes/page.tsx` (1.424 L) | Client | Autenticada (Cadastro/Config) | `Root` + `Dashboard` | Requer token |
| 39 | `/dashboard/integracoes` | `dashboard/integracoes/page.tsx` (206 L) | Client | Autenticada (Integração Mock) | `Root` + `Dashboard` | Requer token |
| 40 | `/dashboard/comunicacao` | `dashboard/comunicacao/page.tsx` (320 L) | Client | Autenticada (Chat/Tickets) | `Root` + `Dashboard` | Requer token |

---

## 3. Matriz Completa: Rota → Componente → Estados → Endpoint → Permissões/Billing

### 3.1 Providers Globais Herdados
- **`RootLayout` (`frontend/app/layout.tsx:51-95`):** envolve todas as 39 páginas em `ClerkProvider` -> `TenantProvider` + `DynamicTitleWatcher` + scripts Google Tag Manager (`G-THWRY46SCN`).
- **`DashboardLayout` (`frontend/app/dashboard/layout.tsx:11-42`):** envolve todas as 20 rotas `/dashboard/*` em `MarcoZeroThemeProvider` -> `BillingGateProvider` -> `ActiveClientProvider`, renderizando `TopBar`, `SubNavPills`, `<main>`, `BottomNavDock` e `SupportChatWidget`.

### 3.2 Bloco Público, Aquisição PLG, Auth e Redirects (Rotas 1–20)

| Rota | Componentes / Modais / Forms | Hooks & Estados de UI | Endpoints, Métodos & Router Backend | Permissões / Billing / Tratamento |
|---|---|---|---|---|
| `/` | `XRayDemoCard`, `AntigravityAmbientCanvas`, `RealTimeViewsSimulator`, `InlineMarketXRay` (inclui `<form>` / CTA) | Estado local de planos e componentes embutidos | `GET /api/billing/plans` (`billing.py`); via filhos: `POST /api/public/simulate-views` (`public_simulator.py`), endpoints `/api/public/market-xray/*` (`market_xray.py`) | Pública (`isPublicRoute=true`). `billing.py` e `market_xray.py` têm rotas públicas, porém `public_simulator.py` possui `get_current_user` detectado no arquivo (verificar rotas individuais). |
| `/raio-x` | `InlineMarketXRay` (`frontend/components/landing/InlineMarketXRay.tsx`, 1.115 L) | `useSearchParams`; estados de formulário, polling de job (`/jobs/{id}`), erro e preview de relatório | `GET /api/public/market-xray/segments`, `POST /api/public/market-xray`, `POST /api/public/market-xray/jobs`, `GET /api/public/market-xray/jobs/{id}`, `GET /api/public/market-xray/{token}` (`routers/market_xray.py`) | **Risco P0:** omitida de `isPublicRoute` em `TenantContext.tsx:32-43`. No backend, `market_xray.py` mistura rotas públicas e rotas autenticadas (`get_current_user`). |
| `/r/[token]` | Renderização própria (`r/[token]/page.tsx`) | `useParams`; `loading`, `error`, `report` | `GET /api/public/reports/{token}` (`public_reports.py`); também referencia `/api/public/market-xray/{token}` | **Risco P0:** omitida de `isPublicRoute` em `TenantContext.tsx:32-43`. White-label via `hide_platform_branding` e `agency_brand_name`. |
| `/mercado` | Renderização própria (`mercado/page.tsx`) | Lista de segmentos (`loading`/erro) | `GET /api/public/research/segments` (`public_research.py`) | **Risco P0:** omitida de `isPublicRoute` em `TenantContext.tsx:32-43`. Backend `public_research.py` sem auth. |
| `/mercado/[slug]` | Renderização própria (`mercado/[slug]/page.tsx`) | `useParams`; `loading`, `error`, `report` + bloco k-anonimato LGPD | `GET /api/public/research/segments/{slug}` (`public_research.py`) | **Risco P0:** omitida de `isPublicRoute` em `TenantContext.tsx:32-43`. |
| `/p/[slug]` | `LinkpageClassic` (`frontend/components/linkpage/LinkpageClassic.tsx`) | Server Component (`revalidate: 60`); `notFound()` se `!data` | `GET /api/client-portal/public/linkpage/{slug}` (`client_portal.py`) | `isPublicRoute=true` (`startsWith("/p/")`). Avatar passa por `getSafeAvatarUrl` (`LinkpageClassic.tsx:144`). |
| `/aprovacao/[token]` | Renderização própria (`aprovacao/[token]/page.tsx`) | `useParams`; `loading`, `errorMsg`, `submittingId`, `itemErrors`, `commentsByItem` | `GET /api/public/studio/approval/{token}`, `POST /api/public/studio/approval/{token}/items/{item_id}` (`studio_extras.py`) | **Risco P0:** omitida de `isPublicRoute` em `TenantContext.tsx:32-43`. Valida comentário obrigatório quando `decision === "changes_requested"` (`page.tsx:61`). |
| `/trial` | `<form>` próprio (`trial/page.tsx`) | `useSearchParams`; plano selecionado, loading, erro | `POST /api/billing/start-trial`, `POST /api/billing/checkout/{plan}` (`billing.py`) | `isPublicRoute=true`. |
| `/ativar` | `<form>` próprio (`ativar/page.tsx`) | `useSearchParams`; validação de token, senha, sucesso/erro | `GET /api/auth/validate-activation-token`, `POST /api/auth/activate-account` (`auth.py`) | `isPublicRoute=true`. |
| `/login` | `<form>` próprio (`login/page.tsx`, 1.879 L) | `useClerk`; etapas dinâmicas (e-mail, senha, access code, 2FA/TOTP setup & verify, forgot/reset password), loading, erro | `POST /api/auth/check-email`, `clerk-exchange`, `login`, `login-access-code`, `verify-2fa`, `totp/setup-and-verify`, `forgot-password`, `reset-password` (`auth.py`) | `isPublicRoute=true`. Staff (`admin`/`gestor`/`colaborador`) bloqueado sem TOTP validado. |
| `/login/sso-callback` | Callback Clerk (`sso-callback/page.tsx`) | Redirecionamento automático | Handshake via `@clerk/nextjs` | `isPublicRoute=true`. |
| `/termos` | Estática (`termos/page.tsx`) | Estática | Nenhum | **Risco P0:** omitida de `isPublicRoute` em `TenantContext.tsx:32-43`. |
| `/seguranca` | Estática (`seguranca/page.tsx`) | Estática | Nenhum | `isPublicRoute=true`. |
| `/changelog` | Estática (`changelog/page.tsx`) | Estática | Nenhum | `isPublicRoute=true`. |
| `/checkup`, `/checkup/como-calculamos`, `/orion`, `/privacidade`, `/teste` | `redirect("/")` (`next/navigation`) | N/A | Nenhum (`next.config.ts:5-31` também redireciona) | Redirecionam imediatamente para `/`. |
| `/api/diagnostic` | Route Handler Next.js (`route.ts`) | N/A | Responde `410 Gone` (`GET`/`POST`) direcionando para `/api/checkup` | Legado desativado. |

### 3.3 Bloco Dashboard Autenticado (Rotas 21–40)

| Rota | Arquivo / Componente Principal | Modais / Forms / Hooks | Estados de UI | Endpoints Consumidos & Método | Router Backend / Guards & Tratamento HTTP |
|---|---|---|---|---|---|
| `/dashboard` | `dashboard/page.tsx` -> `MarcoZeroBipolarView` (524 L), `ClientInstagramStrip`, `InstagramDeepPanel`, `GoalsDualHorizonCard`, `NextBusinessStepsCard`, `MarketRadar` | Modal inline em `ClientInstagramStrip` (`<form>` "+ Novo Cliente"); `useBilling`, `useActiveClient` | `loading`, skeletons, `syncing`, `avatarFailed`, estado vazio honesto sem `@`/sync | `GET /api/instagram/portfolio-profiles`, `GET /api/instagram/deep-profile?tenant_id=`, `GET /api/client-portal/status`, `GET /api/radar/opportunities`, `GET /api/projects/tasks`, `GET /api/library/items?limit=10`, `POST /api/studio/agency/workspaces`, `PATCH .../instagram`, `POST /api/instagram/sync`, `POST /api/studio/metrics/manual` | `instagram.py` (`get_current_user` + `resolve_authorized_tenant`), `client_portal.py`, `radar.py`, `projects.py`, `library.py`, `studio_extras.py` (`require_active_access` + anti-IDOR). `fetch` bruto via `Promise.allSettled` (não dispara evento 402). |
| `/dashboard/prisma` | `prisma/page.tsx` -> `PrismaCompleteHub` (471 L), `Module1..6View`, `StudyFormModal` (703 L) | `StudyFormModal` (6 etapas + autosave); checkbox inline consentimento | `loading`, `launching`, `downloadingPdf`, `activeTab` (`m1`..`m6`, `evidences`), polling 6s quando `isRunning`, painel erro + retry | `GET /api/prisma/studies/latest?tenant_id=`, `GET /api/prisma/briefing/integrity?tenant_id=`, `GET /api/prisma/studies/{id}/complete-modules`, `POST /api/prisma/studies`, `GET /api/prisma/studies/{id}/editorial-pdf`; via modal: `GET /api/prisma/schema`, `GET/PUT /api/business-memory/study-draft`, `GET /api/prisma/taxonomy` | `prisma_study.py` (`require_active_access`, `require_feature("persona_study")`, `resolve_authorized_tenant`) e `business_memory.py`. Trata `409` amigavelmente (sincroniza estudo ativo); `StudyFormModal` usa `apiFetch`/`ApiError`; `PrismaCompleteHub` usa `fetch` bruto. |
| `/dashboard/meu-negocio` | `meu-negocio/page.tsx` -> `MeuNegocioTabs` (2.447 L), `PrismaSuggestionsBanner`, `PrismaStudyPanel`, `StudyFormModal`, `LinkPageBriefingModal` | `StudyFormModal`, `LinkPageBriefingModal`; abas `missoes`/`dossie`/`canais`/`ativos` | `loading`, estado por aba/checklist, `linkPageModalOpen`, envio de briefing | `GET /api/central/journey`, `POST /api/central/missions/{id}`, `GET /api/client-portal/status`, `GET /api/business-memory/business-profile`, `GET /api/instagram/metrics`, `GET /api/instagram/posts`, `GET /api/client-portal/linkpage/stats`, `GET /api/business-memory/prisma-suggestions`, `POST .../prisma-suggestions/{id}/{action}`, `POST /api/prisma/studies/delta`, `POST /api/client-portal/briefing/upload-asset`, `POST /api/business-memory/linkpage-briefing` | `central.py` (`require_active_access`), `business_memory.py` (`require_active_access`, `require_feature("linkpage")`), `prisma_study.py`, `client_portal.py`, `instagram.py`. **Não consome `useActiveClient`** (opera sem reagir ao seletor global de cliente). |
| `/dashboard/pagina` | `pagina/page.tsx` -> `StrategyHub` (1.253 L), `LinkPageBriefingModal` | `LinkPageBriefingModal`; `useBilling` (`canAccessLinkpage`) | `loading`, `evalFilter` (`instagram`/`linkpage`/`funil`), bloqueio por plano | `GET /api/client-portal/status`, `GET /api/business-memory/business-profile`, `GET /api/instagram/metrics`, `GET /api/instagram/posts`, `GET /api/client-portal/linkpage/stats`, **`GET /api/funnel/Blueprint` (Risco P1: rota legada desativada/410!)** | `client_portal.py`, `business_memory.py`, `instagram.py`, `funnel.py` (desativado em `main.py:334` por padrão!). **Não consome `useActiveClient`.** |
| `/dashboard/persona` | `persona/page.tsx` -> `PrismaStudyPanel` (1.739 L), `DossieVantagemPanel` (2.601 L) | Modais internos de revisão/anotação | `loading`, polling, abas de Claim Ledger, Anexo H, Diff Temporal, Coletor Health | `GET /api/prisma/studies/latest`, `GET/POST /api/prisma/studies/{id}/*`, `GET /api/prisma/flywheel/status`, `POST /api/prisma/flywheel/retrain`, `POST /api/prisma/annotations/{id}/review`, `GET /api/central/map`, `POST /api/business-memory/choose-positioning`, `GET /api/studio/exports/studies/{id}` | `prisma_study.py`, `business_memory.py`, `central.py`, `studio_extras.py`. **Não consome `useActiveClient`.** |
| `/dashboard/estrategia` | `estrategia/page.tsx` -> `StrategyHub` (1.253 L) | Idêntico a `/dashboard/pagina` | Idêntico a `/dashboard/pagina` | Idêntico a `/dashboard/pagina` | **Sobreposição total** com `/dashboard/pagina`. |
| `/dashboard/radar` | `radar/page.tsx` -> `ContentScout` (597 L) | Filtros e criação de pauta | `loading`, refresh, geração de roteiro | `GET /api/radar/scout`, `POST /api/radar/scout/script` | `radar.py` (apenas `get_current_user`; sem `require_active_access` e sem `useActiveClient`). |
| `/dashboard/conteudo` | `conteudo/page.tsx` (1.960 L) + `PlanWizardModal`, `PlanHorizonsView`, `CalendarMultiView`, `BatchProductionView`, `OlavoStudioPanel`, `LiveMetricsView`, `ExportsAndApprovalsView`, `AgencyPortfolioView`, `StudioOnboardingGuide` | `PlanWizardModal`; `useSearchParams`, `useActiveClient` (em `BatchProductionView.tsx`) | Abas do Estúdio v3, produção em lote semanal, refinamento Olavo, checagem de divergência de fórmula, export PDF | `GET/POST /api/studio/plans*`, `GET/POST /api/studio/calendar/*`, `GET/POST /api/studio/production/*`, `POST /api/copywriter/{tenant_id}/studio-items/{item_id}/refine`, `POST .../check-divergence`, `GET/POST /api/studio/metrics/*`, `GET/POST /api/studio/approvals/*`, `GET /api/studio/exports/*`, `GET/POST/DELETE /api/studio/agency/*`, `GET/POST /api/content/*` | `studio_plans.py`, `studio_calendar.py`, `studio_production.py`, `studio_extras.py`, `copywriter_agent.py` (todos com `require_active_access` + anti-IDOR) e `content_studio.py` (`get_current_user` + `resolve_authorized_tenant`). Uso de `fetch` bruto na página principal. |
| `/dashboard/biblioteca` | `biblioteca/page.tsx` (1.324 L) -> `SwipeDossierModal` (953 L) | `SwipeDossierModal`, `<form>` de cadastro/busca | `loading`, modal aberto, filtro por categoria/Cialdini/Schwartz | `GET/POST/DELETE /api/library/items`, `POST /api/content/transpose-swipe` | `library.py` (`require_feature`), `content_studio.py`. Não usa `useActiveClient`. |
| `/dashboard/projetos` | `projetos/page.tsx` (846 L) | `<form>` de nova tarefa | `loading`, colunas Kanban, edição/conclusão | `GET/POST /api/projects/tasks`, `PATCH /api/projects/tasks/{id}`, `POST /api/projects/tasks/{id}/complete` | `projects.py` (apenas `get_current_user`, sem `require_active_access` nem `useActiveClient`). |
| `/dashboard/copywriter` | `copywriter/page.tsx` (18 L) | Nenhum (`router.replace("/dashboard/conteudo")`) | Mensagem de redirecionamento | Nenhum | Redirect client-side (ADR-09). |
| `/dashboard/plano` | `plano/page.tsx` (159 L) | Nenhum | `loading`, **`if (!data) return null;` (sem UI de erro/empty)** | `GET /api/central/plan` | `central.py` (`require_active_access`). Visual legado escuro (`text-white`, `bg-[#0B101E]`). |
| `/dashboard/mapa` | `mapa/page.tsx` (553 L) | Nenhum | `loading`, seleção de pilar (`selectedSlug`), `reviewing`, `reviewSuccessMsg` | `GET /api/central/map`, `POST /api/central/map/review/{slug}` | `central.py` (`require_active_access`). Não usa `useActiveClient`. |
| `/dashboard/resultados` | `resultados/page.tsx` -> `ConversionLoopHub` (890 L) | Forms nas abas (Outcomes, Proof Vault, Calculadora True Fans, DM Kit) | 4 abas (`report`, `proofs`, `fans`, `swipe_dm`), `savingOutcome`, `savingProof`, `copiedWa`, `copiedKit` | `GET /api/conversion/weekly-report`, `GET /api/conversion/leaderboard`, `GET/POST/DELETE /api/conversion/proofs*`, `POST /api/conversion/true-fans`, `POST /api/conversion/outcomes`, `POST /api/conversion/dm-kit`, `GET /api/content/pieces` | `conversion.py`, `content_studio.py`. `conversion.py` tem apenas `get_current_user` (sem `require_active_access` nem `useActiveClient`). |
| `/dashboard/consultoria` | `consultoria/page.tsx` -> `ConsultoriaHub` (1.079 L), `CohortFrente3Panel` (655 L) | Forms de agendamento/coorte | Deck 4 Eixos, fullscreen, console admin de clientes (staff), painel coorte | `GET /api/consultoria/admin/clients`, `GET /api/consultoria/overview`, `GET /api/consultoria/presentation`, `GET /api/consultoria/eixo/{id}`, `POST /api/consultoria/meeting`, `POST /api/consultoria/admin/clients/{id}/grant-consulting`, `GET/POST/PATCH /api/consultoria/admin/cohort*` | `consultoria.py` (usa `get_current_user` + checagem admin nas rotas `/admin/*`). |
| `/dashboard/comunidade` | `comunidade/page.tsx` (1.565 L) | `<form>` de post/comentário/market | Feed, reações, comentários, anúncios Market + inquiries | `GET /api/community/feed`, `GET/POST/DELETE /api/community/posts*`, `POST/DELETE /api/community/comments*`, `GET/POST/PATCH/DELETE /api/community/market*` | `community.py` (apenas `get_current_user`, sem `require_active_access`). |
| `/dashboard/partner` | `partner/page.tsx` -> `PartnerScaleHub` (647 L) | Forms de workspace, white-label e pesquisa PMF | 3 abas (`partner`, `benchmarks`, `pmf_plans`), preview Markdown | `GET/POST /api/scale/partner/workspaces*`, `GET /api/scale/benchmarks`, `GET /api/scale/pmf/summary`, `POST /api/scale/pmf/respond`, `GET /api/billing/plans` | `scale.py` (apenas `get_current_user`, sem `require_active_access` nos metadados de router). |
| `/dashboard/configuracoes` | `configuracoes/page.tsx` (1.526 L) -> `PrismaSuggestionsBanner` | Campos completos do negócio | Abas (`identificacao`, `instagram`, etc.), `loading`, `saving`, `syncingApify`, `avatarImgFailed` | `GET /api/prisma/taxonomy`, `GET/PUT /api/business-memory/business-profile`, `POST /api/business-memory/sync-instagram` | `business_memory.py` (`require_active_access`, `resolve_authorized_tenant`), `prisma_study.py`. **Não consome `useActiveClient`.** |
| `/dashboard/integracoes` | `integracoes/page.tsx` (222 L) | `<form>` simulado | `saving`, `feedback`, lê `localStorage` | `GET /api/client-portal/status` | **Risco P1:** `handleSaveInstagram` (`integracoes/page.tsx:68-85`) simula salvamento em `setTimeout` + `localStorage` e **não chama** `routers/integrations.py`. |
| `/dashboard/comunicacao` | `comunicacao/page.tsx` (351 L) | `<form>` de mensagem/ticket | 2 abas (`chat`, `tickets`), `loading`, `sending` | `GET/POST /api/central/messages`, `GET /api/central/support-requests` | `central.py` (`require_active_access`). |

### 3.4 Roteadores Backend Sem Consumidor Identificado nas 39 Páginas (ou Desativados)
Dos **41 roteadores** em `routers/`:
- **Desativados por padrão (`ENABLE_LEGACY_ROUTERS=false` em `main.py:328-334`):** `oracle.py`, `showrunner.py`, `copy_chief.py`, `tessera.py`, `content_forge.py`, `funnel.py` (6 roteadores — mas `StrategyHub.tsx:111` ainda faz `fetch` em `/api/funnel/Blueprint`).
- **Webhooks / Links / Auxiliares sem página dedicada direta no App Router:** `asaas.py` (webhook externo), `whatsapp_attribution.py` (`/w/{code}` + stats consumidas ou internas), `integrations.py` (não consumido nem por `/dashboard/integracoes`), `dashboard.py`, `branding.py`, `campaigns.py`, `campaign_architect.py`, `persona_engine.py` (depreciado RFC 8594 -> PRISMA), `scout.py`, `tenants.py` (chamado apenas pelo `TenantContext` legado via `OrionAPI.getTenants()`).

---

## 4. Mapa de Navegação

```
ENTRADA PÚBLICA
├── "/" (Landing) ──> "/raio-x" ──> "/r/[token]" ──> "/raio-x" (loop viral)
│                 ──> "/trial" ──> "/ativar" ──> "/login"
│                 ──> "/mercado" ──> "/mercado/[slug]"
│                 ──> "/login" ──> "/login/sso-callback" ──> "/dashboard"
└── Externos diretos: "/p/[slug]" (Linkpage) | "/aprovacao/[token]" (Aprovação sem login)

DASHBOARD (/dashboard/*) — 4 CAMADAS DE NAVEGAÇÃO
├── Camada 1: BottomNavDock (4 Pilares Fixos — BottomNavDock.tsx:22-74)
│   ├── 1. Início ───────────────> "/dashboard"
│   ├── 2. PRISMA ───────────────> "/dashboard/prisma"
│   ├── 3. Plano & Calendário ───> "/dashboard/conteudo"
│   └── 4. Resultados ───────────> "/dashboard/resultados"
│
├── Camada 2: SubNavPills (3 Sub-Abas por Pilar — SubNavPills.tsx:32-117)
│   ├── Pilar PRISMA ────────────> "Estudo PRISMA Completo" (/dashboard/prisma)
│   │                          ──> "Dados do Negócio" (/dashboard/meu-negocio)
│   │                          ──> "Página de Links" (/dashboard/pagina)
│   ├── Pilar Plano & Calendário─> "Plano & Estúdio" (/dashboard/conteudo)
│   │                          ──> "Swipe File" (/dashboard/biblioteca)
│   │                          ──> "Fila de Tarefas" (/dashboard/projetos)
│   └── Pilar Resultados ────────> "Resultados & Provas" (/dashboard/resultados)
│                              ──> "Consultoria" (/dashboard/consultoria)
│                              ──> "Comunidade" (/dashboard/comunidade)
│
├── Camada 3: TopBar (TopBar.tsx:123-241, 605-650)
│   ├── Seletor Global de Cliente (GlobalClientSelector) -> ActiveClientContext
│   ├── Menu do Perfil ──────────> "/dashboard/configuracoes", "/dashboard/meu-negocio", "/dashboard/pagina"
│   └── Command Palette (Ctrl+K) ─> Atalhos de navegação (INCLUI rota redirect "/dashboard/copywriter")
│
├── Camada 4: SupportChatWidget ─> Chat flutuante (/api/central/messages)
│
└── Rotas Fora do Dock e Fora do SubNav (acessíveis por URL direta ou links internos):
    • "/dashboard/persona" (PRISMA técnico/v1-v3)
    • "/dashboard/estrategia" (espelho de /dashboard/pagina)
    • "/dashboard/radar" (Radar isolado)
    • "/dashboard/plano" (Plano 30d Central)
    • "/dashboard/mapa" (Mapa Estratégico 5 volumes)
    • "/dashboard/partner" (Agência White-Label & PMF)
    • "/dashboard/integracoes" (Stub de integrações)
    • "/dashboard/comunicacao" (Mensagens & Tickets)
    • "/dashboard/copywriter" (Redirect -> /dashboard/conteudo)
```

---

## 5. Mapa Funcional (Agrupado por Objetivo do Usuário)

### 5.1 Agrupamento por Objetivo
1. **Aquisição & Diagnóstico Gratuito (PLG):** `/`, `/raio-x`, `/r/[token]`, `/mercado`, `/mercado/[slug]`.
2. **Onboarding, Acesso & Assinatura:** `/trial`, `/ativar`, `/login`, `/login/sso-callback`, `BillingGate`.
3. **Leitura Real de Instagram & Carteira:** `/dashboard` (`ClientInstagramStrip`, `InstagramDeepPanel`, `GoalsDualHorizonCard`).
4. **Briefing & Inteligência PRISMA:** `/dashboard/prisma`, `/dashboard/meu-negocio`, `/dashboard/persona`, `/dashboard/mapa`, `/dashboard/radar`, `/dashboard/configuracoes`.
5. **Planejamento, Produção 50/50 (Olavo) & Aprovação:** `/dashboard/conteudo`, `/dashboard/biblioteca`, `/dashboard/projetos`, `/aprovacao/[token]`, `/dashboard/plano`.
6. **Presença & Captação (Linkpage):** `/dashboard/pagina`, `/dashboard/estrategia`, `/p/[slug]`.
7. **Conversão, Consultoria, Comunidade & Escala Partner:** `/dashboard/resultados`, `/dashboard/consultoria`, `/dashboard/comunidade`, `/dashboard/partner`.
8. **Administração de Conta & Suporte:** `/dashboard/configuracoes`, `/dashboard/integracoes`, `/dashboard/comunicacao`, `SupportChatWidget`.

### 5.2 Sobreposições, Caminhos Alternativos, Órfãos e Redirects

- **Constatações Confirmadas de Sobreposição:**
  1. `/dashboard/pagina` e `/dashboard/estrategia` renderizam exatamente o mesmo componente `<StrategyHub />`.
  2. Inteligência PRISMA aparece em **3 superfícies**: `/dashboard/prisma` (`PrismaCompleteHub`), `/dashboard/persona` (`PrismaStudyPanel` + `DossieVantagemPanel`) e dentro de `/dashboard/meu-negocio` (`MeuNegocioTabs` importando `PrismaStudyPanel`).
  3. Cadastro do negócio + Instagram + sugestões PRISMA aparecem tanto em `/dashboard/meu-negocio` quanto em `/dashboard/configuracoes` (e parte em `/dashboard/pagina`).
  4. Conexão/visão de Instagram aparece em `/dashboard` (`InstagramDeepPanel`), `/dashboard/configuracoes` (aba Instagram), `/dashboard/meu-negocio` (aba Canais), `/dashboard/pagina` e `/dashboard/integracoes` (mock `localStorage`).
  5. Planos/tarefas existem em **3 sistemas paralelos**: Estúdio v3 (`/dashboard/conteudo` -> `studio_plans`), Central 30 dias (`/dashboard/plano` -> `/api/central/plan` e `/dashboard/meu-negocio` -> `/api/central/journey`) e Kanban (`/dashboard/projetos` -> `/api/projects/tasks`).
  6. Criação de workspaces de cliente existe em **3 lugares**: `ClientInstagramStrip` (`/dashboard`), `AgencyPortfolioView` (`/dashboard/conteudo`) e `PartnerScaleHub` (`/dashboard/partner`).

- **14 Componentes Órfãos Confirmados (zero importadores em `app/`, `components/`, `contexts/`, `src/`):**
  - `frontend/components/central/CentralDashboard.tsx` (827 L)
  - `frontend/components/dashboard/copywriter/CopywriterChatStage.tsx`
  - `frontend/components/dashboard/copywriter/LiveContextDrawer.tsx`
  - `frontend/components/dashboard/copywriter/ThreadSidebar.tsx` *(nota: legado da remoção da aba isolada `/dashboard/copywriter`)*
  - `frontend/components/dashboard/ExecutiveOpportunitiesHome.tsx`
  - `frontend/components/dashboard/marco-zero/CycleRibbon.tsx`
  - `frontend/components/dashboard/marco-zero/JourneyTrail.tsx` (2.101 L)
  - `frontend/components/dashboard/marco-zero/MissionCenter.tsx`
  - `frontend/components/dashboard/marco-zero/ResultsPanel.tsx` (298 L)
  - `frontend/components/dashboard/marco-zero/SidePanels.tsx`
  - `frontend/components/dashboard/marco-zero/StrategicMap.tsx` (121 L)
  - `frontend/components/dashboard/marco-zero/StrategicXRayPanel.tsx`
  - `frontend/components/onboarding/ClientOnboarding.tsx` (714 L)
  - `frontend/components/onboarding/LinkpageSetup.tsx`

- **Hipóteses a Confirmar na Etapa 2:**
  - *Hipótese 1:* Diversos painéis grandes em `marco-zero/` (`OpportunitiesPipeline.tsx` 1.265 L, `RelationshipCyclePanel.tsx` 1.116 L, `AnnualRetrospectivePanel.tsx` 1.040 L, `OfferLabPanel.tsx` 1.004 L, `AcquisitionExperimentPanel.tsx` 975 L, `OptimizationHubPanel.tsx` 892 L, `TrustPanel.tsx` 772 L, `ConversionMap.tsx` 702 L) são renderizados apenas dentro de abas antigas de `StrategyHub` ou `MeuNegocioTabs` e podem possuir sobreposição funcional com os 4 Pilares novos.
  - *Hipótese 2:* Os hooks `useTenant` (`TenantContext.tsx:103`) e `OrionAPI` (`frontend/lib/api.ts`) apresentam **0 referências** em páginas/componentes — provavelmente são vestígios da arquitetura V1/V2 anterior ao `ActiveClientContext`.

---

## 6. Riscos Identificados (Classificados por Criticidade)

### Severidade P0 (Crítico / Bloqueador de Produto ou Segurança)
1. **Bloqueio de 6 rotas públicas pelo `TenantContext` (`frontend/contexts/TenantContext.tsx:32-64`):**
   - `/raio-x`, `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]` e `/termos` **não** estão em `isPublicRoute`. Para qualquer visitante anônimo (sem `orion_token` no storage), o `TenantContext` limpa o storage e executa `router.replace("/login")`, impedindo o funcionamento do funil PLG e do portal público de aprovação sem login.
   - Adicionalmente, `TenantContext.tsx:38` lista `/reset-password` (rota inexistente em `frontend/app/`).
2. **Ausência de `middleware.ts` server-side + Cobertura Desigual de Guards no Backend:**
   - Não existe `frontend/middleware.ts` protegendo rotas no servidor; a guarda de sessão do dashboard ocorre apenas client-side no `TenantContext`.
   - No backend, roteadores como `prisma_study.py`, `business_memory.py`, `studio_plans.py`, `studio_calendar.py`, `studio_production.py`, `studio_extras.py`, `copywriter_agent.py` e `central.py` aplicam `require_active_access` e/ou `resolve_authorized_tenant`, enquanto roteadores como `community.py`, `consultoria.py`, `conversion.py`, `projects.py`, `radar.py`, `scale.py`, `integrations.py`, `branding.py` usam apenas `get_current_user` (sem checagem de assinatura suspensa/trial expirado no router).

### Severidade P1 (Alto Impacto Funcional / UX / Manutenção)
3. **Fragmentação de Contexto Multi-Cliente (`ActiveClientContext` vs `TenantContext`):**
   - `useActiveClient` está integrado em apenas **6 arquivos** (`TopBar`, `GlobalClientSelector`, `PrismaCompleteHub`, `StudyFormModal`, `BatchProductionView` e o próprio provider).
   - Páginas críticas do cliente (`MeuNegocioTabs`, `StrategyHub`, `PrismaStudyPanel`, `ConversionLoopHub`, `configuracoes/page.tsx`, `projetos/page.tsx`, `mapa/page.tsx`, `biblioteca/page.tsx`, `radar/page.tsx`) **não** reagem à troca de cliente no `GlobalClientSelector`.
4. **Endpoints quebrados, Mocks e Estados Faltantes:**
   - `StrategyHub.tsx:111` faz `fetch("${API_URL}/api/funnel/Blueprint")`, apontando para um router desativado em `main.py:334` (`ENABLE_LEGACY_ROUTERS=false`).
   - `StrategyHub.tsx:585` possui link WhatsApp placeholder `https://wa.me/5511999999999?...`.
   - `integracoes/page.tsx:68-85` simula salvamento com `setTimeout` + `localStorage` sem comunicar com `routers/integrations.py`.
   - `plano/page.tsx:43` retorna `null` se `!data`, deixando tela em branco sem mensagem de erro ou estado vazio, e usa cores fixas de tema escuro (`bg-[#0B101E]`, `text-white`).
5. **Inconsistência na Camada HTTP (`apiFetch` vs `fetch` bruto):**
   - Apenas **8 arquivos** usam `apiFetch` (`frontend/components/dashboard/marco-zero/api.ts`), que centraliza redirecionamento em `401`, disparo de `marco_zero_billing_suspended` em `402` e parsing de `422`. O restante das telas usa `fetch()` direto, perdendo tratamento padronizado de `402` (bloqueio de billing) e `422`.
   - Existem **dois** arquivos `api.ts` distintos: `frontend/lib/api.ts` (186 L, com `OrionAPI` não utilizado em telas) e `frontend/components/dashboard/marco-zero/api.ts` (`apiFetch` + `useApi`).
6. **Divergência de Dependências & Qualidade de CI:**
   - `requirements.txt` vs `pyproject.toml` desalinhados (`celery`/`redis` vs `duckdb`/`chromadb`/`apify-client`/`fpdf2`; `playwright` ausente de ambos).
   - O suíte global `pytest` falha na coleta por erro pré-existente em `tests/test_fase1_flow.py:23` (`ImportError: ASAAS_WEBHOOK_TOKEN` em `routers.asaas`).

### Severidade P2 (Dívida Técnica & Risco de Redesign)
7. **Concentração em Monólitos (>700 a 2.600 linhas) + 14 Componentes Órfãos:**
   - 16+ arquivos no frontend entre 700 e 2.601 linhas (`DossieVantagemPanel.tsx` 2.601 L, `MeuNegocioTabs.tsx` 2.447 L, `JourneyTrail.tsx` 2.181 L [órfão], `page.tsx` 1.945 L, `login/page.tsx` 1.879 L, `conteudo/page.tsx` 1.849 L, `PrismaStudyPanel.tsx` 1.739 L) e `pipeline.py` (>1.800 L) elevam drasticamente o risco de regressão em qualquer redesign.
8. **Inconsistências de Navegação, Metadados e Error Boundaries:**
   - Ausência de `error.tsx`, `global-error.tsx`, `not-found.tsx` e `loading.tsx` em `frontend/app/`.
   - `frontend/app/layout.tsx:22` ainda declara `"moldagem autoral 85/15"` na meta description (o padrão atual é 50/50).
   - `TopBar.tsx:152-158` (Command Palette) e `prisma/page.tsx:35-38` (botão `"Ir para Copywriter"`) ainda apontam para `/dashboard/copywriter` (que redireciona para `/dashboard/conteudo`).
   - `TenantContext.tsx` chama `OrionAPI.getTenants()` em toda navegação autenticada, com loading screen escuro (`bg-[#020202] text-[#d4af37]`) dissonante da paleta clara `sovereign` do dashboard.
9. **Arquitetura do Worker PRISMA em Thread Daemon + Subprocesso Local (`main.py:238`):**
   - Apesar de endurecido com heartbeat e boot recovery para 1 instância, o modelo in-process não escala para múltiplas réplicas horizontais.

---

## 7. Rotas Não Localizadas ou Informações Indisponíveis

- **Rota `/reset-password`:** citada em `TenantContext.tsx:38`, **não existe** como pasta/página em `frontend/app/`. (O fluxo de redefinição de senha está embutido em `frontend/app/login/page.tsx`.)
- **Arquivos estruturais do Next.js não localizados:** `frontend/middleware.ts`, `error.tsx`, `global-error.tsx`, `not-found.tsx`, `loading.tsx`.
- **Manifestos de deploy não localizados na raiz:** não foram encontrados `render.yaml`, `Procfile`, `Dockerfile`, `docker-compose.yml` ou `vercel.json` na raiz/frontend (configuração de infraestrutura mantida fora do repositório, nos provedores Render/Vercel).
- **Credenciais e variáveis reais:** conteúdos de `.env` / `.env.local` (exceto leitura restrita à existência da chave `NEXT_PUBLIC_API_URL`) e estado de secrets no Render/Vercel não foram inspecionados por restrição absoluta de segurança.
- **Comportamento em runtime não verificado nesta etapa:** fluxos reais dependentes de Clerk OAuth, Asaas Webhook/Checkout, Apify, Serper, OpenAI `gpt-4o`, Resend e renderização Chromium do Playwright.

---

## 8. Questões que Precisam de Inspeção Visual (Etapa 2)

1. **Acesso anônimo às 6 rotas públicas bloqueadas pelo `TenantContext`:** testar em aba anônima `/raio-x`, `/r/[token]`, `/aprovacao/[token]`, `/mercado`, `/mercado/[slug]` e `/termos` para confirmar o redirecionamento indevido para `/login`.
2. **Contraste e consistência de tema (Claro `sovereign` vs Escuro):** inspecionar `/dashboard/plano`, `/dashboard/mapa` e o loading screen do `TenantContext` (que possuem classes dark hardcoded) em contraste com as demais telas.
3. **Renderização da miniatura de avatar do Instagram:** conferir visualmente em `TopBar` (pílula + dropdown), `GlobalClientSelector`, `ClientInstagramStrip`, `InstagramDeepPanel`, `AgencyPortfolioView`, `/dashboard/configuracoes` e `/p/[slug]`.
4. **Comportamento do Seletor Global de Cliente (`GlobalClientSelector`):** trocar entre 2 clientes e verificar visualmente quais telas atualizam os dados e quais permanecem congeladas no cliente proprietário.
5. **Sobreposição visual de abas PRISMA e Estratégia:** comparar `/dashboard/prisma`, `/dashboard/persona` e `/dashboard/meu-negocio`; comparar `/dashboard/pagina` vs `/dashboard/estrategia`.
6. **Responsividade mobile (`375px`–`430px`):** verificar se `BottomNavDock` (`z-[70]`), `SubNavPills` e `SupportChatWidget` colidem com botões de ação inferiores ou tabelas largas.
7. **Fluxo real do Estúdio v3 (`/dashboard/conteudo`):** validar wizard de criação de plano, calendário multi-visão, painel do Olavo (`OlavoStudioPanel`), alerta de divergência de fórmula e visualização móvel da página pública `/aprovacao/[token]`.
8. **Tratamento visual de erros e bloqueios:** inspecionar estado de `409 Conflict` no `StudyFormModal`/`PrismaCompleteHub`, estado de estudo `error`, modal de `HTTP 402` do `BillingGate`, e telas com `if (!data) return null` (`/dashboard/plano`).
9. **Auditoria de marca VRTICE:** verificar visualmente ausência de tons rosados (`pink-*`/`rose-*`), uso da palavra `"dossiê"` na interface do cliente e aderência às 5 cores oficiais.

---

## 9. Limitações da Auditoria

- **Análise estática exclusivamente:** nenhuma alteração foi feita no projeto, nenhum servidor foi iniciado nesta etapa, nenhuma consulta ou mutação foi executada no banco de dados e nenhum teste automatizado ou build foi disparado durante este levantamento.
- **Cobertura de código profundo:** foram auditados diretamente todos os arquivos de entrada (`frontend/app/**`), providers, layouts, navegação, roteadores FastAPI (41 arquivos) e componentes centrais citados; componentes internos secundários (>1.000 linhas em `marco-zero/` como `DossieVantagemPanel.tsx`, `OpportunitiesPipeline.tsx`, `OfferLabPanel.tsx`, etc.) foram inventariados em nível de arquivo, tamanho e endpoints sem leitura integral linha a linha.
- **Dependências externas:** integrações com Clerk, Asaas, Apify, OpenAI, YouTube, Serper e Resend não foram testadas ao vivo para evitar efeitos colaterais ou custos.
