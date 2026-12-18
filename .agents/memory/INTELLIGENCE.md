# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O pipeline **PRISMA 2.1** agora materializa a separacao arquitetural entre saneamento de dados (`corpus_auditor.py`, quarentena legal, boilerplate/off-topic), inteligencia analitica (`voc_classifier.py` em 8 planos + Krippendorff alpha + regra `>= 2` fontes `DIRECT` para `E2_corroborated`) e sintese sob contrato JSON Schema (`ai_synthesizer.py`, `contracts_v21.py`).
- A resistencia epistemologica foi comprovada em runtime independente: **`24/24` (100%)** na suite adversarial (`gpt-4o` + juiz `gemini-3.5-flash-lite`) e **`PASS`** no full-book do Estudo `#290` (`0` erros no `prisma-eval --full-book --require-semantic-review`), preservando `G1_EXPLORATORY` sem fabricacao causal.

## 2. Pontos Cegos & Riscos Silenciosos
- **Retracao defensiva de cobertura no Book `#290` (`used_evidence_count=4`, `3` findings):** ao aplicar o entailment estrito na sintese (`gpt-4o`), o modelo reduziu drasticamente as citacoes para apenas `4` evidencias unicas em `3` findings (com `6` warnings semanticos: `4` `SEMANTIC_CITATION_PARTIAL` e `2` `MODEL_CITATION_REVIEW_NEEDS_ADJUDICATION`). Isso zera erros formais, mas entrega um livro estrategico curto/conservador demais para um cliente pagante.
- **Dependencia de app reviews e sinais indiretos no Lake atual:** mesmo apos filtrar B2C homonimos e boilerplate FAQ/off-topic, o corpus Silver ainda tem baixa densidade de fontes `DIRECT` B2B profundas (fichas completas de concorrentes, precos, entrevistas Classe A e metricas Classe B).
- **Pacote pos-hardening sincronizado no Neon (Estudo `#291`):** `rebuild_study_287_prisma21.py` persistiu o Estudo `#291` (`parent_study_id=287`, `160` evidencias, `8` claims, `184` nos / `255` arestas, `G1_EXPLORATORY`, `score=79`) e regenerou os 11 arquivos + PDF oficial (`262.469` bytes) em `storage/exports/prisma_2_1_audit_bundle_290/`. Nota: na re-execucao do rebuild, `synthesize_domain2_from_bundle` caiu em `synthesis_mode="deterministic_fallback"` (enquanto a avaliacao dedicada `eval_study_290_with_prisma_eval.py` rodou com `gpt-4o` + `gemini-3.5-flash-lite` e passou com `0` erros).
- **Desconexao Backend 2.0/2.1 x Frontend VRTICE:** `frontend/` tem alteracoes locais nao commitadas fora do PRISMA 2.1, e o Cockpit VRTICE completo ainda aguarda alinhamento visual antes de expor `/strategic-book*` e `/decision-loop/*`.

## 3. Trade-offs & Dissonancias Abertas
- **Poda por cosseno (`>= 0.16`) + round-robin no `voc_classifier.py`:** garante claims coesos semanticamente e nao sufoca fontes diretas antes de `google_play`, mas depende de volume minimo de textos `DIRECT` por cluster para produzir `E2_corroborated` sem cair em `E3_inferred`.
- **Revisor semantico externo (`gemini-3.5-flash-lite`):** evita auto-aprovacao pelo `gpt-4o`, mas ainda sinaliza suporte parcial em reviews curtos onde a ligacao entre friccao de ferramenta e demanda de consultoria e inferida — reforçando que dados primarios nao sao opcionais.

## 4. Alavancas 80/20 (Maior Retorno Agora)
1. **Destravar Pesquisa Primaria Classe A + Classe B:** coletar 8–12 entrevistas reais com decisores PME e metricas internas de funil para sair do teto `G1_EXPLORATORY` e elevar a densidade de citacoes `E1`/`E2` reais.
2. **Aprofundar Coleta Direta B2B + Dimensoes Competitiva/Marca/Economica:** enriquecer o Lake com fichas estruturadas de concorrentes (precos, posicionamento, SLA, vulnerabilidades) para que o sintetizador tenha massa direta sem recuar para `used_evidence_count=4`.
3. **Alinhar e entregar Cockpit VRTICE + `rebuild_study_287_prisma21.py` sincronizado:** atualizar o estudo no Neon caso queira persistir o bundle endurecido e desenhar a interface VRTICE com fluxo nativo de upload/ingestao Classe A.

## 5. Pulso Atual
- **Estado:** `verify-fast` VERDE (`383,1s`), `54 passed` PRISMA, `40/40` Eval Suite, `24/24` adversariais, `#290` `PASS` (`0` erros, `6` warnings). PRISMA 2.1 pronto para commit seletivo em `main`.
- **Risco Principal:** Custo editorial da cautela (`3` findings / `4` evidencias citadas no `#290`) e ausencia de dados primarios Classe A/B para promover o estudo de `G1` para `G2/G3`.
