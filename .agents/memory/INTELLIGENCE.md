# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O PRISMA 2.4 fechou a lacuna de aplicabilidade comercial com duas pecas coerentes (`Playbook Executivo` + `Livro de Auditoria`, `68.5/100`), separacao real de provedores cross-geracao (`3.1-flash-lite` vs `flash-lite-latest`), e saneamento P0 de corpus (`0` ruído de financas pessoais, IBGE racial ou IPCC no `#299`).
- A coerencia epistemologica permanece integra: `Maturidade Metodologica = EXPLORATORY (score 79, alpha 0.517)`, `Validacao de Mercado = NOT_STARTED` e `Validacao Comercial = NOT_STARTED` enquanto nao houver Classe A/B.

## 2. Pontos Cegos & Riscos Silenciosos
- **Cobertura rasa dos findings (`9/160` evidencias):** apenas 4 findings e 2 decisoes sustentam o nucleo do `#299`; parte dos 160 registros saneados fica subutilizada fora do resumo de corpus.
- **Fit semantico do Swipe File:** `select_best_swipe_letter_for_study` escolheu `Jay Abraham #50 (Dutch Auction)` por overlap lexical; formatos agressivos de leilao/urgencia precisam de filtro de adequacao de modelo de negocio B2B consultivo antes de escalar para outros clientes.
- **Risco comercial do Modulo 7 pronto:** entregar hooks, VSL, LSL e 5 anuncios prontos em texto fluido cria a ilusao de campanha validada se a equipe ignorar o aviso de hipotese (`E4`/`E5`) antes das 12 entrevistas e 3–5 pilotos pagos.
- **SPOF de provedores LLM:** `OPENAI_API_KEY` segue em `429` sem saldo e modelos `gemini-3.5-flash-lite`/`flash-lite-latest` oscilam `503` em payloads grandes; o pipeline inteiro hoje depende da disponibilidade de uma unica chave Gemini.
- **`RESEARCH_CORE_SPEC.md` v1.1 sem prova em Postgres:** SQLite de testes nao valida RLS, `set_config(..., true)`, FKs compostas, `pgvector` HNSW ou triggers `DEFERRABLE`; toda a confiabilidade prometida pela Fase 1 depende de testes contra Neon/PostgreSQL real.

## 3. Trade-offs & Dissonancias Abertas
- **`alpha` caiu de `0.615` (`#297`) para `0.517` (`#299`):** retirar ruído aumentou honestidade metodologica, mas reduziu concordancia automatica (`< 0.667`). Nao baixar o limiar; resolver com taxonomia + adjudicacao humana na Fase 1.
- **Escopo contido intencionalmente:** ClickBank/Offer Intelligence, 10 especialistas autonomos, DSPy, algoritmo autoaprendiz e Cockpit UI seguem bloqueados para Fase 2+ ate o loop com 1 entrevista real funcionar ponta a ponta.

## 4. Alavancas 80/20 (Maior Retorno Agora)
1. **Executar Etapas 1–8 do `RESEARCH_CORE_SPEC.md` v1.1 com 1 entrevista real Classe A:** provar `rc_*` + RLS + dupla codificacao + adjudicacao imutavel em Postgres/Neon antes de abrir qualquer tela de Cockpit.
2. **Calibrar `select_best_swipe_letter_for_study` + cobertura de findings:** filtrar cartas do Swipe File por ticket/modelo B2B e exigir `>= 6–8` findings cobrindo mais dos 160 registros.
3. **Commit seletivo + `git push` imediato:** proteger `cad1c7c`, `c7b7f3c` e o PRISMA 2.4 antes de tocar o schema `fase19`.

## 5. Pulso Atual
- **Estado:** `c7b7f3c` (`[ahead 2]`) + PRISMA 2.4 uncommitted no working tree; `verify-fast` VERDE (`345,7s`); 80 testes PRISMA passando; `#299` PASS/PASS (`68.5/100`).
- **Risco Principal:** iniciar `fase19` com work uncommitted/unpushed ou deixar o Modulo 7 ser usado comercialmente sem rodar as entrevistas Classe A e os pilotos pagos.
