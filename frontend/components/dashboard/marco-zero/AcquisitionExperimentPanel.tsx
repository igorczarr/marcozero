"use client";

import React, { useState } from "react";
import {
  Rocket,
  ShieldCheck,
  ShieldAlert,
  Target,
  DollarSign,
  Calendar,
  Layers,
  Award,
  CheckCircle2,
  AlertTriangle,
  AlertCircle,
  Copy,
  Check,
  ArrowRight,
  TrendingUp,
  BarChart3,
  Sliders,
  Filter,
  Users,
  Compass,
  FileCheck,
  Play,
  Pause,
  ExternalLink,
  Lock,
  PieChart,
  HelpCircle,
  Clock,
  Eye,
  MessageSquare,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

interface ReadinessItem {
  id: string;
  dimension: string;
  title: string;
  condition: string;
  checked: boolean;
  isCritical: boolean;
}

interface CreativeAngle {
  id: "problema" | "demonstracao" | "prova" | "educacao" | "comparacao" | "oferta";
  name: string;
  summary: string;
  hookTemplate: string;
  bodyTemplate: string;
  ctaTemplate: string;
}

interface AcquisitionExperimentPanelProps {
  brandName?: string;
  primaryOffer?: string;
  buyerSituation?: string;
}

export function AcquisitionExperimentPanel({
  brandName = "Vrtice",
  primaryOffer = "Estruturação de Posicionamento e Presença Digital",
  buyerSituation = "Profissionais e empresas que buscam clareza na oferta e atendimento comercial consistente",
}: AcquisitionExperimentPanelProps) {
  const [activeTab, setActiveTab] = useState<
    "readiness_gate" | "experiment_card" | "creative_angles" | "funnel_decision"
  >("readiness_gate");

  const [copiedId, setCopiedId] = useState<string | null>(null);

  // 1. Portão de Prontidão (8 dimensões)
  const [readinessItems, setReadinessItems] = useState<ReadinessItem[]>([
    {
      id: "r1",
      dimension: "Oferta",
      title: "Solução Comercial Ativa e Compreensível",
      condition: "Existe uma oferta clara com escopo, limites e entregáveis definidos (Mês 8).",
      checked: true,
      isCritical: true,
    },
    {
      id: "r2",
      dimension: "Economia",
      title: "Margem de Contribuição e Custos Conhecidos",
      condition: "A empresa conhece seus custos variáveis e sabe quanto sobra em reais por venda.",
      checked: true,
      isCritical: true,
    },
    {
      id: "r3",
      dimension: "Conversão",
      title: "Destino Funcional e Rota Sem Atritos",
      condition: "O link, página de captura ou conversa no WhatsApp funciona em < 3 segundos no celular.",
      checked: true,
      isCritical: true,
    },
    {
      id: "r4",
      dimension: "Mensuração",
      title: "Capacidade de Rastrear Oportunidades Reais",
      condition: "O negócio consegue distinguir clique de curiosos de um contato comercial qualificado.",
      checked: true,
      isCritical: true,
    },
    {
      id: "r5",
      dimension: "Atendimento",
      title: "Responsável Ativo e SLA de Resposta < 1h",
      condition: "Existe uma pessoa escalada para responder contatos imediatamente no horário comercial.",
      checked: true,
      isCritical: true,
    },
    {
      id: "r6",
      dimension: "Entrega",
      title: "Folga de Capacidade Operacional > 20%",
      condition: "A operação e a equipe conseguem absorver novos clientes sem atrasar entregas atuais.",
      checked: true,
      isCritical: true,
    },
    {
      id: "r7",
      dimension: "Privacidade",
      title: "Transparência e Conformidade LGPD / ANPD",
      condition: "Práticas éticas de coleta de dados, transparência no contato e respeito ao opt-out.",
      checked: true,
      isCritical: false,
    },
    {
      id: "r8",
      dimension: "Orçamento",
      title: "Limite Financeiro Sem Risco ao Caixa Essencial",
      condition: "Existe uma verba máxima estipulada que pode ser gasta no teste sem afetar custos fixos.",
      checked: true,
      isCritical: true,
    },
  ]);

  const [selectedRoute, setSelectedRoute] = useState<"rota_paga" | "rota_alternativa">("rota_paga");

  // 2. Construtor de Hipótese & Cartão de Experimento
  const [hypoAudience, setHypoAudience] = useState(
    "Profissionais liberais e pequenas empresas de serviços"
  );
  const [hypoAngle, setHypoAngle] = useState(
    "Uma demonstração prática do método e da transformação"
  );
  const [hypoChannel, setHypoChannel] = useState("Meta Ads (Instagram)");
  const [hypoOutcome, setHypoOutcome] = useState(
    "Contatos qualificados com solicitação de diagnóstico no WhatsApp"
  );
  const [hypoEvidence, setHypoEvidence] = useState(
    "No Mês 2 e 6, vimos que compradores hesitam por incerteza de método e confiam mais ao ver o processo funcionando."
  );

  const [experimentBudget, setExperimentBudget] = useState(300);
  const [experimentDays, setExperimentDays] = useState(10);
  const [targetCPOQ, setTargetCPOQ] = useState(45);

  // 3. Ângulos Criativos
  const [selectedAngleId, setSelectedAngleId] = useState<CreativeAngle["id"]>("demonstracao");

  const creativeAngles: CreativeAngle[] = [
    {
      id: "problema",
      name: "1. Ângulo Problema / Sintoma",
      summary: "Apresenta a dor aguda e o cansaço do cliente com soluções genéricas.",
      hookTemplate: `Você sente que atrai curiosos de baixo valor ou tem dificuldade de cobrar o preço justo por seus serviços?`,
      bodyTemplate: `A maioria dos profissionais tenta compensar isso postando mais conteúdo ou baixando o preço. O verdadeiro gargalo é a falta de clareza na proposta de valor. ${primaryOffer} organiza o posicionamento para que o comprador compreenda o valor antes da primeira conversa.`,
      ctaTemplate: `Toque abaixo para entender se esta solução se aplica ao seu momento de negócio.`,
    },
    {
      id: "demonstracao",
      name: "2. Ângulo Demonstração / Método",
      summary: "Mostra o funcionamento prático e o processo tangível da entrega.",
      hookTemplate: `Veja na prática como transformamos uma presença dispersa em um fluxo comercial organizado em 30 dias.`,
      bodyTemplate: `Em vez de teorias complexas, aplicamos 4 etapas pragmáticas: diagnóstico da voz do cliente, arquitetura de posicionamento, ponto de conversão soberano e roteiros de resposta comercial.`,
      ctaTemplate: `Toque no botão para falar diretamente no WhatsApp e conhecer o processo em detalhes.`,
    },
    {
      id: "prova",
      name: "3. Ângulo Prova / Caso Real",
      summary: "Apresenta um caso factual com contexto real, sem sensacionalismo.",
      hookTemplate: `Como um cliente de consultoria organizou seu atendimento e fechou 3 novos contratos qualificados no primeiro ciclo.`,
      bodyTemplate: `Sem fórmulas mágicas ou promessas de faturamento milionário: ajustamos a mensagem comercial, eliminamos o atrito no WhatsApp e instalamos um processo claro de acompanhamento.`,
      ctaTemplate: `Conheça a estrutura completa que aplicamos tocando abaixo.`,
    },
    {
      id: "educacao",
      name: "4. Ângulo Educação / Critério",
      summary: "Ensina um critério essencial de escolha e quebra um mito do mercado.",
      hookTemplate: `Os 3 erros que fazem pequenas empresas desperdiçarem verba tentando atrair clientes na internet.`,
      bodyTemplate: `1. Impulsionar publicações sem ter destino claro de conversão. 2. Não ter margem calculada para absorver o CAC. 3. Deixar mensagens sem resposta rápida. Descubra como estruturar sua base antes de investir.`,
      ctaTemplate: `Leia o guia prático e tire dúvidas com nossa equipe.`,
    },
    {
      id: "comparacao",
      name: "5. Ângulo Comparação / Alternativas",
      summary: "Contrasta soluções tradicionais lentas com o método estruturado.",
      hookTemplate: `Agência tradicional com mensalidade cara ou estruturação autoral focada no seu domínio?`,
      bodyTemplate: `Em vez de contratos longos sem ativos proprietários, você constrói seu posicionamento soberano, sua Link Page exclusiva e seus roteiros comerciais em um ciclo fechado de 30 dias.`,
      ctaTemplate: `Compare os modelos e veja qual faz sentido para a sua empresa.`,
    },
    {
      id: "oferta",
      name: "6. Ângulo Oferta Direta",
      summary: "Apresenta diretamente o escopo, garantia e condições de entrada.",
      hookTemplate: `Vagas abertas para o próximo ciclo de ${primaryOffer} da ${brandName}.`,
      bodyTemplate: `Inclui diagnóstico estratégico, Link Page configurada e manual de roteiros comerciais com garantia legal do CDC e suporte direto. Capacidade limitada a 4 clientes por ciclo.`,
      ctaTemplate: `Confira a disponibilidade e solicite seu alinhamento.`,
    },
  ];

  // 4. Funil & Decisão
  const [funnelData, setFunnelData] = useState({
    impressions: 4820,
    clicks: 142,
    rawContacts: 21,
    qualifiedLeads: 7,
    proposals: 4,
    sales: 2,
    totalSpent: 285.5,
  });

  const [decisionOutcome, setDecisionOutcome] = useState<"escalar" | "revisar" | "encerrar">("escalar");
  const [decisionNotes, setDecisionNotes] = useState(
    "O canal Meta Ads com ângulo de Demonstração gerou 7 oportunidades qualificadas com CPOQ de R$ 40,78 (abaixo da meta de R$ 45). Duas vendas confirmadas cobriram os custos com alta margem residual. Aprovado para expansão cautelosa de 20% no Mês 11."
  );

  const totalChecked = readinessItems.filter((i) => i.checked).length;
  const isFullyReady = totalChecked === 8;
  const isConditionallyReady = totalChecked >= 6 && totalChecked < 8;

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2500);
  };

  const toggleReadiness = (id: string) => {
    setReadinessItems((prev) =>
      prev.map((item) => (item.id === id ? { ...item, checked: !item.checked } : item))
    );
  };

  const cpc = (funnelData.totalSpent / (funnelData.clicks || 1)).toFixed(2);
  const costPerContact = (funnelData.totalSpent / (funnelData.rawContacts || 1)).toFixed(2);
  const cpoq = (funnelData.totalSpent / (funnelData.qualifiedLeads || 1)).toFixed(2);
  const cac = (funnelData.totalSpent / (funnelData.sales || 1)).toFixed(2);
  const qualificationRate = Math.round(
    (funnelData.qualifiedLeads / (funnelData.rawContacts || 1)) * 100
  );

  const activeCreative = creativeAngles.find((a) => a.id === selectedAngleId) || creativeAngles[1];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      {/* =====================================================================
          CABEÇALHO PRINCIPAL DA CENTRAL DE EXPERIMENTOS
          ===================================================================== */}
      <Panel variant="gold" className="border border-[var(--mz-gold)]/25">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center gap-2 flex-wrap">
              <Badge tone="gold">Mês 10 · Trilha Anual</Badge>
              <Badge tone="steel">Central de Experimentos</Badge>
              <Badge tone={isFullyReady ? "gold" : isConditionallyReady ? "steel" : "rose"}>
                {isFullyReady
                  ? "Portão: Liberado para Mídia"
                  : isConditionallyReady
                  ? "Portão: Condicionado"
                  : "Portão: Rota Alternativa"}
              </Badge>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[var(--mz-text)]">
              Experimento de Aquisição & Mídia Paga
            </h1>
            <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
              Descubra um caminho previsível para gerar oportunidades comerciais relevantes com
              hipótese definida, limite de risco estrito e mensuração factual. Anúncios só devem ser
              ativados quando a operação, o atendimento e o caixa estiverem protegidos.
            </p>
          </div>

          <div className="shrink-0 p-4 rounded-2xl bg-[var(--mz-action-bg)]/80 border border-[var(--mz-rule)] max-w-sm">
            <p className="text-[10px] uppercase font-bold tracking-widest text-[var(--mz-gold-text)] mb-1">
              Pergunta Decisória do Mês
            </p>
            <p className="text-xs font-semibold text-[var(--mz-text)] leading-snug">
              &ldquo;Qual canal ou abordagem pode gerar oportunidades relevantes sem exceder a
              capacidade e o orçamento do negócio?&rdquo;
            </p>
          </div>
        </div>

        {/* =====================================================================
            TOP METRICS
            ===================================================================== */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-8 pt-6 border-t border-[var(--mz-rule)]">
          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Teto de Orçamento</span>
              <DollarSign className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">R$ {experimentBudget}</p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">Limite inviolável do teste</p>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Duração Planejada</span>
              <Calendar className="w-3.5 h-3.5 text-[var(--mz-navy)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">{experimentDays} dias</p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">Janela para estabilização</p>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>CPOQ Alvo</span>
              <Target className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">R$ {targetCPOQ}</p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">Custo por lead qualificado</p>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Critérios Atendidos</span>
              <ShieldCheck className="w-3.5 h-3.5 text-[var(--mz-navy)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">{totalChecked} / 8</p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">
              {isFullyReady ? "Pronto para mídia paga" : "Ajustes necessários"}
            </p>
          </div>
        </div>

        {/* ALERTA DE RISCO & GOVERNANÇA */}
        <div className="mt-6 p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-[var(--mz-gold)] shrink-0 mt-0.5" />
            <div className="text-xs space-y-1">
              <p className="font-semibold text-[var(--mz-text)]">
                Diretriz de Experimentação Meta Blueprint & Google Ads
              </p>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                Um teste científico requer variável isolada (ângulos criativos) com público e destino
                idênticos. Não altere o anúncio diariamente. Confronte sempre as métricas da
                plataforma com os contatos reais recebidos no WhatsApp.
              </p>
            </div>
          </div>
          <div className="shrink-0 flex items-center gap-2">
            <Badge tone="steel">Meta Blueprint 2024</Badge>
            <Badge tone="muted">ANPD Guia PMEs</Badge>
          </div>
        </div>
      </Panel>

      {/* =====================================================================
          SUB-NAV / ABAS DE NAVEGAÇÃO DA CENTRAL DE EXPERIMENTOS
          ===================================================================== */}
      <div className="flex items-center gap-2 border-b border-[var(--mz-rule)] pb-3 overflow-x-auto">
        <button
          type="button"
          onClick={() => setActiveTab("readiness_gate")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "readiness_gate"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <ShieldCheck className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>1. Portão de Prontidão & Rotas</span>
          <span className="text-[10px] opacity-75">({totalChecked}/8)</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("experiment_card")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "experiment_card"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <Target className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>2. Cartão de Experimento & Hipótese</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("creative_angles")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "creative_angles"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <Award className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>3. Estúdio de Ângulos Criativos</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("funnel_decision")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "funnel_decision"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <BarChart3 className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>4. Funil Comercial, CAC & Decisão</span>
        </button>
      </div>

      {/* =====================================================================
          TAB 1: PORTÃO DE PRONTIDÃO & ROTAS DE AQUISIÇÃO
          ===================================================================== */}
      {activeTab === "readiness_gate" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <Eyebrow tone="gold">Governança Comercial</Eyebrow>
              <h2 className="text-lg font-bold text-[var(--mz-text)]">
                Portão de Prontidão para Aquisição
              </h2>
              <p className="text-xs text-[var(--mz-muted)]">
                Audite os 8 requisitos indispensáveis para investir em mídia paga com segurança.
                Caso contrário, ative a Rota Alternativa de parcerias ou distribuição orgânica.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Badge tone={isFullyReady ? "gold" : isConditionallyReady ? "steel" : "rose"}>
                {isFullyReady
                  ? "Liberado para Mídia Paga"
                  : isConditionallyReady
                  ? "Liberado com Restrições"
                  : "Não Liberar Anúncios"}
              </Badge>
            </div>
          </div>

          {/* CHECKLIST DAS 8 CONDIÇÕES */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
            {readinessItems.map((item) => (
              <div
                key={item.id}
                onClick={() => toggleReadiness(item.id)}
                className={`p-4 rounded-xl border flex items-start gap-3.5 cursor-pointer transition-all ${
                  item.checked
                    ? "bg-[var(--mz-surface)] border-[var(--mz-gold)]/40 shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] hover:border-[var(--mz-rule)]/80"
                }`}
              >
                <div className="shrink-0 mt-0.5">
                  {item.checked ? (
                    <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold)]" />
                  ) : (
                    <div className="w-4 h-4 rounded-md border border-[var(--mz-muted)]/60"></div>
                  )}
                </div>
                <div className="space-y-1 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[10px] uppercase font-bold tracking-wider text-[var(--mz-gold-text)]">
                      {item.dimension}
                    </span>
                    {item.isCritical && (
                      <span className="text-[9px] uppercase font-semibold text-[var(--mz-muted)]">
                        Crítico
                      </span>
                    )}
                  </div>
                  <h3
                    className={`text-xs font-bold ${
                      item.checked ? "text-[var(--mz-text)]" : "text-[var(--mz-muted)]"
                    }`}
                  >
                    {item.title}
                  </h3>
                  <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">{item.condition}</p>
                </div>
              </div>
            ))}
          </div>

          {/* AS 2 ROTAS DE AQUISIÇÃO */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <h3 className="text-sm font-bold text-[var(--mz-text)]">
              Escolha da Rota Oficial para o Mês 10
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div
                onClick={() => setSelectedRoute("rota_paga")}
                className={`p-4 rounded-xl border cursor-pointer transition-all ${
                  selectedRoute === "rota_paga"
                    ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] opacity-75"
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <Badge tone={isFullyReady ? "gold" : "steel"}>Rota A · Mídia Paga Controlada</Badge>
                  {selectedRoute === "rota_paga" && <Check className="w-4 h-4 text-[var(--mz-gold)]" />}
                </div>
                <h4 className="text-xs font-bold text-[var(--mz-text)] mb-1">
                  Meta Ads ou Google Ads com Teto Rígido
                </h4>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  Para operações com portão aprovado, verba delimitada (R$ 200 a R$ 500) e rotina de
                  atendimento pronta para responder contatos imediatamente.
                </p>
              </div>

              <div
                onClick={() => setSelectedRoute("rota_alternativa")}
                className={`p-4 rounded-xl border cursor-pointer transition-all ${
                  selectedRoute === "rota_alternativa"
                    ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] opacity-75"
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <Badge tone="steel">Rota B · Alternativas Sem Anúncios</Badge>
                  {selectedRoute === "rota_alternativa" && (
                    <Check className="w-4 h-4 text-[var(--mz-gold)]" />
                  )}
                </div>
                <h4 className="text-xs font-bold text-[var(--mz-text)] mb-1">
                  Parcerias, Distribuição Orgânica & Prospecção Ética
                </h4>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                  A ausência de investimento em anúncios não é fracasso: testa a mensagem em
                  comunidades, parcerias complementares e listas consentidas sem risco financeiro.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          TAB 2: CARTÃO DE EXPERIMENTO & HIPÓTESE ASSISTIDA
          ===================================================================== */}
      {activeTab === "experiment_card" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <Eyebrow tone="gold">Planejamento & Risco</Eyebrow>
              <h2 className="text-lg font-bold text-[var(--mz-text)]">
                Cartão de Experimento de Aquisição
              </h2>
              <p className="text-xs text-[var(--mz-muted)]">
                Todo teste comercial deve ter hipótese expressa, teto financeiro, duração máxima e
                regras de parada pré-definidas.
              </p>
            </div>
            <button
              type="button"
              onClick={() =>
                copyToClipboard(
                  `CARTÃO DE EXPERIMENTO DE AQUISIÇÃO (${brandName})\n\nHipótese: Acreditamos que ${hypoAudience} responderá melhor a ${hypoAngle} por meio de ${hypoChannel}, gerando ${hypoOutcome}, porque ${hypoEvidence}.\n\nOrçamento Máximo: R$ ${experimentBudget}\nDuração Máxima: ${experimentDays} dias\nCPOQ Alvo: R$ ${targetCPOQ}\nIndicador Primário: Custo por Oportunidade Qualificada (CPOQ)\nCritério de Parada: Interromper se atingir R$ ${experimentBudget} sem contatos válidos ou se tempo de resposta ultrapassar 4h.`,
                  "cartao_experimento"
                )
              }
              className="px-4 py-2 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] text-xs font-bold hover:bg-[var(--mz-gold)] hover:text-black transition-all flex items-center gap-1.5 cursor-pointer shrink-0"
            >
              {copiedId === "cartao_experimento" ? (
                <>
                  <Check className="w-3.5 h-3.5 text-green-600" />
                  <span>Cartão Copiado</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5" />
                  <span>Copiar Cartão de Experimento</span>
                </>
              )}
            </button>
          </div>

          {/* CONSTRUTOR DE HIPÓTESE */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <h3 className="text-sm font-bold text-[var(--mz-text)] flex items-center gap-2">
              <Award className="w-4 h-4 text-[var(--mz-gold)]" />
              Hipótese Comercial Estruturada
            </h3>

            <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs leading-relaxed space-y-2">
              <p className="text-[var(--mz-text)] font-medium">
                &ldquo;Acreditamos que{" "}
                <span className="text-[var(--mz-gold-text)] font-bold">{hypoAudience}</span>{" "}
                responderá melhor a{" "}
                <span className="text-[var(--mz-gold-text)] font-bold">{hypoAngle}</span> por meio de{" "}
                <span className="text-[var(--mz-gold-text)] font-bold">{hypoChannel}</span>, gerando{" "}
                <span className="text-[var(--mz-gold-text)] font-bold">{hypoOutcome}</span>, porque{" "}
                <span className="italic text-[var(--mz-muted)]">{hypoEvidence}</span>&rdquo;
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="block text-[11px] font-bold text-[var(--mz-muted)] uppercase mb-1">
                  Público Alvo Selecionado:
                </label>
                <input
                  type="text"
                  value={hypoAudience}
                  onChange={(e) => setHypoAudience(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[var(--mz-text)] text-xs focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold text-[var(--mz-muted)] uppercase mb-1">
                  Canal de Teste:
                </label>
                <select
                  value={hypoChannel}
                  onChange={(e) => setHypoChannel(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[var(--mz-text)] text-xs focus:outline-none focus:border-[var(--mz-gold)]"
                >
                  <option value="Meta Ads (Instagram)">Meta Ads (Instagram Feed & Stories)</option>
                  <option value="Google Ads (Pesquisa Direta)">Google Ads (Rede de Pesquisa)</option>
                  <option value="Parceria Comercial com Negócio Complementar">
                    Parceria com Negócio Complementar
                  </option>
                  <option value="Distribuição Orgânica em Comunidades">
                    Distribuição Orgânica em Comunidades
                  </option>
                  <option value="Prospecção Ativa Consentida (LinkedIn/WhatsApp)">
                    Prospecção Ativa Consentida (LinkedIn/WhatsApp)
                  </option>
                </select>
              </div>
            </div>
          </div>

          {/* PARÂMETROS DE CONTROLE & REGRAS DE PARADA */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
              <h3 className="text-sm font-bold text-[var(--mz-text)]">
                Limites Financeiros & Temporais
              </h3>

              <div className="space-y-3 text-xs">
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--mz-muted)] font-semibold">Teto Orçamentário:</span>
                    <span className="font-bold text-[var(--mz-text)]">R$ {experimentBudget}</span>
                  </div>
                  <input
                    type="range"
                    min="100"
                    max="1000"
                    step="50"
                    value={experimentBudget}
                    onChange={(e) => setExperimentBudget(Number(e.target.value))}
                    className="w-full accent-[var(--mz-gold)] cursor-pointer"
                  />
                  <p className="text-[10px] text-[var(--mz-muted)] mt-1">
                    Valor total que pode ser consumido sem gerar impacto financeiro nas contas fixas.
                  </p>
                </div>

                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--mz-muted)] font-semibold">Duração Máxima:</span>
                    <span className="font-bold text-[var(--mz-text)]">{experimentDays} dias</span>
                  </div>
                  <input
                    type="range"
                    min="5"
                    max="21"
                    step="1"
                    value={experimentDays}
                    onChange={(e) => setExperimentDays(Number(e.target.value))}
                    className="w-full accent-[var(--mz-gold)] cursor-pointer"
                  />
                  <p className="text-[10px] text-[var(--mz-muted)] mt-1">
                    Janela mínima necessária para permitir o aprendizado de entrega da plataforma.
                  </p>
                </div>

                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--mz-muted)] font-semibold">CPOQ Máximo Tolerável:</span>
                    <span className="font-bold text-[var(--mz-text)]">R$ {targetCPOQ}</span>
                  </div>
                  <input
                    type="range"
                    min="15"
                    max="150"
                    step="5"
                    value={targetCPOQ}
                    onChange={(e) => setTargetCPOQ(Number(e.target.value))}
                    className="w-full accent-[var(--mz-gold)] cursor-pointer"
                  />
                  <p className="text-[10px] text-[var(--mz-muted)] mt-1">
                    Custo por oportunidade qualificada máximo que a margem unitária do Mês 8 suporta.
                  </p>
                </div>
              </div>
            </div>

            <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
              <h3 className="text-sm font-bold text-[var(--mz-text)] flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-[var(--mz-gold)]" />
                Regras de Parada Preventiva
              </h3>
              <p className="text-xs text-[var(--mz-muted)]">
                Critérios objetivos para desligar a veiculação antes do fim dos {experimentDays} dias:
              </p>

              <div className="space-y-2 text-xs">
                <div className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-2">
                  <span className="font-bold text-[var(--mz-gold-text)]">1.</span>
                  <span>Gasto atingir 100% do teto (R$ {experimentBudget}) sem contatos válidos.</span>
                </div>
                <div className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-2">
                  <span className="font-bold text-[var(--mz-gold-text)]">2.</span>
                  <span>Falha técnica no link, na Link Page ou no formulário que impeça conversões.</span>
                </div>
                <div className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-2">
                  <span className="font-bold text-[var(--mz-gold-text)]">3.</span>
                  <span>Capacidade de atendimento saturada (tempo de resposta &gt; 4 horas no dia).</span>
                </div>
                <div className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-2">
                  <span className="font-bold text-[var(--mz-gold-text)]">4.</span>
                  <span>Custo por lead qualificado ultrapassar 2x a meta (R$ {targetCPOQ * 2}).</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          TAB 3: ESTÚDIO DE ÂNGULOS CRIATIVOS
          ===================================================================== */}
      {activeTab === "creative_angles" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <Eyebrow tone="gold">Variação Controlada</Eyebrow>
              <h2 className="text-lg font-bold text-[var(--mz-text)]">
                Estúdio de Ângulos Criativos & Validação Técnica
              </h2>
              <p className="text-xs text-[var(--mz-muted)]">
                Para aprender o que realmente atrai o comprador, teste variações de mensagem mantendo
                público, destino e preço rigorosamente constantes.
              </p>
            </div>
            <button
              type="button"
              onClick={() =>
                copyToClipboard(
                  `${activeCreative.name}\n\n[GANCHO / HEADLINE]:\n${activeCreative.hookTemplate}\n\n[CORPO DO TEXTO]:\n${activeCreative.bodyTemplate}\n\n[CHAMADA PARA AÇÃO]:\n${activeCreative.ctaTemplate}`,
                  `creative_${activeCreative.id}`
                )
              }
              className="px-4 py-2 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] text-xs font-bold hover:bg-[var(--mz-gold)] hover:text-black transition-all flex items-center gap-1.5 cursor-pointer shrink-0"
            >
              {copiedId === `creative_${activeCreative.id}` ? (
                <>
                  <Check className="w-3.5 h-3.5 text-green-600" />
                  <span>Copy Copiada</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5" />
                  <span>Copiar Roteiro do Ângulo</span>
                </>
              )}
            </button>
          </div>

          {/* SELETOR DOS 6 ÂNGULOS */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
            {creativeAngles.map((angle) => (
              <button
                key={angle.id}
                type="button"
                onClick={() => setSelectedAngleId(angle.id)}
                className={`p-3 rounded-xl border text-left cursor-pointer transition-all ${
                  selectedAngleId === angle.id
                    ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] text-[var(--mz-action-text)] shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                <p className="text-xs font-bold capitalize mb-1">{angle.id}</p>
                <p className="text-[10px] line-clamp-2 leading-tight opacity-80">{angle.summary}</p>
              </button>
            ))}
          </div>

          {/* VISUALIZADOR DA PEÇA SELECIONADA */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-8 p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
              <div className="flex items-center justify-between">
                <Badge tone="gold">{activeCreative.name}</Badge>
                <span className="text-[11px] text-[var(--mz-muted)]">Variável Única em Teste</span>
              </div>

              <div className="space-y-3">
                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                  <p className="text-[10px] uppercase font-bold tracking-wider text-[var(--mz-gold-text)] mb-1">
                    Gancho / Headline (Primeiros 3 segundos):
                  </p>
                  <p className="text-xs font-semibold text-[var(--mz-text)] leading-relaxed">
                    {activeCreative.hookTemplate}
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                  <p className="text-[10px] uppercase font-bold tracking-wider text-[var(--mz-gold-text)] mb-1">
                    Corpo da Mensagem (Desenvolvimento & Argumento):
                  </p>
                  <p className="text-xs text-[var(--mz-text)] leading-relaxed whitespace-pre-wrap">
                    {activeCreative.bodyTemplate}
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                  <p className="text-[10px] uppercase font-bold tracking-wider text-[var(--mz-gold-text)] mb-1">
                    Chamada para Ação (CTA Padronizado):
                  </p>
                  <p className="text-xs font-bold text-[var(--mz-text)]">
                    {activeCreative.ctaTemplate}
                  </p>
                </div>
              </div>
            </div>

            {/* CHECKLIST TÉCNICO DE HOMOLOGAÇÃO */}
            <div className="lg:col-span-4 p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                Checklist Técnico Pré-Publicação
              </h3>
              <p className="text-[11px] text-[var(--mz-muted)]">
                Homologue a rota antes de ativar a veiculação:
              </p>

              <div className="space-y-2 text-xs">
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-green-600 shrink-0" />
                  <span>Links com UTMs em minúsculas</span>
                </div>
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-green-600 shrink-0" />
                  <span>Pixel/Tag de conversão testado</span>
                </div>
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-green-600 shrink-0" />
                  <span>Simulação de envio no celular feita</span>
                </div>
                <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-green-600 shrink-0" />
                  <span>Atendente com alertas sonoros ativos</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          TAB 4: FUNIL COMERCIAL, CAC & DECISÃO
          ===================================================================== */}
      {activeTab === "funnel_decision" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <Eyebrow tone="gold">Análise Factual de Resultados</Eyebrow>
              <h2 className="text-lg font-bold text-[var(--mz-text)]">
                Funil Comercial, Economia Unitária & Decisão
              </h2>
              <p className="text-xs text-[var(--mz-muted)]">
                Cruze a exposição com contatos reais e vendas confirmadas. A decisão deve respeitar a
                economia do negócio, mesmo quando o resultado for inconclusivo.
              </p>
            </div>
            <Badge tone="gold">Experimento em Validação</Badge>
          </div>

          {/* FUNIL EM 6 ETAPAS */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            <div className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center">
              <span className="text-[10px] text-[var(--mz-muted)] uppercase font-semibold">1. Distribuição</span>
              <p className="text-lg font-bold text-[var(--mz-text)] mt-1">{funnelData.impressions}</p>
              <span className="text-[10px] text-[var(--mz-muted)]">Impressões</span>
            </div>

            <div className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center">
              <span className="text-[10px] text-[var(--mz-muted)] uppercase font-semibold">2. Interesse</span>
              <p className="text-lg font-bold text-[var(--mz-text)] mt-1">{funnelData.clicks}</p>
              <span className="text-[10px] text-[var(--mz-muted)]">Cliques no link</span>
            </div>

            <div className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center">
              <span className="text-[10px] text-[var(--mz-muted)] uppercase font-semibold">3. Contatos</span>
              <p className="text-lg font-bold text-[var(--mz-text)] mt-1">{funnelData.rawContacts}</p>
              <span className="text-[10px] text-[var(--mz-muted)]">No WhatsApp</span>
            </div>

            <div className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/40 text-center shadow-sm">
              <span className="text-[10px] text-[var(--mz-gold-text)] uppercase font-bold">4. Qualificados</span>
              <p className="text-lg font-bold text-[var(--mz-gold-text)] mt-1">{funnelData.qualifiedLeads}</p>
              <span className="text-[10px] text-[var(--mz-gold-text)] font-medium">
                {qualificationRate}% de taxa
              </span>
            </div>

            <div className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center">
              <span className="text-[10px] text-[var(--mz-muted)] uppercase font-semibold">5. Progressão</span>
              <p className="text-lg font-bold text-[var(--mz-text)] mt-1">{funnelData.proposals}</p>
              <span className="text-[10px] text-[var(--mz-muted)]">Propostas enviadas</span>
            </div>

            <div className="p-3.5 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-gold)] text-center shadow-sm">
              <span className="text-[10px] text-[var(--mz-gold-text)] uppercase font-bold">6. Vendas</span>
              <p className="text-lg font-bold text-[var(--mz-text)] mt-1">{funnelData.sales}</p>
              <span className="text-[10px] text-[var(--mz-gold-text)] font-medium">Contratos fechados</span>
            </div>
          </div>

          {/* CALCULADORA ECONÔMICA & CAC */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <h3 className="text-sm font-bold text-[var(--mz-text)] flex items-center gap-2">
              <DollarSign className="w-4 h-4 text-[var(--mz-gold)]" />
              Economia Unitária do Experimento
            </h3>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="text-[10px] text-[var(--mz-muted)] uppercase">Custo por Clique (CPC)</span>
                <p className="text-base font-bold text-[var(--mz-text)] mt-1">R$ {cpc}</p>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="text-[10px] text-[var(--mz-muted)] uppercase">Custo por Contato Bruto</span>
                <p className="text-base font-bold text-[var(--mz-text)] mt-1">R$ {costPerContact}</p>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-gold-soft)]/20 border border-[var(--mz-gold)]/40">
                <span className="text-[10px] text-[var(--mz-gold-text)] uppercase font-bold">
                  CPOQ (Oportunidade Qualificada)
                </span>
                <p className="text-base font-bold text-[var(--mz-gold-text)] mt-1">R$ {cpoq}</p>
                <span className="text-[9px] text-[var(--mz-gold-text)]">Meta: R$ {targetCPOQ}</span>
              </div>

              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="text-[10px] text-[var(--mz-muted)] uppercase font-bold">CAC Unitário Real</span>
                <p className="text-base font-bold text-[var(--mz-text)] mt-1">R$ {cac}</p>
                <span className="text-[9px] text-green-600 font-semibold">Total Gasto: R$ {funnelData.totalSpent}</span>
              </div>
            </div>
          </div>

          {/* MATRIZ DE DECISÃO EXECUTIVA */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <h3 className="text-sm font-bold text-[var(--mz-text)]">
              Decisão Oficial para o Próximo Ciclo (Mês 11)
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <button
                type="button"
                onClick={() => setDecisionOutcome("escalar")}
                className={`p-4 rounded-xl border text-left cursor-pointer transition-all ${
                  decisionOutcome === "escalar"
                    ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] text-[var(--mz-action-text)] shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] text-[var(--mz-muted)]"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <Badge tone="gold">1. Escalar Cautelosamente</Badge>
                  {decisionOutcome === "escalar" && <Check className="w-3.5 h-3.5 text-[var(--mz-gold)]" />}
                </div>
                <p className="text-xs font-bold mt-1 text-[var(--mz-text)]">Aumentar em 20% a 30%</p>
                <p className="text-[11px] text-[var(--mz-muted)] mt-1">
                  Sinais consistentes, CPOQ abaixo do teto e capacidade disponível na entrega.
                </p>
              </button>

              <button
                type="button"
                onClick={() => setDecisionOutcome("revisar")}
                className={`p-4 rounded-xl border text-left cursor-pointer transition-all ${
                  decisionOutcome === "revisar"
                    ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] text-[var(--mz-action-text)] shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] text-[var(--mz-muted)]"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <Badge tone="steel">2. Revisar & Testar Novamente</Badge>
                  {decisionOutcome === "revisar" && <Check className="w-3.5 h-3.5 text-[var(--mz-gold)]" />}
                </div>
                <p className="text-xs font-bold mt-1 text-[var(--mz-text)]">Ajustar Variável Específica</p>
                <p className="text-[11px] text-[var(--mz-muted)] mt-1">
                  Sinal promissor mas amostra pequena ou mensuração instável que exige novo teste controlado.
                </p>
              </button>

              <button
                type="button"
                onClick={() => setDecisionOutcome("encerrar")}
                className={`p-4 rounded-xl border text-left cursor-pointer transition-all ${
                  decisionOutcome === "encerrar"
                    ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] text-[var(--mz-action-text)] shadow-sm"
                    : "bg-[var(--mz-subtle)] border-[var(--mz-rule)] text-[var(--mz-muted)]"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <Badge tone="rose">3. Encerrar o Experimento</Badge>
                  {decisionOutcome === "encerrar" && <Check className="w-3.5 h-3.5 text-[var(--mz-gold)]" />}
                </div>
                <p className="text-xs font-bold mt-1 text-[var(--mz-text)]">Interromper o Canal</p>
                <p className="text-[11px] text-[var(--mz-muted)] mt-1">
                  Custo proibitivo, leads desqualificados ou saturação de risco. Preservar o caixa.
                </p>
              </button>
            </div>

            <div>
              <label className="block text-[11px] font-bold text-[var(--mz-muted)] uppercase mb-1">
                Justificativa Estratégica & Aprendizados Transferidos para o Mês 11:
              </label>
              <textarea
                rows={3}
                value={decisionNotes}
                onChange={(e) => setDecisionNotes(e.target.value)}
                className="w-full p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[var(--mz-text)] text-xs focus:outline-none focus:border-[var(--mz-gold)] leading-relaxed"
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
