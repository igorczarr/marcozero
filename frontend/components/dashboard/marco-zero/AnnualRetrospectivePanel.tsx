"use client";

import React, { useState } from "react";
import {
  Award,
  Calendar,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Copy,
  Check,
  ArrowRight,
  BarChart3,
  Layers,
  Clock,
  ShieldCheck,
  BookOpen,
  FileText,
  Sliders,
  Compass,
  DollarSign,
  TrendingUp,
  Target,
  Zap,
  CheckSquare,
  Lock,
  ChevronRight,
  FolderArchive,
  RefreshCw,
  Users,
  Eye,
  FileCheck,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

interface TimelineEvent {
  month: number;
  phaseName: string;
  keyDecision: string;
  consequenceObserved: string;
  category: "estrategia" | "comercial" | "conteudo" | "operacao";
}

interface EvidenceItem {
  id: string;
  type: "fato" | "relacao" | "hipotese" | "inconclusivo";
  title: string;
  statement: string;
  sourceOrProof: string;
  decisionImpact: string;
}

interface StrategicLearning {
  id: string;
  title: string;
  discovery: string;
  evidence: string;
  confidence: "alta" | "media";
  consequence: string;
  nextApplication: string;
}

interface BusinessGap {
  id: string;
  dimension: "informacao" | "comercial" | "operacional" | "estrategico";
  title: string;
  currentLimitation: string;
  actionCycle2: string;
}

interface PermanentAsset {
  id: string;
  title: string;
  description: string;
  version: string;
  status: "ativo" | "revisado" | "arquivado";
}

interface AnnualRetrospectivePanelProps {
  brandName?: string;
  primaryOffer?: string;
  buyerSituation?: string;
}

export function AnnualRetrospectivePanel({
  brandName = "Vrtice",
  primaryOffer = "Estruturação de Posicionamento e Presença Digital",
  buyerSituation = "Profissionais e empresas que buscam clareza na oferta e atendimento comercial consistente",
}: AnnualRetrospectivePanelProps) {
  const [activeTab, setActiveTab] = useState<
    "history_timeline" | "evidence_interpretation" | "growth_plan" | "system_renewal"
  >("history_timeline");

  const [copiedId, setCopiedId] = useState<string | null>(null);

  // 1. Linha do Tempo Anual dos 12 Meses
  const [timelineEvents] = useState<TimelineEvent[]>([
    {
      month: 1,
      phaseName: "Estruturação Inicial",
      keyDecision: "Configuração do perfil comercial e lançamento da primeira versão da oferta.",
      consequenceObserved: "Negócio colocado em movimento com canal de contato direto funcional.",
      category: "operacao",
    },
    {
      month: 2,
      phaseName: "Posicionamento & Voz do Cliente",
      keyDecision: "Entrevistas reais com compradores e definição da situação de compra prioritária.",
      consequenceObserved: "Fim das mensagens genéricas; identificação do mecanismo único de diferenciação.",
      category: "estrategia",
    },
    {
      month: 3,
      phaseName: "Sistema Editorial Autoral",
      keyDecision: "Criação de séries proprietárias e formato diagnóstico em 7 etapas.",
      consequenceObserved: "Produção de conteúdo regular sem bloqueio criativo nem cópia de concorrentes.",
      category: "conteudo",
    },
    {
      month: 4,
      phaseName: "Descoberta & Encontrabilidade",
      keyDecision: "Otimização de termos no Google/Instagram e padronização de links com UTMs.",
      consequenceObserved: "+38 visitas semanais e rastreamento da real origem dos visitantes.",
      category: "comercial",
    },
    {
      month: 5,
      phaseName: "Conversão & Rota Comercial",
      keyDecision: "Eliminação do formulário longo com 12 campos e foco no WhatsApp direto.",
      consequenceObserved: "Taxa de clique na chamada saltou para 14% com zero abandono por atrito.",
      category: "comercial",
    },
    {
      month: 6,
      phaseName: "Confiança & Provas Técnicas",
      keyDecision: "Criação de vídeo bastidor de demonstração técnica e FAQ de transparência.",
      consequenceObserved: "Redução sensível de objeções de preço e aumento na velocidade de avanço.",
      category: "estrategia",
    },
    {
      month: 7,
      phaseName: "Captação & Pipeline Comercial",
      keyDecision: "Instalação do pipeline visual em 6 estágios com próxima ação obrigatória.",
      consequenceObserved: "Fim das conversas esquecidas; follow-up em 48h com taxa de resposta de 65%.",
      category: "comercial",
    },
    {
      month: 8,
      phaseName: "Oferta, Pacote & Preço",
      keyDecision: "Documentação formal de escopo, limites e cálculo da margem de contribuição.",
      consequenceObserved: "Oferta mais valorizada, fim do retrabalho e lucro líquido previsível.",
      category: "estrategia",
    },
    {
      month: 9,
      phaseName: "Retenção, Pós-Venda & Indicação",
      keyDecision: "Implantação do protocolo de onboarding em 24h e check-in aos 14 dias.",
      consequenceObserved: "Zero cancelamentos na entrega e primeiros pedidos espontâneos de continuidade.",
      category: "operacao",
    },
    {
      month: 10,
      phaseName: "Experimento de Aquisição",
      keyDecision: "Teste controlado de aquisição com teto de risco e cálculo preciso de CPOQ.",
      consequenceObserved: "Aprendizado concreto sobre canais viáveis e decisão executiva fundamentada.",
      category: "comercial",
    },
    {
      month: 11,
      phaseName: "Otimização & Matriz MCP",
      keyDecision: "Aplicação da Matriz MCP (Manter, Corrigir, Parar) e replicação com 1 variável.",
      consequenceObserved: "Liberação de 5 horas semanais de vaidade para foco em vendas ativas.",
      category: "operacao",
    },
    {
      month: 12,
      phaseName: "Retrospectiva & Plano Ano 2",
      keyDecision: "Consolidação da Memória Estratégica e definição das 3 prioridades do novo ciclo.",
      consequenceObserved: "Transição madura para o segundo ano com autonomia e método permanente.",
      category: "estrategia",
    },
  ]);

  // 2. Matriz de Evidências (Fatos vs. Hipóteses)
  const [evidenceItems] = useState<EvidenceItem[]>([
    {
      id: "ev-1",
      type: "fato",
      title: "Taxa de Resposta do Follow-up em 48h",
      statement: "38 propostas comerciais foram emitidas no ano; o contato em 48h recuperou 65% das oportunidades paradas.",
      sourceOrProof: "Pipeline Comercial (Mês 7 e 11). Registros factuais no banco.",
      decisionImpact: "Follow-up em 48h permanece como rotina inegociável no Ano 2.",
    },
    {
      id: "ev-2",
      type: "fato",
      title: "Capacidade Liberada pela Matriz MCP",
      statement: "A interrupção de postagens genéricas diárias devolveu 5h semanais sem queda no faturamento.",
      sourceOrProof: "Auditoria de Capacidade (Mês 11). Planilhas de horas e vendas.",
      decisionImpact: "Proibido produzir conteúdo de mero preenchimento no Ano 2.",
    },
    {
      id: "ev-3",
      type: "relacao",
      title: "Conteúdo Educativo e Volume de Mensagens",
      statement: "Semanas com posts diagnósticos registraram mais mensagens no direct, mas houve sazonalidade simultânea.",
      sourceOrProof: "Métricas de engajamento do Mês 3 e 4 associadas ao WhatsApp.",
      decisionImpact: "Manter formato diagnóstico, mas com teste A/B isolado no Ano 2.",
    },
    {
      id: "ev-4",
      type: "hipotese",
      title: "Vídeo Bastidor Reduz Tempo de Fechamento",
      statement: "A hipótese de que o vídeo de 90s acelera a assinatura da proposta em 4 dias parece plausível.",
      sourceOrProof: "Observação qualitativa de 6 clientes no Mês 6.",
      decisionImpact: "Definida como primeira missão experimental do novo ciclo (Missão 12.12).",
    },
    {
      id: "ev-5",
      type: "inconclusivo",
      title: "Impacto Isolado de Anúncios Pagos",
      statement: "Não foi possível determinar se o custo por lead decorreu do criativo ou da segmentação fria.",
      sourceOrProof: "Experimento com amostra curta no Mês 10.",
      decisionImpact: "Pausar mídia paga até que as 3 prioridades orgânicas atinjam meta.",
    },
  ]);

  const [evidenceFilter, setEvidenceFilter] = useState<"todos" | "fato" | "relacao" | "hipotese" | "inconclusivo">("todos");

  // 3. Os Três Aprendizados Estratégicos
  const [learnings] = useState<StrategicLearning[]>([
    {
      id: "sl-1",
      title: "Especificidade de Sintoma Converte Mais que Promessa Ampla",
      discovery: "Descrever 3 sintomas práticos da rotina do comprador gera 3x mais identificação e contatos do que prometer 'alavanque seus resultados'.",
      evidence: "Testado nos carrosséis do Mês 3, no teste de mensagem do Mês 2 e nas conversas do Mês 7.",
      confidence: "alta",
      consequence: "Toda comunicação oficial de Vrtice começará pela descrição exata de sintomas reais.",
      nextApplication: "Estruturação dos templates de comunicação e novos diagnósticos do Ano 2.",
    },
    {
      id: "sl-2",
      title: "Demonstração de Método Destrava Decisões de Alto Valor",
      discovery: "Mostrar a tela ou os bastidores da execução em 90 segundos elimina mais dúvidas do que 10 depoimentos de texto genéricos.",
      evidence: "Retenção de 82% no vídeo bastidor do Mês 6 e aceleração comprovada no pipeline comercial.",
      confidence: "alta",
      consequence: "A proposta comercial terá obrigatoriamente um link de demonstração técnica acoplado.",
      nextApplication: "Gravação e homologação do vídeo de demonstração na primeira semana do Ciclo 2.",
    },
    {
      id: "sl-3",
      title: "Acompanhamento Ativo Supera Atração de Novos Contatos",
      discovery: "Para o porte atual de Vrtice, recuperar propostas mornas com follow-up ativo gerou mais caixa do que tentar dobrar os visitantes da página.",
      evidence: "65% de conversão de propostas recuperadas no Mês 7 e 11 com custo marginal zero.",
      confidence: "alta",
      consequence: "Foco total na eficiência comercial e conversão antes de qualquer investimento em escala de mídia.",
      nextApplication: "Meta prioritária do Ano 2 focada na taxa de conversão proposta-contrato.",
    },
  ]);

  // 4. Os Três Gaps Prioritários
  const [gaps] = useState<BusinessGap[]>([
    {
      id: "gap-1",
      dimension: "informacao",
      title: "Rastreamento da Origem Exata do Cliente que Compra",
      currentLimitation: "Sabemos de onde vieram as visitas, mas ainda não cruzamos perfeitamente o canal de entrada com o faturamento final no banco.",
      actionCycle2: "Instalar pergunta padronizada de triagem na emissão do contrato: 'Onde você nos conheceu exatamente?'.",
    },
    {
      id: "gap-2",
      dimension: "comercial",
      title: "Taxa de Perda por Motivo de Preço / Escopo",
      currentLimitation: "Cerca de 25% das propostas não fecham porque o comprador achou o escopo completo além do que precisava no momento.",
      actionCycle2: "Desenvolver uma opção modular de entrada na oferta prioritária no T2 do próximo ciclo.",
    },
    {
      id: "gap-3",
      dimension: "operacional",
      title: "Centralização da Entrega no Fundador",
      currentLimitation: "A execução do serviço consome 70% do tempo do fundador, limitando a expansão da carteira para além de 8 novos clientes/mês.",
      actionCycle2: "Padronizar roteiros de entrega e checklists no T1 para preparar apoio operacional.",
    },
  ]);

  // 5. Cofre da Memória Estratégica (10 Ativos Permanentes)
  const [permanentAssets] = useState<PermanentAsset[]>([
    {
      id: "pa-1",
      title: "Mapa Estratégico & Mecanismo Único",
      description: "Posicionamento claro, situação de compra prioritária e proposta de valor consolidada.",
      version: "v2.0 Oficial",
      status: "ativo",
    },
    {
      id: "pa-2",
      title: "Biblioteca de Inteligência do Cliente",
      description: "Dores reais mapeadas, perguntas frequentes, mapa de concorrentes e critérios de escolha.",
      version: "v2.0 Oficial",
      status: "ativo",
    },
    {
      id: "pa-3",
      title: "Memória de Marca & Tom de Voz",
      description: "Diretrizes de linguagem, argumentos legítimos, símbolos e vocabulário proprietário.",
      version: "v1.5 Consolidada",
      status: "ativo",
    },
    {
      id: "pa-4",
      title: "Biblioteca Editorial & Formatos Campeões",
      description: "Acervo de carrosséis diagnósticos, roteiros de texto e temas que geraram engajamento real.",
      version: "v2.0 Oficial",
      status: "ativo",
    },
    {
      id: "pa-5",
      title: "Biblioteca de Evidências & Provas",
      description: "Estudos de caso contextualizados, dados de bastidor, prints autorizados e FAQ de transparência.",
      version: "v2.0 Oficial",
      status: "ativo",
    },
    {
      id: "pa-6",
      title: "Sistema Comercial & Pipeline de Vendas",
      description: "Pipeline de 6 estágios, scripts de atendimento, regras de avanço e rotina de follow-up em 48h.",
      version: "v2.0 Operacional",
      status: "ativo",
    },
    {
      id: "pa-7",
      title: "Arquitetura da Oferta Prioritária",
      description: "Ficha oficial de escopo, entregáveis, limites, garantias e ancoragem de preço de {oferta_curta}.",
      version: "v2.0 Oficial",
      status: "ativo",
    },
    {
      id: "pa-8",
      title: "Jornada Pós-Compra & Onboarding",
      description: "Roteiro de boas-vindas em 24h, suporte preventivo aos 14 dias e protocolo de satisfação.",
      version: "v1.0 Ativa",
      status: "ativo",
    },
    {
      id: "pa-9",
      title: "Biblioteca de Experimentos & Canais",
      description: "Cartões de teste de canais, métricas de custo por oportunidade e histórico de aprendizados.",
      version: "v1.0 Auditada",
      status: "ativo",
    },
    {
      id: "pa-10",
      title: "Biblioteca de Aprendizados & Padrões",
      description: "Regras testadas e comprovadas, contra-padrões e decisões de Matriz MCP documentadas.",
      version: "v1.0 Consolidada",
      status: "ativo",
    },
  ]);

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2500);
  };

  const filteredEvidence = evidenceItems.filter(
    (item) => evidenceFilter === "todos" || item.type === evidenceFilter
  );

  return (
    <div className="space-y-6">
      {/* Header Retrospectiva Marco Zero */}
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
              <Badge tone="gold">Mês 12 · Fechamento do Ciclo Anual</Badge>
              <Badge tone="steel">Retrospectiva & Plano Ano 2</Badge>
            </div>
            <h2 className="text-2xl font-bold tracking-tight text-[var(--mz-text)]">
              Retrospectiva Marco Zero & Memória Estratégica
            </h2>
            <p className="text-sm mt-1 max-w-3xl text-[var(--mz-muted)]">
              Consolidação honesta da evolução de <strong className="text-[var(--mz-text)]">{brandName}</strong>,
              preservação dos 10 ativos permanentes e planejamento modular dos próximos 12 meses.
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
              <Award className="w-5 h-5 text-[var(--mz-gold)]" />
              <div>
                <div className="text-[10px] uppercase font-bold tracking-wider text-[var(--mz-gold-text)]">
                  Ciclo 1 Concluído
                </div>
                <div className="text-base font-bold text-[var(--mz-text)]">
                  12 Meses de Maturidade
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 4 Métricas de Topo da Retrospectiva */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-6 pt-6 border-t border-[var(--mz-rule)]">
          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Período Analisado</span>
              <Calendar className="w-3.5 h-3.5 text-[var(--mz-muted)]" />
            </div>
            <div className="text-xl font-bold text-[var(--mz-text)]">12 Meses</div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">48 semanas de método</div>
          </div>

          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-emerald-400 mb-1">
              <span>Cofre da Memória</span>
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
            </div>
            <div className="text-xl font-bold text-emerald-300">10 Ativos</div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">Patrimônio permanente</div>
          </div>

          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-gold)] mb-1">
              <span>Aprendizados Chave</span>
              <Layers className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
            </div>
            <div className="text-xl font-bold text-[var(--mz-gold-text)]">3 Fatos Sólidos</div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">Evidências comprovadas</div>
          </div>

          <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-amber-400 mb-1">
              <span>Gaps & Riscos</span>
              <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
            </div>
            <div className="text-xl font-bold text-amber-300">3 Prioridades</div>
            <div className="text-[11px] text-[var(--mz-muted)] mt-0.5">Mapeadas para o Ano 2</div>
          </div>
        </div>
      </div>

      {/* Navegação de Abas */}
      <div className="flex items-center gap-2 border-b border-[var(--mz-rule)] pb-2 overflow-x-auto">
        <button
          onClick={() => setActiveTab("history_timeline")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "history_timeline"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <Calendar className="w-4 h-4" />
          <span>1. Histórico Anual & Linha do Tempo</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            12 Meses
          </span>
        </button>

        <button
          onClick={() => setActiveTab("evidence_interpretation")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "evidence_interpretation"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <BarChart3 className="w-4 h-4" />
          <span>2. Matriz de Evidências, Aprendizados & Gaps</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            {evidenceItems.length}
          </span>
        </button>

        <button
          onClick={() => setActiveTab("growth_plan")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "growth_plan"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <Compass className="w-4 h-4" />
          <span>3. Próximo Plano de 12 Meses (Ano 2)</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            4 Trimestres
          </span>
        </button>

        <button
          onClick={() => setActiveTab("system_renewal")}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all whitespace-nowrap ${
            activeTab === "system_renewal"
              ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] border border-[rgba(212,175,55,0.3)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-action-bg)]"
          }`}
        >
          <FolderArchive className="w-4 h-4" />
          <span>4. Cofre da Memória & Primeira Missão Ciclo 2</span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-[var(--mz-surface)] text-[var(--mz-muted)]">
            10 Ativos
          </span>
        </button>
      </div>

      {/* ABA 1: Histórico Anual, Linha de Base & Linha do Tempo */}
      {activeTab === "history_timeline" && (
        <div className="space-y-6">
          {/* Card Antes vs. Depois Geral */}
          <div className="p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <Eyebrow>Balanço da Jornada de 1 Ano</Eyebrow>
                <h3 className="text-lg font-bold text-[var(--mz-text)] mt-0.5">
                  Evolução Antes vs. Depois: Onde Estávamos e Onde Estamos
                </h3>
              </div>
              <Badge tone="gold">Transformação Estrutural Comprovada</Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
              <div className="p-4 rounded-xl bg-rose-950/20 border border-rose-900/40 space-y-2">
                <span className="text-xs font-bold uppercase tracking-wider text-rose-400 block">
                  Ponto de Partida (Mês 1 · Marco Zero)
                </span>
                <ul className="text-xs text-[var(--mz-muted)] space-y-1.5 list-disc list-inside">
                  <li>Mensagem genérica tentando agradar a todos sem nicho ou mecanismo único definido.</li>
                  <li>Postagens diárias sem método, gerando exaustão sem conversão comercial.</li>
                  <li>Conversas com clientes dispersas no direct sem registro, status nem follow-up.</li>
                  <li>Falta de clareza sobre margem de contribuição, custos reais e limites de entrega.</li>
                </ul>
              </div>

              <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-900/40 space-y-2">
                <span className="text-xs font-bold uppercase tracking-wider text-emerald-400 block">
                  Situação Atual (Mês 12 · Maturidade)
                </span>
                <ul className="text-xs text-[var(--mz-text)] space-y-1.5 list-disc list-inside">
                  <li>Posicionamento defensável com situação de compra (CEP) prioritária validada.</li>
                  <li>Sistema editorial autoral com formatos campeões e rotina semanal sustentável.</li>
                  <li>Pipeline de vendas de 6 estágios instalado com rotina de follow-up em 48h.</li>
                  <li>Oferta consolidada com escopo delimitado, margem saudável e pós-venda ativo.</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Linha do Tempo dos 12 Meses */}
          <div className="p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <Eyebrow>Cronologia de Decisões</Eyebrow>
                <h3 className="text-base font-bold text-[var(--mz-text)] mt-0.5">
                  Linha do Tempo dos 12 Meses: Decisões e Consequências Reais
                </h3>
              </div>
              <span className="text-xs text-[var(--mz-muted)] hidden sm:inline">
                Acontecimentos estratégicos consolidados
              </span>
            </div>

            <div className="space-y-3 relative before:absolute before:inset-0 before:left-3.5 before:w-0.5 before:bg-[var(--mz-rule)]">
              {timelineEvents.map((evt) => (
                <div key={evt.month} className="relative flex items-start gap-3 pl-8">
                  <div className="absolute left-1.5 top-2 w-4 h-4 rounded-full bg-[var(--mz-gold)] border-2 border-[var(--mz-surface)] shrink-0" />
                  <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] w-full space-y-1">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-bold text-[var(--mz-gold-text)]">
                        Mês {evt.month} · {evt.phaseName}
                      </span>
                      <Badge tone="steel">
                        {evt.category.toUpperCase()}
                      </Badge>
                    </div>
                    <div className="text-xs text-[var(--mz-text)] font-semibold mt-1">
                      {evt.keyDecision}
                    </div>
                    <div className="text-[11px] text-[var(--mz-muted)]">
                      ↳ <strong className="text-emerald-400">Impacto Prático:</strong> {evt.consequenceObserved}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ABA 2: Matriz de Evidências, Aprendizados & Gaps */}
      {activeTab === "evidence_interpretation" && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-surface)] flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-semibold text-[var(--mz-gold)] uppercase tracking-wider">
                <Layers className="w-3.5 h-3.5" />
                Rigor Factual · Separar Fatos de Especulações
              </div>
              <p className="text-sm text-[var(--mz-muted)] mt-1">
                Uma venda registrada é um fato. A afirmação de que uma postagem causou essa venda é uma hipótese que precisa de sustentação adicional. Não inventamos crescimento nem justificativas vazias.
              </p>
            </div>

            {/* Filtros da Matriz */}
            <div className="flex items-center gap-1.5 bg-[var(--mz-action-bg)] p-1 rounded-lg border border-[var(--mz-rule)]">
              {(["todos", "fato", "relacao", "hipotese", "inconclusivo"] as const).map((filter) => (
                <button
                  key={filter}
                  onClick={() => setEvidenceFilter(filter)}
                  className={`px-3 py-1 rounded text-xs font-medium capitalize transition-all ${
                    evidenceFilter === filter
                      ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold)]"
                      : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                  }`}
                >
                  {filter === "todos" ? "Todos os Registros" : filter}
                </button>
              ))}
            </div>
          </div>

          {/* Grid da Matriz de Evidências */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredEvidence.map((item) => {
              const isFato = item.type === "fato";
              const isRelacao = item.type === "relacao";
              const isHipotese = item.type === "hipotese";

              return (
                <div
                  key={item.id}
                  className="p-5 rounded-2xl border bg-[var(--mz-surface)] space-y-3"
                  style={{
                    borderColor: isFato
                      ? "rgba(16, 185, 129, 0.3)"
                      : isRelacao
                      ? "rgba(212, 175, 55, 0.3)"
                      : isHipotese
                      ? "rgba(59, 130, 246, 0.3)"
                      : "rgba(244, 63, 94, 0.3)",
                  }}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                        Classificação Epistemológica
                      </span>
                      <h4 className="text-base font-bold text-[var(--mz-text)] mt-0.5">
                        {item.title}
                      </h4>
                    </div>

                    <Badge tone={isFato ? "steel" : isRelacao ? "gold" : "muted"}>
                      {item.type === "fato"
                        ? "Fato Observado"
                        : item.type === "relacao"
                        ? "Relação Observada"
                        : item.type === "hipotese"
                        ? "Hipótese a Validar"
                        : "Inconclusivo"}
                    </Badge>
                  </div>

                  <p className="text-xs text-[var(--mz-text)] italic bg-[var(--mz-action-bg)] p-2.5 rounded-lg border border-[var(--mz-rule)]">
                    &ldquo;{item.statement}&rdquo;
                  </p>

                  <div className="text-xs text-[var(--mz-muted)] space-y-1">
                    <div>
                      <strong className="text-[var(--mz-gold)]">Origem documental: </strong>
                      {item.sourceOrProof}
                    </div>
                    <div>
                      <strong className="text-emerald-400">Decisão para o Ano 2: </strong>
                      {item.decisionImpact}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Os 3 Aprendizados Estratégicos */}
          <div className="p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-4 mt-6">
            <div className="flex items-center justify-between">
              <div>
                <Eyebrow>Memória de Inteligência</Eyebrow>
                <h3 className="text-lg font-bold text-[var(--mz-text)] mt-0.5">
                  Os Três Aprendizados Mais Bem Sustentados de {brandName}
                </h3>
              </div>
              <Badge tone="gold">Pilares de Decisão do Ano 2</Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {learnings.map((sl, idx) => (
                <div
                  key={sl.id}
                  className="p-4 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-action-bg)] flex flex-col justify-between space-y-3"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2 mb-1.5">
                      <span className="text-[10px] font-bold text-[var(--mz-gold)] uppercase tracking-wider">
                        Aprendizado {idx + 1}
                      </span>
                      <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 font-bold">
                        Confiança Alta
                      </span>
                    </div>

                    <h5 className="text-sm font-bold text-[var(--mz-text)]">
                      {sl.title}
                    </h5>

                    <p className="text-xs text-[var(--mz-muted)] mt-2">
                      {sl.discovery}
                    </p>

                    <div className="mt-3 pt-3 border-t border-[var(--mz-rule)] text-[11px] text-[var(--mz-muted)] space-y-1">
                      <div>
                        <strong className="text-[var(--mz-text)]">Evidência: </strong>
                        {sl.evidence}
                      </div>
                      <div>
                        <strong className="text-[var(--mz-gold-text)]">Consequência Decisória: </strong>
                        {sl.consequence}
                      </div>
                    </div>
                  </div>

                  <div className="pt-2 border-t border-[var(--mz-rule)] text-[10px] text-emerald-400 font-medium">
                    ✓ Aplicação no Ano 2: {sl.nextApplication}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Os 3 Principais Gaps e Riscos */}
          <div className="p-5 rounded-2xl border border-amber-900/40 bg-[var(--mz-surface)] space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-amber-400 block">
                  Honestidade Sobre Fragilidades
                </span>
                <h3 className="text-base font-bold text-[var(--mz-text)] mt-0.5">
                  Os Três Gaps Prioritários a Resolver no Próximo Ciclo
                </h3>
              </div>
              <Badge tone="rose">Focos de Correção</Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {gaps.map((gap) => (
                <div
                  key={gap.id}
                  className="p-4 rounded-xl border border-amber-950/60 bg-[var(--mz-action-bg)] space-y-2"
                >
                  <span className="text-[10px] uppercase font-bold tracking-wider text-amber-400 block">
                    Dimensão: {gap.dimension}
                  </span>
                  <h5 className="text-sm font-bold text-[var(--mz-text)]">{gap.title}</h5>
                  <p className="text-xs text-[var(--mz-muted)]">{gap.currentLimitation}</p>
                  <div className="pt-2 border-t border-[var(--mz-rule)] text-[11px] text-amber-300">
                    <strong>Ação no Ano 2:</strong> {gap.actionCycle2}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ABA 3: Próximo Plano de 12 Meses (Ano 2) */}
      {activeTab === "growth_plan" && (
        <div className="space-y-6">
          {/* Objetivo Comercial Primário */}
          <div className="p-5 rounded-2xl border border-[rgba(212,175,55,0.3)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <Eyebrow>Foco Dominante do Ano 2</Eyebrow>
                <h3 className="text-lg font-bold text-[var(--mz-text)] mt-0.5">
                  Objetivo Comercial Primário dos Próximos 12 Meses
                </h3>
              </div>
              <Badge tone="gold">Uma Só Direção Central</Badge>
            </div>

            <div className="p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-2">
              <span className="text-xs font-semibold text-[var(--mz-gold-text)] block">
                Definição do Objetivo Comercial Primário:
              </span>
              <p className="text-sm font-bold text-[var(--mz-text)]">
                &ldquo;Elevar a taxa de conversão de propostas qualificadas em contratos fechados de 40% para 60%, consolidando {primaryOffer} com ticket médio atualizado e margem de contribuição saudável.&rdquo;
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
                <span className="text-[10px] font-bold text-[var(--mz-muted)] uppercase block">
                  Linha de Base Atual
                </span>
                <span className="text-sm font-bold text-[var(--mz-text)] mt-0.5 block">
                  40% de conversão
                </span>
                <span className="text-[11px] text-[var(--mz-muted)]">38 propostas/ano</span>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
                <span className="text-[10px] font-bold text-emerald-400 uppercase block">
                  Meta Realista Ano 2
                </span>
                <span className="text-sm font-bold text-emerald-300 mt-0.5 block">
                  60% de conversão
                </span>
                <span className="text-[11px] text-[var(--mz-muted)]">+50% de eficiência de caixa</span>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)]">
                <span className="text-[10px] font-bold text-[var(--mz-gold)] uppercase block">
                  Limite de Capacidade
                </span>
                <span className="text-sm font-bold text-[var(--mz-text)] mt-0.5 block">
                  Máx. 8 clientes/mês
                </span>
                <span className="text-[11px] text-[var(--mz-muted)]">Sem sobrecarga de entrega</span>
              </div>
            </div>
          </div>

          {/* As Três Prioridades Estratégicas + NÃO Prioridades */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <div className="lg:col-span-2 p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <Eyebrow>Plano de Foco</Eyebrow>
                  <h4 className="text-base font-bold text-[var(--mz-text)] mt-0.5">
                    As Três Prioridades Estratégicas do Ano 2
                  </h4>
                </div>
                <Badge tone="steel">3 Projetos de Suporte</Badge>
              </div>

              <div className="space-y-3">
                <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-xs text-[var(--mz-gold-text)]">
                      Prioridade 1 · Velocidade Comercial & Demonstração
                    </span>
                    <span className="text-[10px] text-emerald-400 font-semibold">T1 em diante</span>
                  </div>
                  <p className="text-xs text-[var(--mz-text)]">
                    Implantar envio de proposta modular em até 24h acoplada ao vídeo de demonstração técnica de 90 segundos.
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-xs text-[var(--mz-gold-text)]">
                      Prioridade 2 · Ajuste de Escopo & Proteção de Margem
                    </span>
                    <span className="text-[10px] text-emerald-400 font-semibold">T2 em diante</span>
                  </div>
                  <p className="text-xs text-[var(--mz-text)]">
                    Eliminar entregas manuais de baixo valor percebido de {primaryOffer} e estruturar opção de entrada modular.
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-xs text-[var(--mz-gold-text)]">
                      Prioridade 3 · Distribuição Focada no Canal Campeão
                    </span>
                    <span className="text-[10px] text-emerald-400 font-semibold">T1 a T4</span>
                  </div>
                  <p className="text-xs text-[var(--mz-text)]">
                    Manter produção estrita de 2 carrosséis quinzenais de diagnóstico com chamada direta para conversa no WhatsApp.
                  </p>
                </div>
              </div>
            </div>

            {/* Acordo Formal de NÃO Priorização */}
            <div className="p-5 rounded-2xl border border-rose-900/40 bg-[var(--mz-surface)] space-y-3">
              <div className="flex items-center gap-2 text-rose-400 font-bold text-sm">
                <XCircle className="w-4 h-4" />
                <span>O que NÃO faremos no Ano 2</span>
              </div>
              <p className="text-xs text-[var(--mz-muted)]">
                Toda nova ideia consome o tempo necessário para manter o negócio funcionando. Estes acordos protegem o foco:
              </p>

              <div className="space-y-2 text-xs">
                <div className="p-2.5 rounded-lg bg-rose-950/30 border border-rose-950 text-[var(--mz-text)]">
                  ✕ NÃO abriremos contas em redes sociais periféricas.
                </div>
                <div className="p-2.5 rounded-lg bg-rose-950/30 border border-rose-950 text-[var(--mz-text)]">
                  ✕ NÃO investiremos em anúncios sem antes estabilizar conversão orgânica em 50%+.
                </div>
                <div className="p-2.5 rounded-lg bg-rose-950/30 border border-rose-950 text-[var(--mz-text)]">
                  ✕ NÃO lançaremos novas ofertas dispersas antes de atingir a meta da oferta principal.
                </div>
              </div>
            </div>
          </div>

          {/* Cronograma Modular dos 4 Trimestres */}
          <div className="p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <Eyebrow>Arquitetura do Segundo Ciclo</Eyebrow>
                <h4 className="text-base font-bold text-[var(--mz-text)] mt-0.5">
                  Planejamento Trimestral: 4 Etapas de 90 Dias
                </h4>
              </div>
              <span className="text-xs text-[var(--mz-muted)] hidden sm:inline">
                Revisão e adaptação a cada trimestre
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              <div className="p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-2">
                <div className="flex items-center justify-between text-xs font-bold text-[var(--mz-gold)]">
                  <span>1º Trimestre</span>
                  <span>ESTRUTURAR</span>
                </div>
                <p className="text-xs text-[var(--mz-text)] font-semibold">
                  Fundamentos & Proposta Ágil
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Gravar vídeo de demonstração técnica, atualizar templates de proposta comercial e testar envio em até 24h.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-2">
                <div className="flex items-center justify-between text-xs font-bold text-blue-400">
                  <span>2º Trimestre</span>
                  <span>IMPLEMENTAR</span>
                </div>
                <p className="text-xs text-[var(--mz-text)] font-semibold">
                  Operação Comercial Ativa
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Conduzir pipeline com novos roteiros de triagem, medir taxa de avanço e estruturar opção modular de entrada.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-2">
                <div className="flex items-center justify-between text-xs font-bold text-amber-400">
                  <span>3º Trimestre</span>
                  <span>OTIMIZAR</span>
                </div>
                <p className="text-xs text-[var(--mz-text)] font-semibold">
                  Correção de Atritos & MCP
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Auditar motivos de recusa comercial, aplicar Matriz MCP trimestral e remover gargalos de tempo de entrega.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-2">
                <div className="flex items-center justify-between text-xs font-bold text-emerald-400">
                  <span>4º Trimestre</span>
                  <span>CONSOLIDAR</span>
                </div>
                <p className="text-xs text-[var(--mz-text)] font-semibold">
                  Maturidade & Expansão
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Auditar rentabilidade final, atualizar a Memória Estratégica e preparar as diretrizes do Ano 3.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ABA 4: Cofre da Memória Estratégica & Primeira Missão Ciclo 2 */}
      {activeTab === "system_renewal" && (
        <div className="space-y-6">
          {/* Cofre da Memória Estratégica: 10 Ativos Permanentes */}
          <div className="p-5 rounded-2xl border border-[var(--mz-card-border)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <Eyebrow>Patrimônio Permanente de Vrtice</Eyebrow>
                <h3 className="text-lg font-bold text-[var(--mz-text)] mt-0.5">
                  Cofre da Memória Estratégica: Os 10 Ativos Consolidados
                </h3>
              </div>
              <Badge tone="steel">Preservação Vitalícia</Badge>
            </div>

            <p className="text-xs text-[var(--mz-muted)]">
              Estes materiais não são tarefas concluídas de um curso; são as ferramentas permanentes que continuarão gerando receita, autoridade e organização operacional no Ano 2:
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {permanentAssets.map((asset) => (
                <div
                  key={asset.id}
                  className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex items-start justify-between gap-3"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <h5 className="text-xs font-bold text-[var(--mz-text)]">{asset.title}</h5>
                      <span className="text-[10px] px-1.5 py-0.2 rounded bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-medium">
                        {asset.version}
                      </span>
                    </div>
                    <p className="text-[11px] text-[var(--mz-muted)]">{asset.description}</p>
                  </div>

                  <span className="text-[10px] font-bold text-emerald-400 shrink-0 uppercase tracking-wider">
                    ✓ Ativo
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Ficha da Primeira Missão do Ciclo 2 */}
          <div className="p-6 rounded-2xl border border-[rgba(212,175,55,0.4)] bg-[var(--mz-surface)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <Zap className="w-5 h-5 text-[var(--mz-gold)]" />
                <div>
                  <h3 className="text-base font-bold text-[var(--mz-text)]">
                    Primeira Missão do Ciclo 2: Rumo à Execução Imediata
                  </h3>
                  <span className="text-xs text-[var(--mz-gold-text)]">
                    Ação concreta agendada para a próxima segunda-feira
                  </span>
                </div>
              </div>

              <button
                onClick={() =>
                  copyToClipboard(
                    "Missão c2.m1_1: Gravar o Vídeo Bastidor de Demonstração Técnica de " +
                      primaryOffer +
                      "\nObjetivo: Reduzir a hesitação de escopo dos compradores na emissão da proposta.\nTempo: 45 minutos.\nInstrução: Gravar tela ou bastidor de 90 segundos mostrando o método prático em execução.",
                    "c2-m1"
                  )
                }
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-[var(--mz-gold-soft)] text-[var(--mz-gold)] hover:bg-[var(--mz-action-bg)] border border-[rgba(212,175,55,0.3)] transition-all cursor-pointer"
              >
                {copiedId === "c2-m1" ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Copiada!</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3.5 h-3.5" />
                    <span>Copiar Ficha</span>
                  </>
                )}
              </button>
            </div>

            <div className="p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] space-y-3 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[var(--mz-rule)]">
                <span className="font-bold text-[var(--mz-text)]">
                  Código: <span className="text-[var(--mz-gold)]">c2.m1_1</span> · Prioridade 1 (Comercial)
                </span>
                <span className="text-[var(--mz-muted)]">Tempo Estimado: 45 min</span>
              </div>

              <div className="space-y-1.5">
                <strong className="text-[var(--mz-gold-text)] block">
                  Título: Gravar o Vídeo Bastidor de Demonstração Técnica de {primaryOffer}
                </strong>
                <p className="text-[var(--mz-text)]">
                  <strong>Instrução Prática:</strong> Ligue a câmera do celular ou gravador de tela e mostre em 90 segundos como funciona o método de trabalho por dentro. Sem jargões corporativos nem promessas mirabolantes: apenas o processo real de execução que resolve a dor do cliente.
                </p>
                <p className="text-[var(--mz-muted)]">
                  <strong>Entregável:</strong> Link de vídeo hospedado e anexado ao modelo oficial de proposta em 24h.
                </p>
                <p className="text-emerald-400">
                  <strong>Critério de Conclusão:</strong> Vídeo gravado e aprovado pelo fundador demonstrando a entrega sem enrolação.
                </p>
              </div>
            </div>

            {/* Mensagem Final de Conclusão */}
            <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-900/40 text-xs text-[var(--mz-text)] space-y-1">
              <div className="flex items-center gap-2 font-bold text-emerald-400">
                <CheckCircle2 className="w-4 h-4" />
                <span>Ciclo 1 Concluído com Sucesso e Autonomia Estratégica!</span>
              </div>
              <p className="text-[var(--mz-muted)] pt-1">
                {brandName} concluiu seu primeiro ciclo de 12 meses do Marco Zero. O negócio agora possui posicionamento, sistema editorial, rota comercial sem atrito, provas de confiança, oferta delimitada e pós-venda estruturado. O Ano 2 começa em um patamar muito mais elevado. Parabéns pela disciplina e pelo método!
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
