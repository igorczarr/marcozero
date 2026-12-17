/plan /grill-me

A memória em `.agents/memory/` (`SHORT.md`, `MEDIUM.md`, `LONG.md`, `INTELLIGENCE.md`) está atualizada após a conclusão e validação das **5 Fases do PRISMA 2.0** e a reconstrução auditada do Estudo `#287` (`#289`).

### Estado Verificado do Repositório e Banco
- **Git:** `HEAD = 5ab6f2f` (`chore(ci): trilha de manutencao - verify-fast exit 0`); toda a entrega **PRISMA 2.0 (Fases 1, 1B, 2, 3, 4 e 5)** está validada no working tree local (ainda não commitada).
- **Neon PostgreSQL:** `alembic current = fase18_prisma_evidence_graph (head)`; Estudo `#287` preservado intacto e **Estudo `#289`** (`parent_study_id=287`, `schema_version=2`) persistido com `184` evidências estratificadas, `193` nós no Evidence Graph, `gate_level="G1_EXPLORATORY"`, `scope_divergent=false`.
- **Data Lake & Artefatos:** `storage/lake/silver/niche=estruturacao-operacional-crm-pme/signals.parquet` com **`10.620` registros limpos** (`pt: 10618`, `en: 2`, `es: 0`); PDF oficial VRTICE em `storage/exports/Strategic-Intelligence-Book-VRTICE-Rebuild-287.pdf` (`342.727` bytes) e artefato `ESTUDO_PRISMA_2_0_VRTICE_REBUILD.md`.
- **Última Verificação:** `verify-fast` global **VERDE** (`5` checks em `347,2s`: Secret Scan, TypeScript `8,3s`, Build `36,8s`, Ruff `0,1s`, Pytest `299s`) e `36 passed` na suíte direcionada `S2` + Fases 1–5.

### Contratos-Chave e Principal Ponto Cego
- **Contratos críticos:** importar `database.models` antes de `database.marco_zero_models`; `DATA_GOVERNANCE_MATRIX` em `sources.py` com `len == 9`; zero `"dossiê"` (`ADR-04`); `60/40` e `50/50` sempre como `experimental_initial_parameter` (`ADR-05`).
- **Principal Ponto Cego:** no corpus Google Play (`9.408` reviews), termos curtos (`Asana`, `Bling`, `PagBank`) capturaram homônimos/apps de consumo de alto volume (`Asana Rebel: Yoga`, `Bling - Bate-papo por vídeo`, `Banco PicPay`, `Mercado Livre`), que apareceram no topo por engajamento (`OBJ-02..05` e `E002–E024` do `#289`).

### Próxima Decisão Atômica (conduza o `/grill-me` a partir daqui)
1. Executar **`@release-audit` + commit seletivo** do PRISMA 2.0 em `main` (excluindo `data/`/`storage/` e `database/swipe_profiles_audit_s3.json`); e/ou
2. Adicionar filtro de categoria B2B/Productivity no `GooglePlayReviewsCollector` (`app_reviews.py`) + re-gerar a estratificação do Estudo `#289`/`#290` e conectar o Lake Silver automaticamente dentro de `PrismaPipeline.run()`; e/ou
3. Desenhar sob identidade VRTICE real a interface do **Strategic Intelligence Cockpit** (`/strategic-book*` + `/decision-loop/*` + ingestão de entrevistas Classe A para destravar `G2/G3`).
