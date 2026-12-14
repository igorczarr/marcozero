# Memoria de Longo Prazo - orion-social-suite
<!-- Teto rigoroso: 80 linhas | Atualize apenas em mudancas estruturais definitivas -->

## 1. Identidade e Tese do Produto
- **Projeto:** orion-social-suite
- **Nicho / Vertical:** Marketing, Branding, Inteligencia de Mercado & Conversao (PRISMA / Marco Zero — um produto VRTICE)
- **Proposta de Valor Central:** Plataforma de inteligencia estrategica (Persona, Mercado, Branding, Estrategia) com memoria hierarquica Macro-Nicho -> Subnicho e motor comercial de alta conversao.

## 2. Arquitetura Raiz
- **Stack:** Python (PRISMA, DuckDB, Parquet, ChromaDB, Scrapers/Apify, Playwright) | Frontend Marco Zero (Next.js)
- **Higiene de Repo:** codigo separado de dados/caches/builds (ver `.antigravityignore`).

## 3. Decisoes Arquiteturais Definitivas (ADRs)
- [ADR-01] Modulos e componentes coesos (<300 linhas), contratos tipados na fronteira.
- [ADR-02] Validacao via `verify-fast`; conferencias visuais feitas manualmente em `localhost`.
- [ADR-03] Chats descartaveis (~100-150 passos) ancorados em `.agents/memory/`.
- [ADR-04] **Identidade Oficial VRTICE · Marco Zero:** Marco Zero e produto oficial da VRTICE (`assets/vrtice_logo.png` / `vrtice_symbol.png`), utilizando estritamente a paleta oficial de 5 cores (`#090909` Preto, `#131E34` Blue, `#3E2B1D` Marrom, `#C7A86F` Dourado, `#EFEBE0` Creme + `#FFFFFF`), com proibicao permanente de qualquer tom rosado, sem fotos genericas de capa e sem usar a palavra "dossie".
- [ADR-05] **Estudio 50/50 Autoral:** 50% estrutura/evidencias reais `[E0xx]` + 50% espacos abertos para prova humana (`[SUA PROVA REAL]` / `[SEU TOQUE AUTORAL]`), gerando roteiros especificos com base nos Pilares 1–3 da marca.
- [ADR-06] **Coleta Etica & Renderizacao Editorial:** Scraping respeita `robots.txt` sem burlar CAPTCHAs/logins; PDF oficial compilado via Playwright Chromium HTML/SVG com fallback `fpdf2` apenas em testes rapidos ou ausencia de Chromium.
- [ADR-07] **Vinculo Obrigatorio de Instagram & Zero Metricas Fake:** Todo workspace cliente exige `@instagram` valido (`TrackedProfile(is_client_account=True)`); `/dashboard` exibe apenas dados reais sincronizados ou estado vazio honesto, com Metas Dual-Horizon (Sharp & Romaniuk + Resposta Direta) e Proximos Passos abaixo do bloco Instagram/Metas.
- [ADR-08] **Navegacao em 4 Pilares + Estudo PRISMA Completo (6 Modulos):** UX consolidada em 4 pilares (`Inicio`, `PRISMA`, `Plano & Calendario`, `Resultados`) sincronizados pelo seletor global de cliente (`ActiveClientContext`) e Estudo PRISMA Completo unificado em 6 modulos com citacoes `[E0xx]`, export HTML/PDF VRTICE e modulo de saida `olavo_config_pack`.
- [ADR-09] **Olavo — Copywriter Senior Embutido no Estudio:** Agente nativo sem aba isolada (`/dashboard/copywriter` redireciona), configurado pelo PRISMA + Debriefing da peca + Resultados Regressos + `StyleMemoryStore` (re-hidratavel no PostgreSQL), gerando roteiros/legendas em silencio com `olavo_formula_snapshot` imutavel e aviso explicito ao divergir da formula.

## 4. Invariantes Inegociaveis
- Fronteira fisica entre codigo-fonte e Data Lake/caches (isolados em `.antigravityignore`).
- Copy de resposta direta sem cliches genericos de IA, com lexico humano direto e conformidade regulatoria (`CFO`/`CONAR`).
- Arquitetura Macro-Nicho -> Subnicho sem vazamento semantico entre clientes e isolamento completo em `tests/conftest.py`.
- Nunca expor segredos/chaves de API no codigo, prompts ou logs.
