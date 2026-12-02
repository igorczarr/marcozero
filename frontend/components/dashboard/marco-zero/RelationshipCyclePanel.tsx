"use client";

import React, { useState } from "react";
import {
  HeartHandshake,
  Users,
  Clock,
  CheckCircle2,
  AlertCircle,
  ShieldAlert,
  ShieldCheck,
  Send,
  Copy,
  Check,
  MessageSquare,
  ArrowRight,
  Filter,
  Layers,
  Compass,
  BookOpen,
  LifeBuoy,
  FileCheck,
  CheckSquare,
  ChevronRight,
  HelpCircle,
  ExternalLink,
  Lock,
  ThumbsUp,
  AlertTriangle,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

interface CustomerCycleCard {
  id: string;
  name: string;
  companyOrRole: string;
  stage: "onboarding" | "utilizacao" | "acompanhamento" | "continuidade";
  joinedDate: string;
  channel: "WhatsApp" | "E-mail" | "Presencial";
  timeToValueStatus: "pendente" | "atingido" | "em_andamento";
  hasOpenIssue: boolean;
  notes: string;
  continuityPath: string;
}

interface SupportIssue {
  id: string;
  customerName: string;
  category: "duvida" | "prazo" | "ajuste" | "reclamacao";
  openedAt: string;
  description: string;
  status: "aberta" | "em_atendimento" | "resolvida";
  resolution?: string;
}

interface RelationshipCyclePanelProps {
  brandName?: string;
  primaryOffer?: string;
  buyerSituation?: string;
}

export function RelationshipCyclePanel({
  brandName = "Vrtice",
  primaryOffer = "Estruturação de Posicionamento e Presença Digital",
  buyerSituation = "Profissionais e empresas que buscam clareza na oferta e atendimento comercial consistente",
}: RelationshipCyclePanelProps) {
  const [activeTab, setActiveTab] = useState<
    "cycle_board" | "onboarding_scripts" | "feedback_issues" | "continuity_gate"
  >("cycle_board");

  const [copiedId, setCopiedId] = useState<string | null>(null);

  const [customers, setCustomers] = useState<CustomerCycleCard[]>([
    {
      id: "c1",
      name: "Dra. Carolina Mendes",
      companyOrRole: "Clínica Dermatológica Integrada",
      stage: "onboarding",
      joinedDate: "Há 2 dias",
      channel: "WhatsApp",
      timeToValueStatus: "em_andamento",
      hasOpenIssue: false,
      notes: "Contrato assinado, link de briefing enviado, aguardando envio dos materiais de logo.",
      continuityPath: "Protocolo de acompanhamento semestral e manutenção da Link Page",
    },
    {
      id: "c2",
      name: "Roberto Silveira",
      companyOrRole: "Silveira Engenharia & Laudos",
      stage: "onboarding",
      joinedDate: "Ontem",
      channel: "E-mail",
      timeToValueStatus: "pendente",
      hasOpenIssue: true,
      notes: "Dúvida no formulário de briefing e prazo de agendamento da reunião de alinhamento.",
      continuityPath: "Novo projeto de laudos corporativos para clientes industriais",
    },
    {
      id: "c3",
      name: "Mariana Vasconcelos",
      companyOrRole: "Studio MV Arquitetura",
      stage: "utilizacao",
      joinedDate: "Há 8 dias",
      channel: "WhatsApp",
      timeToValueStatus: "atingido",
      hasOpenIssue: false,
      notes: "Link Page e Dossiê entregues. Já recebeu 3 contatos de alto padrão pelo novo canal.",
      continuityPath: "Indicação espontânea de 2 escritórios parceiros",
    },
    {
      id: "c4",
      name: "Felipe Albuquerque",
      companyOrRole: "Albuquerque Consultoria Tributária",
      stage: "acompanhamento",
      joinedDate: "Há 18 dias",
      channel: "WhatsApp",
      timeToValueStatus: "atingido",
      hasOpenIssue: false,
      notes: "Check-in relacional de 14 dias concluído. Avaliação 5/5 no formulário neutro.",
      continuityPath: "Upgrade para acompanhamento trimestral de posicionamento",
    },
    {
      id: "c5",
      name: "Renata Prado",
      companyOrRole: "Prado & Associados Advocacia",
      stage: "utilizacao",
      joinedDate: "Há 5 dias",
      channel: "WhatsApp",
      timeToValueStatus: "em_andamento",
      hasOpenIssue: true,
      notes: "Solicitou ajuste de cor e tipografia na versão prévia da Link Page.",
      continuityPath: "Manutenção técnica continuada",
    },
    {
      id: "c6",
      name: "Guilherme Santos",
      companyOrRole: "GS Soluções Industriais",
      stage: "continuidade",
      joinedDate: "Há 35 dias",
      channel: "WhatsApp",
      timeToValueStatus: "atingido",
      hasOpenIssue: false,
      notes: "Ciclo completo com sucesso. Aceitou convite voluntário e enviou depoimento em vídeo.",
      continuityPath: "Renovação de suporte e indicação de fornecedores da cadeia",
    },
  ]);

  const [supportIssues, setSupportIssues] = useState<SupportIssue[]>([
    {
      id: "iss-1",
      customerName: "Roberto Silveira",
      category: "duvida",
      openedAt: "Ontem às 16:30",
      description: "Dúvida sobre preenchimento das situações de compra no briefing inicial.",
      status: "em_atendimento",
    },
    {
      id: "iss-2",
      customerName: "Renata Prado",
      category: "ajuste",
      openedAt: "Hoje às 10:15",
      description: "Ajuste fino no tom de voz da bio e contraste das fontes na Link Page.",
      status: "aberta",
    },
    {
      id: "iss-3",
      customerName: "Mariana Vasconcelos",
      category: "duvida",
      openedAt: "Há 6 dias",
      description: "Como conectar o domínio personalizado .com.br na Link Page entregue.",
      status: "resolvida",
      resolution: "Enviado vídeo tutorial de 2 minutos e apontamento DNS validado.",
    },
  ]);

  // Readiness Checklist for Month 10 Gate
  const [gateChecklist, setGateChecklist] = useState<
    { id: string; title: string; desc: string; checked: boolean; isCritical: boolean }[]
  >([
    {
      id: "g1",
      title: "Roteiro de Onboarding & Primeiro Contato em < 24h",
      desc: "Todo novo comprador recebe confirmação imediata, canal de contato direto e guia de primeiros passos.",
      checked: true,
      isCritical: true,
    },
    {
      id: "g2",
      title: "Central de Suporte sem Pendências Críticas Abertas",
      desc: "Nenhum cliente com chamado de insatisfação ou dúvida paralisante sem resolução.",
      checked: false, // Roberto and Renata still open
      isCritical: true,
    },
    {
      id: "g3",
      title: "Recurso de Apoio (Time-to-Value) Disponibilizado",
      desc: "Cliente conta com manual de boas práticas ou checklist que acelera a primeira vitória.",
      checked: true,
      isCritical: false,
    },
    {
      id: "g4",
      title: "Folga de Capacidade Operacional Mínima de 25%",
      desc: "A operação e a equipe conseguem absorver um aumento de 25% no volume sem atrasar entregas.",
      checked: true,
      isCritical: true,
    },
    {
      id: "g5",
      title: "Margem de Contribuição Validada para Cobrir o CAC",
      desc: "A precificação consolidada no Mês 8 garante lucro unitário após deduzir o custo de aquisição de mídia.",
      checked: true,
      isCritical: true,
    },
  ]);

  const [selectedBusinessModel, setSelectedBusinessModel] = useState<
    "servicos_especializados" | "profissional_liberal" | "b2b" | "comercio_local"
  >("servicos_especializados");

  const openIssuesCount = supportIssues.filter((i) => i.status !== "resolvida").length;

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2500);
  };

  const toggleIssueStatus = (issueId: string) => {
    setSupportIssues((prev) =>
      prev.map((iss) => {
        if (iss.id !== issueId) return iss;
        const nextStatus =
          iss.status === "aberta"
            ? "em_atendimento"
            : iss.status === "em_atendimento"
            ? "resolvida"
            : "aberta";
        return {
          ...iss,
          status: nextStatus,
          resolution:
            nextStatus === "resolvida"
              ? "Atendimento finalizado e homologado com o cliente."
              : iss.resolution,
        };
      })
    );
  };

  const toggleGateCheck = (gateId: string) => {
    setGateChecklist((prev) =>
      prev.map((item) => (item.id === gateId ? { ...item, checked: !item.checked } : item))
    );
  };

  const totalGateChecked = gateChecklist.filter((g) => g.checked).length;
  const isGateReady = totalGateChecked === gateChecklist.length && openIssuesCount === 0;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      {/* =====================================================================
          CABEÇALHO PRINCIPAL DO CICLO DE RELACIONAMENTO & PÓS-VENDA
          ===================================================================== */}
      <Panel variant="gold" className="border border-[var(--mz-gold)]/25">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center gap-2 flex-wrap">
              <Badge tone="gold">Mês 09 · Trilha Anual</Badge>
              <Badge tone="steel">Ciclo de Relacionamento & Pós-Venda</Badge>
              <Badge tone="muted">Prontidão para Aquisição</Badge>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[var(--mz-text)]">
              Retenção, Recompra e Indicação Ética
            </h1>
            <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
              O fechamento da venda não encerra o relacionamento comercial: ele inicia a fase em
              que a empresa realmente entrega a transformação prometida. Desenvolva um onboarding
              operacional claro, apoie o uso com recursos dedicados, resolva atritos de forma
              preventiva e abra caminho para indicações legítimas.
            </p>
          </div>

          <div className="shrink-0 p-4 rounded-2xl bg-[var(--mz-action-bg)]/80 border border-[var(--mz-rule)] max-w-sm">
            <p className="text-[10px] uppercase font-bold tracking-widest text-[var(--mz-gold-text)] mb-1">
              Pergunta Decisória do Mês
            </p>
            <p className="text-xs font-semibold text-[var(--mz-text)] leading-snug">
              &ldquo;Depois de comprar, que próximo contato, orientação ou recurso realmente ajuda o
              cliente a ter sucesso e segurança?&rdquo;
            </p>
          </div>
        </div>

        {/* =====================================================================
            TOP METRICS
            ===================================================================== */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-8 pt-6 border-t border-[var(--mz-rule)]">
          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Clientes Registrados</span>
              <Users className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">{customers.length}</p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">Acompanhados no ciclo</p>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Em Onboarding Inicial</span>
              <Clock className="w-3.5 h-3.5 text-[var(--mz-navy)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">
              {customers.filter((c) => c.stage === "onboarding").length}
            </p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">Primeiras 48 horas</p>
          </div>

          <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] mb-1">
              <span>Com Acompanhamento</span>
              <HeartHandshake className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
            </div>
            <p className="text-2xl font-bold text-[var(--mz-text)]">
              {customers.filter((c) => c.stage === "acompanhamento" || c.stage === "continuidade").length}
            </p>
            <p className="text-[11px] text-[var(--mz-muted)] mt-1">Check-in e continuidade</p>
          </div>

          <div
            className={`p-4 rounded-xl border ${
              openIssuesCount > 0
                ? "bg-[#B83B32]/8 border-[#B83B32]/30"
                : "bg-[var(--mz-surface)] border-[var(--mz-rule)]"
            }`}
          >
            <div className="flex items-center justify-between text-xs mb-1">
              <span className={openIssuesCount > 0 ? "text-[#B83B32] font-semibold" : "text-[var(--mz-muted)]"}>
                Pendências de Suporte
              </span>
              <AlertCircle
                className={`w-3.5 h-3.5 ${openIssuesCount > 0 ? "text-[#B83B32]" : "text-[var(--mz-muted)]"}`}
              />
            </div>
            <p
              className={`text-2xl font-bold ${
                openIssuesCount > 0 ? "text-[#B83B32]" : "text-[var(--mz-text)]"
              }`}
            >
              {openIssuesCount}
            </p>
            <p
              className={`text-[11px] mt-1 ${
                openIssuesCount > 0 ? "text-[#B83B32] font-medium" : "text-[var(--mz-muted)]"
              }`}
            >
              {openIssuesCount > 0 ? "Bloqueio de indicação ativo" : "Sem bloqueios ativos"}
            </p>
          </div>
        </div>

        {/* ALERTA DE GOVERNANÇA ÉTICA & LEGAL */}
        <div className="mt-6 p-4 rounded-xl bg-[var(--mz-action-bg)] border border-[var(--mz-rule)] flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-[var(--mz-gold)] shrink-0 mt-0.5" />
            <div className="text-xs space-y-1">
              <p className="font-semibold text-[var(--mz-text)]">
                Diretrizes Regulatórias & Integridade da Relação Pós-Compra
              </p>
              <p className="text-[var(--mz-muted)] leading-relaxed">
                <strong>Google Reviews / PROCON:</strong> É estritamente proibido oferecer brindes
                ou descontos em troca de 5 estrelas ou filtrar apenas clientes felizes para avaliar
                (review gating). <br />
                <strong>LGPD / ANPD:</strong> Contatos posteriores devem ter base legítima, pertinência
                com o serviço e canal de opt-out imediato.
              </p>
            </div>
          </div>
          <div className="shrink-0 flex items-center gap-2">
            <Badge tone="steel">CDC Art. 39 & 49</Badge>
            <Badge tone="muted">ANPD Guia 2024</Badge>
          </div>
        </div>
      </Panel>

      {/* =====================================================================
          SUB-NAV / ABAS DE NAVEGAÇÃO DO PAINEL
          ===================================================================== */}
      <div className="flex items-center gap-2 border-b border-[var(--mz-rule)] pb-3 overflow-x-auto">
        <button
          type="button"
          onClick={() => setActiveTab("cycle_board")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "cycle_board"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <Layers className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>1. Quadro do Ciclo Pós-Compra</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("onboarding_scripts")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "onboarding_scripts"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <BookOpen className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>2. Roteiros de Onboarding & Recursos</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("feedback_issues")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "feedback_issues"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <LifeBuoy className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>3. Central de Feedback & Pendências</span>
          {openIssuesCount > 0 && (
            <span className="w-5 h-5 rounded-full bg-[#B83B32] text-white text-[10px] flex items-center justify-center font-bold">
              {openIssuesCount}
            </span>
          )}
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("continuity_gate")}
          className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 ${
            activeTab === "continuity_gate"
              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm border border-[var(--mz-rule)]"
              : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
          }`}
        >
          <ShieldCheck className="w-4 h-4 text-[var(--mz-gold)]" />
          <span>4. Matriz de Continuidade & Portão M10</span>
          {isGateReady ? (
            <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold)]" />
          ) : (
            <Lock className="w-3.5 h-3.5 text-[var(--mz-muted)]" />
          )}
        </button>
      </div>

      {/* =====================================================================
          TAB 1: QUADRO DO CICLO PÓS-COMPRA (KANBAN DE 4 ETAPAS)
          ===================================================================== */}
      {activeTab === "cycle_board" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <Eyebrow tone="gold">Gestão Operacional da Jornada</Eyebrow>
              <h2 className="text-lg font-bold text-[var(--mz-text)]">
                Quadro de Acompanhamento Pós-Venda
              </h2>
              <p className="text-xs text-[var(--mz-muted)]">
                Acompanhe em qual momento da experiência o cliente se encontra e garanta o avanço
                sem lacunas de comunicação.
              </p>
            </div>
            <div className="flex items-center gap-2 text-xs text-[var(--mz-muted)]">
              <span className="w-2 h-2 rounded-full bg-[var(--mz-gold)]"></span>
              <span>Time-to-Value (TTV): Tempo até o primeiro resultado percebido</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* ETAPA 1: ENTRADA & ONBOARDING */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col h-full">
              <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule)] mb-3">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-[var(--mz-navy)]"></span>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                    1. Onboarding
                  </h3>
                </div>
                <span className="text-[11px] font-bold text-[var(--mz-muted)]">
                  {customers.filter((c) => c.stage === "onboarding").length}
                </span>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)] mb-3 leading-relaxed">
                Boas-vindas operacionais, alinhamento de prazos e envio dos links de acesso em &lt; 24h.
              </p>

              <div className="space-y-3 flex-1">
                {customers
                  .filter((c) => c.stage === "onboarding")
                  .map((cust) => (
                    <div
                      key={cust.id}
                      className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] shadow-sm space-y-2.5 text-xs hover:border-[var(--mz-gold)]/40 transition-all"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-bold text-[var(--mz-text)]">{cust.name}</span>
                        {cust.hasOpenIssue && (
                          <Badge tone="rose" className="text-[9px] py-0.5">
                            Dúvida
                          </Badge>
                        )}
                      </div>
                      <p className="text-[11px] text-[var(--mz-muted)]">{cust.companyOrRole}</p>
                      <div className="p-2 rounded-lg bg-[var(--mz-subtle)] text-[11px] text-[var(--mz-text)] leading-tight">
                        {cust.notes}
                      </div>
                      <div className="flex items-center justify-between pt-2 border-t border-[var(--mz-rule)] text-[10px] text-[var(--mz-muted)]">
                        <span>{cust.channel}</span>
                        <span>{cust.joinedDate}</span>
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* ETAPA 2: UTILIZAÇÃO & ENTREGA */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col h-full">
              <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule)] mb-3">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-[var(--mz-gold)]"></span>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                    2. Utilização
                  </h3>
                </div>
                <span className="text-[11px] font-bold text-[var(--mz-muted)]">
                  {customers.filter((c) => c.stage === "utilizacao").length}
                </span>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)] mb-3 leading-relaxed">
                Uso ativo do serviço/produto. Suporte ao primeiro valor percebido (Time-to-Value).
              </p>

              <div className="space-y-3 flex-1">
                {customers
                  .filter((c) => c.stage === "utilizacao")
                  .map((cust) => (
                    <div
                      key={cust.id}
                      className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] shadow-sm space-y-2.5 text-xs hover:border-[var(--mz-gold)]/40 transition-all"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-bold text-[var(--mz-text)]">{cust.name}</span>
                        <Badge
                          tone={cust.timeToValueStatus === "atingido" ? "gold" : "steel"}
                          className="text-[9px] py-0.5"
                        >
                          {cust.timeToValueStatus === "atingido" ? "Valor Validado" : "Em Espera"}
                        </Badge>
                      </div>
                      <p className="text-[11px] text-[var(--mz-muted)]">{cust.companyOrRole}</p>
                      <div className="p-2 rounded-lg bg-[var(--mz-subtle)] text-[11px] text-[var(--mz-text)] leading-tight">
                        {cust.notes}
                      </div>
                      <div className="flex items-center justify-between pt-2 border-t border-[var(--mz-rule)] text-[10px] text-[var(--mz-muted)]">
                        <span>{cust.channel}</span>
                        <span>{cust.joinedDate}</span>
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* ETAPA 3: ACOMPANHAMENTO & FEEDBACK */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col h-full">
              <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule)] mb-3">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-[var(--mz-gold)]"></span>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                    3. Acompanhamento
                  </h3>
                </div>
                <span className="text-[11px] font-bold text-[var(--mz-muted)]">
                  {customers.filter((c) => c.stage === "acompanhamento").length}
                </span>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)] mb-3 leading-relaxed">
                Check-in relacional (dia 7-14) e pesquisa neutra de feedback antes de propor novos passos.
              </p>

              <div className="space-y-3 flex-1">
                {customers
                  .filter((c) => c.stage === "acompanhamento")
                  .map((cust) => (
                    <div
                      key={cust.id}
                      className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] shadow-sm space-y-2.5 text-xs hover:border-[var(--mz-gold)]/40 transition-all"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-bold text-[var(--mz-text)]">{cust.name}</span>
                        <Badge tone="gold" className="text-[9px] py-0.5">
                          Check-in Feito
                        </Badge>
                      </div>
                      <p className="text-[11px] text-[var(--mz-muted)]">{cust.companyOrRole}</p>
                      <div className="p-2 rounded-lg bg-[var(--mz-subtle)] text-[11px] text-[var(--mz-text)] leading-tight">
                        {cust.notes}
                      </div>
                      <div className="flex items-center justify-between pt-2 border-t border-[var(--mz-rule)] text-[10px] text-[var(--mz-muted)]">
                        <span>{cust.channel}</span>
                        <span>{cust.joinedDate}</span>
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* ETAPA 4: CONTINUIDADE ADEQUADA */}
            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col h-full">
              <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule)] mb-3">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-[var(--mz-navy)]"></span>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
                    4. Continuidade
                  </h3>
                </div>
                <span className="text-[11px] font-bold text-[var(--mz-muted)]">
                  {customers.filter((c) => c.stage === "continuidade").length}
                </span>
              </div>
              <p className="text-[11px] text-[var(--mz-muted)] mb-3 leading-relaxed">
                Manutenção, novo ciclo, reposição ou convite transparente a indicação espontânea.
              </p>

              <div className="space-y-3 flex-1">
                {customers
                  .filter((c) => c.stage === "continuidade")
                  .map((cust) => (
                    <div
                      key={cust.id}
                      className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] shadow-sm space-y-2.5 text-xs hover:border-[var(--mz-gold)]/40 transition-all"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-bold text-[var(--mz-text)]">{cust.name}</span>
                        <Badge tone="steel" className="text-[9px] py-0.5">
                          Indicação/Recompra
                        </Badge>
                      </div>
                      <p className="text-[11px] text-[var(--mz-muted)]">{cust.companyOrRole}</p>
                      <div className="p-2 rounded-lg bg-[var(--mz-gold-soft)]/20 border border-[var(--mz-gold)]/30 text-[11px] text-[var(--mz-gold-text)] font-medium leading-tight">
                        Roteiro: {cust.continuityPath}
                      </div>
                      <div className="flex items-center justify-between pt-2 border-t border-[var(--mz-rule)] text-[10px] text-[var(--mz-muted)]">
                        <span>{cust.channel}</span>
                        <span>{cust.joinedDate}</span>
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          TAB 2: ROTEIROS DE ONBOARDING & RECURSOS DE UTILIZAÇÃO
          ===================================================================== */}
      {activeTab === "onboarding_scripts" && (
        <div className="space-y-6">
          <div>
            <Eyebrow tone="gold">Os 3 Tipos de Comunicação Pós-Venda</Eyebrow>
            <h2 className="text-lg font-bold text-[var(--mz-text)]">
              Roteiros Prontos para Uso & Recursos de Apoio
            </h2>
            <p className="text-xs text-[var(--mz-muted)]">
              Cada comunicação pós-venda deve ter um objetivo claro: operacional (status e
              direção), educacional (ajuda no uso) ou relacional (cuidado e escuta).
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* ROTEIRO 1: COMUNICAÇÃO OPERACIONAL */}
            <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <Badge tone="steel">Comunicação Operacional</Badge>
                  <span className="text-[11px] text-[var(--mz-muted)]">Primeiras 2 horas</span>
                </div>
                <h3 className="text-sm font-bold text-[var(--mz-text)]">
                  Confirmação de Contratação & Próximos Passos
                </h3>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  Elimina a ansiedade pós-pagamento, informa prazos exatos e define o canal de
                  atendimento oficial.
                </p>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-mono text-[var(--mz-text)] leading-relaxed whitespace-pre-wrap">
{`Olá, [Nome do Cliente]! Tudo bem?

Confirmamos com sucesso a sua contratação de ${primaryOffer}.

Para que você tenha total clareza do que acontece a partir de agora:

1. Próxima etapa: [Ex: Envio do formulário de alinhamento em até 24h]
2. Prazo previsto de entrega inicial: [Ex: 7 dias úteis a contar do envio das informações]
3. Seu canal direto de suporte: este número de WhatsApp ou pelo e-mail suporte@[suamarca].com.br

Em anexo, você encontra o comprovante operacional e o Guia Rápido de Início. Qualquer dúvida imediata, basta responder a esta mensagem.`}
                </div>
              </div>

              <button
                type="button"
                onClick={() =>
                  copyToClipboard(
                    `Olá, [Nome do Cliente]! Tudo bem?\n\nConfirmamos com sucesso a sua contratação de ${primaryOffer}.\n\nPara que você tenha total clareza do que acontece a partir de agora:\n\n1. Próxima etapa: [Ex: Envio do formulário de alinhamento em até 24h]\n2. Prazo previsto de entrega inicial: [Ex: 7 dias úteis a contar do envio das informações]\n3. Seu canal direto de suporte: este número de WhatsApp ou pelo e-mail suporte@[suamarca].com.br\n\nEm anexo, você encontra o comprovante operacional e o Guia Rápido de Início. Qualquer dúvida imediata, basta responder a esta mensagem.`,
                    "script_operacional"
                  )
                }
                className="w-full py-2.5 px-4 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] text-xs font-bold hover:bg-[var(--mz-gold)] hover:text-black transition-all flex items-center justify-center gap-2 cursor-pointer"
              >
                {copiedId === "script_operacional" ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-green-600" />
                    <span>Copiado com Sucesso</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3.5 h-3.5" />
                    <span>Copiar Roteiro Operacional</span>
                  </>
                )}
              </button>
            </div>

            {/* ROTEIRO 2: RECURSO EDUCACIONAL */}
            <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <Badge tone="gold">Comunicação Educacional</Badge>
                  <span className="text-[11px] text-[var(--mz-muted)]">No início do uso</span>
                </div>
                <h3 className="text-sm font-bold text-[var(--mz-text)]">
                  Recurso de Apoio: Guia de Primeiros Passos
                </h3>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  Acelera o Time-to-Value (tempo até o valor) e ensina o cliente a extrair o melhor
                  resultado sem depender de suporte para o básico.
                </p>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-mono text-[var(--mz-text)] leading-relaxed whitespace-pre-wrap">
{`Olá, [Nome do Cliente]!

Para ajudar você a aproveitar ao máximo ${primaryOffer}, preparamos este Guia Prático de 3 Passos:

• Passo 1: Como revisar o material ou serviço entregue de forma objetiva.
• Passo 2: Os 3 erros mais frequentes que você deve evitar no início.
• Passo 3: Onde encontrar os links, arquivos e acessos sempre que precisar.

Você pode acessar o documento resumido em PDF aqui: [Link do Recurso de Apoio].

Recomendamos reservar 10 minutos para essa leitura. Isso tornará sua experiência muito mais ágil e proveitosa!`}
                </div>
              </div>

              <button
                type="button"
                onClick={() =>
                  copyToClipboard(
                    `Olá, [Nome do Cliente]!\n\nPara ajudar você a aproveitar ao máximo ${primaryOffer}, preparamos este Guia Prático de 3 Passos:\n\n• Passo 1: Como revisar o material ou serviço entregue de forma objetiva.\n• Passo 2: Os 3 erros mais frequentes que você deve evitar no início.\n• Passo 3: Onde encontrar os links, arquivos e acessos sempre que precisar.\n\nVocê pode acessar o documento resumido em PDF aqui: [Link do Recurso de Apoio].\n\nRecomendamos reservar 10 minutos para essa leitura. Isso tornará sua experiência muito mais ágil e proveitosa!`,
                    "script_educacional"
                  )
                }
                className="w-full py-2.5 px-4 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] text-xs font-bold hover:bg-[var(--mz-gold)] hover:text-black transition-all flex items-center justify-center gap-2 cursor-pointer"
              >
                {copiedId === "script_educacional" ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-green-600" />
                    <span>Copiado com Sucesso</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3.5 h-3.5" />
                    <span>Copiar Roteiro Educacional</span>
                  </>
                )}
              </button>
            </div>

            {/* ROTEIRO 3: COMUNICAÇÃO RELACIONAL */}
            <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <Badge tone="steel">Comunicação Relacional</Badge>
                  <span className="text-[11px] text-[var(--mz-muted)]">Dia 7 a 14</span>
                </div>
                <h3 className="text-sm font-bold text-[var(--mz-text)]">
                  Check-in de Satisfação & Escuta Ativa
                </h3>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  Contato de acompanhamento sem pressão comercial para detectar dúvidas ou
                  frustrações antes que se transformem em atrito.
                </p>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-mono text-[var(--mz-text)] leading-relaxed whitespace-pre-wrap">
{`Olá, [Nome do Cliente]! Passando para saber como você está.

Faz [X dias] que você começou a utilizar ${primaryOffer}.

Gostaria de saber como tem sido sua experiência prática até aqui:
1. Conseguiu colocar em uso o que combinamos?
2. Ficou alguma dúvida ou ponto que precise de ajuste?
3. Há algo que possamos fazer para melhorar o seu resultado?

Não é uma mensagem automática: leio e respondo diretamente. Seu feedback é fundamental para nós!`}
                </div>
              </div>

              <button
                type="button"
                onClick={() =>
                  copyToClipboard(
                    `Olá, [Nome do Cliente]! Passando para saber como você está.\n\nFaz [X dias] que você começou a utilizar ${primaryOffer}.\n\nGostaria de saber como tem sido sua experiência prática até aqui:\n1. Conseguiu colocar em uso o que combinamos?\n2. Ficou alguma dúvida ou ponto que precise de ajuste?\n3. Há algo que possamos fazer para melhorar o seu resultado?\n\nNão é uma mensagem automática: leio e respondo diretamente. Seu feedback é fundamental para nós!`,
                    "script_relacional"
                  )
                }
                className="w-full py-2.5 px-4 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] text-xs font-bold hover:bg-[var(--mz-gold)] hover:text-black transition-all flex items-center justify-center gap-2 cursor-pointer"
              >
                {copiedId === "script_relacional" ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-green-600" />
                    <span>Copiado com Sucesso</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3.5 h-3.5" />
                    <span>Copiar Roteiro Relacional</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          TAB 3: CENTRAL DE FEEDBACK & PENDÊNCIAS
          ===================================================================== */}
      {activeTab === "feedback_issues" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <Eyebrow tone="gold">Integridade Operacional</Eyebrow>
              <h2 className="text-lg font-bold text-[var(--mz-text)]">
                Fila de Suporte, Ajustes & Resolução de Pendências
              </h2>
              <p className="text-xs text-[var(--mz-muted)]">
                A regra de ouro: nenhum pedido de indicação ou avaliação pública deve ser feito
                enquanto houver um chamado em aberto com o cliente.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-[var(--mz-muted)]">Status do Bloqueio:</span>
              <Badge tone={openIssuesCount > 0 ? "rose" : "gold"}>
                {openIssuesCount > 0
                  ? `${openIssuesCount} Chamados em Aberto (Indicação Travada)`
                  : "Zero Pendências (Indicações Liberadas)"}
              </Badge>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--mz-text)]">
              Fila Ativa de Atendimento ao Cliente
            </h3>

            <div className="space-y-2.5">
              {supportIssues.map((issue) => (
                <div
                  key={issue.id}
                  className={`p-4 rounded-xl border transition-all ${
                    issue.status === "resolvida"
                      ? "bg-[var(--mz-surface)]/60 border-[var(--mz-rule)] opacity-75"
                      : "bg-[var(--mz-surface)] border-[var(--mz-rule)] shadow-sm"
                  }`}
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-bold text-sm text-[var(--mz-text)]">
                          {issue.customerName}
                        </span>
                        <Badge
                          tone={
                            issue.status === "resolvida"
                              ? "gold"
                              : issue.status === "em_atendimento"
                              ? "steel"
                              : "rose"
                          }
                          className="text-[10px]"
                        >
                          {issue.status === "resolvida"
                            ? "Resolvido"
                            : issue.status === "em_atendimento"
                            ? "Em Atendimento"
                            : "Aberto"}
                        </Badge>
                        <span className="text-[11px] text-[var(--mz-muted)]">
                          Aberto em: {issue.openedAt}
                        </span>
                      </div>
                      <p className="text-xs text-[var(--mz-text)]">{issue.description}</p>
                      {issue.resolution && (
                        <p className="text-[11px] text-[var(--mz-gold-text)] font-medium">
                          ✓ Resolução: {issue.resolution}
                        </p>
                      )}
                    </div>

                    <button
                      type="button"
                      onClick={() => toggleIssueStatus(issue.id)}
                      className={`px-3.5 py-1.5 text-xs rounded-lg font-bold transition-all cursor-pointer shrink-0 ${
                        issue.status === "resolvida"
                          ? "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                          : "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] hover:bg-[var(--mz-gold)] hover:text-black"
                      }`}
                    >
                      {issue.status === "resolvida"
                        ? "Reabrir Chamado"
                        : issue.status === "em_atendimento"
                        ? "Marcar como Resolvido"
                        : "Iniciar Atendimento"}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* PROTOCOLO ÉTICO DE AVALIAÇÃO NEUTRA */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <div className="flex items-center gap-2">
                <ThumbsUp className="w-4 h-4 text-[var(--mz-gold)]" />
                <h3 className="text-sm font-bold text-[var(--mz-text)]">
                  Protocolo Ético de Avaliação & Indicação (Google Reviews / PROCON)
                </h3>
              </div>
              <Badge tone="steel">Sem Review Gating</Badge>
            </div>

            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
              O formulário interno de feedback deve ser neutro e enviado a 100% dos clientes
              elegíveis, sem filtrar previamente quem elogiou ou criticou. A solicitação de
              avaliação pública no Google deve ser voluntária e sem condicionamento a prêmios.
            </p>

            <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2 text-xs">
              <p className="font-semibold text-[var(--mz-text)]">
                Exemplo de Pergunta Neutra para Pesquisa de Satisfação:
              </p>
              <p className="italic text-[var(--mz-muted)]">
                &ldquo;Em uma escala de 1 a 5, como você avalia a sua experiência com a {brandName}? O que
                funcionou perfeitamente e qual ponto podemos aprimorar no nosso atendimento?&rdquo;
              </p>
              <div className="pt-2 flex items-center gap-4 text-[11px] text-[var(--mz-muted)]">
                <span>Nota 1 a 3: Ação corretiva imediata</span>
                <span>Nota 4 ou 5: Convite transparente a depoimento espontâneo</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          TAB 4: MATRIZ DE CONTINUIDADE & PORTÃO M10
          ===================================================================== */}
      {activeTab === "continuity_gate" && (
        <div className="space-y-6">
          <div>
            <Eyebrow tone="gold">Transição Estratégica</Eyebrow>
            <h2 className="text-lg font-bold text-[var(--mz-text)]">
              Matriz de Continuidade & Portão de Prontidão para o Mês 10
            </h2>
            <p className="text-xs text-[var(--mz-muted)]">
              Antes de investir em aquisição acelerada ou tráfego pago no Mês 10, certifique-se de
              que o pós-venda está operando com excelência e há capacidade disponível para atender
              novos clientes sem perder qualidade.
            </p>
          </div>

          {/* ADAPTAÇÃO POR MODELO DE NEGÓCIO */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <h3 className="text-sm font-bold text-[var(--mz-text)]">
                Continuidade Adequada por Modelo de Negócio
              </h3>
              <div className="flex items-center gap-1.5 flex-wrap">
                <button
                  type="button"
                  onClick={() => setSelectedBusinessModel("servicos_especializados")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                    selectedBusinessModel === "servicos_especializados"
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                  }`}
                >
                  Serviços Especializados
                </button>
                <button
                  type="button"
                  onClick={() => setSelectedBusinessModel("profissional_liberal")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                    selectedBusinessModel === "profissional_liberal"
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                  }`}
                >
                  Profissional Liberal
                </button>
                <button
                  type="button"
                  onClick={() => setSelectedBusinessModel("b2b")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                    selectedBusinessModel === "b2b"
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                  }`}
                >
                  Negócio B2B
                </button>
                <button
                  type="button"
                  onClick={() => setSelectedBusinessModel("comercio_local")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                    selectedBusinessModel === "comercio_local"
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                  }`}
                >
                  Comércio / Varejo
                </button>
              </div>
            </div>

            <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2 text-xs">
              {selectedBusinessModel === "servicos_especializados" && (
                <div>
                  <p className="font-semibold text-[var(--mz-text)]">
                    Foco: Manutenção Estratégica, Próxima Fase do Projeto ou Indicação Qualificada
                  </p>
                  <p className="text-[var(--mz-muted)] mt-1">
                    Não force planos mensais recorrentes se o cliente comprou um projeto pontual. O
                    caminho ideal é oferecer suporte técnico evolutivo ou alinhamento para novos
                    desafios após 60 a 90 dias.
                  </p>
                </div>
              )}
              {selectedBusinessModel === "profissional_liberal" && (
                <div>
                  <p className="font-semibold text-[var(--mz-text)]">
                    Foco: Protocolo de Retorno Preventivo & Manutenção de Cuidados
                  </p>
                  <p className="text-[var(--mz-muted)] mt-1">
                    Agende o contato de retorno como parte do plano de tratamento ou consultoria. O
                    cliente se sente amparado e o profissional assegura a continuidade técnica
                    necessária.
                  </p>
                </div>
              )}
              {selectedBusinessModel === "b2b" && (
                <div>
                  <p className="font-semibold text-[var(--mz-text)]">
                    Foco: Expansão de Escopo (Upsell/Cross-sell) & Renovação de Contrato Anual
                  </p>
                  <p className="text-[var(--mz-muted)] mt-1">
                    Audite o uso da equipe cliente. Apresente relatórios periódicos de resultado para
                    justificar a renovação com naturalidade muito antes do término do contrato.
                  </p>
                </div>
              )}
              {selectedBusinessModel === "comercio_local" && (
                <div>
                  <p className="font-semibold text-[var(--mz-text)]">
                    Foco: Linha Complementar & Recompra por Reposição Natural
                  </p>
                  <p className="text-[var(--mz-muted)] mt-1">
                    Oriente sobre a vida útil ou duração do produto. Envie aviso de reposição
                    respeitando o tempo médio de consumo, com canal direto no WhatsApp.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* CHECKLIST DO PORTÃO DE PRONTIDÃO PARA O MÊS 10 */}
          <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-[var(--mz-gold)]" />
                  <h3 className="text-sm font-bold text-[var(--mz-text)]">
                    Auditoria do Portão de Prontidão Operacional
                  </h3>
                </div>
                <p className="text-xs text-[var(--mz-muted)]">
                  Marque os critérios atendidos para verificar se a empresa pode iniciar o Mês 10
                  (Aquisição e Mídia Paga).
                </p>
              </div>
              <Badge tone={isGateReady ? "gold" : "rose"}>
                {isGateReady
                  ? "✓ Prontidão Aprovada para o Mês 10"
                  : `${totalGateChecked}/${gateChecklist.length} Critérios Atendidos`}
              </Badge>
            </div>

            <div className="space-y-3">
              {gateChecklist.map((item) => (
                <div
                  key={item.id}
                  onClick={() => toggleGateCheck(item.id)}
                  className={`p-3.5 rounded-xl border flex items-start gap-3 cursor-pointer transition-all ${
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
                  <div className="space-y-0.5 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <p
                        className={`text-xs font-bold ${
                          item.checked ? "text-[var(--mz-text)]" : "text-[var(--mz-muted)]"
                        }`}
                      >
                        {item.title}
                      </p>
                      {item.isCritical && (
                        <span className="text-[10px] text-[var(--mz-gold-text)] font-semibold uppercase">
                          Obrigatório
                        </span>
                      )}
                    </div>
                    <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">{item.desc}</p>
                  </div>
                </div>
              ))}
            </div>

            {/* CARD DE VEREDITO */}
            <div
              className={`p-4 rounded-xl border flex items-start gap-3 ${
                isGateReady
                  ? "bg-[var(--mz-gold-soft)]/20 border-[var(--mz-gold)]/30 text-[var(--mz-text)]"
                  : "bg-[var(--mz-action-bg)] border-[var(--mz-rule)] text-[var(--mz-muted)]"
              }`}
            >
              {isGateReady ? (
                <CheckCircle2 className="w-5 h-5 text-[var(--mz-gold)] shrink-0 mt-0.5" />
              ) : (
                <AlertTriangle className="w-5 h-5 text-[#B83B32] shrink-0 mt-0.5" />
              )}
              <div className="text-xs space-y-1">
                <p className="font-bold text-[var(--mz-text)]">
                  {isGateReady
                    ? "Veredito: Portão de Prontidão Liberado para o Mês 10"
                    : "Atenção Operacional: Resolva as pendências antes de acelerar aquisição"}
                </p>
                <p className="leading-relaxed">
                  {isGateReady
                    ? "Sua operação possui capacidade de entrega, canal de onboarding estruturado, central de suporte sob controle e margem unitária validada. Você está pronto para executar experimentos controlados de mídia paga no Mês 10 sem risco de quebra de confiança."
                    : "Investir em tráfego ou campanhas quando o onboarding ou o suporte possuem gargalos gera desperdício de verba e queima de reputação. Finalize os atendimentos pendentes para liberar a transição com total segurança."}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
