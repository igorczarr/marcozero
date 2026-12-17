# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O núcleo intelectual **PRISMA 2.0** agora reflete integralmente a arquitetura de 5 Domínios (`D01–D15`), 8 escolas científicas, `Research Charter`, `Evidence Graph` em Postgres (`fase18`), `Quality Gate G0–G3` (8 dimensões) e compilação em **4 Peças / 11 Partes Editoriais** sob a identidade VRTICE (`ADR-04`, zero `"dossiê"`).
- O **Estudo `#289`** reconstruiu o Estudo `#287` (`@igorvrtice`) sobre **`10.620` relatos reais PT-BR** (`0` em espanhol, `scope_divergent=false`, `8` concorrentes reais ERP/CRM na SERP) mantendo honestamente `gate_level="G1_EXPLORATORY"` e `modality="market_scan"` enquanto não há dados `A_primary`/`B_internal`.

## 2. Pontos Cegos & Riscos Silenciosos
- **Contaminação por homônimos B2C no Google Play (`E002–E024` e `OBJ-02..05` do `#289`):** a busca por termos curtos como `"Asana"`, `"Bling"` e `"PagBank"` retornou aplicativos B2C de alto volume (`Asana Rebel: Yoga`, `Bling - Bate-papo por vídeo`, `Banco PicPay`, `Mercado Livre`) que dominaram o `ORDER BY engagement DESC`, poluindo as objeções de topo do `#289`.
- **Entrega inteira ainda não commitada:** todas as Fases 1–5 do PRISMA 2.0 estão no working tree local sobre `5ab6f2f`; qualquer queda de máquina ou `git reset` descuidado coloca o ciclo em risco sem commit auditado e push.
- **Teto `G1_EXPLORATORY` como risco comercial:** o motor agora barra promessas infladas, mas na prática todo estudo automático nasce em `market_scan`. Sem fluxo rápido de ingestão de 8–10 entrevistas reais (Classe A) na UI, o produto pode entregar "exploratório demais" para clientes que esperam decisão fechada.
- **Desconexão Backend 2.0 x Frontend VRTICE:** já existem endpoints v2 de Memory/Strategy/Copilot + `/strategic-book*` + `/decision-loop/*`, mas o frontend ainda não expõe o Cockpit nem o Book 2.0 (protótipo A/B anterior foi rejeitado pelo fundador por perder identidade).

## 3. Trade-offs & Dissonancias Abertas
- **`rebuild_study_287_prisma2.py` vs `PrismaPipeline.run()`:** a reconstrução usou o mesmo núcleo (`PersonaMLEngine`, `build_research_charter`, `run_all_five_domains_pipeline`, `Evidence Graph`, `Quality Gate`, `book_compiler`), mas a amostragem estratificada veio do Lake Silver pré-coletado; no fluxo end-to-end da UI (`PrismaPipeline.run()`), convém garantir leitura automática do Lake Silver da vertical quando o estudo tiver menos de 200 sinais frescos.
- **YouTube Data API HTTP 429:** a busca via Serper `/videos` + `youtube_comment_downloader` contornou o bloqueio sem custo extra de proxy, mas depende de créditos Serper.

## 4. Alavancas 80/20 (Maior Retorno Agora)
1. **`@release-audit` + Commit seletivo do PRISMA 2.0 (`Fases 1–5`):** proteger todo o trabalho verificado no `main` / `origin/main` com higiene estrita (zero `data/`/`storage/`).
2. **Filtro B2B/Productivity no `GooglePlayReviewsCollector` + re-amostragem de `#289`:** remover homônimos B2C (`genreId` / whitelist de pacotes ERP/CRM) para deixar 100% das citações `[E0xx]` e `OBJ-01..05` cirúrgicas ao comprador de gestão/CRM.
3. **Frontend VRTICE Cockpit + Fluxo Classe A:** expor as 4 Peças (`/strategic-book*`) e o Decision Loop (`/decision-loop/*`) em UI sob a paleta VRTICE real, com botão direto para subir entrevistas (Classe A) e destravar `G2/G3`.

## 5. Pulso Atual
- **Estado:** `HEAD = 5ab6f2f` + working tree PRISMA 2.0 completo (`verify-fast` VERDE em `347,2s`) + Neon em `fase18` + Corpus `10.620` + Estudo `#289` salvo.
- **Risco Principal:** Working tree grande ainda fora do Git + homônimos B2C da Play Store aparecendo nas objeções de topo do `#289`.
