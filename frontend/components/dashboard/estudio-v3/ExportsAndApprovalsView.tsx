"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  Download,
  Printer,
  FileText,
  Link2,
  Copy,
  Check,
  CheckCircle2,
  AlertTriangle,
  Clock,
  RotateCw,
  ExternalLink,
  ShieldCheck,
  Calendar,
  Lock,
  Send,
} from "lucide-react";
import {
  ApprovalRequestRecord,
  ExportAndApprovalCapabilities,
  HORIZON_LABELS,
  HorizonCode,
  MonthlyExecutiveReport,
  ProductionQueueItem,
  StudioPlanDetail,
  formatLabelShort,
} from "./types";
import { exportHtmlDocumentToPdf } from "@/lib/exportContentPdf";

interface ExportsAndApprovalsViewProps {
  plansByHorizon: Partial<Record<HorizonCode, StudioPlanDetail>>;
  apiUrl: string;
  getAuthHeaders: () => Record<string, string>;
  activePieceTitle?: string;
  canExportActiveBenchPiece: boolean;
  exportingBenchPdf: boolean;
  onExportActiveBenchPiecePdf: () => Promise<void>;
  onOpenWizardIfEmpty: () => void;
  onApprovalStateChanged?: () => Promise<void>;
}

const DECISION_BADGE: Record<string, { label: string; cls: string }> = {
  pending: {
    label: "Aguardando Parecer",
    cls: "bg-amber-500/15 text-amber-800 border border-amber-500/35",
  },
  approved: {
    label: "Aprovada pelo Cliente",
    cls: "bg-emerald-600/15 text-emerald-800 border border-emerald-600/35",
  },
  changes_requested: {
    label: "Ajuste Solicitado",
    cls: "bg-rose-500/15 text-rose-800 border border-rose-500/35",
  },
};

export default function ExportsAndApprovalsView({
  plansByHorizon,
  apiUrl,
  getAuthHeaders,
  activePieceTitle,
  canExportActiveBenchPiece,
  exportingBenchPdf,
  onExportActiveBenchPiecePdf,
  onOpenWizardIfEmpty,
  onApprovalStateChanged,
}: ExportsAndApprovalsViewProps) {
  const [selectedHorizon, setSelectedHorizon] = useState<HorizonCode>("12m");
  const [capabilities, setCapabilities] = useState<ExportAndApprovalCapabilities | null>(null);
  const [whiteLabelName, setWhiteLabelName] = useState<string>("");

  // Fila de produção para seleção de avaliação / aprovação
  const [queueWeeks, setQueueWeeks] = useState<Array<{ week_monday: string; label: string; total: number }>>([]);
  const [selectedWeekMonday, setSelectedWeekMonday] = useState<string>("all");
  const [onlyProducedEval, setOnlyProducedEval] = useState<boolean>(false);
  const [queueItems, setQueueItems] = useState<ProductionQueueItem[]>([]);

  // Estados de carregamento de PDFs
  const [busyDoc, setBusyDoc] = useState<string | null>(null);
  const [feedbackMsg, setFeedbackMsg] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  // Fluxo de link público de aprovação
  const [selectedItemIds, setSelectedItemIds] = useState<number[]>([]);
  const [reviewerName, setReviewerName] = useState<string>("");
  const [reviewerEmail, setReviewerEmail] = useState<string>("");
  const [ttlDays, setTtlDays] = useState<number>(7);
  const [sendingLink, setSendingLink] = useState<boolean>(false);
  const [generatedApproval, setGeneratedApproval] = useState<{
    token: string;
    public_path: string;
    expires_at: string;
    included_item_ids: number[];
  } | null>(null);
  const [copiedLink, setCopiedLink] = useState<boolean>(false);
  const [approvalHistory, setApprovalHistory] = useState<ApprovalRequestRecord[]>([]);
  const [loadingApprovals, setLoadingApprovals] = useState<boolean>(false);

  // Relatório Mensal Automático
  const [referenceMonth, setReferenceMonth] = useState<string>("");
  const [monthlyReport, setMonthlyReport] = useState<MonthlyExecutiveReport | null>(null);
  const [loadingMonthly, setLoadingMonthly] = useState<boolean>(false);

  const activePlan =
    plansByHorizon[selectedHorizon] ||
    plansByHorizon["12m"] ||
    plansByHorizon["3m"] ||
    plansByHorizon["1m"];

  const planWithItems = plansByHorizon["1m"] || activePlan;

  const availableMonths = useMemo(() => {
    const set = new Set<string>();
    const items = plansByHorizon["1m"]?.items || [];
    for (const it of items) {
      if (it.scheduled_date && it.scheduled_date.length >= 7) {
        set.add(it.scheduled_date.slice(0, 7));
      }
    }
    if (activePlan?.start_date) {
      set.add(activePlan.start_date.slice(0, 7));
    }
    const nowMonth = new Date().toISOString().slice(0, 7);
    set.add(nowMonth);
    return Array.from(set).sort();
  }, [plansByHorizon, activePlan]);

  useEffect(() => {
    if (!referenceMonth && availableMonths.length > 0) {
      setReferenceMonth(availableMonths[0]);
    }
  }, [availableMonths, referenceMonth]);

  const loadCapabilities = useCallback(async () => {
    try {
      const res = await fetch(`${apiUrl}/api/studio/exports/capabilities`, {
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        const data: ExportAndApprovalCapabilities = await res.json();
        setCapabilities(data);
        if (data.default_white_label_name) {
          setWhiteLabelName(data.default_white_label_name);
        }
      }
    } catch {
      // silencioso
    }
  }, [apiUrl, getAuthHeaders]);

  const loadQueueAndApprovals = useCallback(async () => {
    if (!planWithItems) return;
    setLoadingApprovals(true);
    try {
      const [qRes, aRes] = await Promise.all([
        fetch(`${apiUrl}/api/studio/production/plans/${planWithItems.id}/queue`, {
          headers: getAuthHeaders(),
        }),
        fetch(`${apiUrl}/api/studio/approvals/plans/${planWithItems.id}`, {
          headers: getAuthHeaders(),
        }),
      ]);

      if (qRes.ok) {
        const qData = await qRes.json();
        setQueueWeeks(qData.weeks || []);
        const allItems: ProductionQueueItem[] = qData.queue || [];
        setQueueItems(allItems);
        const eligibleIds = allItems
          .filter((it) => ["drafting", "in_review", "changes_requested"].includes(it.status))
          .map((it) => it.item_id);
        setSelectedItemIds((prev) => (prev.length > 0 ? prev : eligibleIds));
      }

      if (aRes.ok) {
        const aData = await aRes.json();
        setApprovalHistory(aData.requests || []);
      }
    } finally {
      setLoadingApprovals(false);
    }
  }, [apiUrl, getAuthHeaders, planWithItems]);

  const loadMonthlyReport = useCallback(async () => {
    if (!activePlan) return;
    setLoadingMonthly(true);
    try {
      const qs = referenceMonth ? `?reference_month=${encodeURIComponent(referenceMonth)}` : "";
      const res = await fetch(
        `${apiUrl}/api/studio/exports/plans/${activePlan.id}/monthly-report${qs}`,
        { headers: getAuthHeaders() }
      );
      if (res.ok) {
        const data: MonthlyExecutiveReport = await res.json();
        setMonthlyReport(data);
      }
    } finally {
      setLoadingMonthly(false);
    }
  }, [activePlan, apiUrl, getAuthHeaders, referenceMonth]);

  useEffect(() => {
    loadCapabilities();
  }, [loadCapabilities]);

  useEffect(() => {
    loadQueueAndApprovals();
  }, [loadQueueAndApprovals]);

  useEffect(() => {
    loadMonthlyReport();
  }, [loadMonthlyReport]);

  if (!activePlan) {
    return (
      <div className="p-8 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center space-y-4">
        <span className="font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
          CENTRAL DE EXPORTAÇÃO &amp; APROVAÇÃO
        </span>
        <h2 className="font-abhaya text-3xl font-bold text-[var(--mz-text)]">
          Crie seu Plano Estratégico para habilitar PDFs e Aprovações
        </h2>
        <p className="text-sm text-[var(--mz-muted)] max-w-xl mx-auto">
          Assim que o plano de 12, 6, 3 e 1 mês estiver gerado, você poderá exportar o PDF do Plano Completo, o Caderno de Conteúdos para Avaliação, o Relatório Mensal Automático e gerar links externos de aprovação.
        </p>
        <button
          type="button"
          onClick={onOpenWizardIfEmpty}
          className="mz-btn-primary py-3 px-6 text-xs font-bold inline-flex items-center gap-2 cursor-pointer"
        >
          <span>Construir Plano Estratégico Agora</span>
        </button>
      </div>
    );
  }

  const eligibleApprovalItems = queueItems.filter((it) =>
    ["drafting", "in_review", "changes_requested"].includes(it.status)
  );

  const buildWlQuery = () => {
    if (capabilities?.white_label_pdf_enabled && whiteLabelName.trim()) {
      return `white_label_name=${encodeURIComponent(whiteLabelName.trim())}`;
    }
    return "";
  };

  const handleDownloadHtmlDoc = async (
    docKey: string,
    endpointPath: string,
    filename: string,
    mode: "pdf" | "print"
  ) => {
    setBusyDoc(`${docKey}-${mode}`);
    setFeedbackMsg(null);
    try {
      const res = await fetch(`${apiUrl}${endpointPath}`, {
        headers: getAuthHeaders(),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "Falha ao gerar documento." }));
        setFeedbackMsg({
          type: "err",
          text: typeof err.detail === "string" ? err.detail : "Não foi possível exportar este documento no seu plano atual.",
        });
        return;
      }
      const html = await res.text();
      await exportHtmlDocumentToPdf(html, filename, mode);
    } finally {
      setBusyDoc(null);
    }
  };

  const handleExportFullPlan = (mode: "pdf" | "print") => {
    const wl = buildWlQuery();
    const qs = wl ? `?${wl}` : "";
    handleDownloadHtmlDoc(
      "plan",
      `/api/studio/exports/plans/${activePlan.id}/plan.html${qs}`,
      `plano-estrategico-${activePlan.horizon}-v${activePlan.version}.pdf`,
      mode
    );
  };

  const handleExportEvaluationBook = (mode: "pdf" | "print") => {
    if (!planWithItems) return;
    const params = new URLSearchParams();
    if (selectedWeekMonday !== "all") {
      params.set("week_monday", selectedWeekMonday);
    }
    if (onlyProducedEval) {
      params.set("only_produced", "true");
    }
    if (capabilities?.white_label_pdf_enabled && whiteLabelName.trim()) {
      params.set("white_label_name", whiteLabelName.trim());
    }
    const qs = params.toString() ? `?${params.toString()}` : "";
    handleDownloadHtmlDoc(
      "eval",
      `/api/studio/exports/plans/${planWithItems.id}/evaluation.html${qs}`,
      `caderno-avaliacao-conteudos-${selectedWeekMonday}.pdf`,
      mode
    );
  };

  const handleExportMonthlyPdf = (mode: "pdf" | "print") => {
    const params = new URLSearchParams();
    if (referenceMonth) params.set("reference_month", referenceMonth);
    if (capabilities?.white_label_pdf_enabled && whiteLabelName.trim()) {
      params.set("white_label_name", whiteLabelName.trim());
    }
    const qs = params.toString() ? `?${params.toString()}` : "";
    handleDownloadHtmlDoc(
      "monthly",
      `/api/studio/exports/plans/${activePlan.id}/monthly-report.html${qs}`,
      `relatorio-mensal-${referenceMonth || "atual"}.pdf`,
      mode
    );
  };

  const toggleItemSelection = (id: number) => {
    setSelectedItemIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const handleGenerateApprovalLink = async () => {
    if (!planWithItems || selectedItemIds.length === 0) return;
    setSendingLink(true);
    setFeedbackMsg(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/approvals/plans/${planWithItems.id}/send`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          item_ids: selectedItemIds,
          reviewer_name: reviewerName.trim() || undefined,
          reviewer_email: reviewerEmail.trim() || undefined,
          ttl_days: ttlDays,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        const msg =
          typeof data.detail === "string"
            ? data.detail
            : data.detail?.message || "Não foi possível gerar o link público de aprovação.";
        setFeedbackMsg({ type: "err", text: msg });
        return;
      }
      setGeneratedApproval(data);
      setFeedbackMsg({
        type: "ok",
        text: `Link público gerado para ${data.included_item_ids.length} peça(s). Copie e envie ao aprovador.`,
      });
      await loadQueueAndApprovals();
      if (onApprovalStateChanged) {
        await onApprovalStateChanged();
      }
    } finally {
      setSendingLink(false);
    }
  };

  const fullPublicUrl =
    generatedApproval && typeof window !== "undefined"
      ? `${window.location.origin}${generatedApproval.public_path}`
      : generatedApproval?.public_path || "";

  const handleCopyPublicUrl = async () => {
    if (!fullPublicUrl || typeof navigator === "undefined") return;
    await navigator.clipboard.writeText(fullPublicUrl);
    setCopiedLink(true);
    setTimeout(() => setCopiedLink(false), 2200);
  };

  return (
    <div className="space-y-8">
      {/* BARRA DE IDENTIDADE EDITORIAL / WHITE-LABEL */}
      <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
              CENTRAL DE DOCUMENTOS EXECUTIVOS &amp; VALIDAÇÃO DE CONTEÚDO
            </span>
          </div>
          <p className="text-xs text-[var(--mz-muted)]">
            {capabilities?.white_label_pdf_enabled
              ? "Modo White-Label Partner ativo: todos os PDFs e links externos saem assinados pela sua agência (sem menção ao Marco Zero)."
              : "Identidade Oficial Marco Zero ativa nos documentos executivos A4."}
          </p>
        </div>

        {capabilities?.white_label_pdf_enabled && (
          <div className="flex items-center gap-2.5">
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] whitespace-nowrap">
              Assinatura White-Label:
            </label>
            <input
              type="text"
              value={whiteLabelName}
              onChange={(e) => setWhiteLabelName(e.target.value)}
              placeholder="Nome da sua Agência"
              className="px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] font-medium w-52"
            />
          </div>
        )}
      </div>

      {feedbackMsg && (
        <div
          className={`p-4 rounded-2xl text-xs font-medium flex items-center gap-2.5 ${
            feedbackMsg.type === "ok"
              ? "bg-emerald-600/10 border border-emerald-600/30 text-emerald-900"
              : "bg-rose-500/10 border border-rose-500/30 text-rose-900"
          }`}
        >
          {feedbackMsg.type === "ok" ? (
            <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-700" />
          ) : (
            <AlertTriangle className="w-4 h-4 shrink-0 text-rose-700" />
          )}
          <span>{feedbackMsg.text}</span>
        </div>
      )}

      {/* =====================================================================
          1. OS DOIS PDFs PRINCIPAIS (PLANO COMPLETO + CONTEÚDOS PARA AVALIAÇÃO)
          ===================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* DOCUMENTO 01: PDF DO PLANO COMPLETO */}
        <div className="p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col justify-between gap-5">
          <div className="space-y-4">
            <div>
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                DOCUMENTO EXECUTIVO 01
              </span>
              <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-1">
                PDF do Plano Completo &amp; Métricas Realizadas
              </h3>
              <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed mt-1.5">
                Capa executiva, diagnóstico do negócio, arquitetura encadeada dos 4 horizontes, semáforo de metas planejadas x realizadas, campanhas, CEPs, recomendações do Plano Vivo e calendário peça a peça.
              </p>
            </div>

            <div className="space-y-1.5">
              <label className="font-mono text-[10px] font-bold uppercase tracking-[0.12em] text-[var(--mz-muted)] block">
                Horizonte Principal do Documento
              </label>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {(["12m", "6m", "3m", "1m"] as HorizonCode[]).map((hz) => {
                  const exists = Boolean(plansByHorizon[hz]);
                  const active = selectedHorizon === hz;
                  return (
                    <button
                      key={hz}
                      type="button"
                      disabled={!exists}
                      onClick={() => setSelectedHorizon(hz)}
                      className={`py-2 px-2.5 rounded-xl text-[11px] font-bold border transition cursor-pointer disabled:opacity-40 ${
                        active
                          ? "bg-[#261810] text-[#FAF8F4] border-[#261810]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                      }`}
                    >
                      {HORIZON_LABELS[hz].short}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 pt-2 border-t border-[var(--mz-rule)]">
            <button
              type="button"
              disabled={busyDoc !== null || capabilities?.plan_pdf_enabled === false}
              onClick={() => handleExportFullPlan("pdf")}
              className="mz-btn-primary py-3 px-4 text-xs font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-45"
            >
              <Download className="w-4 h-4" />
              <span>
                {busyDoc === "plan-pdf" ? "Gerando PDF..." : "Baixar PDF do Plano Completo"}
              </span>
            </button>
            <button
              type="button"
              disabled={busyDoc !== null || capabilities?.plan_pdf_enabled === false}
              onClick={() => handleExportFullPlan("print")}
              className="mz-btn-secondary py-3 px-4 text-xs font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-45"
            >
              <Printer className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span>Imprimir A4</span>
            </button>
          </div>
        </div>

        {/* DOCUMENTO 02: CADERNO DE CONTEÚDOS PARA AVALIAÇÃO */}
        <div className="p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col justify-between gap-5">
          <div className="space-y-4">
            <div>
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                DOCUMENTO EXECUTIVO 02
              </span>
              <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-1">
                PDF de Conteúdos para Avaliação
              </h3>
              <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed mt-1.5">
                Uma peça por página com roteiro em blocos, legenda oficial (1ª linha monitorada pelo Radar), referência do Swipe File, justificativa estratégica, direção de arte e quadro formal de aprovação.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="font-mono text-[10px] font-bold uppercase tracking-[0.12em] text-[var(--mz-muted)] block mb-1">
                  Recorte de Semana
                </label>
                <select
                  value={selectedWeekMonday}
                  onChange={(e) => setSelectedWeekMonday(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] font-medium"
                >
                  <option value="all">Todas as semanas do mês ({queueItems.length} pautas)</option>
                  {queueWeeks.map((w) => (
                    <option key={w.week_monday} value={w.week_monday}>
                      {w.label} ({w.total} peças)
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex items-end pb-1.5">
                <label className="inline-flex items-center gap-2 text-xs text-[var(--mz-text)] cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={onlyProducedEval}
                    onChange={(e) => setOnlyProducedEval(e.target.checked)}
                    className="rounded border-[var(--mz-rule)]"
                  />
                  <span>Incluir apenas peças já produzidas</span>
                </label>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 pt-2 border-t border-[var(--mz-rule)]">
            <button
              type="button"
              disabled={busyDoc !== null || capabilities?.evaluation_pdf_enabled === false}
              onClick={() => handleExportEvaluationBook("pdf")}
              className="mz-btn-primary py-3 px-4 text-xs font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-45"
            >
              <FileText className="w-4 h-4" />
              <span>
                {busyDoc === "eval-pdf" ? "Gerando Caderno..." : "Baixar Caderno de Avaliação (PDF)"}
              </span>
            </button>
            <button
              type="button"
              disabled={busyDoc !== null || capabilities?.evaluation_pdf_enabled === false}
              onClick={() => handleExportEvaluationBook("print")}
              className="mz-btn-secondary py-3 px-4 text-xs font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-45"
            >
              <Printer className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span>Imprimir A4</span>
            </button>
            {canExportActiveBenchPiece && (
              <button
                type="button"
                disabled={exportingBenchPdf}
                onClick={onExportActiveBenchPiecePdf}
                title={activePieceTitle || "Peça avulsa aberta na bancada"}
                className="py-2.5 px-3.5 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)] text-[11px] font-bold text-[var(--mz-text)] hover:border-[var(--mz-gold)] transition cursor-pointer"
              >
                {exportingBenchPdf ? "Exportando..." : "PDF da Peça Avulsa"}
              </button>
            )}
          </div>
        </div>
      </div>

      {/* =====================================================================
          2. LINK PÚBLICO DE APROVAÇÃO EXTERNA (SEM LOGIN)
          ===================================================================== */}
      <div className="p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              FLUXO DE APROVAÇÃO EXTERNA · SEM LOGIN
            </span>
            <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-0.5">
              Link Público para Aprovação e Comentários por Peça
            </h3>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1">
              Selecione as peças produzidas e envie um link seguro com validade controlada. O cliente aprova ou solicita ajustes peça a peça sem precisar criar conta, atualizando a fila em tempo real.
            </p>
          </div>
          <button
            type="button"
            onClick={loadQueueAndApprovals}
            disabled={loadingApprovals}
            className="mz-btn-secondary py-2 px-3.5 text-xs font-bold inline-flex items-center gap-1.5 self-start cursor-pointer"
          >
            <RotateCw className={`w-3.5 h-3.5 ${loadingApprovals ? "animate-spin" : ""}`} />
            <span>Atualizar Respostas</span>
          </button>
        </div>

        {capabilities && !capabilities.external_approval_link_enabled ? (
          <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-3.5">
            <Lock className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
            <div className="space-y-1">
              <p className="text-sm font-bold text-[var(--mz-text)]">
                Recurso exclusivo do Modo Agência (Plano Partner)
              </p>
              <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                No seu plano atual você já pode exportar o <strong>Caderno de Conteúdos para Avaliação em PDF</strong> acima sem limites. Para disparar links públicos interativos sem login com aprovação e comentários diretos na fila, faça upgrade para o plano <strong>Partner</strong>.
              </p>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Seleção de peças */}
            <div className="lg:col-span-7 space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
                  Peças Elegíveis para Envio ({eligibleApprovalItems.length})
                </span>
                {eligibleApprovalItems.length > 0 && (
                  <button
                    type="button"
                    onClick={() =>
                      setSelectedItemIds(
                        selectedItemIds.length === eligibleApprovalItems.length
                          ? []
                          : eligibleApprovalItems.map((x) => x.item_id)
                      )
                    }
                    className="text-[11px] font-bold text-[var(--mz-gold-text)] underline cursor-pointer"
                  >
                    {selectedItemIds.length === eligibleApprovalItems.length
                      ? "Desmarcar todas"
                      : "Selecionar todas"}
                  </button>
                )}
              </div>

              {eligibleApprovalItems.length === 0 ? (
                <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
                  Nenhuma peça está em rascunho/revisão no momento. Gere os roteiros da semana na aba <strong>Produção</strong> para enviá-los à aprovação externa.
                </div>
              ) : (
                <div className="max-h-64 overflow-y-auto space-y-2 pr-1">
                  {eligibleApprovalItems.map((it) => {
                    const checked = selectedItemIds.includes(it.item_id);
                    return (
                      <label
                        key={it.item_id}
                        className={`p-3 rounded-xl border flex items-start gap-3 cursor-pointer transition ${
                          checked
                            ? "bg-[#FAF8F4] border-[#8A6832]"
                            : "bg-[var(--mz-subtle)] border-[var(--mz-rule)]"
                        }`}
                      >
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => toggleItemSelection(it.item_id)}
                          className="mt-1"
                        />
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="font-mono text-[9.5px] font-bold uppercase px-2 py-0.5 rounded-full bg-[#261810] text-[#C7A96F]">
                              {it.display_format}
                            </span>
                            <span className="font-mono text-[10px] text-[var(--mz-muted)]">
                              {it.scheduled_date}
                            </span>
                          </div>
                          <p className="text-xs font-bold text-[var(--mz-text)] mt-1 truncate">
                            {it.title}
                          </p>
                        </div>
                      </label>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Configuração e Disparo do Link */}
            <div className="lg:col-span-5 p-4 sm:p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3.5">
              <div>
                <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                  Nome do Aprovador / Cliente
                </label>
                <input
                  type="text"
                  value={reviewerName}
                  onChange={(e) => setReviewerName(e.target.value)}
                  placeholder="Ex.: Dra. Helena Costa"
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                />
              </div>
              <div className="grid grid-cols-2 gap-2.5">
                <div>
                  <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                    E-mail (opcional)
                  </label>
                  <input
                    type="email"
                    value={reviewerEmail}
                    onChange={(e) => setReviewerEmail(e.target.value)}
                    placeholder="cliente@empresa.com"
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                  />
                </div>
                <div>
                  <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                    Validade do Link
                  </label>
                  <select
                    value={ttlDays}
                    onChange={(e) => setTtlDays(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                  >
                    <option value={3}>3 dias</option>
                    <option value={7}>7 dias</option>
                    <option value={14}>14 dias</option>
                    <option value={30}>30 dias</option>
                  </select>
                </div>
              </div>

              <button
                type="button"
                disabled={sendingLink || selectedItemIds.length === 0}
                onClick={handleGenerateApprovalLink}
                className="w-full mz-btn-primary py-3 px-4 text-xs font-bold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-45"
              >
                <Send className="w-3.5 h-3.5" />
                <span>
                  {sendingLink
                    ? "Gerando Link Seguro..."
                    : `Gerar Link Público (${selectedItemIds.length} peça${selectedItemIds.length === 1 ? "" : "s"})`}
                </span>
              </button>

              {generatedApproval && (
                <div className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[#8A6832] space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1">
                      <Link2 className="w-3.5 h-3.5" /> Link Público Ativo
                    </span>
                    <a
                      href={generatedApproval.public_path}
                      target="_blank"
                      rel="noreferrer"
                      className="text-[11px] font-bold text-[var(--mz-text)] inline-flex items-center gap-1 hover:underline"
                    >
                      <span>Abrir página</span>
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                  <div className="flex items-center gap-2">
                    <input
                      type="text"
                      readOnly
                      value={fullPublicUrl}
                      className="flex-1 px-2.5 py-1.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[10.5px] text-[var(--mz-text)]"
                    />
                    <button
                      type="button"
                      onClick={handleCopyPublicUrl}
                      className="px-3 py-1.5 rounded-lg bg-[#261810] text-[#FAF8F4] text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer"
                    >
                      {copiedLink ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                      <span>{copiedLink ? "Copiado" : "Copiar"}</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* HISTÓRICO DE RESPOSTAS E COMENTÁRIOS */}
        {approvalHistory.length > 0 && (
          <div className="pt-4 border-t border-[var(--mz-rule)] space-y-3">
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
              ACOMPANHAMENTO DE PARECERES DO CLIENTE ({approvalHistory.length})
            </span>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {approvalHistory.slice(0, 8).map((req) => {
                const badge = DECISION_BADGE[req.status] || DECISION_BADGE.pending;
                return (
                  <div
                    key={req.id}
                    className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className={`px-2.5 py-0.5 rounded-full font-mono text-[9.5px] font-bold uppercase ${badge.cls}`}>
                        {badge.label}
                      </span>
                      <span className="font-mono text-[10px] text-[var(--mz-muted)] inline-flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {req.scheduled_date || "—"}
                      </span>
                    </div>
                    <p className="text-xs font-bold text-[var(--mz-text)]">
                      {req.format} · {req.item_title}
                    </p>
                    {req.reviewer_name && (
                      <p className="text-[11px] text-[var(--mz-muted)]">
                        Aprovador: <strong className="text-[var(--mz-text)]">{req.reviewer_name}</strong>
                      </p>
                    )}
                    {req.comment && (
                      <div className="p-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11.5px] text-[var(--mz-text)]">
                        “{req.comment}”
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* =====================================================================
          3. RELATÓRIO MENSAL AUTOMÁTICO
          ===================================================================== */}
      <div className="p-6 sm:p-7 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              DOCUMENTO EXECUTIVO 03 · FECHAMENTO DE CICLO
            </span>
            <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-0.5">
              Relatório Mensal Automático
            </h3>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1">
              Consolidação automática das entregas do mês, taxa de aprovação, avanço real das metas, aprendizados do Swipe File e prioridades recomendadas para o próximo mês.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <Calendar className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <select
                value={referenceMonth}
                onChange={(e) => setReferenceMonth(e.target.value)}
                className="bg-transparent text-xs font-bold text-[var(--mz-text)] outline-none"
              >
                {availableMonths.map((m) => (
                  <option key={m} value={m}>
                    Competência {m}
                  </option>
                ))}
              </select>
            </div>

            <button
              type="button"
              disabled={busyDoc !== null || capabilities?.plan_pdf_enabled === false}
              onClick={() => handleExportMonthlyPdf("pdf")}
              className="mz-btn-primary py-2.5 px-4 text-xs font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-45"
            >
              <Download className="w-3.5 h-3.5" />
              <span>{busyDoc === "monthly-pdf" ? "Gerando..." : "Baixar Relatório Mensal (PDF)"}</span>
            </button>

            <button
              type="button"
              disabled={busyDoc !== null || capabilities?.plan_pdf_enabled === false}
              onClick={() => handleExportMonthlyPdf("print")}
              className="mz-btn-secondary py-2.5 px-3.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-45"
            >
              <Printer className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Imprimir</span>
            </button>
          </div>
        </div>

        {loadingMonthly ? (
          <div className="py-8 text-center text-xs text-[var(--mz-muted)]">
            Consolidando indicadores mensais automaticamente...
          </div>
        ) : monthlyReport ? (
          <div className="space-y-4">
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                  Pautas Planejadas
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
                  {monthlyReport.execution_summary.planned_count}
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  {monthlyReport.execution_summary.brand_count} Marca · {monthlyReport.execution_summary.activation_count} Ativação
                </p>
              </div>
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                  Cobertura de Produção
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
                  {monthlyReport.execution_summary.production_coverage_pct}%
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  {monthlyReport.execution_summary.produced_count} peças confeccionadas
                </p>
              </div>
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                  Taxa de Publicação
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
                  {monthlyReport.execution_summary.execution_rate_pct}%
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  {monthlyReport.execution_summary.published_count} reconciliadas no Radar
                </p>
              </div>
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                  Taxa de Aprovação
                </span>
                <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] mt-1">
                  {monthlyReport.approvals_summary.approval_rate_pct}%
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  {monthlyReport.persona_learnings.best_format
                    ? `Destaque: ${formatLabelShort(monthlyReport.persona_learnings.best_format)}`
                    : "Aprendizados em coleta"}
                </p>
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2">
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
                PRIORIDADES AUTOMÁTICAS PARA O PRÓXIMO MÊS
              </span>
              <ul className="space-y-1.5 text-xs text-[var(--mz-text)] list-disc pl-4">
                {monthlyReport.next_month_priorities.map((pr, idx) => (
                  <li key={idx}>{pr}</li>
                ))}
              </ul>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
