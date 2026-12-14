# Playbook de Economia de Cota — Google Antigravity

Protocolo padrão para todos os projetos. Objetivo: reduzir em até 70% a releitura
de contexto (`Cache Read`) e evitar drenagem silenciosa de cota por subagentes.

---

## 1. Regra de Ouro das Conversas (1 Escopo = 1 Chat)

O maior vilão de cota não é a resposta do modelo (`Output`), mas o reenvio do
histórico acumulado (`Cache Read`) a cada nova mensagem.

- **Nunca empilhe sprints ou fases no mesmo chat.** Concluiu o Sprint S0 ou a Fase 1?
  Encerre o chat e abra um novo para o próximo passo.
- **Teto prático por conversa:** Ao atingir cerca de 100 a 150 passos (ou quando o
  assunto mudar de arquitetura para ajuste fino de UI), encerre a thread.
- **Microajustes sempre em chat limpo:** Mudar cor, margem, velocidade de animação,
  remover ícone ou corrigir texto nunca deve ser pedido no fim de uma conversa longa.

### Protocolo de transição (Handoff em 10 segundos)
Antes de fechar uma conversa produtiva, envie:
> "Resuma em até 8 bullets o que foi implementado, os arquivos alterados e o próximo
> passo exato. Sem código."

Abra um **novo chat**, cole esse resumo (ou mencione o `.md` de plano já salvo) e
continue com o contexto limpo.

---

## 2. Disciplina de Modelos e Modos

Trocar de modelo no meio de uma conversa longa quebra o cache e gera picos caros
de `Input` novo.

| Tipo de tarefa | Modo recomendado | Classe de modelo |
|---|---|---|
| Ajustes de UI/CSS, copy, pequenos fixes, commits | **Fast Mode** | Modelo leve / rápido |
| Implementação de feature já planejada | **Fast Mode** | Modelo intermediário |
| Arquitetura nova, refactor complexo, bug crítico | **Planning Mode** | Modelo de ponta (Pro / Opus) |

- **Um modelo por conversa:** Escolha o modelo antes do primeiro prompt e evite
  alternar modelos na mesma thread.
- **Planning Mode só para planejar:** Depois de gerar e aprovar o plano em Markdown,
  execute as etapas em chats separados usando **Fast Mode**.

---

## 3. Freio em Subagentes (`browser`, `research` e loops)

Subagentes de navegador enviam screenshots e árvores DOM completas a cada clique,
podendo multiplicar o consumo por 5x a 10x em poucos minutos.

- **Validação visual é manual por padrão:** Em tarefas de frontend, instrua o agente
  a apenas editar o código e validar o build (`npm run build` / `tsc --noEmit`).
  Inspecione você mesmo em `localhost`.
- **Bloqueie subagentes desnecessários no prompt:** Use sempre que não precisar de
  navegação ou pesquisa externa:
  > *"Não abra o navegador, não rode subagentes de inspeção visual nem de pesquisa
  > externa. Apenas aplique a alteração nos arquivos indicados e rode o build."*
- **Interrompa loops cedo:** Se o agente falhar duas vezes seguidas no mesmo erro de
  terminal ou teste, pare a execução, leia o erro e dê uma direção objetiva em vez
  de deixá-lo tentar em loop.

---

## 4. Higiene de Repositório e Prompt

- **`.antigravityignore` obrigatório:** Todo projeto novo deve nascer com o
  `.antigravityignore` padrão na raiz antes do primeiro prompt.
- **Aponte arquivos exatos:** Em vez de pedir *"analise o projeto inteiro e ajuste o
  header"*, cite o caminho direto (ex.: `src/components/Header.tsx`).
- **Não cole logs gigantes:** Envie apenas as 20–30 linhas relevantes do stack trace
  ou da saída de erro.
- **Segurança:** Nunca cole chaves de API ou tokens (`.env`, Clerk, OpenAI, etc.) no
  chat. Configure no `.env` local (ignorado pelo `.antigravityignore` e `.gitignore`).

---

## 5. Instrução Fixa para Colar nas Regras do Antigravity

Copie o bloco abaixo nas regras do workspace/agente para reforçar o comportamento
automaticamente em todas as sessões:

```text
Regras operacionais obrigatórias:
1. Não dispare subagentes de navegador (browser) nem inspeção visual automática sem
   autorização explícita no prompt.
2. Não dispare subagentes de pesquisa (research) quando a resposta já estiver nos
   arquivos locais do projeto.
3. Para validar alterações de frontend, execute apenas typecheck/build (ex.: tsc ou
   npm run build) e informe os arquivos alterados.
4. Leia apenas os arquivos diretamente ligados à tarefa; evite varreduras amplas no
   repositório.
5. Ao concluir uma etapa/sprint, forneça um resumo curto (máximo 8 bullets) pronto
   para iniciar uma nova conversa limpa.