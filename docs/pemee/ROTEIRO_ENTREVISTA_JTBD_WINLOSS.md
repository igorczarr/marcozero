# Roteiro Reutilizavel — Entrevistas JTBD Switch & Win/Loss (PEMEE / LGPD)

> O PEMEE e uma sintese metodologica fundamentada em praticas consolidadas, ainda nao declarada como cientificamente validada; sua eficacia integrada sera demonstrada progressivamente por aplicacoes reais, auditorias e resultados comerciais.

## 1. Objetivo
Coletar **evidencia primaria humana independente** (`primary_human_research`, `KB-01`) reconstruindo decisoes **reais passadas** de compra ou recusa. Nunca perguntar hipoteses futuras (ex.: *"voce pagaria R$ 10.000?"*).

## 2. Perfil Amostral Recomendado (3 a 5 entrevistas de 15–25 min)
- **1–2 clientes** que compraram o servico/programa anterior (*Win*).
- **1–2 leads** que pediram proposta/diagnostico e **nao fecharam** (*Loss*).
- **1–2 decisores B2B** do perfil-alvo que contrataram alternativa/consultoria nos ultimos 6 meses.

## 3. Termo Resumido de Consentimento LGPD & Pseudonimizacao
Leia ou envie antes de iniciar:

> *"Esta conversa de 15–25 minutos tem finalidade exclusiva de pesquisa estrategica para melhorar nossos servicos. Sua participacao e voluntaria, voce pode interromper ou pedir exclusao a qualquer momento, e suas respostas serao registradas de forma pseudonimizada (sem nome, e-mail, CPF, telefone ou nome de empresa identificavel nos relatorios). Voce autoriza o registro anonimizado destas anotacoes?"*

**Regra de pseudonimizacao:** salve sempre com codigo (`P01`, `P02`, `P03`, ...), **nunca** com nome, `@`, e-mail, telefone ou CPF. Guarde a referencia do consentimento (ex.: `lgpd-2026-p01-whatsapp-ok`) fora do texto da transcricao.

## 4. Os 6 Blocos de Perguntas (JTBD Switch + Win/Loss)

1. **Gatilho / Push (o estopim real)**
   - *"Volta na semana em que voce decidiu buscar ajuda externa em marketing/vendas. O que tinha acabado de acontecer que fez voce pensar 'nao da mais para continuar assim'?"*
2. **Alternativas comparadas (concorrentes reais + status quo)**
   - *"Antes de falar com consultorias/agencias, o que voce tentou fazer por conta propria? Quais outras opcoes ou empresas voce comparou de verdade?"*
3. **Atracao / Pull (o que chamou atencao)**
   - *"Na proposta ou conversa que voce considerou mais forte, qual entregavel ou promessa fez voce pensar 'isso resolve o meu gargalo'?"*
4. **Habito / Inercia (o que segurava)**
   - *"Mesmo sabendo do problema, o que fez voce adiar a decisao por semanas ou meses?"*
5. **Ansiedade / Objecoes (o medo de errar)**
   - *"Na hora de assinar (ou recusar), qual era o seu maior receio — tempo da equipe, experiencia ruim anterior, preco, medo de nao executar?"*
6. **Criterio final Win/Loss (prova e investimento reais)**
   - *Se fechou:* *"O que destravou o 'sim' final e qual sinal nos primeiros 30–60 dias provou que o investimento valeu?"*
   - *Se nao fechou:* *"O que faltou na proposta, no formato ou na prova para voce sentir seguranca de investir aquele valor naquele momento?"*

## 5. Checklist Pos-Entrevista
- [ ] Remover nomes proprios, e-mails, telefones, CNPJs/CPFs e valores identificaveis de terceiros da transcricao.
- [ ] Registrar referencia do consentimento LGPD (`--consent-ref`).
- [ ] Ingerir com `ingest-interview`, rodar `auto-code` e revisar as claims impactadas com `review-claim`.

## 6. Comandos CLI Prontos

Cadastrar apenas o participante:
```powershell
python -m modules.pemee.cli add-participant `
  --tenant-id 7 `
  --project-id vrtice-piloto-2026 `
  --pseudonym P01 `
  --consent-ref "lgpd-2026-p01-ok" `
  --segment-hint "B2B servicos" `
  --channel "win_loss_lead"
```

Ingerir transcricao limpa (ja sem PII) vinculada ao participante:
```powershell
python -m modules.pemee.cli ingest-interview `
  --tenant-id 7 `
  --project-id vrtice-piloto-2026 `
  --pseudonym P01 `
  --consent-ref "lgpd-2026-p01-ok" `
  --input-file .\caminho\entrevista_p01_anon.txt `
  --segment-hint "B2B servicos" `
  --channel "win_loss_lead" `
  --limitations "Entrevista qualitativa individual (n=1); nao representa estatisticamente toda a categoria."
```

Re-codificar e reavaliar o `Gate Estudo`:
```powershell
python -m modules.pemee.cli auto-code --tenant-id 7 --project-id vrtice-piloto-2026
python -m modules.pemee.cli evaluate-study-gate --tenant-id 7 --project-id vrtice-piloto-2026
```
