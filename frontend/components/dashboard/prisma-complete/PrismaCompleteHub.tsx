"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  Download,
  ExternalLink,
  Layers,
  Play,
  RotateCw,
  ShieldCheck,
} from "lucide-react";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { Panel, Skeleton } from "@/components/dashboard/marco-zero/ui";
import { StudyFormModal } from "@/components/dashboard/marco-zero/StudyFormModal";
import {
  Module1VoiceView,
  Module2CompetitionView,
  Module3PositioningView,
} from "./PrismaModuleViewsA";
import {
  Module4FunnelView,
  Module5EditorialView,
  Module6ActionView,
} from "./PrismaModuleViewsB";
import type { PrismaCompleteModulesPayload } from "./types";

type ModuleTabKey =
  | "m1"
  | "m2"
  | "m3"
  | "m4"
  | "m5"
  | "m6"
  | "evidences";

const MODULE_TABS: Array<{ key: ModuleTabKey; label: string }> = [
  { key: "m1", label: "01 · Voz & Persona" },
  { key: "m2", label: "02 · Concorrência & IG" },
  { key: "m3", label: "03 · Posicionamento & Big Idea" },
  { key: "m4", label: "04 · Funil & CEPs" },
  { key: "m5", label: "05 · Editorial 60/40" },
  { key: "m6", label: "06 · Ação & Metas" },
  { key: "evidences", label: "Evidências [E0xx]" },
];

export function PrismaCompleteHub() {
  const { activeTenantId, activeClient } = useActiveClient();
  const [loading, setLoading] = useState(true);
  const [launching, setLaunching] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [activeTab, setActiveTab] = useState<ModuleTabKey>("m1");
  const [latestStudy, setLatestStudy] = useState<any>(null);
  const [completeData, setCompleteData] = useState<PrismaCompleteModulesPayload | null>(null);
  const [feedback, setFeedback] = useState<string>("");
  const [missingRequired, setMissingRequired] = useState<string[]>([]);
  const [authConsent, setAuthConsent] = useState<boolean>(false);
  const [showBriefingModal, setShowBriefingModal] = useState<boolean>(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getHeaders = useCallback((): Record<string, string> => {
    if (typeof window === "undefined") return {};
    const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
    return token ? { Authorization: `Bearer ${token}` } : {};
  }, []);

  const loadStudy = useCallback(async () => {
    setLoading(true);
    setFeedback("");
    try {
      const headers = getHeaders();
      const qs = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
      const [res, integRes] = await Promise.all([
        fetch(`${API_URL}/api/prisma/studies/latest${qs}`, { headers }),
        fetch(`${API_URL}/api/prisma/briefing/integrity${qs}`, { headers }).catch(() => null),
      ]);
      if (integRes && integRes.ok) {
        const integ = await integRes.json().catch(() => null);
        const reqs: string[] = Array.isArray(integ?.missing_required) ? integ.missing_required : [];
        setMissingRequired(reqs);
        if (!reqs.includes("data_authorization")) {
          setAuthConsent(true);
        }
      }
      if (!res.ok) {
        setLatestStudy(null);
        setCompleteData(null);
        return;
      }
      const st = await res.json();
      setLatestStudy(st);
      if (st && (st.status === "complete" || st.status === "completed")) {
        const modRes = await fetch(
          `${API_URL}/api/prisma/studies/${st.id}/complete-modules`,
          { headers }
        );
        if (modRes.ok) {
          const payload: PrismaCompleteModulesPayload = await modRes.json();
          setCompleteData(payload);
        }
      } else {
        setCompleteData(null);
      }
    } finally {
      setLoading(false);
    }
  }, [API_URL, activeTenantId, getHeaders]);

  useEffect(() => {
    loadStudy();
  }, [loadStudy]);

  const isRunning = Boolean(
    latestStudy &&
      ["queued", "pending", "extracting", "cleaning", "analyzing", "synthesizing"].includes(
        latestStudy.status
      )
  );

  useEffect(() => {
    if (!isRunning) return;
    const id = setInterval(() => {
      loadStudy();
    }, 6000);
    return () => clearInterval(id);
  }, [isRunning, loadStudy]);

  const handleLaunchStudy = async (authorizeOverride?: boolean) => {
    setLaunching(true);
    setFeedback("");
    const sendAuth = authorizeOverride === true || authConsent;
    try {
      const res = await fetch(`${API_URL}/api/prisma/studies`, {
        method: "POST",
        headers: { ...getHeaders(), "Content-Type": "application/json" },
        body: JSON.stringify({
          depth: "avancado",
          tenant_id: activeTenantId,
          ...(sendAuth ? { data_authorization: true } : {}),
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.status === 409) {
        await loadStudy();
        setFeedback(
          "Já existe um estudo PRISMA em andamento — conectando ao acompanhamento em tempo real."
        );
        return;
      }
      if (!res.ok) {
        const detail = data?.detail;
        if (detail && typeof detail === "object") {
          const reqs: string[] = Array.isArray(detail.missing_required) ? detail.missing_required : [];
          const lbls: string[] = Array.isArray(detail.missing_labels) ? detail.missing_labels : [];
          setMissingRequired(reqs);
          if (reqs.length === 1 && reqs[0] === "data_authorization") {
            setFeedback(
              "Falta apenas confirmar a autorização de coleta pública e agregada de dados para disparar o estudo."
            );
          } else if (lbls.length > 0) {
            setFeedback(`${detail.message || "Preencha os campos obrigatórios:"} ${lbls.join(" · ")}`);
          } else {
            setFeedback(detail.message || "Preencha o briefing do negócio antes de rodar o estudo.");
          }
        } else {
          setFeedback(
            typeof detail === "string"
              ? detail
              : "Preencha o briefing do negócio antes de rodar o estudo."
          );
        }
        return;
      }
      setFeedback("");
      setAuthConsent(true);
      setMissingRequired([]);
      await loadStudy();
    } finally {
      setLaunching(false);
    }
  };

  const handleDownloadPdf = async () => {
    if (!completeData) return;
    setDownloadingPdf(true);
    try {
      const res = await fetch(
        `${API_URL}/api/prisma/studies/${completeData.study_id}/editorial-pdf`,
        { headers: getHeaders() }
      );
      if (!res.ok) {
        setFeedback("Não foi possível gerar o PDF editorial neste momento.");
        return;
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Estudo-PRISMA-Completo-VRTICE-${completeData.client_name || "Cliente"}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setDownloadingPdf(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-28" />
        <Skeleton className="h-80" />
      </div>
    );
  }

  const onlyMissingAuth =
    missingRequired.length === 1 && missingRequired[0] === "data_authorization";
  const hasOtherMissing = missingRequired.some((k) => k !== "data_authorization");

  return (
    <div className="space-y-6">
      {/* Barra de Controle VRTICE do Estudo Completo */}
      <Panel variant="default">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] inline-flex items-center gap-1">
                <Layers className="w-3.5 h-3.5" />
                {completeData?.taxonomy.subniche_name || activeClient?.niche || "Estudo PRISMA Completo"}
              </span>
              {completeData && (
                <span
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold inline-flex items-center gap-1 border ${
                    completeData.regulatory_audit.passed
                      ? "bg-emerald-600/10 text-emerald-800 border-emerald-600/30"
                      : "bg-amber-500/15 text-amber-900 border-amber-600/35"
                  }`}
                >
                  <ShieldCheck className="w-3 h-3" />
                  {completeData.regulatory_audit.passed
                    ? "Conformidade Verificada"
                    : "Revisão Regulatória Recomendada"}
                </span>
              )}
            </div>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              {activeClient ? `${activeClient.name} (${activeClient.social_handle})` : "Estudo Estratégico PRISMA"}
            </h2>
            {completeData && (
              <p className="text-xs text-[var(--mz-muted)]">
                {completeData.stats.total_evidences} evidências reais [E0xx] ·{" "}
                {completeData.stats.voice_quotes_count} citações orgânicas ·{" "}
                {completeData.stats.ceps_count} CEPs mapeados
              </p>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => handleLaunchStudy()}
              disabled={launching || Boolean(isRunning)}
              className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            >
              {isRunning ? <RotateCw className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5" />}
              <span>{isRunning ? "Processando..." : completeData ? "Atualizar Estudo" : "Gerar Estudo PRISMA"}</span>
            </button>
            {completeData && (
              <button
                type="button"
                onClick={handleDownloadPdf}
                disabled={downloadingPdf}
                className="mz-btn-secondary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
              >
                <Download className="w-3.5 h-3.5 text-[#C7A86F]" />
                <span>{downloadingPdf ? "Compilando..." : "Baixar PDF VRTICE"}</span>
              </button>
            )}
          </div>
        </div>

        {missingRequired.includes("data_authorization") && !isRunning && (
          <label className="mt-4 p-3 rounded-xl bg-[#EFEBE0] border border-[#C7A86F]/60 text-xs text-[#090909] flex items-center gap-2.5 cursor-pointer">
            <input
              type="checkbox"
              checked={authConsent}
              onChange={(e) => setAuthConsent(e.target.checked)}
              className="rounded border-[#3E2B1D] text-[#131E34] focus:ring-0 cursor-pointer"
            />
            <span>
              Autorizo a coleta pública e agregada de sinais de mercado para gerar o Estudo PRISMA deste cliente.
            </span>
          </label>
        )}

        {feedback && (
          <div className="mt-4 p-3 rounded-xl bg-[#EFEBE0] border border-[#3E2B1D]/40 text-xs text-[#3E2B1D] flex flex-wrap items-center justify-between gap-3">
            <span className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" /> {feedback}
            </span>
            <div className="flex items-center gap-2 shrink-0">
              {onlyMissingAuth ? (
                <button
                  type="button"
                  onClick={() => handleLaunchStudy(true)}
                  disabled={launching}
                  className="mz-btn-primary px-3 py-1.5 text-xs font-bold cursor-pointer disabled:opacity-50"
                >
                  {launching ? "Iniciando..." : "Autorizar e Gerar Agora"}
                </button>
              ) : (
                <button
                  type="button"
                  onClick={() => setShowBriefingModal(true)}
                  className="font-bold underline cursor-pointer text-[#131E34]"
                >
                  {hasOtherMissing ? "Completar Briefing" : "Abrir Briefing"}
                </button>
              )}
            </div>
          </div>
        )}
      </Panel>

      {isRunning && (
        <Panel variant="default">
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="text-sm font-bold text-[var(--mz-text)]">{latestStudy.phase}</p>
              <p className="text-xs text-[var(--mz-muted)]">
                Coletando evidências multi-fonte e construindo os 6 módulos do cliente.
              </p>
            </div>
            <button
              type="button"
              onClick={loadStudy}
              className="mz-btn-secondary px-3 py-1.5 text-xs font-bold cursor-pointer"
            >
              Atualizar Status
            </button>
          </div>
        </Panel>
      )}

      {!isRunning && latestStudy?.status === "error" && (
        <Panel variant="default">
          <div className="p-4 rounded-xl bg-[#EFEBE0] border border-[#C7A86F]/60 text-[#3E2B1D] flex flex-wrap items-center justify-between gap-3">
            <div className="space-y-1">
              <p className="text-xs font-bold uppercase tracking-wider text-[#090909] flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4 text-[#3E2B1D]" />
                Última execução interrompida (#{latestStudy.id})
              </p>
              <p className="text-xs text-[#3E2B1D]">
                {latestStudy.phase || "A geração anterior foi interrompida antes da conclusão."}
              </p>
            </div>
            <button
              type="button"
              onClick={() => handleLaunchStudy()}
              disabled={launching}
              className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            >
              <RotateCw className={`w-3.5 h-3.5 ${launching ? "animate-spin" : ""}`} />
              <span>{launching ? "Reiniciando..." : "Gerar Novamente"}</span>
            </button>
          </div>
        </Panel>
      )}

      {!completeData && !isRunning && (
        <Panel variant="default">
          <div className="py-8 text-center space-y-3">
            <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
              Nenhum Estudo PRISMA Completo concluído para este cliente
            </h3>
            <p className="text-xs text-[var(--mz-muted)] max-w-xl mx-auto">
              Preencha os dados do negócio em <strong>Dados do Negócio</strong> e clique em{" "}
              <strong>Gerar Estudo PRISMA</strong> para desbloquear os 6 módulos estratégicos.
            </p>
            <div className="flex justify-center gap-2 pt-1">
              <button
                type="button"
                onClick={() => setShowBriefingModal(true)}
                className="mz-btn-secondary px-4 py-2 text-xs font-bold cursor-pointer"
              >
                Preencher Briefing
              </button>
            </div>
          </div>
        </Panel>
      )}

      {completeData && (
        <>
          <div
            role="tablist"
            aria-label="Módulos do Estudo PRISMA Completo"
            className="flex items-center gap-1.5 overflow-x-auto pb-1"
          >
            {MODULE_TABS.map((tab) => {
              const selected = activeTab === tab.key;
              return (
                <button
                  key={tab.key}
                  type="button"
                  role="tab"
                  aria-selected={selected}
                  onClick={() => setActiveTab(tab.key)}
                  className={`shrink-0 px-3.5 py-2 rounded-full text-xs font-bold border transition-all cursor-pointer ${
                    selected
                      ? "bg-[#131E34] text-[#EFEBE0] border-[#C7A86F]"
                      : "bg-[var(--mz-surface)] text-[var(--mz-muted)] border-[var(--mz-rule)] hover:text-[var(--mz-text)]"
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>

          {activeTab === "m1" && <Module1VoiceView m1={completeData.modules.m1_voice_and_persona} />}
          {activeTab === "m2" && <Module2CompetitionView m2={completeData.modules.m2_competition_and_ads} />}
          {activeTab === "m3" && <Module3PositioningView m3={completeData.modules.m3_positioning_and_offer} />}
          {activeTab === "m4" && <Module4FunnelView m4={completeData.modules.m4_funnel_and_ceps} />}
          {activeTab === "m5" && <Module5EditorialView m5={completeData.modules.m5_editorial_and_topics} />}
          {activeTab === "m6" && <Module6ActionView m6={completeData.modules.m6_action_and_goals} />}
          {activeTab === "evidences" && (
            <Panel variant="default">
              <div className="space-y-3">
                <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block">
                  Base de Evidências Rastreáveis ({completeData.evidence_index.length})
                </span>
                <div className="divide-y divide-[var(--mz-rule-subtle)]">
                  {completeData.evidence_index.slice(0, 40).map((ev) => (
                    <div key={ev.code} className="py-3 space-y-1">
                      <div className="flex items-center justify-between text-[10px] font-mono font-bold text-[#131E34]">
                        <span>
                          [{ev.code}] · {ev.platform} · {ev.territory}
                        </span>
                        {ev.source_url && (
                          <a
                            href={ev.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-[var(--mz-gold-text)] hover:underline"
                          >
                            Abrir fonte <ExternalLink className="w-2.5 h-2.5" />
                          </a>
                        )}
                      </div>
                      <p className="text-xs text-[var(--mz-text)] leading-relaxed">{ev.excerpt}</p>
                    </div>
                  ))}
                </div>
              </div>
            </Panel>
          )}
        </>
      )}

      <StudyFormModal
        isOpen={showBriefingModal}
        onClose={() => setShowBriefingModal(false)}
        onSuccess={() => loadStudy()}
        onStudyStarted={() => loadStudy()}
      />
    </div>
  );
}
