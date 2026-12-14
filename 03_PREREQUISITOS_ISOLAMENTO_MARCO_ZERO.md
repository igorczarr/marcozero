# 03 — Auditoria 03 (Fase 0 — Bloqueio de Segurança): Pré-Requisitos para Isolamento de Ambiente

- **Projeto:** Marco Zero / VRTICE (`orion-social-suite`)
- **Referências:** [01_INVENTARIO_TECNICO_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/01_INVENTARIO_TECNICO_MARCO_ZERO.md) e [02_VALIDACAO_ACHADOS_MARCO_ZERO.md](file:///C:/Users/igorc/.gemini/antigravity/brain/35fdd1b6-f8ef-4bee-af4f-797e6128fd74/02_VALIDACAO_ACHADOS_MARCO_ZERO.md)
- **Etapa Atual:** Fase 0 — Verificação de Segurança do Ambiente (Modo Diagnóstico)
- **Estado do Repositório:** Branch `main`, commit `9ec6038`, `655` entradas em `git status --short` preservadas integralmente (incluindo os relatórios prévios `01_INVENTARIO_TECNICO_MARCO_ZERO.md` e `02_VALIDACAO_ACHADOS_MARCO_ZERO.md` não rastreados na raiz).

---

## 1. Veredito da Fase 0 — Bloqueio de Segurança Acionado

**Resultado:** **BLOQUEADO PARA TESTES AUTENTICADOS / RUNTIME.** Não existe ambiente de staging nem banco de testes isolado pré-configurado para execução de servidor + navegador.

Em estrito cumprimento às diretrizes da Fase 0:
- Nenhum servidor (`uvicorn` ou `next dev`) foi iniciado.
- Nenhum navegador foi aberto ou conectado a `localhost` ou produção.
- Nenhuma consulta a dados reais de clientes foi realizada.
- Nenhum usuário, banco de dados, arquivo `.env` ou infraestrutura foi criado ou alterado.
- **Cobertura visual atual:** **0 / 39 páginas capturadas** (**39 / 39 pendentes**, aguardando autorização de ambiente isolado).

---

## 2. Diagnóstico dos 5 Pontos da Fase 0 (Sem Expor Segredos)

### 2.1 Ambiente de Staging Previamente Configurado
- **Constatação:** **Inexistente no repositório.**
- **Evidência:** Varredura na raiz e em `frontend/` confirmou ausência de `render.yaml`, `docker-compose.yml`, `Dockerfile`, `vercel.json`, `.github/workflows/`, `.env.staging` e `frontend/.env.staging`. Apenas `pyproject.toml`, `.env`, `.env.example` e `frontend/.env.local` estão presentes.

### 2.2 Banco de Testes Independente
- **Constatação:** **Inexistente para runtime de servidor.**
- **Evidência:**
  - Os arquivos `app.db` (`0 bytes`) e `orion_database.db` (`0 bytes`) na raiz estão vazios e não são utilizados pelo boot da aplicação.
  - Em [database/connection.py:18-33](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/database/connection.py#L18-L33), `engine` e `SessionLocal` leem obrigatoriamente `os.getenv("DATABASE_URL")` (via `load_dotenv()` na linha `15`), abortando com `ValueError` se ausente.
  - Em [config/settings.py:29](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/config/settings.py#L29), apenas `Settings.Database.URL` prevê fallback SQLite (`data/orion_data.db`), mas `database/connection.py` não consome `Settings.Database.URL`.
  - **Dependência de PostgreSQL:** `11` arquivos backend utilizam sintaxe ou tipos específicos de PostgreSQL (`JSONB`, `ADD COLUMN IF NOT EXISTS`, `postgresql+psycopg2`), incluindo `database/connection.py`, `database/checkup_models.py`, `database/studio_v3_models.py`, `main.py` e `modules/prisma_engine/schema_init.py`.

### 2.3 Resolução das Configurações de Conexão (Apenas Nomes de Chaves)
- **Backend (`.env` na raiz — 31 chaves, carregado por `load_dotenv()` em [main.py:13](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/main.py#L13) e [database/connection.py:15](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/database/connection.py#L15)):**
  - **Banco e Auth:** `DATABASE_URL`, `SECRET_KEY`, `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY`.
  - **Provedores Pagos / Externos Ativos:** `APIFY_TOKEN`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `YOUTUBE_API_KEY`, `SERPER_API_KEY`, `SCOUT_YOUTUBE_API_KEY`, `GOOGLE_ADS_API_KEY`.
  - **Billing / Pagamentos:** `ASAAS_API_KEY`, `ASAAS_WEBHOOK_TOKEN`, `ASAAS_API_URL`, `BILLING_GRACE_DAYS`, `BILLING_ENFORCE`, `TRIAL_DAYS`, além de 6 chaves `ASAAS_CHECKOUT_*`.
  - **Ausência de chave de modo seguro:** Não há nenhuma flag global (`DRY_RUN`, `MOCK_EXTERNAL_APIS` ou `DISABLE_OUTBOUND_AI`) no `.env` ou no `main.py` para impedir chamadas externas caso um endpoint seja acessado.
- **Frontend ([frontend/.env.local](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/frontend/.env.local) — 2 chaves):**
  - Contém somente `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` e `CLERK_SECRET_KEY`.
  - `NEXT_PUBLIC_API_URL` não está declarada, fazendo todos os clientes HTTP do frontend usarem o fallback `http://127.0.0.1:8000` (ex.: [marco-zero/api.ts:5](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/frontend/components/dashboard/marco-zero/api.ts#L5)).
  - Em [frontend/app/layout.tsx:57](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/frontend/app/layout.tsx#L57), `<ClerkProvider publishableKey={process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY}>` envolve todas as 39 rotas.
- **Boot com Escrita Automática (`lifespan` em [main.py:50-110](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/main.py#L50-L110)):**
  - Apenas subir o servidor FastAPI executa: `init_db()`, `ensure_studio_v3_schema(engine)`, `seed_checkup_questionnaire_v1(db)`, `seed_official_calendar_events(db)`, `recover_orphaned_prisma_studies(...)` (iniciando worker PRISMA em background caso `PYTEST_CURRENT_TEST` não esteja definido) e comandos `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`.

### 2.4 Testes e Fixtures Disponíveis no Projeto
- **Backend (`tests/`):** `48` arquivos `pytest` (`16` usam `TestClient`, `40` usam `SessionLocal` contando com o isolamento de `conftest.py`).
  - [tests/conftest.py:15-53](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/tests/conftest.py#L15-L53) implementa isolamento automático **restrito ao executor `pytest`**: define `DATABASE_URL` para SQLite temporário (`mz_tests_*`), registra `@compiles(JSONB, "sqlite")` e redireciona Data Lake, cache Gold, `niche_cache` e `collector_cache` para `tmp_path` via `monkeypatch`.
  - Não há script pronto de seed completo de aplicação nem configuração de servidor HTTP isolado.
- **Frontend (`frontend/`):** `0` testes configurados ([frontend/package.json:5-10](file:///c:/Users/igorc/OneDrive/Desktop/orion-social-suite/frontend/package.json#L5-L10) define apenas `dev`, `build`, `start` e `lint`), sem Playwright/Cypress/MSW configurados no projeto.
- **Ferramental disponível na máquina (verificação somente leitura):** `docker` (`sim`), `sqlite3` (`sim`), `npx` (`sim`), `playwright` CLI e `playwright` Python (`sim`), `psql` (`não`).

### 2.5 Possibilidade de Utilizar Exclusivamente Dados Fictícios
- **Constatação:** **Viável apenas após provisionamento e autorização explícita de isolamento.** Sem isolar `DATABASE_URL`, `PYTEST_CURRENT_TEST`, diretórios `data/`/`storage/` e chaves externas pagas em ambiente separado, o simples carregamento de telas do dashboard pode consultar/gravar no Neon de produção e acionar APIs externas reais.

---

## 3. Vetores de Risco Contra Produção se Executado Sem Isolamento

1. **Contaminação ou exposição de dados reais:** `SessionLocal` e `engine` conectam diretamente no Neon PostgreSQL definido em `.env`.
2. **Escrita automática no boot (`main.py:50-110`):** O evento `lifespan` dispara DDL, seeds e recuperação de fila PRISMA na nuvem antes de qualquer requisição.
3. **Chamadas externas pagas no carregamento de telas:** Endpoints como `GET /api/radar/opportunities` (`routers/radar.py:78-79`) disparam `sync_real_opportunities_for_tenant(..., allow_live_fetch=True)` se o tenant não tiver oportunidades verificadas, consumindo chaves reais de `.env`.
4. **Conflito no repositório local:** `data/` e `storage/lake/` estão no working tree (`655` entradas em `git status --short`); execuções sem redirecionamento criariam/alterariam arquivos dentro do repositório.

---

## 4. Opções de Isolamento para Autorização (Antes da Fase 1)

Nenhuma infraestrutura foi criada ainda. Escolha uma das opções abaixo para liberar a execução das Fases 1 a 6:

### Opção A — PostgreSQL Efêmero Local (Docker) + Env em Memória + Playwright *(Recomendada)*
- **Como funciona sem alterar o repositório:**
  1. Subir container efêmero `postgres:16-alpine` em porta dedicada (ex.: `5439`), destruído ao fim da auditoria.
  2. Iniciar `uvicorn main:app --port 8010` com variáveis de ambiente **somente na sessão do processo** (sobrescrevendo o `.env` para esse processo): `DATABASE_URL` apontando para o Postgres efêmero, `SECRET_KEY` sintética, chaves pagas/externas (`APIFY_TOKEN`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `YOUTUBE_API_KEY`, `SERPER_API_KEY`, `ASAAS_API_KEY`, etc.) vazias/desativadas, e `PYTEST_CURRENT_TEST=audit_visual` (bloqueando boot de worker PRISMA automático).
  3. Rodar um script de seed externo (em pasta de scratch fora do repo) gravando **apenas dados fictícios** no Postgres efêmero e redirecionando caminhos locais para uma pasta temporária externa.
  4. Iniciar `next dev` na porta `3010` com `NEXT_PUBLIC_API_URL=http://127.0.0.1:8010`.
  5. Executar as capturas Playwright nas 4 resoluções (`1440×900`, `1366×768`, `768×1024`, `390×844`), interceptando mutações (`POST/PUT/PATCH/DELETE`) na Fase 3.
- **Prós:** Fidelidade máxima ao PostgreSQL/JSONB real do Marco Zero; testa SSR/CSR, redirects públicos da Investigação 01, troca de clientes e telas autenticadas sem tocar produção.
- **Requisito adicional:** Confirmar tratamento da chave `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` presente em `frontend/.env.local` (se já é chave de desenvolvimento ou se devemos interceptar requests para Clerk no Playwright).

### Opção B — Wrapper Externo SQLite Efêmero + Env em Memória + Playwright *(Sem Docker)*
- **Como funciona:** Script wrapper fora do repositório replica `tests/conftest.py` (`@compiles(JSONB, "sqlite")` + `DATABASE_URL=sqlite:///...` em diretório temporário + redirecionamento de `data/` e `storage/` + chaves pagas vazias), inicia `uvicorn` na porta `8010` e `next dev` na porta `3010`.
- **Contras:** Menor paridade que PostgreSQL em consultas/DDL nativas (embora `main.py` trate falhas de `ALTER TABLE` com `rollback`).

### Opção C — Frontend Isolado com Mock 100% via Playwright `page.route` *(Sem Backend)*
- **Como funciona:** Sobe apenas `next dev` na porta `3010` com `NEXT_PUBLIC_API_URL=http://127.0.0.1:8999` (porta sem servidor) e intercepta 100% das requisições `/api/*` diretamente no Playwright retornando payloads fictícios.
- **Prós:** Isolamento absoluto do backend e de chaves externas.
- **Contras:** Não testa integração real FastAPI↔Next.js, respostas HTTP reais de auth/billing ou geração SSR conectada à API.

---

## 5. Checklist de Fixtures 100% Fictícias (Quando Autorizado)

1. **Perfis sintéticos:**
   - **Visitante anônimo** (sem token — Fase 1 / Jornada 1).
   - **Conta Parceiro/Consultoria Fictícia** (`demo.partner@example.test`, 2 workspaces na carteira: `Marca Demo Alfa` `@marca.alfa.demo` e `Marca Demo Beta` `@marca.beta.demo` — Jornadas 2 a 10).
   - **Conta Trial Fictícia** (`demo.trial@example.test` — para capturar banners/bloqueios de trial).
2. **Conteúdo e tokens sintéticos:**
   - Estudo PRISMA completo (6 módulos) + `ClientBriefing` preenchido para `Marca Demo Alfa`.
   - Planos Estúdio v3 em 4 horizontes (`12m`, `6m`, `3m`, `1m`) + fila semanal com itens em rascunho.
   - Tokens públicos sintéticos: `/r/demo-report-001`, `/aprovacao/demo-approval-001`, `/p/marca-alfa-demo`, `/mercado/segmento-demo`.
   - Itens fictícios de Radar, Comunidade, Cofre de Provas, Projetos/Kanban e Consultoria (reunião + 4 eixos).

---

## 6. Índice de Cobertura Inicial das 39 Páginas (Fase 0)

> Nota: A Auditoria 01 mapeou 40 pontos em `frontend/app/`, sendo **39 rotas de página (`page.tsx`)** e **1 Route Handler (`/api/diagnostic/route.ts`)**. Todas as 39 páginas iniciam em estado **Pendente**.

| # | Rota | Grupo | Status Fase 0 | Resoluções Pendentes |
|---|---|---|---|---|
| 1 | `/` | Pública / Landing | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 2 | `/raio-x` | Pública / PLG | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 3 | `/r/[token]` | Pública / Relatório | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 4 | `/mercado` | Pública / Research | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 5 | `/mercado/[slug]` | Pública / Research | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 6 | `/p/[slug]` | Pública / Linkpage | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 7 | `/aprovacao/[token]` | Pública / Aprovação | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 8 | `/trial` | Pública / Checkout | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 9 | `/ativar` | Pública / Ativação | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 10 | `/login` | Pública / Auth | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 11 | `/login/sso-callback` | Pública / OAuth | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 12 | `/termos` | Pública / Jurídico | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 13 | `/seguranca` | Pública / LGPD | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 14 | `/changelog` | Pública / Changelog | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 15 | `/checkup` | Redirect (`-> /`) | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 16 | `/checkup/como-calculamos` | Redirect (`-> /`) | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 17 | `/orion` | Redirect (`-> /`) | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 18 | `/privacidade` | Redirect (`-> /`) | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 19 | `/teste` | Redirect (`-> /`) | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 20 | `/dashboard` | Dashboard / Pilar 1 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 21 | `/dashboard/prisma` | Dashboard / Pilar 2 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 22 | `/dashboard/meu-negocio` | Dashboard / Pilar 2 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 23 | `/dashboard/pagina` | Dashboard / Pilar 2 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 24 | `/dashboard/persona` | Dashboard / Legado | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 25 | `/dashboard/estrategia` | Dashboard / Redundante | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 26 | `/dashboard/radar` | Dashboard / Radar | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 27 | `/dashboard/conteudo` | Dashboard / Pilar 3 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 28 | `/dashboard/biblioteca` | Dashboard / Pilar 3 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 29 | `/dashboard/projetos` | Dashboard / Pilar 3 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 30 | `/dashboard/copywriter` | Redirect (`-> /conteudo`) | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 31 | `/dashboard/plano` | Dashboard / Legado | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 32 | `/dashboard/mapa` | Dashboard / Mapa | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 33 | `/dashboard/resultados` | Dashboard / Pilar 4 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 34 | `/dashboard/consultoria` | Dashboard / Pilar 4 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 35 | `/dashboard/comunidade` | Dashboard / Pilar 4 | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 36 | `/dashboard/partner` | Dashboard / Partner | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 37 | `/dashboard/configuracoes` | Dashboard / Config | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 38 | `/dashboard/integracoes` | Dashboard / Mock | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |
| 39 | `/dashboard/comunicacao` | Dashboard / Tickets | **Pendente (Bloqueada Fase 0)** | 1440×900, 1366×768, 768×1024, 390×844 |

---

## 7. Decisões Solicitadas Antes de Avançar para a Fase 1

1. **Qual estratégia de isolamento autorizar** (`Opção A — Docker Postgres Efêmero`, `Opção B — Wrapper SQLite Efêmero`, `Opção C — Mock 100% Playwright` ou URL de staging já existente)?
2. **Autorização operacional para runtime isolado:** subir servidores dedicados em portas temporárias (`8010`/`3010`) com variáveis em memória e gravar capturas Playwright fora do repositório (`0` alterações no código-fonte).
3. **Instância Clerk (`NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`):** confirmar se a chave em `frontend/.env.local` já é de desenvolvimento/teste ou se devemos interceptar tráfego de rede para o Clerk no Playwright durante as capturas.
