# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **PEMEE Etapa 2** (`619e2d1`) commitada com higiene de testes/gitignore e **Piloto Real VRTICE (Passo 01)** executado com sucesso no **Neon PostgreSQL real** (`vrtice-piloto-2026`, `tenant_id=7`, `Gate Pesquisa = PASS`).

## Feito Nesta Sessao
- Higiene concluida: `swipe_profiler.AUDIT_EXPORT_PATH` e `annotation_tool.DEFAULT_GOLD_DATASET_PATH` isolados em `tests/conftest.py`; caches/exports de `storage/` e `data/persona_niche_cache/` adicionados ao `.gitignore`; arquivos rastreados mutados restaurados.
- `modules/pemee/research_service.py` (297 linhas) blindado contra `expire_on_commit` sob `FORCE ROW LEVEL SECURITY`.
- Commit `619e2d1`: 14 arquivos explicitos da Etapa 2 + higiene (sem harness local).
- Piloto real VRTICE (`vrtice-piloto-2026`, `tenant_id=7`) no Neon via `python -m modules.pemee.cli`:
  - `6` fontes (`client_first_party_crm` #198 sem PII, 2 `sebrae`, 3 `competitor_public_web`: `Mkt4Sales`, `Demand Consultoria`, `MktPass`), `6` snapshots, `26` observacoes, `4` entradas em `competitors`, `5` ofertas, `5` criativos, `1` avaliacao `Gate Pesquisa = PASS`.
  - **Deduplicacao SHA-256** provada em producao (`Mkt4Sales`: `deduplicated=true`, `observations_created=0`).
  - **RLS real** provado com `SET LOCAL ROLE pemee_app_rw`: `tenant_id=7` le tudo; `tenant_id=999` le `0` nas 9 tabelas.
  - Relatorio gerado: `docs/pemee/PILOTO_VRTICE_PESQUISA_AUDIT.md` (zero PII).

## Status de Verificacao
- Ruff: `All checks passed!`
- Pytest (`constitution`, `research_funnel_slice`, `prisma_retirement_isolation`): **17 passed**.
- Neon `alembic current`: `fase20_pemee_research_funnel_core (head)`.
- `database/swipe_profiles_audit_s3.json` e `storage/lake/gold/classifier_annotations.jsonl`: limpos.

## Proximo Passo Atomico
- Iniciar **Etapa 3 do PEMEE (Motor de Estudo — Passo 02)** sobre `vrtice-piloto-2026`: corrigir ruido do extrator (fontes institucionais fora de `competitors`, nav/footer/preco truncado, `raw_text[:500]`) e construir `CodedObservation`, `Claim`/`Counterclaim`, `Segment`, `JobToBeDone`, `Gate Estudo` e entregaveis `01`–`03`.
