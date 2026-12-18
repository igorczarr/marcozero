# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O PRISMA 2.3 fechou os vazamentos estruturais P0 no Data Plane e na Inteligência Competitiva: no Estudo `#297`, `amazon` saiu de `DIRECT`, IBGE geodésia (`E-029`) e finanças pessoais (`E-051`) foram eliminados, `E-015..E-018` colapsaram num único `independence_group` e todos os 7 concorrentes agora usam páginas oficiais reais (`omie.com.br`, `contaazul.com`, `bling.com.br`, `clickup.com`, `agendor.com.br`, `pipedrive.com`, consultorias B2B).
- O sistema deixou de mascarar fragilidades: `prisma-eval` (`0` erros, `16` warnings) e `coherence_auditor` (`0` erros, `1` warning) aprovaram a integridade formal, enquanto o próprio painel independente em 3 papéis (`gemini-3.1-flash-lite-preview`) deu **`59.0/100` (`REPROVADO`)** e manteve `G1_EXPLORATORY` — comportamento desejável de um motor que se recusa a certificar decisões comerciais sem pesquisa primária.

## 2. Pontos Cegos & Riscos Silenciosos
- **Alucinação numérica sutil em texto livre de seção (`S02` vs Quality Gate):** mesmo com `prisma-eval` e `coherence_auditor` em `PASS`, a leitura integral do `#297` revelou que a LLM escreveu `Alpha de Krippendorff | 0.72 | APROVADO` em `S02` enquanto o Quality Gate real (`## 0`), `S05`, `S12` e o parecer metodológico registram `alpha=0.615 < 0.667` (`Não`). Números de governança devem ser injetados deterministicamente ou auditados contra `quality_gate`.
- **Tabela `0A` vazia no livro `#297`:** `prisma_complete_book_renderer.py` procurou `corpus_manifest.get("by_platform")`, chave ausente em `corpus_audit_manifest.json`, deixando o cabeçalho de `## 0A` sem linhas.
- **Rotulagem apressada na tabela de custos de `S07`:** a LLM marcou 7 dos 8 componentes de custo como `Validado` quando a economia unitária de entrega ainda é `E5_unknown` antes dos 3–5 pilotos pagos.
- **Delta grande ainda não commitado:** todo o trabalho PRISMA 2.2 + 2.3 está apenas no working tree local sobre `93fa429`, sem `verify-fast` global pós-edição e misturado a alterações antigas de `frontend/`, `data/` e `storage/`.
- **Profundidade vs teto de 160 sinais digitais:** `S13`–`S15` ficaram curtas (~350–400 chars cada) e 16 evidências em 6 findings ainda deixam `1` warning de evidências de findings não citadas nas seções e nota `1/4` em Diagnóstico de Marca (`E5_UNKNOWN`).

## 3. Trade-offs & Dissonancias Abertas
- **Queda de `alpha` para `0.615` após saneamento rigoroso:** limpar `amazon`, geodésia e ruído pessoal melhorou a pertinência real, mas reduziu a concordância entre codificadores de `0.648` para `0.615` (`< 0.667`), forçando `S04/S05/S12` para `PARTIAL`. O trade-off é saudável, mas pede calibração do codificador VoC ou revisão humana da taxonomia.
- **Síntese via Gemini com rotação sob `429/503`:** `OPENAI_API_KEY` está sem saldo (`429`); Gemini funcionou bem com `PRISMA_SYNTHESIS_PROVIDER=gemini`, porém oscilações 429/503 exigem manter separação estrita entre pool de síntese e pool de revisão independente.

## 4. Alavancas 80/20 (Maior Retorno Agora)
1. **Blindagem determinística de números de governança + fix da tabela `0A` (30 min):** injetar a tabela de Quality Gate/Alpha deterministicamente (ou checar divergência de `alpha` e status `Validado` em `S07` no `coherence_auditor.py`) e corrigir as chaves de `corpus_manifest` em `0A`, fechando 100% da coerência editorial antes de commitar o PRISMA 2.2/2.3 com `verify-fast` + `@release-audit`.
2. **Ingestão real Classe A + Classe B:** coletar 12 entrevistas estruturadas (4 grupos x 3) e 3–5 pilotos pagos para destravar `G2/G3`, validar custo/hora de entrega vs `R$ 800` e tirar a rubrica 10D da banda `59.0/100`.
3. **Cockpit VRTICE com fluxo nativo de adjudicação e ingestão Classe A:** conectar `/strategic-book*`, `/decision-loop/*` e `/primary-ingestion` na UI VRTICE para transformar o livro auditado em ferramenta operacional viva.

## 5. Pulso Atual
- **Estado:** `ruff check` limpo, `61 passed` na suíte PRISMA (`tests/test_prisma_2_*.py` + `tests/test_prisma_phase*.py`), Estudo `#297` com `prisma-eval` **PASS** (`0` erros, `16` warnings) e `coherence_auditor` **PASS** (`0` erros, `1` warning).
- **Risco Principal:** Commitar sem `verify-fast` global ou enviar o `#297` para auditoria externa mantendo a contradição `0.72` vs `0.615` em `S02` e a tabela `0A` vazia.
