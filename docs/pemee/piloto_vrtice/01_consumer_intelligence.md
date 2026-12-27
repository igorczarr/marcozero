# Entregavel 01 — Consumer Intelligence — Piloto VRTICE — Consultoria Estrategica PEMEE (`vrtice-piloto-2026`)

> O PEMEE e uma sintese metodologica fundamentada em praticas consolidadas, ainda nao declarada como cientificamente validada; sua eficacia integrada sera demonstrada progressivamente por aplicacoes reais, auditorias e resultados comerciais.

> [!CAUTION]
> **RASCUNHO — GATE ESTUDO REPROVADO (FAIL).** Proibido avancar para Modelagem ou publicar recomendacoes finais.

- **Tenant:** `7` | **Categoria:** Consultoria Estrategica B2B | **Gate Estudo:** **FAIL**

### Pendencias Bloqueantes
- Afirmacoes criticas sem revisao humana.

### Alertas Metodologicos
- Ausencia de pesquisa primaria humana (0 participantes/entrevistas JTBD ou Win/Loss): dores de compra, objecoes e disposicao a pagar permanecem NAO CORROBORADAS por compradores reais.
- Dados de primeira parte (client_first_party_crm) refletem autodeclaracao interna e nao substituem entrevistas independentes de clientes/nao-clientes.

> [!WARNING]
> **NAO CORROBORADO POR COMPRADORES REAIS:** este projeto ainda nao possui entrevistas primarias humanas (JTBD/Win-Loss) registradas. Dores, objecoes e disposicao a pagar devem ser tratadas como hipoteses/autodeclaracao.

## Participantes (LGPD / Pseudonimizados)
- Nenhum participante entrevistado ate o momento.

## Segmentos Delimitados
- **Industrias e Empresas de Tecnologia (Vendas Complexas)** (`competitor_surface`)
  - Necessidades: Estruturar ABM, geracao de demanda qualificada e integracao marketing-vendas; Organizar CRM, cadencias e funil para ciclos longos de decisao
  - Circunstancias: Empresas com time comercial ativo reclamando da qualidade dos leads
  - Alternativas: Agencias verticais de TI (ex.: MarkP); Consultorias de vendas B2B/ABM (ex.: Mkt4Sales, B2B Agency, Demand Consultoria)
  - WTP / notas: Faixas de qualificacao de verba de marketing observadas em formulario publico (B2B Agency: R$ 4 mil a > R$ 20 mil/mes), nao equivalem ao honorario da consultoria.
  - Limitacoes: Inferido apenas de superficies publicas (homepages) dos 5 concorrentes auditados; sem dados de conversao, churn ou margem.
- **PMEs B2B de Servicos e Especialistas (30-55 anos)** (`secondary_and_1p`)
  - Necessidades: Sair da dependencia de indicacoes para aquisicao previsivel; Estruturar posicionamento, oferta e processo comercial executavel; Superar gargalos operacionais com equipe enxuta
  - Circunstancias: Quando o fundador percebe estagnacao comercial ou leads sem conversao; Transicao de operacao artesanal para processo comercial estruturado
  - Alternativas: Indicacao passiva e networking; Consultorias B2B de maquina de vendas / geracao de demanda; Execucao interna isolada por 1 pessoa
  - WTP / notas: Hipotese interna de R$ 10.000 (acima do programa anterior de R$ 5.000 e ticket medio historico de R$ 500). NAO validada por entrevistas independentes.
  - Limitacoes: Baseado em autodeclaracao 1P (ClientBriefing #198) e panorama macro Sebrae; 0 entrevistas primarias JTBD/Win-Loss realizadas ate o momento.

## Jobs To Be Done (4 Forcas)
- **[PMEs B2B de Servicos e Especialistas (30-55 anos)]** Gatilho: Quando os leads nao geram vendas ou a operacao digital centralizada em poucas pessoas trava o crescimento (hipotese secundaria) -> Progresso: Substituir acoes isoladas e dependencia de indicacao por um sistema comercial claro, mensuravel e executavel
  - Push: Dependencia de indicacao passiva; Leads chegando sem conversao em vendas; Sobrecarga de operacao digital concentrada em 1 pessoa | Pull: Diagnostico objetivo identificando onde oportunidades sao perdidas; Plano executavel de posicionamento, oferta e maquina de vendas
  - Habit: Continuar operando em 1-2 canais com equipe enxuta; Manter rotina reativa baseada em networking e indicacoes | Anxiety: Receio de relatorio teorico sem execucao (a confirmar em entrevistas); Sensibilidade ao salto de investimento para R$ 10.000 (a confirmar em entrevistas)
  - Obs: `obs_3946ee8269294a4d, obs_5cde6c760f4f4c4f, obs_71fbdf2080b84af2, obs_e2b668f207744f3a`
- **[Industrias e Empresas de Tecnologia (Vendas Complexas)]** Gatilho: Time comercial reclama da qualidade dos leads enquanto empresa ja investe em canais digitais -> Progresso: Alinhar ICP, marketing e vendas complexas em pipeline previsivel com decisores B2B
  - Push: Desalinhamento entre marketing e comercial; Desperdicio de investimento antes de mapear perda de oportunidades | Pull: Abordagem de parceiro estrategico com foco em ABM, ICP e dados
  - Habit: Contratos vigentes com agencias generalistas de trafego | Anxiety: Incerteza sobre retorno em ciclos longos de venda (a confirmar em entrevistas)
  - Obs: `obs_4be9a2bf59be47f7, obs_e544ac7833ad45f3, obs_c74637e634c94f54`

## Claims & Evidencias Auditadas
- **`clm_2aad4eb89ff64dbe`** [observed | CRITICA | pendente revisao humana]: Baseline interna da VRTICE registra segmento B2B de consultoria/servicos (3-5 anos), ticket medio historico de R$ 500, programa anterior declarado em R$ 5.000 e meta de R$ 10.000 para a consultoria completa PEMEE.
  - Origens: `first_party:client_self_report` | Obs: `obs_7da890b9899b4ff0, obs_fd09e0c7469f4b7e, obs_3946ee8269294a4d`
  - Limitacoes: Origem restrita a autodeclaracao 1P (ClientBriefing #198); exige reconciliacao com vendas reais e entrevistas independentes.
  - *Counterclaim* `ccl_62a1cff2bcf84de4` (ticket_mismatch, severidade `high`, obs `obs_fd09e0c7469f4b7e`): Salto entre ticket medio historico (R$ 500) / programa anterior (R$ 5.000) e meta PEMEE (R$ 10.000) exige prova concreta, escopo demonstravel e validacao Win/Loss real antes de escalar precificacao.
- **`clm_1f075459d303468c`** [hypothesis | CRITICA | pendente revisao humana]: Disposicao a pagar R$ 10.000, objecoes reais de compra e gatilhos de decisao do publico-alvo B2B permanecem hipoteses em aberto ate a realizacao de 3-5 entrevistas JTBD/Win-Loss.
  - Origens: `first_party:client_self_report` | Obs: `obs_3946ee8269294a4d, obs_5ba5ddf2314744da`
  - Limitacoes: Ausencia total de pesquisa primaria humana (0 participantes) e de registro formal de win/loss. Origem restrita a autodeclaracao 1P (client_first_party_crm); nao corroborada por compradores independentes.
