/plan /grill-me

Memoria `.agents/memory/` atualizada apos a **aposentadoria e isolamento nao-destrutivo do PRISMA (`ADR-13`, `PRISMA_ENABLED=false`)**. Leia `LONG` (Secao 1 atualizada + `ADR-13`) -> `MEDIUM` -> `SHORT` -> `INTELLIGENCE`.

## Estado Verificado
- **Git:** `HEAD = d25c6da` (sincronizado com `origin/main`). Working tree com alteracoes locais nao commitadas de (a) PRISMA 2.4.1 + Research Core Etapas 1–3 (`fase19` ja aplicada no Neon com `rc_*` + `pgvector` + RLS estrito, preservada) e (b) aposentadoria & isolamento completo do PRISMA (`PRISMA_ENABLED=false` em backend + frontend + testes). `data/` rastreado limpo (ha arquivos nao rastreados gerados por testes em `data/` e caches em `storage/` — nunca usar `git add .`).
- **Verificacao:** `verify-fast` global **VERDE** (`5 checks em 370,5s`: Secret Scan PASS, TypeScript frontend `12,4s` PASS, Build frontend `49,5s` PASS, Ruff `0,1s` PASS, Pytest `306,9s` PASS).

## Contratos-Chave Ativos
- `is_prisma_enabled()` (`modules/prisma_engine/flags.py`) default `false` (`PRISMA_ENABLED=false` em `.env.example`).
- `main.py` nao monta `/api/prisma*` nem `/api/persona*`, nao roda boot recovery de PRISMA e devolve `410 Gone` em `/api/business-memory/prisma-suggestions*` e `/api/studio/dossier/prisma*`.
- `extract_study_dna_and_gate` (`modules/studio/editorial_blueprint.py`) destrava o `Estudio` diretamente pelo `ClientBriefing` (`Meu Negocio`).
- Frontend ativo tem zero chamadas `/api/prisma`, zero links `/dashboard/prisma` e zero mencoes `"PRISMA"` (guardado por `tests/test_prisma_retirement_isolation.py`); `/dashboard/prisma` e `/dashboard/persona` redirecionam para `/dashboard/meu-negocio`.
- Suites legadas PRISMA (`s0/s1/s3/s6`) usam fixture `autouse` com `PRISMA_ENABLED=true` sem enfraquecer assercoes; `test_prisma_research_core_stage3_ingestion_lgpd.py` valida que a rota `rc` existe no router mas nao esta montada no `main.py`.

## Proxima Decisao Atomica (conduza o `/grill-me` daqui)
1. Organizar e executar commit seletivo (separando ou consolidando isolamento PRISMA `ADR-13` e Research Core Etapas 1–3, deixando `data/` e `storage/` de fora) + `git push origin main`.
2. Definir qual sera o novo foco de produto do **Marco Zero** sem PRISMA (ex.: evoluir `Meu Negocio` -> `Estudio` -> `Olavo` -> `Swipe File` -> `Raio-X`, ou desenhar uma camada enxuta de inteligencia de cliente acoplada direto ao `Meu Negocio`).
3. Decidir se isolamos `data/` nos testes (`tmp_path`) e excluimos componentes `Prisma*` legados do typecheck ou mantemos como esta.

Provocacao: Com o PRISMA isolado (`PRISMA_ENABLED=false`), o `Estudio` e o `Olavo` passaram a gerar copy apenas a partir do que o proprio cliente declara em `Meu Negocio` + `Swipe File` — antes de empilhar novas telas, decida se o proximo salto 80/20 do Marco Zero e alimentar o Olavo com sinais reais (Raio-X + performance das pecas publicadas) ou limpar a fundacao (commit seletivo + higiene de testes).
