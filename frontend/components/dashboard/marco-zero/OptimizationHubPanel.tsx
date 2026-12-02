"use client";

import React, { useState } from "react";
import {
  FileText,
  Sliders,
  Filter,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Copy,
  Check,
  ArrowRight,
  TrendingUp,
  BarChart3,
  Layers,
  Clock,
  Zap,
  Repeat,
  ShieldCheck,
  Award,
  BookOpen,
  FileCheck,
  Trash2,
  Edit3,
  Calendar,
  CheckSquare,
  HelpCircle,
  Compass,
  DollarSign,
  Users,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

interface AuditSignal {
  id: string;
  objective: string;
  channelOrActivity: string;
  metricObserved: string;
  signalType: "favoravel" | "inconclusivo" | "desfavoravel";
  reason: string;
  recommendation: string;
  category: "curto_prazo" | "longo_prazo";
}

interface ReplicationVariant {
  id: string;
  name: string;
  variableChanged: "angulo" | "prova" | "formato" | "cta";
  description: string;
  beforeText: string;
  variantText: string;
  expectedHypothesis: string;
}

interface McpItem {
  id: string;
  title: string;
  category: "manter" | "corrigir" | "parar";
  hoursSavedWeekly?: number;
  reason: string;
  actionRequired: string;
}

interface LearningPattern {
  id: string;
  title: string;
  dimension: string;
  maturity: "testado" | "promissor" | "descartado";
  patternDescription: string;
  counterPatternWarning: string;
  evidenceSource: string;
}

interface OptimizationHubPanelProps {
  brandName?: string;
  primaryOffer?: string;
  buyerSituation?: string;
}

export function OptimizationHubPanel({
  brandName = "Vrtice",
  primaryOffer = "Estruturação de Posicionamento e Presença Digital",
  buyerSituation = "Profissionais e empresas que buscam clareza na oferta e atendimento comercial consistente",
}: OptimizationHubPanelProps) {
  const [activeTab, setActiveTab] = useState<
    "signals_audit" | "replication_lab" | "mcp_matrix" | "learning_library"
  >("signals_audit");

  const [copiedId, setCopiedId] = useState<string | null>(null);

  // 1. Auditoria e Sinais Acumulados (M1-M10)
  const [signals, setSignals] = useState<AuditSignal[]>([
    {
      id: "sig-1",
      objective: "Descoberta & Notoriedade",
      channelOrActivity: "Perfil Instagram & Busca Local Google",
      metricObserved: "+38 visitas/semana no perfil; 6 buscas diretas pelo nome",
      signalType: "favoravel",
      reason: "Palavras-chave no bio e perfil comercial geraram descoberta orgânica qualificada.",
      recommendation: "Manter atualização quinzenal de destaques e fixar 3 posts essenciais.",
      category: "longo_prazo",
    },
    {
      id: "sig-2",
      objective: "Educação & Utilidade",
      channelOrActivity: "Carrossel Diagnóstico ('3 sinais de que...')",
      metricObserved: "24 salvamentos e 11 encaminhamentos em 1 única publicação",
      signalType: "favoravel",
      reason: "Formato prático com sintomas palpáveis gerou alta identificação sem exigir esforço excessivo.",
      recommendation: "Replicar formato com novos ângulos de dor mantendo a mesma estrutura visual.",
      category: "curto_prazo",
    },
    {
      id: "sig-3",
      objective: "Conversão & Proposta",
      channelOrActivity: "Página de Apresentação da Oferta v2",
      metricObserved: "Taxa de clique no CTA WhatsApp: 14% dos visitantes qualificados",
      signalType: "favoravel",
      reason: "Escopo delimitado e seção 'Para quem é / Para quem não é' eliminaram atritos de decisão.",
      recommendation: "Preservar estrutura textual e testar variação de chamada final.",
      category: "curto_prazo",
    },
    {
      id: "sig-4",
      objective: "Confiança & Prova",
      channelOrActivity: "Estudo de Caso em Vídeo Bastidor",
      metricObserved: "82% de retenção no vídeo de 2 min; 3 menções espontâneas em conversas",
      signalType: "favoravel",
      reason: "Demonstração factual do processo transmite segurança técnica superior a depoimentos vagos.",
      recommendation: "Produzir segundo caso com cliente de outro segmento prioritário.",
      category: "longo_prazo",
    },
    {
      id: "sig-5",
      objective: "Resposta & Acompanhamento",
      channelOrActivity: "Follow-up de Propostas Comerciais em 48h",
      metricObserved: "Taxa de resposta de 65%; tempo médio de fechamento reduzido em 4 dias",
      signalType: "favoravel",
      reason: "Mensagem direta oferecendo esclarecimento de escopo destravou negociações paradas.",
      recommendation: "Padronizar roteiro de acompanhamento como rotina obrigatória.",
      category: "curto_prazo",
    },
    {
      id: "sig-6",
      objective: "Retenção & Pós-Venda",
      channelOrActivity: "Mensagem de Alinhamento aos 14 dias de entrega",
      metricObserved: "90% de satisfação; 2 clientes solicitaram módulo complementar",
      signalType: "favoravel",
      reason: "O cliente se sentiu assistido no momento em que as primeiras dúvidas reais surgiram.",
      recommendation: "Consolidar protocolo de onboarding pós-venda como padrão contratual.",
      category: "longo_prazo",
    },
    {
      id: "sig-7",
      objective: "Descoberta & Notoriedade",
      channelOrActivity: "Postagens diárias de 'frases inspiracionais' em redes sociais",
      metricObserved: "Poucas curtidas, zero comentários qualificados, zero pedidos de orçamento",
      signalType: "desfavoravel",
      reason: "Conteúdo genérico sem ponto de vista específico nem conexão com a dor do comprador.",
      recommendation: "INTERROMPER imediatamente. Liberar 3 horas semanais de produção vazia.",
      category: "curto_prazo",
    },
    {
      id: "sig-8",
      objective: "Conversão & Proposta",
      channelOrActivity: "Formulário longo com 12 campos antes do WhatsApp",
      metricObserved: "Abandono de 78% na etapa 2 do preenchimento",
      signalType: "desfavoravel",
      reason: "Excesso de fricção burocrática para contatos frios ou mornos.",
      recommendation: "CORRIGIR: Reduzir para 3 perguntas essenciais ou direcionar direto ao WhatsApp.",
      category: "curto_prazo",
    },
    {
      id: "sig-9",
      objective: "Educação & Utilidade",
      channelOrActivity: "Artigos longos em blog institucional sem chamada",
      metricObserved: "12 leituras/mês sem rastreamento de continuidade",
      signalType: "inconclusivo",
      reason: "Conteúdo de boa qualidade técnica, porém sem distribuição nem ligação com a esteira comercial.",
      recommendation: "Manter artigos existentes, mas pausar novas redações até ajustar distribuição.",
      category: "longo_prazo",
    },
  ]);

  const [signalFilter, setSignalFilter] = useState<"todos" | "favoravel" | "inconclusivo" | "desfavoravel">("todos");

  // 2. Laboratório de Replicação (Variantes com 1 variável isolada)
  const [selectedChampion, setSelectedChampion] = useState<string>("carrossel_diagnostico");
  const [variants] = useState<ReplicationVariant[]>([
    {
      id: "var-1",
      name: "Variante A: Ângulo de Abordagem Isolado",
      variableChanged: "angulo",
      description: "Mantém formato carrossel de 5 telas e mesmo CTA, alterando apenas o ângulo da dor: de 'falta de tempo' para 'insegurança no preço'.",
      beforeText: "Ângulo Original: '3 sinais de que sua operação está perdendo tempo com retrabalho manual.'",
      variantText: "Novo Ângulo: '3 sinais de que você está cobrando menos do que sua entrega realmente vale.'",
      expectedHypothesis: "Testar se a dor financeira gera maior volume de comentários qualificados do que a dor de rotina operacional.",
    },
    {
      id: "var-2",
      name: "Variante B: Evidência de Prova Isolada",
      variableChanged: "prova",
      description: "Mantém a mesma promessa e estrutura, trocando o depoimento em texto por uma demonstração visual do antes vs. depois em bastidor.",
      beforeText: "Prova Original: Citação de cliente: 'O processo ficou muito mais organizado após a consultoria.'",
      variantText: "Nova Prova: Foto real da planilha desorganizada comparada com o painel estruturado em 3 colunas.",
      expectedHypothesis: "Provar se a demonstração visual direta reduz o tempo de hesitação do comprador em 30%.",
    },
    {
      id: "var-3",
      name: "Variante C: Chamada para Ação (CTA) Isolada",
      variableChanged: "cta",
      description: "Mantém todo o corpo do conteúdo idêntico, alterando apenas o convite final de 'link na bio' para 'palavra-chave no direct/WhatsApp'.",
      beforeText: "CTA Original: 'Acesse o link no meu perfil para agendar uma conversa diagnóstica.'",
      variantText: "Novo CTA: 'Envie a palavra DIAGNÓSTICO no direct para receber um check-up rápido de 3 minutos.'",
      expectedHypothesis: "Reduzir o atrito do clique externo aumentando a taxa de início de conversas em 40%.",
    },
  ]);

  // 3. Matriz Manter, Corrigir ou Parar (MCP)
  const [mcpItems, setMcpItems] = useState<McpItem[]>([
    {
      id: "mcp-1",
      title: "Follow-up Ativo no WhatsApp em 48h",
      category: "manter",
      reason: "Gera 60%+ das decisões positivas de fechamento sem custo adicional.",
      actionRequired: "Preservar como rotina inegociável às terças e quintas-feiras.",
    },
    {
      id: "mcp-2",
      title: "Carrosséis Diagnósticos de Conteúdo Útil",
      category: "manter",
      reason: "Principal fonte de novos seguidores qualificados e encaminhamentos.",
      actionRequired: "Produzir 1 edição quinzenal com roteiro padronizado.",
    },
    {
      id: "mcp-3",
      title: "Protocolo de Boas-Vindas Pós-Venda",
      category: "manter",
      reason: "Zero cancelamentos e suporte preventivo elogiado pelos clientes.",
      actionRequired: "Manter envio automático do pacote de boas-vindas em 24h.",
    },
    {
      id: "mcp-4",
      title: "Triagem Prévia de Leads Qualificados",
      category: "corrigir",
      reason: "Muitas conversas demoradas com curiosos sem perfil de compra.",
      actionRequired: "Adicionar 2 perguntas de filtro rápido antes de enviar proposta detalhada.",
    },
    {
      id: "mcp-5",
      title: "Tempo de Envio da Proposta Comercial",
      category: "corrigir",
      reason: "Média de 3 a 5 dias para enviar PDF de proposta; lead esfria.",
      actionRequired: "Migrar para modelo de proposta modular pré-formatada enviada em até 24h.",
    },
    {
      id: "mcp-6",
      title: "Apresentação Visual do Portfólio de Casos",
      category: "corrigir",
      reason: "Provas existem mas estão dispersas em conversas do celular.",
      actionRequired: "Organizar pasta única com 3 fichas resumidas de estudo de caso.",
    },
    {
      id: "mcp-7",
      title: "Postagens Diárias de 'Conteúdo de Preenchimento'",
      category: "parar",
      hoursSavedWeekly: 3.5,
      reason: "Consome energia diária sem gerar conversão, autoridade nem aprendizado.",
      actionRequired: "Interromper imediatamente e focar em 2 peças de alto impacto por semana.",
    },
    {
      id: "mcp-8",
      title: "Relatórios de Métricas de Vaidade não Utilizados",
      category: "parar",
      hoursSavedWeekly: 1.5,
      reason: "Gasto de tempo gerando planilhas de curtidas e impressões que não guiam decisões.",
      actionRequired: "Parar de preencher e acompanhar apenas 3 números: contatos, propostas e vendas.",
    },
  ]);

  // 4. Biblioteca de Aprendizados Permanentes
  const [learnings] = useState<LearningPattern[]>([
    {
      id: "lp-1",
      title: "Especificidade Concreta Supera Promessa Genérica",
      dimension: "Posicionamento & Mensagem",
      maturity: "testado",
      patternDescription: "Explicar 'como organizamos o fluxo de atendimento em 4 etapas' gera 3x mais interesse do que prometer 'alavanque seus resultados'.",
      counterPatternWarning: "Evitar jargões corporativos vazios ('soluções integradas', 'excelência em gestão') que o cliente não consegue visualizar.",
      evidenceSource: "Validado nos Mês 2, Mês 5 e Mês 8 nas conversas comerciais.",
    },
    {
      id: "lp-2",
      title: "Demonstração Técnica Supera Depoimento Textual",
      dimension: "Confiança & Prova",
      maturity: "testado",
      patternDescription: "Mostrar 60 segundos de tela ou bastidor do método em execução dissipa dúvidas que depoimentos em texto não conseguem resolver.",
      counterPatternWarning: "Não esconder o método achando que o concorrente vai copiar; o cliente compra a segurança da execução, não o segredo.",
      evidenceSource: "Validado no Mês 6 com aumento de 40% na retenção de atenção.",
    },
    {
      id: "lp-3",
      title: "Atrito na Etapa Certa Aumenta a Eficiência Comercial",
      dimension: "Vendas & Conversão",
      maturity: "promissor",
      patternDescription: "Facilitar o contato inicial (WhatsApp direto) mas filtrar no primeiro diálogo poupa tempo do empreendedor e qualifica o fechamento.",
      counterPatternWarning: "Não criar barreiras de formulário antes do primeiro contato humano quando o negócio ainda tem volume moderado.",
      evidenceSource: "Em validação nos Mês 7 e Mês 10.",
    },
    {
      id: "lp-4",
      title: "Anúncios sem Oferta Validada Geram Apenas Prejuízo",
      dimension: "Aquisição & Escala",
      maturity: "descartado",
      patternDescription: "Impulsionar posts aleatórios sem rota de conversão clara consome orçamento sem gerar vendas previsíveis.",
      counterPatternWarning: "Nunca investir em tráfego pago sem antes cumprir os 8 critérios do Portão de Prontidão.",
      evidenceSource: "Validado no Mês 10 (Portão de Prontidão de Mídia Paga).",
    },
  ]);

  const [activeMaturityFilter, setActiveMaturityFilter] = useState<"todos" | "testado" | "promissor" | "descartado">("todos");

  // Estatísticas da Matriz MCP
  const totalHoursSaved = mcpItems
    .filter((item) => item.category === "parar")
    .reduce((sum, item) => sum + (item.hoursSavedWeekly || 0), 0);

  const countManter = mcpItems.filter((i) => i.category === "manter").length;
  const countCorrigir = mcpItems.filter((i) => i.category === "corrigir").length;
  const countParar = mcpItems.filter((i) => i.category === "parar").length;

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2500);
  };

  const filteredSignals = signals.filter(
    (s) => signalFilter === "todos" || s.signalType === signalFilter
  );

  const filteredLearnings = learnings.filter(
    (l) => activeMaturityFilter === "todos" || l.maturity === activeMaturityFilter
  );

  return (
    <div className="space-y-6">
      {/* Header Principal */}
      <div
        className="p-6 rounded-2xl border"
        style={{
          background: "linear-gradient(135deg, var(--mz-surface) 0%, rgba(20, 20, 26, 0.95) 100%)",
          borderColor: "var(--mz-card-border)",
        }}
      >
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <Badge tone="gold">Mês 11 · Playbook Anual</Badge>
              <Badge tone="steel">Otimização, Repetição & Expansão</Badge>
            </div>
            <h2 className="text-2xl font-bold tracking-tight text-[var(--mz-text)]">
              Centro de Otimização & Eficiência Operacional
            </h2>
            <p className="text-sm mt-1 max-w-3xl text-[var(--mz-muted)]">
              Transforme sinais promissores em processos repetíveis, elimine desperdícios com a Matriz MCP e
              consolide a Biblioteca de Aprendizados permanentes de <strong className="text-[var(--mz-text)]">{brandName}</strong>.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <div
              className="px-4 py-2.5 rounded-xl border flex items-center gap-3"
              style={{
                background: "var(--mz-gold-soft)",
                borderColor: "rgba(212, 175, 55, 0.3)",
              }}
            >
              <Zap className="w-5 h-5 text-[var(--mz-gold)]" />
              <div>
                <div className="text-[10px] uppercase font-bold tracking-wider text-[var(--mz-gold-text)]">
                  Capacidade Semanal Liberada
                </div>
                <div className="text-base font-bold text-[var(--mz-text)]">
                  +{totalHoursSaved}h / semana
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 4 Métricas de Topo */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-6 pt-6 border-t border-[var(--mz-rule)]">
          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Sinais Mapeados</span>
              <BarChart3 className="w-3.5 h-3.5 text-[var(--mz-muted)]" />
            </div>
            <div className="text-xl font-bold text-[var(--mz-text)]">{signals.length} atividades</div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">Auditoria M1 a M10</div>
          </div>

          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-emerald-400 mb-1">
              <span>Sinais Favoráveis</span>
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            </div>
            <div className="text-xl font-bold text-emerald-300">
              {signals.filter((s) => s.signalType === "favoravel").length} ativos
            </div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">Candidatos à replicação</div>
          </div>

          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-amber-400 mb-1">
              <span>Processos a Corrigir</span>
              <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
            </div>
            <div className="text-xl font-bold text-amber-300">{countCorrigir} gargalos</div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">Otimizações em andamento</div>
          </div>

          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-rose-400 mb-1">
              <span>Desperdícios Parados</span>
              <XCircle className="w-3.5 h-3.5 text-rose-400" />
            </div>
            <div className="text-xl font-bold text-rose-300">{countParar} tarefas</div>
            <div className="text-[11px] text-emerald-400 mt-0.5">+{totalHoursSaved}h de foco livre</div>
          </div>
        </div>
      </div>

      {/* Navegação de Abas */}
      <div className="flex items-center gap-2 border-b border-[var(--mz-rule)] pb-2 overflow-x-auto">
        <button
          onClick={() => setActiveTab("signals_audit")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "signals_audit"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <BarChart3 className="w-4 h-4" />
          <span>1. Auditoria Acumulada & Sinais</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            {signals.length}
          </span>
        </button>

        <button
          onClick={() => setActiveTab("replication_lab")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "replication_lab"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <Repeat className="w-4 h-4" />
          <span>2. Laboratório de Replicação (Variantes)</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            3
          </span>
        </button>

        <button
          onClick={() => setActiveTab("mcp_matrix")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "mcp_matrix"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <Sliders className="w-4 h-4" />
          <span>3. Matriz MCP (Manter, Corrigir, Parar)</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            {mcpItems.length}
          </span>
        </button>

        <button
          onClick={() => setActiveTab("learning_library")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "learning_library"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <BookOpen className="w-4 h-4" />
          <span>4. Biblioteca de Aprendizados & Mês 12</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            {learnings.length}
          </span>
        </button>
      </div>

      {/* ABA 1: Auditoria Acumulada & Mapa de Sinais */}
      {activeTab === "signals_audit" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-surface)] flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-semibold text-[var(--mz-gold)] uppercase tracking-wider">
                <FileText className="w-3.5 h-3.5" />
                Fundamento de Decisão · Les Binet & Peter Field (IPA)
              </div>
              <p className="text-sm text-[var(--mz-muted)] mt-1">
                Equilíbrio de Efeitos: Ações de conversão direta (curto prazo) geram caixa imediato, enquanto
                ações de autoridade e conteúdo útil (longo prazo) sustentam a reputação da marca. Não descarte
                atividades de valor de marca só porque não venderam em 7 dias.
              </p>
            </div>

            {/* Filtros de Tipo de Sinal */}
            <div className="flex items-center gap-1.5 bg-[var(--mz-action-bg)] p-1 rounded-lg border border-[var(--mz-rule)]">
              {(["todos", "favoravel", "inconclusivo", "desfavoravel"] as const).map((filter) => (
                <button
                  key={filter}
                  onClick={() => setSignalFilter(filter)}
                  className={`px-3 py-1 rounded text-xs font-medium capitalize transition-all ${
                    signalFilter === filter
                      ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)]"
                      : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                  }`}
                >
                  {filter === "todos" ? "Todos os Sinais" : filter}
                </button>
              ))}
            </div>
          </div>

          {/* Grid de Sinais de Auditoria */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredSignals.map((sig) => {
              const isFav = sig.signalType === "favoravel";
              const isInconc = sig.signalType === "inconclusivo";
              const isDesfav = sig.signalType === "desfavoravel";

              return (
                <div
                  key={sig.id}
                  className="p-5 rounded-2xl border transition-all hover:border-[var(--mz-card-border-hover)] bg-[var(--mz-surface)] space-y-3"
                  style={{
                    borderColor: isFav
                      ? "rgba(16, 185, 129, 0.25)"
                      : isInconc
                      ? "rgba(245, 158, 11, 0.25)"
                      : "rgba(244, 63, 94, 0.25)",
                  }}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                        {sig.objective} · {sig.category === "curto_prazo" ? "Curto Prazo (Vendas)" : "Longo Prazo (Marca)"}
                      </span>
                      <h4 className="text-base font-semibold text-[var(--mz-text)] mt-0.5">
                        {sig.channelOrActivity}
                      </h4>
                    </div>

                    <Badge tone={isFav ? "steel" : isInconc ? "gold" : "rose"}>
                      {isFav ? "Favorável" : isInconc ? "Inconclusivo" : "Desfavorável"}
                    </Badge>
                  </div>

                  <div className="p-2.5 rounded-lg bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
                    <span className="text-[11px] font-medium text-[var(--mz-muted)] block">
                      Evidência Observada:
                    </span>
                    <span className="text-xs font-semibold text-[var(--mz-text)]">
                      {sig.metricObserved}
                    </span>
                  </div>

                  <div className="text-xs text-[var(--mz-muted)] space-y-1">
                    <div>
                      <strong className="text-[var(--mz-text)]">Diagnóstico: </strong>
                      {sig.reason}
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold)]">Decisão Recomendada: </strong>
                      {sig.recommendation}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ABA 2: Laboratório de Replicação (Variantes com 1 variável isolada) */}
      {activeTab === "replication_lab" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-surface)]">
            <div className="flex items-center gap-2 text-xs font-semibold text-[var(--mz-gold)] uppercase tracking-wider">
              <Repeat className="w-3.5 h-3.5" />
              Regra de Ouro da Replicação Científica
            </div>
            <p className="text-sm text-[var(--mz-muted)] mt-1">
              Ao replicar um ativo ou processo que deu certo, <strong>altere apenas UMA variável por vez</strong> (Ângulo, Prova, Formato ou CTA). Se você alterar duas ou mais coisas ao mesmo tempo, não saberá qual mudança causou a melhora ou a queda de resultado.
            </p>
          </div>

          {/* Seletor do Ativo Campeão */}
          <div className="p-5 rounded-2xl border border-[var(--mz-rule)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <Eyebrow>Ativo Campeão Selecionado para Replicação</Eyebrow>
                <h3 className="text-lg font-bold text-[var(--mz-text)] mt-0.5">
                  Carrossel Diagnóstico de Sintomas Práticos
                </h3>
              </div>
              <Badge tone="gold">Campeão de Engajamento & Salvamentos</Badge>
            </div>

            <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
              <strong className="text-[var(--mz-text)]">Estrutura Base do Ativo Campeão: </strong>
              Capa com gancho de identificação imediata ("3 sinais de que...") → 3 telas com sintomas concretos do comprador → 1 tela com o mecanismo de solução de {brandName} → Tela final com CTA direto.
            </div>

            {/* 3 Variantes Controladas */}
            <div className="space-y-4 mt-6">
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold uppercase tracking-wider text-[var(--mz-text)]">
                  3 Variantes Desenvolvidas (Uma Variável Isolada por Vez)
                </h4>
                <span className="text-xs text-[var(--mz-muted)]">Teste controlado de 14 dias</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {variants.map((variant) => (
                  <div
                    key={variant.id}
                    className="p-4 rounded-xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] flex flex-col justify-between space-y-3"
                  >
                    <div>
                      <div className="flex items-center justify-between gap-2 mb-2">
                        <Badge tone="steel">
                          Variável: {variant.variableChanged.toUpperCase()}
                        </Badge>
                        <button
                          onClick={() => copyToClipboard(variant.variantText, variant.id)}
                          className="text-[var(--mz-muted)] hover:text-[var(--mz-gold)] transition-colors p-1"
                          title="Copiar texto da variante"
                        >
                          {copiedId === variant.id ? (
                            <Check className="w-4 h-4 text-emerald-400" />
                          ) : (
                            <Copy className="w-4 h-4" />
                          )}
                        </button>
                      </div>

                      <h5 className="text-sm font-bold text-[var(--mz-text)]">
                        {variant.name}
                      </h5>
                      <p className="text-xs text-[var(--mz-muted)] mt-1">
                        {variant.description}
                      </p>

                      <div className="space-y-2 mt-3 pt-3 border-t border-[var(--mz-rule)]">
                        <div className="p-2 rounded bg-[var(--mz-action-bg)] text-[11px] text-[var(--mz-muted)]">
                          <span className="font-semibold text-rose-300 block">Antes:</span>
                          {variant.beforeText}
                        </div>
                        <div className="p-2 rounded bg-[var(--mz-gold-soft)] text-[11px] text-[var(--mz-text)] border border-[rgba(212,175,55,0.2)]">
                          <span className="font-semibold text-[var(--mz-gold-text)] block">Nova Variante:</span>
                          {variant.variantText}
                        </div>
                      </div>
                    </div>

                    <div className="pt-2 border-t border-[var(--mz-rule)] text-[11px] text-[var(--mz-muted)]">
                      <strong className="text-[var(--mz-gold)]">Hipótese a Validar: </strong>
                      {variant.expectedHypothesis}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ABA 3: Matriz Manter, Corrigir ou Parar (MCP) */}
      {activeTab === "mcp_matrix" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-surface)] flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-semibold text-[var(--mz-gold)] uppercase tracking-wider">
                <Sliders className="w-3.5 h-3.5" />
                Matriz MCP · Otimização da Capacidade Produtiva
              </div>
              <p className="text-sm text-[var(--mz-muted)] mt-1">
                Pequenos negócios não sofrem por falta de ideias; sofrem por excesso de tarefas de baixo retorno.
                A coluna <strong>PARAR</strong> é a mais importante para proteger o tempo do empreendedor.
              </p>
            </div>

            <div className="flex items-center gap-2 text-xs">
              <span className="px-2.5 py-1 rounded-md bg-emerald-950/60 text-emerald-400 border border-emerald-800">
                {countManter} Manter
              </span>
              <span className="px-2.5 py-1 rounded-md bg-amber-950/60 text-amber-400 border border-amber-800">
                {countCorrigir} Corrigir
              </span>
              <span className="px-2.5 py-1 rounded-md bg-rose-950/60 text-rose-400 border border-rose-800">
                {countParar} Parar (+{totalHoursSaved}h)
              </span>
            </div>
          </div>

          {/* As 3 Colunas MCP */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Coluna 1: MANTER */}
            <div className="p-4 rounded-2xl border border-emerald-900/40 bg-[var(--mz-surface)] space-y-3">
              <div className="flex items-center justify-between pb-2 border-b border-emerald-900/40">
                <div className="flex items-center gap-2 text-emerald-400 font-bold text-sm">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>MANTER (Preservar)</span>
                </div>
                <Badge tone="steel">{countManter}</Badge>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)]">
                Atividades com evidência comprovada de resultado comercial ou confiança. Não mexer no que funciona.
              </p>

              <div className="space-y-2.5">
                {mcpItems
                  .filter((i) => i.category === "manter")
                  .map((item) => (
                    <div
                      key={item.id}
                      className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-1.5"
                    >
                      <div className="font-semibold text-xs text-[var(--mz-text)]">{item.title}</div>
                      <div className="text-[11px] text-[var(--mz-muted)]">{item.reason}</div>
                      <div className="text-[10px] text-emerald-400 font-medium">
                        ✓ {item.actionRequired}
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* Coluna 2: CORRIGIR */}
            <div className="p-4 rounded-2xl border border-amber-900/40 bg-[var(--mz-surface)] space-y-3">
              <div className="flex items-center justify-between pb-2 border-b border-amber-900/40">
                <div className="flex items-center gap-2 text-amber-400 font-bold text-sm">
                  <AlertTriangle className="w-4 h-4" />
                  <span>CORRIGIR (Ajustar)</span>
                </div>
                <Badge tone="gold">{countCorrigir}</Badge>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)]">
                Atividades promissoras com atrito de execução, lentidão ou gargalo operacional identificado.
              </p>

              <div className="space-y-2.5">
                {mcpItems
                  .filter((i) => i.category === "corrigir")
                  .map((item) => (
                    <div
                      key={item.id}
                      className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-1.5"
                    >
                      <div className="font-semibold text-xs text-[var(--mz-text)]">{item.title}</div>
                      <div className="text-[11px] text-[var(--mz-muted)]">{item.reason}</div>
                      <div className="text-[10px] text-amber-400 font-medium">
                        ⚙ {item.actionRequired}
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* Coluna 3: PARAR */}
            <div className="p-4 rounded-2xl border border-rose-900/40 bg-[var(--mz-surface)] space-y-3">
              <div className="flex items-center justify-between pb-2 border-b border-rose-900/40">
                <div className="flex items-center gap-2 text-rose-400 font-bold text-sm">
                  <XCircle className="w-4 h-4" />
                  <span>PARAR (Eliminar)</span>
                </div>
                <Badge tone="rose">+{totalHoursSaved}h livres</Badge>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)]">
                Atividades de vaidade ou esforço alto com retorno nulo. Dispensar sem culpa e liberar tempo.
              </p>

              <div className="space-y-2.5">
                {mcpItems
                  .filter((i) => i.category === "parar")
                  .map((item) => (
                    <div
                      key={item.id}
                      className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-rose-950/40 space-y-1.5"
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="font-semibold text-xs text-[var(--mz-text)]">{item.title}</span>
                        {item.hoursSavedWeekly && (
                          <span className="text-[10px] px-1.5 py-0.5 rounded bg-rose-950 text-rose-300">
                            +{item.hoursSavedWeekly}h/sem
                          </span>
                        )}
                      </div>
                      <div className="text-[11px] text-[var(--mz-muted)]">{item.reason}</div>
                      <div className="text-[10px] text-rose-400 font-medium">
                        ✕ {item.actionRequired}
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ABA 4: Biblioteca de Aprendizados & Mês 12 */}
      {activeTab === "learning_library" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-surface)] flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-semibold text-[var(--mz-gold)] uppercase tracking-wider">
                <BookOpen className="w-3.5 h-3.5" />
                Biblioteca de Aprendizados & Preparação para a Retrospectiva Anual (Mês 12)
              </div>
              <p className="text-sm text-[var(--mz-muted)] mt-1">
                Conhecimento que não é documentado se perde quando a rotina aperta. Esta biblioteca reúne os
                padrões validados e as hipóteses descartadas ao longo dos 11 meses de jornada.
              </p>
            </div>

            {/* Filtros de Maturidade */}
            <div className="flex items-center gap-1.5 bg-[var(--mz-action-bg)] p-1 rounded-lg border border-[var(--mz-rule)]">
              {(["todos", "testado", "promissor", "descartado"] as const).map((filter) => (
                <button
                  key={filter}
                  onClick={() => setActiveMaturityFilter(filter)}
                  className={`px-3 py-1 rounded text-xs font-medium capitalize transition-all ${
                    activeMaturityFilter === filter
                      ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)]"
                      : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                  }`}
                >
                  {filter === "todos" ? "Todos os Padrões" : filter}
                </button>
              ))}
            </div>
          </div>

          {/* Cards de Padrões Validados */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredLearnings.map((learning) => (
              <div
                key={learning.id}
                className="p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-3"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                      {learning.dimension}
                    </span>
                    <h4 className="text-base font-bold text-[var(--mz-text)] mt-0.5">
                      {learning.title}
                    </h4>
                  </div>

                  <Badge
                    tone={
                      learning.maturity === "testado"
                        ? "steel"
                        : learning.maturity === "promissor"
                        ? "gold"
                        : "rose"
                    }
                  >
                    {learning.maturity === "testado"
                      ? "Testado & Comprovado"
                      : learning.maturity === "promissor"
                      ? "Promissor em Validação"
                      : "Hipótese Descartada"}
                  </Badge>
                </div>

                <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]">
                  <strong className="text-[var(--mz-gold)] block mb-1">Padrão Operacional Recomendado:</strong>
                  {learning.patternDescription}
                </div>

                <div className="text-xs text-[var(--mz-muted)] space-y-1">
                  <div>
                    <strong className="text-rose-400">Contra-Padrão (O que NÃO fazer): </strong>
                    {learning.counterPatternWarning}
                  </div>
                  <div>
                    <strong className="text-[var(--mz-muted)]">Origem da Evidência: </strong>
                    {learning.evidenceSource}
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Checklist de Preparação para o Mês 12 */}
          <div className="p-5 rounded-2xl border border-[rgba(212,175,55,0.3)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex items-center gap-2">
              <Calendar className="w-5 h-5 text-[var(--mz-gold)]" />
              <h3 className="text-base font-bold text-[var(--mz-text)]">
                Checklist de Transição: Preparação para o Mês 12 (Retrospectiva Anual & Plano Futuro)
              </h3>
            </div>
            <p className="text-xs text-[var(--mz-muted)]">
              Antes de iniciar o último mês do ciclo anual, certifique-se de que os dados essenciais estão salvos:
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex items-start gap-2.5">
                <CheckSquare className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <strong className="text-[var(--mz-text)] block">Histórico de Atividades Consolidado</strong>
                  <span className="text-[var(--mz-muted)]">Linha do tempo dos 11 meses de ativos e experimentos documentada.</span>
                </div>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex items-start gap-2.5">
                <CheckSquare className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <strong className="text-[var(--mz-text)] block">Matriz MCP Aplicada</strong>
                  <span className="text-[var(--mz-muted)]">Tarefas de desperdício eliminadas e horas reinvestidas nas prioridades.</span>
                </div>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex items-start gap-2.5">
                <CheckSquare className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <strong className="text-[var(--mz-text)] block">Métricas Financeiras & Operacionais</strong>
                  <span className="text-[var(--mz-muted)]">Ticket médio, margem de contribuição e volume mensal de clientes mapeados.</span>
                </div>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex items-start gap-2.5">
                <CheckSquare className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <strong className="text-[var(--mz-text)] block">Biblioteca de Aprendizados Salva</strong>
                  <span className="text-[var(--mz-muted)]">Padrões testados prontos para alimentar as decisões estratégicas do Mês 12.</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
