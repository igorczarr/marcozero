# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O PEMEE tem **Passo 01 saneado + Passo 02 deterministico funcionando em producao no Neon** (`vrtice-piloto-2026`, `tenant_id=7`, 15 tabelas `FORCE RLS`, 8 fontes, 41 observacoes, 57 codigos, 7 claims, 3 counterclaims).
- Evidencia competitiva ampliada (**5 players B2B BR**: `Mkt4Sales`, `Demand Consultoria`, `MktPass`, `B2B Agency`, `MarkP`): **nenhum** exibe honorarios nem garantias publicas na homepage; todos convertem via diagnostico/contato/WhatsApp.
- Convergencia `corroborated` (3–5 origens externas distintas): gargalo digital -> pipeline de vendas (Sebrae + 3 players B2B) e posicionamento *"maquina de vendas" / vendas complexas / ICP*.
- PRISMA segue 100% isolado (`PRISMA_ENABLED=false`).

## 2. Pontos Cegos, Riscos & Armadilhas Tecnicas
- **Falso sinal de preco desmascarado manualmente:** em `b2bagency.com.br`, `R$ 4 mil..R$ 20 mil/mes` era dropdown de **verba de marketing do lead** no formulario de contato (nao honorario); em `markp.com.br`, `US$ 4/US$ 1` era citacao ESG de Cornell em post de blog. Mantido como `counterclaim` explicito no piloto.
- **Lacuna comercial critica:** `0` entrevistas primarias humanas (JTBD/Win-Loss) e `vrtice.com.br` fora do ar (DNS `getaddrinfo failed`). **Nenhum** dado de dor de compra, objecao ou disposicao a pagar **R$ 10.000** esta corroborado ainda.
- **Descompasso de universo (Sebrae x B2B complexo):** o estudo Sebrae (`n=3.081`) pesa MEI/ME/EPP (76,2% MEI solo), enquanto Mkt4Sales/B2B Agency vendem para times comerciais complexos. Registrado como `counterclaim` `high`.
- **Contratos automaticos:** todo `modules/pemee/*.py` deve ter `<= 300` linhas (maior hoje: `research_service.py` com 285L; `public_fetcher.py` 282L; `study_repository.py` 276L; `study_audit.py` 274L; `study_service.py` 258L). `database/pemee_models.py` esta em 311L (`SLOP-002` warn).
- **Harness local fora do git:** `.antigravityignore`, `AGENTS.md`, `.agents/CLAUDE_FLASH_PROTOCOL.md`, `.agents/CODE_SKELETON.md`, `.agents/workflows/*` e `.agents/memory/NEXT_PROMPT.md` sao apenas locais (nunca usar `git add .`).
- **Providers LLM:** `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.

## 3. Trade-offs & Dissonancias
- Executar o Passo 02 100% deterministico (zero LLM) eliminou fragilidade de API e alucinacao de citacoes; o custo e curadoria humana/JSON explicita nas claims e counterclaims.
- Permitir `Gate Estudo = PASS` sem entrevistas (com `warning` obrigatorio + banner `NAO CORROBORADO` em `01_consumer_intelligence.md`) cria risco psicologico de tratar `PASS` tecnico como validacao comercial — mitigado por manter a revisao humana obrigatoria (`FAIL` intencional no piloto real).
- `ClientBriefing #198` (ticket historico R$ 500, programa anterior R$ 5.000 -> meta R$ 10.000) segue carimbado como autodeclaracao 1P (`client_first_party_crm`), incapaz de corroborar sozinho.

## 4. Alavancas 80/20
- **Antes de abrir Etapa 4 (Modelagem):** (1) corrigir DNS de `vrtice.com.br`; (2) realizar 3–5 entrevistas reais JTBD/Win-Loss usando `docs/pemee/ROTEIRO_ENTREVISTA_JTBD_WINLOSS.md`; (3) revisar as 5 claims criticas via `review-claim`.
- No extrator futuro, considerar excluir `<form>` e snippets de blog da lista de `price_mentions` para reduzir falsos positivos.
