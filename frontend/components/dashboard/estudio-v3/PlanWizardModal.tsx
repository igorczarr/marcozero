"use client";

import React, { useState } from "react";
import {
  Target,
  Briefcase,
  Layers,
  Calendar,
  CheckCircle2,
  ArrowRight,
  ArrowLeft,
  X,
  Plus,
  RotateCw,
  ShieldCheck,
} from "lucide-react";
import {
  BUSINESS_MODEL_LABELS,
  CalendarEventOccurrence,
  HorizonCode,
  PlanningWizardContext,
} from "./types";

interface PlanWizardModalProps {
  open: boolean;
  onClose: () => void;
  canClose: boolean;
  wizardContext: PlanningWizardContext | null;
  calendarEvents: CalendarEventOccurrence[];
  defaultBrandName: string;
  defaultOffer: string;
  onAddCustomDate: (payload: {
    title: string;
    event_date: string;
    prep_days_before: number;
  }) => Promise<void>;
  onGeneratePlan: (payload: {
    primary_objective: string;
    start_date: string;
    root_horizon: HorizonCode;
    business_model: string;
    operation_mode: string;
    cadence_per_week: number;
    custom_brand_pct: number | null;
    product_name: string;
    offer_price_brl: number | null;
    target_followers_12m: number;
    target_leads_12m: number;
    target_revenue_brl_12m: number;
    muted_calendar_slugs: string[];
  }) => Promise<void>;
}

const DEFAULT_BRAND_BY_MODEL: Record<string, number> = {
  consultative_b2b: 50,
  high_ticket_authority: 70,
  perpetual_infoproduct: 60,
  launch_infoproduct: 60,
  recurring_saas_club: 60,
  seasonal_retail: 60,
  local_service: 55,
};

export default function PlanWizardModal({
  open,
  onClose,
  canClose,
  wizardContext,
  calendarEvents,
  defaultBrandName,
  defaultOffer,
  onAddCustomDate,
  onGeneratePlan,
}: PlanWizardModalProps) {
  const todayIso = new Date().toISOString().slice(0, 10);
  const initialModel = wizardContext?.inferred_business_model || "consultative_b2b";

  const [step, setStep] = useState<number>(1);
  const [submitting, setSubmitting] = useState(false);

  // Passo 1: Meta & OKRs Anuais
  const [primaryObjective, setPrimaryObjective] = useState(
    "Crescer audiência qualificada, consolidar autoridade e gerar vendas previsíveis todos os meses"
  );
  const [targetFollowers12m, setTargetFollowers12m] = useState<number>(6000);
  const [targetLeads12m, setTargetLeads12m] = useState<number>(360);
  const [targetRevenue12m, setTargetRevenue12m] = useState<number>(240000);

  // Passo 2: Modelo de Negócio & Modo Operacional
  const [businessModel, setBusinessModel] = useState<string>(initialModel);
  const [operationMode, setOperationMode] = useState<string>("hybrid");

  // Passo 3: Produto, Ticket & Horizonte
  const [productName, setProductName] = useState<string>(defaultOffer || defaultBrandName);
  const [offerPriceBrl, setOfferPriceBrl] = useState<string>("2500");
  const [rootHorizon, setRootHorizon] = useState<HorizonCode>("12m");
  const [startDate, setStartDate] = useState<string>(todayIso);

  // Passo 4: Capacidade Semanal & Mix Binet & Field
  const [cadencePerWeek, setCadencePerWeek] = useState<number>(5);
  const [brandPct, setBrandPct] = useState<number>(
    wizardContext?.recommended_mix?.brand_pct || DEFAULT_BRAND_BY_MODEL[initialModel] || 60
  );
  const [useCustomMix, setUseCustomMix] = useState<boolean>(false);

  // Passo 5: Calendário Comercial & Datas Próprias
  const [mutedSlugs, setMutedSlugs] = useState<string[]>([]);
  const [newEventTitle, setNewEventTitle] = useState("");
  const [newEventDate, setNewEventDate] = useState("");
  const [newEventPrepDays, setNewEventPrepDays] = useState<number>(21);
  const [addingEvent, setAddingEvent] = useState(false);

  if (!open) return null;

  const toggleMuteSlug = (slug: string) => {
    setMutedSlugs((prev) =>
      prev.includes(slug) ? prev.filter((s) => s !== slug) : [...prev, slug]
    );
  };

  const handleModelSelect = (code: string) => {
    setBusinessModel(code);
    if (!useCustomMix) {
      setBrandPct(DEFAULT_BRAND_BY_MODEL[code] || 60);
    }
  };

  const handleCreateCustomDate = async () => {
    if (!newEventTitle.trim() || !newEventDate) return;
    setAddingEvent(true);
    try {
      await onAddCustomDate({
        title: newEventTitle.trim(),
        event_date: newEventDate,
        prep_days_before: newEventPrepDays,
      });
      setNewEventTitle("");
      setNewEventDate("");
    } finally {
      setAddingEvent(false);
    }
  };

  const handleFinish = async () => {
    setSubmitting(true);
    try {
      const parsedPrice = Number(offerPriceBrl);
      await onGeneratePlan({
        primary_objective: primaryObjective.trim(),
        start_date: startDate || todayIso,
        root_horizon: rootHorizon,
        business_model: businessModel,
        operation_mode: operationMode,
        cadence_per_week: cadencePerWeek,
        custom_brand_pct: useCustomMix ? brandPct : null,
        product_name: productName.trim() || defaultBrandName,
        offer_price_brl: Number.isFinite(parsedPrice) && parsedPrice > 0 ? parsedPrice : null,
        target_followers_12m: Math.max(50, Number(targetFollowers12m) || 6000),
        target_leads_12m: Math.max(5, Number(targetLeads12m) || 360),
        target_revenue_brl_12m: Math.max(500, Number(targetRevenue12m) || 240000),
        muted_calendar_slugs: mutedSlugs,
      });
    } finally {
      setSubmitting(false);
    }
  };

  const stepsMeta = [
    { num: 1, title: "Meta & Resultado", icon: Target },
    { num: 2, title: "Modelo de Venda", icon: Briefcase },
    { num: 3, title: "Oferta & Horizonte", icon: Layers },
    { num: 4, title: "Capacidade & Mix", icon: ShieldCheck },
    { num: 5, title: "Calendário & CEPs", icon: Calendar },
  ];

  return (
    <div className="fixed inset-0 z-50 bg-black/55 backdrop-blur-xs flex items-center justify-center p-3 sm:p-6">
      <div className="w-full max-w-4xl max-h-[92vh] rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 shadow-2xl flex flex-col overflow-hidden">
        {/* Cabeçalho */}
        <div className="px-6 py-5 border-b border-[var(--mz-rule)] flex items-center justify-between gap-4 bg-[var(--mz-subtle)]">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
              ASSISTENTE ESTRATÉGICO EM 5 PERGUNTAS · ESTÚDIO MARCO ZERO V3
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
              Construir Plano de 12, 6, 3 e 1 Mês
            </h2>
          </div>
          {canClose && (
            <button
              type="button"
              onClick={onClose}
              className="p-2 rounded-xl border border-[var(--mz-rule)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
              aria-label="Fechar assistente"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>

        {/* Barra de Progresso dos 5 Passos */}
        <div className="px-6 py-3 border-b border-[var(--mz-rule)] bg-[var(--mz-surface)] grid grid-cols-5 gap-2">
          {stepsMeta.map((s) => {
            const Icon = s.icon;
            const isActive = step === s.num;
            const isDone = step > s.num;
            return (
              <button
                key={s.num}
                type="button"
                onClick={() => setStep(s.num)}
                className={`p-2 rounded-xl border text-left transition-all cursor-pointer flex items-center gap-2 ${
                  isActive
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                    : isDone
                      ? "bg-[var(--mz-gold)]/12 text-[var(--mz-text)] border-[var(--mz-gold)]/40"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border-[var(--mz-rule)]"
                }`}
              >
                <Icon className="w-3.5 h-3.5 shrink-0" />
                <div className="min-w-0">
                  <span className="font-mono text-[9px] font-bold uppercase block">
                    0{s.num}
                  </span>
                  <span className="text-[11px] font-bold truncate block">{s.title}</span>
                </div>
              </button>
            );
          })}
        </div>

        {/* Corpo Rolável */}
        <div className="p-6 overflow-y-auto custom-scrollbar space-y-5 flex-1">
          {step === 1 && (
            <div className="space-y-5">
              <div>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  1. Onde queremos chegar nos próximos 12 meses?
                </h3>
                <p className="text-xs text-[var(--mz-muted)] mt-1">
                  O sistema desdobrará automaticamente esta meta anual para o Semestre (6m), Trimestre (3m) e Mês Imediato (1m), separando indicadores de Marca e de Ativação.
                </p>
              </div>

              <div>
                <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1.5">
                  Objetivo Principal do Negócio
                </label>
                <input
                  type="text"
                  value={primaryObjective}
                  onChange={(e) => setPrimaryObjective(e.target.value)}
                  className="w-full px-4 py-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-sm font-semibold text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                  <label className="block font-mono text-[9.5px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    Meta Anual · Novos Seguidores (Marca)
                  </label>
                  <input
                    type="number"
                    min={100}
                    value={targetFollowers12m}
                    onChange={(e) => setTargetFollowers12m(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-sm font-bold text-[var(--mz-text)]"
                  />
                  <span className="text-[10.5px] text-[var(--mz-muted)] mt-1 block">
                    ~{Math.round(targetFollowers12m / 12).toLocaleString("pt-BR")}/mês (Penetração Byron Sharp)
                  </span>
                </div>

                <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                  <label className="block font-mono text-[9.5px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    Meta Anual · Leads / Interessados
                  </label>
                  <input
                    type="number"
                    min={12}
                    value={targetLeads12m}
                    onChange={(e) => setTargetLeads12m(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-sm font-bold text-[var(--mz-text)]"
                  />
                  <span className="text-[10.5px] text-[var(--mz-muted)] mt-1 block">
                    ~{Math.round(targetLeads12m / 12).toLocaleString("pt-BR")} leads qualificados/mês
                  </span>
                </div>

                <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                  <label className="block font-mono text-[9.5px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    Meta Anual · Faturamento Atribuído (R$)
                  </label>
                  <input
                    type="number"
                    min={1000}
                    step={1000}
                    value={targetRevenue12m}
                    onChange={(e) => setTargetRevenue12m(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-sm font-bold text-[var(--mz-text)]"
                  />
                  <span className="text-[10.5px] text-[var(--mz-muted)] mt-1 block">
                    ~R$ {Math.round(targetRevenue12m / 12).toLocaleString("pt-BR")}/mês
                  </span>
                </div>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-5">
              <div>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  2. Qual é a engrenagem comercial do seu negócio?
                </h3>
                <p className="text-xs text-[var(--mz-muted)] mt-1">
                  Isso define os ciclos de venda (consultivo, perpétuo, lançamento PLF, recorrência ou sazonal) e calibra automaticamente o mix Marca vs. Ativação.
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {Object.entries(BUSINESS_MODEL_LABELS).map(([code, info]) => {
                  const selected = businessModel === code;
                  return (
                    <button
                      key={code}
                      type="button"
                      onClick={() => handleModelSelect(code)}
                      className={`p-4 rounded-2xl border text-left transition-all cursor-pointer ${
                        selected
                          ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)] shadow-sm"
                          : "bg-[var(--mz-surface)] hover:bg-[var(--mz-subtle)]/60 border-[var(--mz-rule)]"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-sm font-bold text-[var(--mz-text)]">{info.label}</span>
                        <span className="font-mono text-[9.5px] font-bold px-2 py-0.5 rounded-full bg-[var(--mz-gold)]/15 text-[var(--mz-gold-text)]">
                          {info.mix}
                        </span>
                      </div>
                      <p className="text-xs text-[var(--mz-muted)] mt-1 leading-relaxed">{info.desc}</p>
                    </button>
                  );
                })}
              </div>

              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2">
                <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                  Modo de Ritmo Comercial
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                  {[
                    { id: "perpetual", label: "Perpétuo Contínuo", desc: "Aquisição e conversão estável toda semana" },
                    { id: "launch", label: "Ciclos de Lançamento", desc: "Janelas de aquecimento + abertura de carrinho" },
                    { id: "hybrid", label: "Híbrido (Recomendado)", desc: "Base perpétua + picos em datas e lançamentos" },
                  ].map((m) => (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => setOperationMode(m.id)}
                      className={`p-3 rounded-xl border text-left cursor-pointer ${
                        operationMode === m.id
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                          : "bg-[var(--mz-surface)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                      }`}
                    >
                      <span className="text-xs font-bold block">{m.label}</span>
                      <span className="text-[10.5px] opacity-80 block mt-0.5">{m.desc}</span>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-5">
              <div>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  3. Qual produto/oferta vamos posicionar e por qual horizonte começar?
                </h3>
                <p className="text-xs text-[var(--mz-muted)] mt-1">
                  Ao escolher 12 meses, o sistema gera automaticamente os 4 níveis coerentes: Anual (12m), Semestral (6m), Trimestral (3m) e Mensal peça a peça (1m).
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="sm:col-span-2">
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                    Nome do Produto / Oferta Principal
                  </label>
                  <input
                    type="text"
                    value={productName}
                    onChange={(e) => setProductName(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-sm font-semibold text-[var(--mz-text)]"
                  />
                </div>
                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                    Ticket Médio (R$ · opcional)
                  </label>
                  <input
                    type="number"
                    value={offerPriceBrl}
                    onChange={(e) => setOfferPriceBrl(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-sm font-semibold text-[var(--mz-text)]"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1.5">
                    Horizonte Raiz do Planejamento
                  </label>
                  <div className="grid grid-cols-2 gap-2">
                    {(["12m", "6m", "3m", "1m"] as HorizonCode[]).map((h) => {
                      const enabled = wizardContext?.tier_capabilities?.horizons_enabled?.includes(h) ?? true;
                      return (
                        <button
                          key={h}
                          type="button"
                          disabled={!enabled}
                          onClick={() => setRootHorizon(h)}
                          className={`p-3 rounded-xl border text-left cursor-pointer disabled:opacity-40 ${
                            rootHorizon === h
                              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                          }`}
                        >
                          <span className="font-mono text-xs font-bold block uppercase">{h}</span>
                          <span className="text-[11px] opacity-85">
                            {h === "12m"
                              ? "Longo Prazo Completo"
                              : h === "6m"
                                ? "Semestral + 3m + 1m"
                                : h === "3m"
                                  ? "Trimestral + 1m"
                                  : "Apenas Mês Imediato"}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                </div>

                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1.5">
                    Data de Início do Plano
                  </label>
                  <input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full px-3.5 py-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-sm font-bold text-[var(--mz-text)]"
                  />
                </div>
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-5">
              <div>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  4. Qual é a sua capacidade semanal real e proporção Marca/Ativação?
                </h3>
                <p className="text-xs text-[var(--mz-muted)] mt-1">
                  Regra #8 do motor: o sistema nunca agenda mais peças na semana do que você consegue produzir com consistência.
                </p>
              </div>

              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-[var(--mz-text)]">
                    Capacidade de Produção Semanal
                  </span>
                  <span className="font-mono text-xs font-bold text-[var(--mz-gold-text)]">
                    {cadencePerWeek} peças / semana (~{cadencePerWeek * 4} no mês)
                  </span>
                </div>
                <div className="grid grid-cols-6 gap-2">
                  {[2, 3, 4, 5, 6, 7].map((n) => (
                    <button
                      key={n}
                      type="button"
                      onClick={() => setCadencePerWeek(n)}
                      className={`py-2.5 rounded-xl font-mono text-xs font-bold border cursor-pointer ${
                        cadencePerWeek === n
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                          : "bg-[var(--mz-surface)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                      }`}
                    >
                      {n}x / sem
                    </button>
                  ))}
                </div>
              </div>

              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3">
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <div>
                    <span className="text-xs font-bold text-[var(--mz-text)] block">
                      Equilíbrio Binet &amp; Field: Construção de Marca vs. Ativação Comercial
                    </span>
                    <span className="text-[11px] text-[var(--mz-muted)]">
                      Em semanas de abertura de carrinho ou pico sazonal, o motor inverte automaticamente para 30% Marca / 70% Ativação.
                    </span>
                  </div>
                  <label className="inline-flex items-center gap-1.5 text-xs font-semibold text-[var(--mz-gold-text)] cursor-pointer">
                    <input
                      type="checkbox"
                      checked={useCustomMix}
                      onChange={(e) => setUseCustomMix(e.target.checked)}
                    />
                    Ajustar manualmente
                  </label>
                </div>

                <div className="space-y-2">
                  <div className="h-3 rounded-full overflow-hidden flex bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
                    <div
                      style={{ width: `${brandPct}%` }}
                      className="bg-[#C7A96F] transition-all"
                    />
                    <div
                      style={{ width: `${100 - brandPct}%` }}
                      className="bg-[#261810] transition-all"
                    />
                  </div>
                  <div className="flex items-center justify-between font-mono text-xs font-bold">
                    <span className="text-[var(--mz-gold-text)]">
                      {brandPct}% Construção de Marca (Alcance, CEPs &amp; Autoridade)
                    </span>
                    <span className="text-[var(--mz-text)]">
                      {100 - brandPct}% Ativação Direta (Leads &amp; Vendas)
                    </span>
                  </div>
                  {useCustomMix && (
                    <input
                      type="range"
                      min={20}
                      max={85}
                      step={5}
                      value={brandPct}
                      onChange={(e) => setBrandPct(Number(e.target.value))}
                      className="w-full accent-[#8A6832] cursor-pointer"
                    />
                  )}
                </div>
              </div>
            </div>
          )}

          {step === 5 && (
            <div className="space-y-5">
              <div>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  5. Confira as Datas Comerciais do seu Nicho e os CEPs do Negócio
                </h3>
                <p className="text-xs text-[var(--mz-muted)] mt-1">
                  Desmarque qualquer data que não faça sentido para a sua marca ou adicione seu próprio evento/lançamento.
                </p>
              </div>

              {/* Adicionar Data Própria do Cliente */}
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/40 space-y-2.5">
                <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                  + Adicionar Data Própria da Marca (Lançamento, Imersão, Aniversário)
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-12 gap-2">
                  <input
                    type="text"
                    placeholder="Ex.: Lançamento Turma de Inverno"
                    value={newEventTitle}
                    onChange={(e) => setNewEventTitle(e.target.value)}
                    className="sm:col-span-6 px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
                  />
                  <input
                    type="date"
                    value={newEventDate}
                    onChange={(e) => setNewEventDate(e.target.value)}
                    className="sm:col-span-3 px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
                  />
                  <button
                    type="button"
                    disabled={addingEvent || !newEventTitle.trim() || !newEventDate}
                    onClick={handleCreateCustomDate}
                    className="sm:col-span-3 mz-btn-secondary py-2 px-3 text-xs font-bold inline-flex items-center justify-center gap-1 cursor-pointer disabled:opacity-50"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>{addingEvent ? "Salvando..." : "Incluir Data"}</span>
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-2 max-h-60 overflow-y-auto custom-scrollbar">
                  <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                    Datas Comerciais Relevantes ({calendarEvents.length})
                  </span>
                  {calendarEvents.map((ev) => {
                    const muted = mutedSlugs.includes(ev.slug);
                    return (
                      <label
                        key={`${ev.slug}-${ev.event_date}`}
                        className={`flex items-start justify-between gap-2 p-2.5 rounded-xl border text-xs cursor-pointer ${
                          muted
                            ? "opacity-45 bg-[var(--mz-subtle)] border-[var(--mz-rule)]"
                            : "bg-[var(--mz-subtle)]/60 border-[var(--mz-gold)]/35"
                        }`}
                      >
                        <div className="flex items-start gap-2">
                          <input
                            type="checkbox"
                            checked={!muted}
                            onChange={() => toggleMuteSlug(ev.slug)}
                            className="mt-0.5"
                          />
                          <div>
                            <span className="font-bold text-[var(--mz-text)] block">
                              {ev.title} {ev.is_custom ? "(Própria)" : ""}
                            </span>
                            <span className="text-[10.5px] text-[var(--mz-muted)]">
                              Data: {ev.event_date} · Preparação: {ev.prep_days_before}d antes
                            </span>
                          </div>
                        </div>
                      </label>
                    );
                  })}
                </div>

                <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-2 max-h-60 overflow-y-auto custom-scrollbar">
                  <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                    Gatilhos de Situação (CEPs do Negócio · {wizardContext?.ceps?.length || 0})
                  </span>
                  {(wizardContext?.ceps || []).map((c) => (
                    <div
                      key={c.code}
                      className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs"
                    >
                      <span className="font-mono text-[9.5px] font-bold text-[var(--mz-gold-text)]">
                        {c.code}
                      </span>
                      <p className="font-semibold text-[var(--mz-text)] mt-0.5">{c.cep}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Rodapé de Navegação */}
        <div className="px-6 py-4 border-t border-[var(--mz-rule)] bg-[var(--mz-subtle)] flex items-center justify-between gap-3">
          <button
            type="button"
            disabled={step === 1}
            onClick={() => setStep((s) => Math.max(1, s - 1))}
            className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-40"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Voltar</span>
          </button>

          {step < 5 ? (
            <button
              type="button"
              onClick={() => setStep((s) => Math.min(5, s + 1))}
              className="mz-btn-primary px-5 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <span>Próxima Pergunta ({step}/5)</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          ) : (
            <button
              type="button"
              disabled={submitting}
              onClick={handleFinish}
              className="mz-btn-primary px-6 py-3 text-xs font-bold uppercase tracking-wider inline-flex items-center gap-2 cursor-pointer disabled:opacity-50 shadow-md"
            >
              {submitting ? (
                <>
                  <RotateCw className="w-4 h-4 animate-spin" />
                  <span>Construindo os 4 Horizontes...</span>
                </>
              ) : (
                <>
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Gerar Plano Estratégico Completo</span>
                </>
              )}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
