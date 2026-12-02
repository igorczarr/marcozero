"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  Award,
  Building2,
  Check,
  Download,
  FileText,
  Gauge,
  Globe,
  Plus,
  ShieldCheck,
  Compass,
} from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type ScaleTab = "partner" | "benchmarks" | "pmf_plans";

function authHeaders(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const token =
    localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export function PartnerScaleHub() {
  const [activeTab, setActiveTab] = useState<ScaleTab>("partner");

  // 1. Partner Workspaces & White-label
  const [partnerData, setPartnerData] = useState<any>(null);
  const [clientName, setClientName] = useState("");
  const [clientNiche, setClientNiche] = useState("Marketing & Gestão");
  const [clientHandle, setClientHandle] = useState("");
  const [clientPain, setClientPain] = useState("");
  const [creatingWs, setCreatingWs] = useState(false);
  const [wsError, setWsError] = useState("");

  const [agencyName, setAgencyName] = useState("Sua Consultoria Estratégica");
  const [agencyTagline, setAgencyTagline] = useState(
    "Arquitetura de Posicionamento e Conteúdo Autoral"
  );
  const [hideBranding, setHideBranding] = useState(true);
  const [exportingId, setExportingId] = useState<number | null>(null);
  const [exportPreview, setExportPreview] = useState<{
    filename: string;
    markdown: string;
    client_name: string;
  } | null>(null);

  // 2. Benchmarks
  const [benchNiche, setBenchNiche] = useState("");
  const [benchmarks, setBenchmarks] = useState<any>(null);

  // 3. PMF & Plans
  const [pmfSummary, setPmfSummary] = useState<any>(null);
  const [pmfLevel, setPmfLevel] = useState<
    "very_disappointed" | "somewhat_disappointed" | "not_disappointed"
  >("very_disappointed");
  const [pmfBenefit, setPmfBenefit] = useState("");
  const [pmfSaved, setPmfSaved] = useState(false);
  const [plansData, setPlansData] = useState<any>(null);

  const loadAll = useCallback(async () => {
    const headers = authHeaders();
    try {
      const [wsRes, bmRes, pmfRes, plRes] = await Promise.all([
        fetch(`${API_URL}/api/scale/partner/workspaces`, { headers }),
        fetch(`${API_URL}/api/scale/benchmarks`, { headers }),
        fetch(`${API_URL}/api/scale/pmf/summary`, { headers }),
        fetch(`${API_URL}/api/billing/plans`),
      ]);
      if (wsRes.ok) setPartnerData(await wsRes.json());
      if (bmRes.ok) {
        const bm = await bmRes.json();
        setBenchmarks(bm);
        setBenchNiche((prev) => prev || bm.niche || "");
      }
      if (pmfRes.ok) setPmfSummary(await pmfRes.json());
      if (plRes.ok) setPlansData(await plRes.json());
    } catch {
      // fallback silencioso
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleCreateWorkspace = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!clientName.trim()) return;
    setCreatingWs(true);
    setWsError("");
    try {
      const res = await fetch(`${API_URL}/api/scale/partner/workspaces`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...authHeaders() },
        body: JSON.stringify({
          client_name: clientName,
          niche: clientNiche,
          social_handle: clientHandle,
          main_pain: clientPain,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setWsError(err.detail || "Não foi possível criar o workspace.");
      } else {
        setClientName("");
        setClientHandle("");
        setClientPain("");
        await loadAll();
      }
    } finally {
      setCreatingWs(false);
    }
  };

  const handleWhiteLabelExport = async (tenantId: number) => {
    setExportingId(tenantId);
    try {
      const res = await fetch(
        `${API_URL}/api/scale/partner/workspaces/${tenantId}/white-label-export`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json", ...authHeaders() },
          body: JSON.stringify({
            agency_name: agencyName,
            agency_tagline: agencyTagline,
            hide_platform_branding: hideBranding,
          }),
        }
      );
      if (res.ok) {
        const data = await res.json();
        setExportPreview({
          filename: data.filename,
          markdown: data.markdown,
          client_name: data.client_name,
        });
      }
    } finally {
      setExportingId(null);
    }
  };

  const handleDownloadMarkdown = () => {
    if (!exportPreview) return;
    const blob = new Blob([exportPreview.markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = exportPreview.filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleQueryBenchmark = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await fetch(
      `${API_URL}/api/scale/benchmarks?niche=${encodeURIComponent(benchNiche)}`,
      { headers: authHeaders() }
    );
    if (res.ok) setBenchmarks(await res.json());
  };

  const handleSubmitPmf = async (e: React.FormEvent) => {
    e.preventDefault();
    setPmfSaved(false);
    const res = await fetch(`${API_URL}/api/scale/pmf/respond`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({
        disappointment_level: pmfLevel,
        main_benefit: pmfBenefit,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      setPmfSummary(data.summary);
      setPmfSaved(true);
    }
  };

  return (
    <div className="space-y-7 pb-16">
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-5 pb-6 border-b border-[var(--mz-rule)]">
        <div className="space-y-2 max-w-3xl">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] font-semibold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            <Building2 className="w-3.5 h-3.5" />
            PAINEL PARA AGÊNCIAS E CONSULTORIAS
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text-strong)] tracking-tight leading-none">
            Agências, Comparativos e Planos
          </h1>
          <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
            Gestão de múltiplos clientes com exportação de estudos com a sua marca, dados comparativos
            anonimizados por segmento (LGPD), pesquisa de satisfação e visão completa dos planos.
          </p>
        </div>

        {partnerData && (
          <div className="px-4 py-2.5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-xs text-[var(--mz-text)]">
            Plano <strong className="uppercase text-[var(--mz-gold-text)]">{partnerData.tier}</strong>{" "}
            · {partnerData.workspaces_used}/{partnerData.workspace_limit} clientes
          </div>
        )}
      </header>

      {/* Tabs */}
      <div className="flex items-center gap-1.5 p-1.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] overflow-x-auto no-scrollbar w-fit max-w-full">
        {[
          { id: "partner" as ScaleTab, label: "Clientes e Marca Própria", icon: FileText },
          { id: "benchmarks" as ScaleTab, label: "Comparativo de Mercado (LGPD)", icon: Globe },
          { id: "pmf_plans" as ScaleTab, label: "Satisfação e Planos", icon: Gauge },
        ].map((t) => {
          const Icon = t.icon;
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTab(t.id)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 whitespace-nowrap transition-all cursor-pointer ${
                active
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* =====================================================================
          ABA 1: WORKSPACES MULTI-CLIENTES & EXPORTAÇÃO WHITE-LABEL
          ===================================================================== */}
      {activeTab === "partner" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Esquerda: Novo Cliente + Config White-Label */}
          <div className="lg:col-span-5 2xl:col-span-4 space-y-5">
            <form
              onSubmit={handleCreateWorkspace}
              className="rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-4"
            >
              <div className="border-b border-[var(--mz-rule)] pb-3">
                <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                  CADASTRO DE CARTEIRA
                </div>
                <h2 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)] mt-1">
                  Novo Cliente
                </h2>
              </div>

              <div className="space-y-3 text-xs">
                <input
                  type="text"
                  required
                  value={clientName}
                  onChange={(e) => setClientName(e.target.value)}
                  placeholder="Nome do cliente / clínica / escritório"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                />
                <div className="grid grid-cols-2 gap-3">
                  <input
                    type="text"
                    required
                    value={clientNiche}
                    onChange={(e) => setClientNiche(e.target.value)}
                    placeholder="Nicho"
                    className="px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                  />
                  <input
                    type="text"
                    value={clientHandle}
                    onChange={(e) => setClientHandle(e.target.value)}
                    placeholder="@instagram"
                    className="px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
                <input
                  type="text"
                  value={clientPain}
                  onChange={(e) => setClientPain(e.target.value)}
                  placeholder="Principal dor / objeção observada (opcional)"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                />
              </div>

              {wsError && <p className="text-xs text-red-600 font-medium">{wsError}</p>}

              <button
                type="submit"
                disabled={creatingWs}
                className="mz-btn-primary w-full py-3 text-xs font-bold inline-flex items-center justify-center gap-1.5 cursor-pointer"
              >
                <Plus className="w-4 h-4" />
                {creatingWs ? "Criando workspace..." : "Adicionar Cliente à Carteira"}
              </button>
            </form>

            {/* Identidade White-Label */}
            <div className="rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-3 text-xs">
              <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                CHANCELA WHITE-LABEL
              </div>
              <input
                type="text"
                value={agencyName}
                onChange={(e) => setAgencyName(e.target.value)}
                placeholder="Nome da sua agência / consultoria"
                className="w-full px-3.5 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-semibold"
              />
              <input
                type="text"
                value={agencyTagline}
                onChange={(e) => setAgencyTagline(e.target.value)}
                placeholder="Subtítulo institucional do dossiê"
                className="w-full px-3.5 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
              />
              <label className="flex items-center gap-2 text-[var(--mz-muted)] cursor-pointer pt-1">
                <input
                  type="checkbox"
                  checked={hideBranding}
                  onChange={(e) => setHideBranding(e.target.checked)}
                />
                Ocultar 100% da marca Marco Zero no dossiê exportado
              </label>
            </div>
          </div>

          {/* Direita: Lista de Clientes + Preview Exportação */}
          <div className="lg:col-span-7 2xl:col-span-8 space-y-4">
            <div className="grid grid-cols-1 xl:grid-cols-2 min-[2100px]:grid-cols-3 gap-3">
              {(partnerData?.workspaces || []).slice(0, 12).map((ws: any) => (
                <div
                  key={ws.tenant_id}
                  className="p-4 sm:p-5 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-abhaya text-xl font-bold text-[var(--mz-text-strong)]">
                        {ws.name}
                      </span>
                      <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-muted)]">
                        {ws.niche}
                      </span>
                    </div>
                    <p className="font-mono text-[10px] text-[var(--mz-muted)] mt-1">
                      {ws.pieces_count} peças · {ws.radar_signals_count} sinais Radar ·{" "}
                      {ws.publishable_proofs_count} provas LGPD · {ws.style_memory_edits} edições voz
                    </p>
                  </div>

                  <button
                    type="button"
                    onClick={() => handleWhiteLabelExport(ws.tenant_id)}
                    disabled={exportingId === ws.tenant_id}
                    className="mz-btn-secondary px-4 py-2 text-xs font-semibold inline-flex items-center gap-1.5 shrink-0 cursor-pointer"
                  >
                    <Download className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                    {exportingId === ws.tenant_id ? "Gerando..." : "Exportar White-Label"}
                  </button>
                </div>
              ))}
            </div>

            {exportPreview && (
              <div className="rounded-3xl bg-[var(--mz-surface)] border border-[#C7A96F]/45 p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="font-mono text-[10px] uppercase text-[var(--mz-gold-text)] font-semibold">
                      DOSSIÊ WHITE-LABEL PRONTO · {exportPreview.filename}
                    </div>
                    <p className="text-xs text-[var(--mz-muted)]">
                      Cliente: {exportPreview.client_name}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={handleDownloadMarkdown}
                    className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <Download className="w-3.5 h-3.5" />
                    Baixar .md
                  </button>
                </div>
                <pre className="max-h-80 overflow-y-auto p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] font-mono text-[11px] text-[var(--mz-text)] whitespace-pre-wrap leading-relaxed">
                  {exportPreview.markdown}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}

      {/* =====================================================================
          ABA 2: BENCHMARKS ANONIMIZADOS POR NICHO (DATA MOAT LGPD)
          ===================================================================== */}
      {activeTab === "benchmarks" && (
        <div className="space-y-6">
          <form onSubmit={handleQueryBenchmark} className="flex flex-wrap items-center gap-3">
            <input
              type="text"
              value={benchNiche}
              onChange={(e) => setBenchNiche(e.target.value)}
              placeholder="Digite um nicho (Ex: Marketing & Gestão)"
              className="flex-1 min-w-[240px] max-w-md px-4 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs"
            />
            <button
              type="submit"
              className="mz-btn-primary px-5 py-2.5 text-xs font-bold cursor-pointer"
            >
              Consultar Benchmark Anonimizado
            </button>
          </form>

          {benchmarks && (
            <div className="space-y-5">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {[
                  { label: "Contas no Nicho", val: benchmarks.sample_tenants },
                  { label: "Peças Analisadas", val: benchmarks.sample_pieces },
                  {
                    label: "Força Média",
                    val:
                      benchmarks.avg_stepps_score != null
                        ? `${benchmarks.avg_stepps_score}/100`
                        : "—",
                  },
                  { label: "Confiança", val: benchmarks.confidence },
                ].map((k) => (
                  <div
                    key={k.label}
                    className="p-5 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)]"
                  >
                    <div className="font-mono text-[10px] uppercase text-[var(--mz-muted)]">
                      {k.label}
                    </div>
                    <div className="font-mono text-2xl font-semibold text-[var(--mz-text-strong)] mt-1">
                      {k.val}
                    </div>
                  </div>
                ))}
              </div>

              <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex items-center gap-2.5 text-xs text-[var(--mz-muted)]">
                <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
                <span>{benchmarks.transparency_note}</span>
              </div>

              {benchmarks.top_swipe_structures?.length > 0 && (
                <div className="rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-3">
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)]">
                    Modelos do Swipe File com Maior Resultado no Segmento
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-3">
                    {benchmarks.top_swipe_structures.map((s: any) => (
                      <div
                        key={s.swipe_id}
                        className="p-4 rounded-2xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule-subtle)] flex items-center justify-between gap-3"
                      >
                        <div>
                          <div className="text-xs font-bold text-[var(--mz-text-strong)]">
                            {s.swipe_title}
                          </div>
                          <div className="font-mono text-[10px] text-[var(--mz-muted)] mt-0.5">
                            {s.cialdini_lever} · {s.usage_count} uso(s)
                          </div>
                        </div>
                        <div className="font-mono text-[11px] font-semibold text-[var(--mz-gold-text)] shrink-0">
                          {s.total_dms} DM · {s.total_leads} leads
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* =====================================================================
          ABA 3: SURVEY PMF SEAN ELLIS (>= 40%) & PLANOS COMERCIAIS v2.1
          ===================================================================== */}
      {activeTab === "pmf_plans" && (
        <div className="space-y-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Termômetro de Satisfação */}
            <div className="lg:col-span-6 rounded-3xl bg-[#261810] text-[#FAF8F4] p-7 space-y-5">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#C7A96F]">
                    ÍNDICE DE SATISFAÇÃO · META ≥ 40%
                  </div>
                  <h3 className="font-abhaya text-3xl font-bold mt-1">
                    Índice de Satisfação dos Clientes
                  </h3>
                </div>
                <div className="font-mono text-4xl font-semibold text-[#C7A96F]">
                  {pmfSummary?.sean_ellis_score_pct ?? 0}%
                </div>
              </div>

              <div className="h-2.5 rounded-full bg-white/10 overflow-hidden">
                <div
                  className="h-full bg-[#C7A96F]"
                  style={{ width: `${Math.min(100, pmfSummary?.sean_ellis_score_pct ?? 0)}%` }}
                />
              </div>

              <div className="grid grid-cols-3 gap-3 font-mono text-xs">
                <div className="p-3 rounded-xl bg-white/5 border border-white/10">
                  <div className="text-[10px] opacity-70">Muito decepc.</div>
                  <div className="text-lg font-semibold mt-0.5">
                    {pmfSummary?.breakdown?.very_disappointed ?? 0}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white/5 border border-white/10">
                  <div className="text-[10px] opacity-70">Um pouco</div>
                  <div className="text-lg font-semibold mt-0.5">
                    {pmfSummary?.breakdown?.somewhat_disappointed ?? 0}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white/5 border border-white/10">
                  <div className="text-[10px] opacity-70">Respostas</div>
                  <div className="text-lg font-semibold mt-0.5">
                    {pmfSummary?.total_responses ?? 0}
                  </div>
                </div>
              </div>
            </div>

            {/* Formulário In-App PMF */}
            <form
              onSubmit={handleSubmitPmf}
              className="lg:col-span-6 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-4"
            >
              <div>
                <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                  PULSO DO CLIENTE
                </div>
                <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)] mt-1">
                  Como você se sentiria se não pudesse mais usar o Marco Zero amanhã?
                </h4>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
                {[
                  { id: "very_disappointed" as const, label: "Muito decepcionado" },
                  { id: "somewhat_disappointed" as const, label: "Um pouco" },
                  { id: "not_disappointed" as const, label: "Não ficaria" },
                ].map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setPmfLevel(opt.id)}
                    className={`py-2.5 px-3 rounded-xl border font-semibold cursor-pointer transition-all ${
                      pmfLevel === opt.id
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-transparent"
                        : "bg-[var(--mz-surface-solid)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>

              <input
                type="text"
                value={pmfBenefit}
                onChange={(e) => setPmfBenefit(e.target.value)}
                placeholder="Qual o maior benefício prático que o Marco Zero gera hoje?"
                className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] text-xs"
              />

              <div className="flex items-center justify-between gap-3">
                <button
                  type="submit"
                  className="mz-btn-primary px-5 py-2.5 text-xs font-bold cursor-pointer"
                >
                  Registrar Resposta PMF
                </button>
                {pmfSaved && (
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-[var(--mz-gold-text)]">
                    <Check className="w-4 h-4" /> Registrado!
                  </span>
                )}
              </div>
            </form>
          </div>

          {/* Catálogo Oficial de Planos v2.1 (da API /api/billing/plans) */}
          {plansData?.plans && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-abhaya text-3xl font-bold text-[var(--mz-text-strong)]">
                  Arquitetura Comercial v2.1 (Pix Recorrente + Anti-Churn)
                </h3>
                <span className="font-mono text-[11px] text-[var(--mz-muted)]">
                  {plansData.dunning_policy?.policy_note}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                {plansData.plans.map((pl: any) => (
                  <div
                    key={pl.id}
                    className="p-6 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-4"
                  >
                    <div className="flex items-center justify-between">
                      <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)]">
                        {pl.name}
                      </h4>
                      <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-semibold">
                        até {pl.max_workspaces} ws
                      </span>
                    </div>
                    <div className="font-mono text-2xl font-semibold text-[var(--mz-text-strong)]">
                      R$ {Number(pl.annual_monthly_brl).toLocaleString("pt-BR")}
                      <span className="text-xs font-normal text-[var(--mz-muted)]">
                        /mês anual (ou R$ {Number(pl.monthly_brl).toLocaleString("pt-BR")}/mês)
                      </span>
                    </div>
                    <ul className="space-y-1.5 text-xs text-[var(--mz-muted)]">
                      {pl.highlights.map((h: string) => (
                        <li key={h} className="flex items-start gap-2">
                          <Compass className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                          <span>{h}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
