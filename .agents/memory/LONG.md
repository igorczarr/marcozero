# Memoria de Longo Prazo - orion-social-suite
<!-- Teto rigoroso: 80 linhas | Atualize apenas em mudancas estruturais definitivas -->

## 1. Identidade e Tese do Produto
- **Projeto:** orion-social-suite
- **Nicho / Vertical:** Strategic Market Intelligence & Growth Engineering (PRISMA / Marco Zero — um produto VRTICE)
- **Proposta de Valor Central:** PRISMA — Strategic Market Intelligence: departamento de inteligencia estrategica que investiga mercados, decodifica comportamentos, constroi conhecimento fundamentado no Evidence Graph e transforma evidencias em estrategias de crescimento.

## 2. Arquitetura Raiz
- **Stack:** Python (PRISMA, DuckDB, Parquet, ChromaDB, Scrapers/Apify, Playwright) | Frontend Marco Zero (Next.js)
- **Higiene de Repo:** codigo separado de dados/caches/builds (ver `.antigravityignore`).

## 3. Decisoes Arquiteturais Definitivas (ADRs)
- [ADR-01] Modulos e componentes coesos (<300 linhas), contratos tipados na fronteira.
- [ADR-02] Validacao via `verify-fast`; conferencias visuais feitas manualmente em `localhost`.
- [ADR-03] Chats descartaveis (~100-150 passos) ancorados em `.agents/memory/`.
- [ADR-04] **Identidade Oficial VRTICE · Marco Zero:** Marco Zero e produto oficial da VRTICE (`assets/vrtice_logo.png` / `vrtice_symbol.png`), utilizando estritamente a paleta oficial de 5 cores (`#090909` Preto, `#131E34` Blue, `#3E2B1D` Marrom, `#C7A86F` Dourado, `#EFEBE0` Creme + `#FFFFFF`), com proibicao permanente de qualquer tom rosado, sem fotos genericas de capa e sem usar a palavra "dossie".
- [ADR-05] **Parametros Experimentais de Comunicacao & Olavo Limitado por Evidencia:** Proporcoes editoriais (`50/50` autoral/evidencias e `60/40` marca/ativacao) sao parametros iniciais testaveis (Binet & Field), nao regras universais. Olavo e limitado pelas evidencias do Evidence Graph (`E1–E5`) e simulacoes sinteticas nunca substituem participantes humanos reais.
- [ADR-06] **Coleta Etica & Renderizacao Editorial:** Scraping respeita `robots.txt` sem burlar CAPTCHAs/logins; PDF oficial compilado via Playwright Chromium HTML/SVG com fallback `fpdf2` apenas em testes rapidos ou ausencia de Chromium.
- [ADR-07] **Vinculo Obrigatorio de Instagram & Zero Metricas Fake:** Todo workspace cliente exige `@instagram` valido (`TrackedProfile(is_client_account=True)`); `/dashboard` exibe apenas dados reais sincronizados ou estado vazio honesto, com Metas Dual-Horizon (Sharp & Romaniuk + Resposta Direta) e Proximos Passos abaixo do bloco Instagram/Metas.
- [ADR-08] **PRISMA Strategic Market Intelligence (5 Dominios · 15 Dimensoes · 4 Pecas de Entrega):** Nucleo intelectual do Marco Zero operando sob `Research Charter` (AAPOR 2026), `Evidence Graph` (`Fonte -> Evidencia -> Constructo -> Insight/Hipotese -> Decisao -> Experimento`), Classes `A/B/C/D`, niveis `E1–E5` e Quality Gate multidimensional `G0–G3`. Entrega em 4 pecas integradas (`Executive Intelligence Brief`, `Strategic Intelligence Book` de 11 partes, `Evidence & Methodology Annex`, `Strategic Intelligence Cockpit`), preservando retrocompatibilidade das APIs v1/v2 durante a transicao.
- [ADR-09] **Olavo — Copywriter Senior Embutido no Estudio:** Agente nativo sem aba isolada (`/dashboard/copywriter` redireciona), configurado pelo PRISMA + Debriefing da peca + Resultados Regressos + `StyleMemoryStore` (re-hidratavel no PostgreSQL), gerando roteiros/legendas em silencio com `olavo_formula_snapshot` imutavel e aviso explicito ao divergir da formula.
- [ADR-10] **PRISMA 2.1 · Separacao Estrita Data Plane -> Analytical Intelligence -> AI Synthesis & Avaliacao Independente:** A IA sintetizadora nunca recebe registros brutos de 10k+ diretamente nem aprova seu proprio trabalho; consome apenas `StudyBundleV21` auditado e estratificado (com quarentena legal por fonte no `SOURCE_PERMISSION_REGISTRY`, filtro B2B 4 tiers, boilerplate/off-topic excluido e `E2_corroborated` exigindo `>= 2` fontes `DIRECT` fora de app reviews adjacentes), passa por Quality Gate nao-compensatorio (`G0–G3`) e é validada por suite deterministica (`prisma-eval`) + juiz semantico de modelo independente.
- [ADR-11] **Governanca Deterministica v2 & Progressao Multidimensional:** alpha, `n` amostral, % por plataforma, gates, status de aprovacao e rotulos `Validado` sao fatos do `GovernanceFactsRegistry` (`governance_facts.py`); `normalize_sections_and_findings` aplica enforcement unico e `coherence_auditor` (20 checks) bloqueia divergencias, "4 fases" canonicas, rotulacao epistêmica em nível de plataforma, prova social de terceiros e promessa de "migracao sem riscos". `Validado` exige evidencia primaria Classe A/B e as progressões `Maturidade Metodologica`, `Validacao de Mercado` e `Validacao Comercial` são avaliadas de forma independente.
- [ADR-12] **PRISMA 2.4 · Entrega em Duas Pecas & Separacao Cross-Geracao:** Toda entrega estrategica gera duas pecas distintas e coerentes com o mesmo Evidence Graph: (1) *Playbook Estrategico Executivo* (texto corrido nos 6 alvos + 3 SVGs nativos VRTICE + Modulo 7 com ganchos, calendario, VSL, LSL e anuncios modelados em carta real do `swipefile_catalog.json`) e (2) *Livro de Auditoria & Evidencias* (Tabela 0A exaustiva, 0C progressões, warnings `prisma-eval` explícitos, 20 checks e rastreabilidade). Sintese e revisao independente usam geracoes distintas de modelo.

## 4. Invariantes Inegociaveis
- Fronteira fisica entre codigo-fonte e Data Lake/caches (isolados em `.antigravityignore`).
- Copy de resposta direta sem cliches genericos de IA, com lexico humano direto e conformidade regulatoria (`CFO`/`CONAR`).
- Arquitetura Macro-Nicho -> Subnicho sem vazamento semantico entre clientes e isolamento completo em `tests/conftest.py`.
- Nunca expor segredos/chaves de API no codigo, prompts ou logs.
