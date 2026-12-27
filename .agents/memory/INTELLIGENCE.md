# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O PEMEE saiu do papel e agora tem **inteligencia real rastreavel em producao no Neon** (`vrtice-piloto-2026`, `tenant_id=7`, `Gate Pesquisa = PASS`, RLS provado com `pemee_app_rw`, SHA-256 idempotente).
- Evidencia competitiva real inicial (3 consultorias B2B BR): **nenhuma** expoe preco ou garantia publicamente; todas convertem via diagnostico/reuniao e WhatsApp (`Mkt4Sales`, `Demand Consultoria`, `MktPass`).
- Evidencia institucional real (**Sebrae** Radar Mercado Digital 2026, `n = 3.081`): `59,2%` operam digital com 1 pessoa (`76,2%` MEI, `42,2%` ME, `28,9%` EPP); `78,8%` usam apenas 1–2 canais.
- PRISMA segue 100% isolado (`PRISMA_ENABLED=false`).

## 2. Pontos Cegos & Riscos Silenciosos
- **Ruido real no extrator HTML (`public_fetcher.py` / `research_service.py`):**
  1. Fontes institucionais (`sebrae`) hoje criam registros em `pemee_competitors` / `pemee_offers` (`Mercado PME Brasil (Sebrae)`), poluindo analise competitiva.
  2. Nav/footer (`Alto contraste`, `Enviar`, `Conteudos Gratuitos...`) vazam para `ctas` e `excerpt_candidates`.
  3. Regex de preco truncou `R$ 13,5` (sem unidade `mil/milhoes/bilhoes`).
  4. `detect_access_block` casa substring `g-recaptcha` em HTML inteiro, bloqueando sites normais com formulario de contato (`b2bagency.com.br`, `markp.com.br`).
  5. `ingest_manual_capture` sem `excerpts` trunca `raw_text[:500]` na `Observation` (texto integral segue salvo em `pemee_source_snapshots.raw_text`).
- **Infraestrutura do piloto:** `https://www.vrtice.com.br/` falhou resolucao DNS (`getaddrinfo failed`) — gap real antes de vender consultoria de R$ 10.000.
- **Harness local fora do git:** `.antigravityignore`, `AGENTS.md`, `.agents/CLAUDE_FLASH_PROTOCOL.md`, `.agents/CODE_SKELETON.md` e `.agents/workflows/*` seguem apenas locais (nunca usar `git add .`).
- **Providers LLM:** `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.

## 3. Trade-offs & Dissonancias
- Executar o piloto real via CLI **antes** de criar `/api/pemee/*` ou UI validou o core e revelou 5 defeitos reais de extracao em 5 minutos — sem custo de retrabalho em frontend.
- `ClientBriefing #198` (R$ 5.000 autodeclarado, ticket medio R$ 500) ancora a transicao para R$ 10.000, mas **ainda faltam entrevistas independentes e win/loss real** de compradores.

## 4. Alavancas 80/20
- Na **Etapa 3**, antes de gerar prompts complexos: (a) limpar as 4 falhas de extracao acima + paginar/segmentar `raw_text` em `ingest_manual_capture`; (b) persistir `CodedObservation`, `Claim`/`Counterclaim`, `Segment`, `JobToBeDone` e `Gate Estudo` com **>= 2 fontes independentes** obrigatorias para `CORROBORATED`.
- Corrigir o DNS de `vrtice.com.br` e coletar ao menos 3–5 entrevistas reais/win-loss antes de declarar qualquer tese comercial como corroborada.
