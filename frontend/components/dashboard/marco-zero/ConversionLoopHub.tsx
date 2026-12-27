"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "./api";
import { BrandHealthTwoLayerPanel } from "./BrandHealthTwoLayerPanel";
import {
  Award,
  BarChart3,
  BookOpen,
  Calculator,
  Check,
  Copy,
  MessageSquare,
  Plus,
  Share2,
  ShieldCheck,
  Compass,
  Trash2,
  TrendingUp,
} from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type HubTab = "report" | "proofs" | "fans" | "swipe_dm";

function authHeaders(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const token =
    localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export function ConversionLoopHub() {
  const { activeTenantId } = useActiveClient();
  const [activeTab, setActiveTab] = useState<HubTab>("report");

  // 1. Weekly Report & Leaderboard
  const [report, setReport] = useState<any>(null);
  const [leaderboard, setLeaderboard] = useState<any>(null);
  const [pieces, setPieces] = useState<Array<{ id: number; title: string; format: string }>>([]);
  const [copiedWa, setCopiedWa] = useState(false);

  // Outcome Quick Form
  const [outcomePieceId, setOutcomePieceId] = useState<string>("");
  const [outcomeDms, setOutcomeDms] = useState<number>(0);
  const [outcomeLeads, setOutcomeLeads] = useState<number>(0);
  const [outcomeSales, setOutcomeSales] = useState<number>(0);
  const [outcomeRevenue, setOutcomeRevenue] = useState<string>("");
  const [savingOutcome, setSavingOutcome] = useState(false);
  const [outcomeFeedback, setOutcomeFeedback] = useState<string>("");

  // 2. Proof Vault
  const [proofs, setProofs] = useState<any[]>([]);
  const [proofCoverage, setProofCoverage] = useState<any>(null);
  const [objectionCatalog, setObjectionCatalog] = useState<Record<string, string>>({
    preco: "Preço / Investimento ('está caro')",
    tempo: "Falta de Tempo ('não tenho tempo')",
    confianca: "Confiança / Credibilidade",
    funciona_para_mim: "Adequação ('funciona para meu nicho?')",
    ja_tentei_antes: "Trauma Anterior ('já tentei antes')",
  });
  const [pTitle, setPTitle] = useState("");
  const [pQuote, setPQuote] = useState("");
  const [pTag, setPTag] = useState("confianca");
  const [pContext, setPContext] = useState("");
  const [pMetric, setPMetric] = useState("");
  const [pConsent, setPConsent] = useState("anonimizado");
  const [savingProof, setSavingProof] = useState(false);

  // 3. True Fans Calculator
  const [goalMonthly, setGoalMonthly] = useState<number>(30000);
  const [avgTicket, setAvgTicket] = useState<number>(2500);
  const [freqYear, setFreqYear] = useState<number>(2);
  const [currentFans, setCurrentFans] = useState<number>(8);
  const [fansResult, setFansResult] = useState<any>(null);

  // 4. DM Kit Generator
  const [kitOffer, setKitOffer] = useState("Diagnóstico Estratégico");
  const [kitKeyword, setKitKeyword] = useState("METODO");
  const [kitWhatsapp, setKitWhatsapp] = useState("");
  const [kitResult, setKitResult] = useState<any>(null);
  const [copiedKit, setCopiedKit] = useState(false);

  const loadAll = useCallback(async () => {
    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    const tenantAmp = activeTenantId ? `&tenant_id=${activeTenantId}` : "";
    try {
      const [repRes, lbRes, prRes, pcRes] = await Promise.allSettled([
        apiFetch<any>(`/api/conversion/weekly-report?days=7${tenantAmp}`),
        apiFetch<any>(`/api/conversion/leaderboard${tenantQuery}`),
        apiFetch<any>(`/api/conversion/proofs${tenantQuery}`),
        apiFetch<any>(`/api/content/pieces${tenantQuery}`),
      ]);
      if (repRes.status === "fulfilled") setReport(repRes.value);
      if (lbRes.status === "fulfilled") setLeaderboard(lbRes.value);
      if (prRes.status === "fulfilled") {
        const prData = prRes.value;
        setProofs(prData?.proofs || []);
        setProofCoverage(prData?.coverage || null);
        if (prData?.objection_catalog) setObjectionCatalog(prData.objection_catalog);
      }
      if (pcRes.status === "fulfilled") {
        const pcData = pcRes.value;
        setPieces((pcData?.pieces || []).slice(0, 20));
      }
    } catch {
      // mantém estado gracioso
    }
  }, [activeTenantId]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const recalcTrueFans = useCallback(async () => {
    try {
      const data = await apiFetch<any>("/api/conversion/true-fans", {
        method: "POST",
        body: JSON.stringify({
          monthly_revenue_goal: goalMonthly,
          average_ticket: avgTicket,
          purchases_per_year: freqYear,
          current_active_fans: currentFans,
        }),
      });
      setFansResult(data);
    } catch {
      // ignore
    }
  }, [goalMonthly, avgTicket, freqYear, currentFans]);

  useEffect(() => {
    recalcTrueFans();
  }, [recalcTrueFans]);

  const handleSaveOutcome = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingOutcome(true);
    setOutcomeFeedback("");
    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    try {
      await apiFetch(`/api/conversion/outcomes${tenantQuery}`, {
        method: "POST",
        body: JSON.stringify({
          piece_id: outcomePieceId ? Number(outcomePieceId) : null,
          dm_conversations: outcomeDms,
          leads: outcomeLeads,
          sales: outcomeSales,
          revenue_brl: Number(outcomeRevenue.replace(",", ".")) || 0,
        }),
      });
      setOutcomeDms(0);
      setOutcomeLeads(0);
      setOutcomeSales(0);
      setOutcomeRevenue("");
      setOutcomeFeedback("Retorno registrado e atribuído ao Swipe File!");
      await loadAll();
    } catch (err: any) {
      setOutcomeFeedback(err?.message || "Erro ao registrar retorno.");
    } finally {
      setSavingOutcome(false);
    }
  };

  const handleAddProof = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pTitle.trim() || !pQuote.trim()) return;
    setSavingProof(true);
    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    try {
      await apiFetch(`/api/conversion/proofs${tenantQuery}`, {
        method: "POST",
        body: JSON.stringify({
          title: pTitle,
          quote: pQuote,
          objection_tag: pTag,
          client_context: pContext,
          result_metric: pMetric,
          lgpd_consent: pConsent,
        }),
      });
      setPTitle("");
      setPQuote("");
      setPContext("");
      setPMetric("");
      await loadAll();
    } finally {
      setSavingProof(false);
    }
  };

  const handleDeleteProof = async (proofId: string) => {
    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    await apiFetch(`/api/conversion/proofs/${proofId}${tenantQuery}`, {
      method: "DELETE",
    });
    await loadAll();
  };

  const handleGenerateDmKit = async (e: React.FormEvent) => {
    e.preventDefault();
    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    const data = await apiFetch<any>(`/api/conversion/dm-kit${tenantQuery}`, {
      method: "POST",
      body: JSON.stringify({
        offer_name: kitOffer,
        keyword: kitKeyword,
        whatsapp_number: kitWhatsapp,
      }),
    });
    setKitResult(data);
  };

  const handleCopyReport = () => {
    if (!report?.whatsapp_share_text) return;
    navigator.clipboard.writeText(report.whatsapp_share_text);
    setCopiedWa(true);
    setTimeout(() => setCopiedWa(false), 2000);
  };

  const handleCopyKit = () => {
    if (!kitResult?.messages) return;
    const txt = kitResult.messages
      .map((m: any) => `[Passo ${m.step} · ${m.principle}]\n${m.text}`)
      .join("\n\n");
    navigator.clipboard.writeText(txt);
    setCopiedKit(true);
    setTimeout(() => setCopiedKit(false), 2000);
  };

  const mix = report?.editorial_mix || leaderboard?.editorial_mix_30d;

  return (
    <div className="space-y-7 pb-16">
      {/* Cabeçalho */}
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-5 pb-6 border-b border-[var(--mz-rule)]">
        <div className="space-y-2 max-w-3xl">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] font-semibold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            <TrendingUp className="w-3.5 h-3.5" />
            ACOMPANHAMENTO DE VENDAS E PROVAS REAIS
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text-strong)] tracking-tight leading-none">
            Resultados e Provas
          </h1>
          <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
            Acompanhe o retorno comercial dos seus conteúdos: depoimentos e provas reais (LGPD) usados
            no Estúdio, simulador de clientes fiéis, modelos do Swipe File que mais geram contatos e
            resumo semanal pronto para enviar no WhatsApp.
          </p>
        </div>

        <Link
          href="/dashboard/conteudo"
          className="mz-btn-primary px-5 py-2.5 text-xs font-semibold inline-flex items-center gap-2 self-start lg:self-auto"
        >
          <Compass className="w-3.5 h-3.5" />
          Voltar ao Estúdio
        </Link>
      </header>

      <BrandHealthTwoLayerPanel />

      {/* Tabs do Hub */}
      <div className="flex items-center gap-1.5 p-1.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] overflow-x-auto no-scrollbar w-fit max-w-full">
        {[
          { id: "report" as HubTab, label: "Resumo da Semana", icon: Share2 },
          { id: "proofs" as HubTab, label: "Depoimentos e Provas (LGPD)", icon: ShieldCheck },
          { id: "fans" as HubTab, label: "Simulador de Clientes Fiéis", icon: Calculator },
          { id: "swipe_dm" as HubTab, label: "Ranking do Swipe File e Direct", icon: Award },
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
          ABA 1: RELATÓRIO SEMANAL ASSINATURA + MIX 60/40 + REGISTRO DE RETORNO
          ===================================================================== */}
      {activeTab === "report" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Cartão Assinatura */}
          <div className="lg:col-span-7 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 sm:p-8 space-y-6 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-4 pb-4 border-b border-[var(--mz-rule)]">
              <div>
                <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                  RESUMO DA SEMANA · ÚLTIMOS 7 DIAS
                </div>
                <h2 className="font-abhaya text-3xl font-bold text-[var(--mz-text-strong)] mt-1">
                  Relatório Semanal Marco Zero
                </h2>
              </div>
              <button
                type="button"
                onClick={handleCopyReport}
                className="mz-btn-primary px-4 py-2 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
              >
                {copiedWa ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedWa ? "Copiado para WhatsApp!" : "Copiar para WhatsApp"}
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {[
                { label: "Peças (7d)", val: report?.metrics?.pieces_created ?? 0 },
                {
                  label: "Força Média",
                  val:
                    report?.metrics?.avg_stepps_score != null
                      ? `${report.metrics.avg_stepps_score}/100`
                      : "—",
                },
                { label: "Conversas DM", val: report?.metrics?.dm_conversations_reported ?? 0 },
                { label: "Leads / Vendas", val: `${report?.metrics?.leads_reported ?? 0} / ${report?.metrics?.sales_reported ?? 0}` },
              ].map((kpi) => (
                <div
                  key={kpi.label}
                  className="p-4 rounded-2xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule-subtle)]"
                >
                  <div className="font-mono text-[10px] uppercase tracking-wider text-[var(--mz-muted)]">
                    {kpi.label}
                  </div>
                  <div className="font-mono text-2xl font-semibold text-[var(--mz-text-strong)] mt-1">
                    {kpi.val}
                  </div>
                </div>
              ))}
            </div>

            {/* Equilíbrio 60/40 */}
            {mix && (
              <div className="p-4 rounded-2xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] space-y-2.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-[var(--mz-text)]">
                    Equilíbrio de Conteúdo 30d (60% Marca e Autoridade / 40% Vendas)
                  </span>
                  <span className="font-mono text-[11px] text-[var(--mz-gold-text)] font-semibold">
                    {mix.brand_pct}% / {mix.activation_pct}%
                  </span>
                </div>
                <div className="h-2.5 rounded-full bg-[var(--mz-subtle)] overflow-hidden flex">
                  <div
                    className="h-full bg-[#261810]"
                    style={{ width: `${Math.max(5, mix.brand_pct)}%` }}
                  />
                  <div
                    className="h-full bg-[#C7A96F]"
                    style={{ width: `${Math.max(5, mix.activation_pct)}%` }}
                  />
                </div>
                <p className="text-xs text-[var(--mz-muted)]">{mix.recommendation}</p>
              </div>
            )}

            {/* Prévia do texto WhatsApp */}
            {report?.whatsapp_share_text && (
              <pre className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[11px] text-[var(--mz-text)] whitespace-pre-wrap leading-relaxed">
                {report.whatsapp_share_text}
              </pre>
            )}
          </div>

          {/* Formulário rápido para fechar o loop de atribuição */}
          <form
            onSubmit={handleSaveOutcome}
            className="lg:col-span-5 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 sm:p-7 space-y-4 h-fit"
          >
            <div className="space-y-1 border-b border-[var(--mz-rule)] pb-3">
              <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                REGISTRAR VENDAS E CONTATOS
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)]">
                Registrar Retorno de um Conteúdo
              </h3>
              <p className="text-xs text-[var(--mz-muted)]">
                Informe os contatos e vendas gerados por uma publicação para identificar os melhores modelos da Biblioteca.
              </p>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                  Peça do Estúdio (opcional)
                </label>
                <select
                  value={outcomePieceId}
                  onChange={(e) => setOutcomePieceId(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                >
                  <option value="">Registro geral da semana</option>
                  {pieces.map((p) => (
                    <option key={p.id} value={p.id}>
                      #{p.id} [{p.format}] {p.title.slice(0, 52)}
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                    Conversas DM
                  </label>
                  <input
                    type="number"
                    min={0}
                    value={outcomeDms}
                    onChange={(e) => setOutcomeDms(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
                <div>
                  <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                    Leads WhatsApp
                  </label>
                  <input
                    type="number"
                    min={0}
                    value={outcomeLeads}
                    onChange={(e) => setOutcomeLeads(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
                <div>
                  <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                    Vendas Fechadas
                  </label>
                  <input
                    type="number"
                    min={0}
                    value={outcomeSales}
                    onChange={(e) => setOutcomeSales(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
                <div>
                  <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                    Receita (R$)
                  </label>
                  <input
                    type="text"
                    placeholder="0,00"
                    value={outcomeRevenue}
                    onChange={(e) => setOutcomeRevenue(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
              </div>
            </div>

            {outcomeFeedback && (
              <p className="text-xs font-semibold text-[var(--mz-gold-text)]">{outcomeFeedback}</p>
            )}

            <button
              type="submit"
              disabled={savingOutcome}
              className="mz-btn-primary w-full py-3 text-xs font-bold cursor-pointer disabled:opacity-60"
            >
              {savingOutcome ? "Registrando..." : "Salvar Retorno e Atualizar Ranking"}
            </button>
          </form>
        </div>
      )}

      {/* =====================================================================
          ABA 2: COFRE DE PROVA SOCIAL POR OBJEÇÃO (LGPD)
          ===================================================================== */}
      {activeTab === "proofs" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <form
            onSubmit={handleAddProof}
            className="lg:col-span-5 2xl:col-span-4 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-4 h-fit"
          >
            <div className="border-b border-[var(--mz-rule)] pb-3">
              <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                DEPOIMENTOS E CASOS · USO AUTOMÁTICO NO ESTÚDIO
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)] mt-1">
                Cadastrar Nova Prova Real
              </h3>
            </div>

            <div className="space-y-3 text-xs">
              <input
                type="text"
                required
                value={pTitle}
                onChange={(e) => setPTitle(e.target.value)}
                placeholder="Título (Ex: Cliente fechou 3 contratos em 15 dias)"
                className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
              />
              <textarea
                rows={4}
                required
                value={pQuote}
                onChange={(e) => setPQuote(e.target.value)}
                placeholder="Depoimento literal ou relato factual do caso (Antes → Mecanismo → Depois)..."
                className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
              />
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <select
                  value={pTag}
                  onChange={(e) => setPTag(e.target.value)}
                  className="px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                >
                  {Object.entries(objectionCatalog).map(([k, label]) => (
                    <option key={k} value={k}>
                      {label}
                    </option>
                  ))}
                </select>
                <select
                  value={pConsent}
                  onChange={(e) => setPConsent(e.target.value)}
                  className="px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                >
                  <option value="anonimizado">LGPD: Anonimizado (Publicável)</option>
                  <option value="autorizado_escrito">LGPD: Autorizado por escrito</option>
                  <option value="pendente">LGPD: Pendente (Não injetar)</option>
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <input
                  type="text"
                  value={pContext}
                  onChange={(e) => setPContext(e.target.value)}
                  placeholder="Contexto (Ex: Consultoria · SP)"
                  className="px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                />
                <input
                  type="text"
                  value={pMetric}
                  onChange={(e) => setPMetric(e.target.value)}
                  placeholder="Métrica factual (opcional)"
                  className="px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={savingProof}
              className="mz-btn-primary w-full py-3 text-xs font-bold inline-flex items-center justify-center gap-1.5 cursor-pointer"
            >
              <Plus className="w-4 h-4" />
              {savingProof ? "Salvando..." : "Salvar no Cofre de Provas"}
            </button>
          </form>

          <div className="lg:col-span-7 2xl:col-span-8 space-y-4">
            {proofCoverage && (
              <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-wrap items-center justify-between gap-3 text-xs">
                <span>
                  <strong className="text-[var(--mz-text)]">
                    {proofCoverage.publishable_proofs}
                  </strong>{" "}
                  prova(s) autorizada(s) prontas para uso no Estúdio ·{" "}
                  <span className="text-[var(--mz-muted)]">
                    {proofCoverage.pending_consent} pendente(s) de consentimento LGPD
                  </span>
                </span>
              </div>
            )}

            {proofs.length === 0 ? (
              <div className="p-10 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-center text-xs text-[var(--mz-muted)]">
                Nenhuma prova cadastrada ainda. Cadastre 1 depoimento autorizado para que o
                Estúdio utilize exemplos reais nos seus roteiros.
              </div>
            ) : (
              <div className="grid grid-cols-1 xl:grid-cols-2 min-[2100px]:grid-cols-3 gap-3">
                {proofs.map((pr) => (
                  <div
                    key={pr.id}
                    className="p-5 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-2"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-semibold">
                            {pr.objection_label}
                          </span>
                          <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-muted)]">
                            LGPD: {pr.lgpd_consent}
                          </span>
                          <span className="font-mono text-[10px] text-[var(--mz-muted)]">
                            Usos: {pr.usage_count || 0}
                          </span>
                        </div>
                        <h4 className="font-abhaya text-xl font-bold text-[var(--mz-text-strong)] mt-1">
                          {pr.title}
                        </h4>
                      </div>
                      <button
                        type="button"
                        onClick={() => handleDeleteProof(pr.id)}
                        className="p-1.5 rounded-lg text-[var(--mz-muted)] hover:text-red-600 cursor-pointer"
                        title="Remover prova"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                    <p className="text-xs italic text-[var(--mz-text)] leading-relaxed">
                      “{pr.quote}”
                    </p>
                    <p className="text-[11px] text-[var(--mz-muted)]">
                      {pr.client_context}
                      {pr.result_metric ? ` · ${pr.result_metric}` : ""}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* =====================================================================
          ABA 3: CALCULADORA DE FÃS VERDADEIROS (KEVIN KELLY / LI JIN)
          ===================================================================== */}
      {activeTab === "fans" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-4">
            <div className="border-b border-[var(--mz-rule)] pb-3">
              <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                PREVISIBILIDADE DE RECEITA
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)] mt-1">
                Simulador de Clientes Fiéis
              </h3>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                  Meta de Faturamento Mensal (R$)
                </label>
                <input
                  type="number"
                  min={1000}
                  step={1000}
                  value={goalMonthly}
                  onChange={(e) => setGoalMonthly(Number(e.target.value))}
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                />
              </div>
              <div>
                <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                  Ticket Médio do Serviço/Produto (R$)
                </label>
                <input
                  type="number"
                  min={50}
                  step={100}
                  value={avgTicket}
                  onChange={(e) => setAvgTicket(Number(e.target.value))}
                  className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                    Compras / Ano por Fã
                  </label>
                  <input
                    type="number"
                    min={1}
                    step={0.5}
                    value={freqYear}
                    onChange={(e) => setFreqYear(Number(e.target.value))}
                    className="w-full px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
                <div>
                  <label className="block font-mono text-[10px] uppercase text-[var(--mz-muted)] mb-1">
                    Fãs Ativos Hoje
                  </label>
                  <input
                    type="number"
                    min={0}
                    value={currentFans}
                    onChange={(e) => setCurrentFans(Number(e.target.value))}
                    className="w-full px-3 py-2.5 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
                  />
                </div>
              </div>
            </div>
          </div>

          {fansResult && (
            <div className="lg:col-span-7 rounded-3xl bg-[#261810] text-[#FAF8F4] p-7 sm:p-8 space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="p-4 rounded-2xl bg-white/5 border border-white/10">
                  <div className="font-mono text-[10px] uppercase text-[#C7A96F]">
                    Fãs Verdadeiros Necessários
                  </div>
                  <div className="font-mono text-4xl font-semibold mt-1">
                    {fansResult.true_fans_needed}
                  </div>
                </div>
                <div className="p-4 rounded-2xl bg-white/5 border border-white/10">
                  <div className="font-mono text-[10px] uppercase text-[#C7A96F]">
                    LTV Anual por Fã
                  </div>
                  <div className="font-mono text-2xl font-semibold mt-2">
                    R$ {Number(fansResult.annual_ltv_per_fan).toLocaleString("pt-BR")}
                  </div>
                </div>
                <div className="p-4 rounded-2xl bg-white/5 border border-white/10">
                  <div className="font-mono text-[10px] uppercase text-[#C7A96F]">
                    Meta Semanal (DM/WhatsApp)
                  </div>
                  <div className="font-mono text-2xl font-semibold mt-2">
                    {fansResult.monthly_plan?.dm_conversations_per_week} conv./sem
                  </div>
                </div>
              </div>

              <p className="text-sm text-[#FAF8F4]/90 leading-relaxed">
                {fansResult.editorial_insight}
              </p>

              <div className="space-y-1.5">
                <div className="flex justify-between font-mono text-[11px] text-[#C7A96F]">
                  <span>Cobertura atual da sua base de fãs</span>
                  <span>{fansResult.coverage_percent}%</span>
                </div>
                <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                  <div
                    className="h-full bg-[#C7A96F]"
                    style={{ width: `${Math.min(100, fansResult.coverage_percent)}%` }}
                  />
                </div>
              </div>

              <p className="text-[11px] text-[#FAF8F4]/60">{fansResult.caveat}</p>
            </div>
          )}
        </div>
      )}

      {/* =====================================================================
          ABA 4: RANKING DE ESTRUTURAS DO SWIPE FILE & KIT PALAVRA-MÁGICA DM
          ===================================================================== */}
      {activeTab === "swipe_dm" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Ranking Biblioteca */}
          <div className="lg:col-span-6 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-4">
            <div className="border-b border-[var(--mz-rule)] pb-3">
              <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                DESEMPENHO POR MODELO
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)] mt-1">
                Modelos do Swipe File que Mais Geram Contatos
              </h3>
            </div>

            {!leaderboard?.leaderboard?.length ? (
              <p className="text-xs text-[var(--mz-muted)] py-6">
                Gere peças no Estúdio e registre o retorno na aba Relatório Semanal para ver
                quais clássicos do Swipe File mais convertem no seu nicho.
              </p>
            ) : (
              <div className="space-y-2.5">
                {leaderboard.leaderboard.map((row: any, idx: number) => (
                  <div
                    key={row.swipe_id}
                    className="p-4 rounded-2xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule-subtle)] flex items-center justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold text-[var(--mz-gold-text)]">
                          #{idx + 1}
                        </span>
                        <span className="text-xs font-bold text-[var(--mz-text-strong)] truncate">
                          {row.swipe_title}
                        </span>
                      </div>
                      <p className="font-mono text-[10px] text-[var(--mz-muted)] mt-0.5">
                        {row.cialdini_lever} · {row.pieces_created} peça(s)
                        {row.avg_stepps ? ` · STEPPS ${row.avg_stepps}` : ""}
                      </p>
                    </div>
                    <div className="text-right shrink-0 font-mono text-[11px]">
                      <div className="font-semibold text-[var(--mz-text-strong)]">
                        {row.dm_conversations} DM · {row.leads} leads
                      </div>
                      {row.revenue_brl > 0 && (
                        <div className="text-[var(--mz-gold-text)]">
                          R$ {Number(row.revenue_brl).toLocaleString("pt-BR")}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Roteiro de Atendimento no Direct DM -> WhatsApp */}
          <div className="lg:col-span-6 rounded-3xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] p-6 space-y-4">
            <div className="border-b border-[var(--mz-rule)] pb-3">
              <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[var(--mz-gold-text)] font-semibold">
                ATENDIMENTO RÁPIDO · DIRECT PARA WHATSAPP
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text-strong)] mt-1">
                Roteiro de Atendimento no Direct (DM → WhatsApp)
              </h3>
            </div>

            <form onSubmit={handleGenerateDmKit} className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
              <input
                type="text"
                value={kitOffer}
                onChange={(e) => setKitOffer(e.target.value)}
                placeholder="Nome da oferta"
                className="px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)]"
              />
              <input
                type="text"
                value={kitKeyword}
                onChange={(e) => setKitKeyword(e.target.value)}
                placeholder="Palavra (Ex: METODO)"
                className="px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono uppercase"
              />
              <input
                type="text"
                value={kitWhatsapp}
                onChange={(e) => setKitWhatsapp(e.target.value)}
                placeholder="WhatsApp (DDD + núm)"
                className="px-3 py-2 rounded-xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] font-mono"
              />
              <button
                type="submit"
                className="sm:col-span-3 mz-btn-primary py-2.5 text-xs font-bold cursor-pointer inline-flex items-center justify-center gap-1.5"
              >
                <MessageSquare className="w-3.5 h-3.5" />
                Gerar Fluxo 3 Mensagens + Link wa.me com UTM
              </button>
            </form>

            {kitResult && (
              <div className="space-y-3 pt-2">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[11px] font-semibold text-[var(--mz-gold-text)]">
                    Gatilho: {kitResult.keyword}
                  </span>
                  <button
                    type="button"
                    onClick={handleCopyKit}
                    className="inline-flex items-center gap-1 font-mono text-[11px] font-semibold text-[var(--mz-text)] hover:underline cursor-pointer"
                  >
                    {copiedKit ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                    {copiedKit ? "Fluxo copiado!" : "Copiar fluxo completo"}
                  </button>
                </div>

                {kitResult.messages.map((m: any) => (
                  <div
                    key={m.step}
                    className="p-3.5 rounded-2xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule-subtle)] space-y-1"
                  >
                    <div className="font-mono text-[10px] text-[var(--mz-gold-text)] font-semibold">
                      PASSO {m.step} · {m.principle}
                    </div>
                    <p className="text-xs text-[var(--mz-text)] leading-relaxed">{m.text}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
