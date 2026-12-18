# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **PRISMA 2.4 concluido e certificado no Estudo `#299` (Peca 1 + Peca 2)**; proximo passo e commit seletivo + `git push origin main` local e liberacao da Etapa 1–2 de `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 (`fase19` em Postgres real).

## Feito Nesta Sessao
- **Ciclo 1 (`c7b7f3c`, local):** `GovernanceFactsRegistry` v2 (`governance_facts.py`), revisao `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 (7 bloqueios P0 corrigidos; `fase19` bloqueada ate liberacao), e Estudo `#298` certificado (`60.5/100`, PASS/PASS).
- **Saneamento & Governanca PRISMA 2.4:** bloqueio de financas pessoais, IBGE racial/saneamento, IPCC e TCU em `corpus_auditor.py` (0 ruído no `#299`, 160 evidencias B2B, teto `45.6%`); 3 progressoes independentes `0C` (`quality_gate.py`); `coherence_auditor` elevado para **20 checks**; funil `0A` exaustivo + warnings explícitos (`prisma_complete_book_renderer.py`).
- **Entrega em 2 Pecas (`#299`, Neon):** Peca 1 (`EXECUTIVE_STRATEGIC_PLAYBOOK_VRTICE_STUDY_299.md/.pdf`, `175 KB`, 3 SVGs VRTICE, Modulos M1–M6 + Modulo 7 modelado em `Jay Abraham Letter #50`) + Peca 2 (`STRATEGIC_INTELLIGENCE_BOOK_VRTICE_PRISMA_2_3_STUDY_299.md/.pdf`, `292 KB`).
- **Resiliencia LLM & Auditoria:** `_parse_llm_json` e validação de checkpoints sem `{}` vazio, titulos canonicos `S01..S15`, poda deterministica de citacoes `NOT_SUPPORTED`, e sintese `gemini-3.1-flash-lite` vs revisor `gemini-flash-lite-latest` (`8 SUPPORTED`, `1 PARTIALLY_SUPPORTED`, `0 NOT_SUPPORTED`).

## Arquivos em Jogo
- `modules/prisma_engine/{corpus_auditor,quality_gate,coherence_auditor,full_book_synthesizer,executive_playbook_builder,decision_defense}.py`
- `modules/exports/{prisma_complete_book_renderer,prisma_executive_playbook_renderer}.py`
- `scripts/generate_full_audit_study_prisma21.py`, `tests/test_prisma_governance_facts.py`, `docs/prisma/RESEARCH_CORE_SPEC.md`

## Status de Verificacao
- **`verify-fast` global:** VERDE (`5 checks em 345,7s`: secret scan, TS frontend, build frontend, ruff, pytest).
- **Suite PRISMA:** **80 passed** (`test_prisma_governance_facts` + `test_prisma_2_*` + `test_prisma_phase*`); fixtures `data/` restaurados.
- **Estudo `#299`:** `prisma-eval` PASS (`0` erros / `9` warnings), `coherence_auditor` PASS (`0` erros / `2` warnings, `20` checks), Rubrica 10D **`68.5/100`** (`sem Classe A/B`).
- **Git:** `HEAD = c7b7f3c` (`[ahead 2]` vs `origin/main`) + alteracoes PRISMA 2.4 no working tree aguardando commit seletivo e push local.

## Proximo Passo Atomico
- Realizar commit seletivo do PRISMA 2.4 (excluindo `frontend/`, `data/`, `storage/`, `prisma/`) + `git push origin main` no terminal local, aprovar `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 e iniciar Etapas 1–2 em PostgreSQL real (Neon).
