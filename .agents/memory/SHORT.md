# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- PRISMA aposentado e isolado de forma nao-destrutiva (`ADR-13`, `PRISMA_ENABLED=false`); pronto para commit seletivo/push e definicao do proximo ciclo do Marco Zero.

## Feito Nesta Sessao
- Commit seletivo PRISMA 2.4 (`d25c6da`, sincronizado com `origin/main`).
- PRISMA 2.4.1 (`23` checks, filtro B2B Swipe File) + Research Core Etapas 1–3 (`fase19` aplicada no Neon com `rc_*` + `pgvector` + RLS estrito + cofre AES-256-GCM/LGPD) preservados intactos em disco/banco.
- Isolamento backend (`PRISMA_ENABLED=false` em `modules/prisma_engine/flags.py` e `.env.example`, zero rotas `/api/prisma*` e `/api/persona*` no `main.py`, middleware `410 Gone` em endpoints legados, desacoplamento de `editorial_blueprint.py`, `planning_engine.py`, `business_memory.py`, `content_studio.py`, `library.py`, `public_research.py`, `market_xray.py`).
- Limpeza frontend (navegacao, redirects `/dashboard/prisma` e `/dashboard/persona`, `MeuNegocioTabs.tsx` incluindo fechamento JSX, `configuracoes`, `conteudo`, `StrategyHub`, `NorthStarAndDiffPanel`, `SwipeDossierModal`, `estudio-v3`, `copywriter`, paginas publicas — zero chamadas `/api/prisma` e zero mencoes `"PRISMA"` na UI ativa).
- Criado `tests/test_prisma_retirement_isolation.py` e opt-in `PRISMA_ENABLED=true` nas suites legadas `s0/s1/s3/s6` sem enfraquecer assercoes.

## Arquivos em Jogo
- `main.py`, `modules/prisma_engine/flags.py`, `modules/studio/{editorial_blueprint,planning_engine}.py`, `routers/{business_memory,content_studio,library,market_xray,public_research}.py`
- `frontend/{app,components/dashboard,components/landing}/...`
- `tests/test_prisma_retirement_isolation.py`, `tests/test_prisma_s{0,1,3,6}_*.py`
- Preservados (nao commitados): `alembic/versions/fase19_research_core_evidence_layer.py`, `database/research_core*.py`, `modules/prisma_engine/rc_*.py`, `routers/prisma_research_core.py`

## Status de Verificacao
- `verify-fast` global **VERDE** (`5 checks em 370,5s`: Secret Scan PASS, TypeScript frontend `12,4s` PASS, Build frontend `49,5s` PASS, Ruff `0,1s` PASS, Pytest `306,9s` PASS).
- 5 fixtures rastreadas em `data/` restauradas via `git checkout --`.

## Proximo Passo Atomico
- Fazer commit seletivo das alteracoes de isolamento PRISMA + Etapas 1–3 (mantendo `data/` e `storage/` fora) + `git push origin main`, e conduzir `/plan /grill-me` para o proximo objetivo do Marco Zero sem PRISMA.
