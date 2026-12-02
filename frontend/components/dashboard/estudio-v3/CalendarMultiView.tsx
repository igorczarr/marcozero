"use client";

import React, { useMemo, useState } from "react";
import {
  Calendar as CalendarIcon,
  ChevronLeft,
  ChevronRight,
  Grid,
  List,
  Clock,
  Layers,
  AlertTriangle,
  Plus,
  PenTool,
  GripVertical,
  X,
} from "lucide-react";
import {
  AWARENESS_LABELS,
  CalendarEventOccurrence,
  CalendarSubView,
  CalendarWindowResponse,
  CIALDINI_LABELS,
  STATUS_LABELS,
  StudioCampaignItem,
  StudioPlanItemRow,
  formatLabelShort,
} from "./types";

interface CalendarMultiViewProps {
  items: StudioPlanItemRow[];
  annualCampaigns: StudioCampaignItem[];
  calendarWindow: CalendarWindowResponse | null;
  cadencePerWeek: number;
  ruleWarnings: string[];
  onClearWarnings: () => void;
  onRescheduleItem: (itemId: number, newDateIso: string) => Promise<void>;
  onOpenItemInProduction: (item: StudioPlanItemRow) => void;
  onAddCustomDate: (payload: {
    title: string;
    event_date: string;
    prep_days_before: number;
  }) => Promise<void>;
}

const WEEKDAY_HEADERS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"];

const MONTH_NAMES_PT = [
  "Janeiro",
  "Fevereiro",
  "Março",
  "Abril",
  "Maio",
  "Junho",
  "Julho",
  "Agosto",
  "Setembro",
  "Outubro",
  "Novembro",
  "Dezembro",
];

function buildMonthGrid(year: number, monthZeroBased: number): Array<{ dateIso: string; inMonth: boolean; dayNum: number }> {
  const first = new Date(year, monthZeroBased, 1);
  // 0=Seg .. 6=Dom
  const startOffset = (first.getDay() + 6) % 7;
  const daysInMonth = new Date(year, monthZeroBased + 1, 0).getDate();

  const cells: Array<{ dateIso: string; inMonth: boolean; dayNum: number }> = [];
  for (let i = startOffset - 1; i >= 0; i--) {
    const d = new Date(year, monthZeroBased, -i);
    const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    cells.push({ dateIso: iso, inMonth: false, dayNum: d.getDate() });
  }
  for (let day = 1; day <= daysInMonth; day++) {
    const iso = `${year}-${String(monthZeroBased + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    cells.push({ dateIso: iso, inMonth: true, dayNum: day });
  }
  while (cells.length % 7 !== 0) {
    const nextIdx = cells.length - (startOffset + daysInMonth) + 1;
    const d = new Date(year, monthZeroBased + 1, nextIdx);
    const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    cells.push({ dateIso: iso, inMonth: false, dayNum: d.getDate() });
  }
  return cells;
}

export default function CalendarMultiView({
  items,
  annualCampaigns,
  calendarWindow,
  cadencePerWeek,
  ruleWarnings,
  onClearWarnings,
  onRescheduleItem,
  onOpenItemInProduction,
  onAddCustomDate,
}: CalendarMultiViewProps) {
  const initialRefDate = items[0]?.scheduled_date || new Date().toISOString().slice(0, 10);
  const [subView, setSubView] = useState<CalendarSubView>("month");
  const [roleFilter, setRoleFilter] = useState<"all" | "brand" | "activation">("all");
  const [viewYear, setViewYear] = useState<number>(Number(initialRefDate.slice(0, 4)));
  const [viewMonth, setViewMonth] = useState<number>(Number(initialRefDate.slice(5, 7)) - 1);
  const [selectedWeekIndex, setSelectedWeekIndex] = useState<number>(0);

  // Estado de Drag-and-Drop
  const [draggedItemId, setDraggedItemId] = useState<number | null>(null);
  const [dropTargetDate, setDropTargetDate] = useState<string | null>(null);

  // Modal inline de Nova Data Própria
  const [showCustomForm, setShowCustomForm] = useState(false);
  const [customTitle, setCustomTitle] = useState("");
  const [customDate, setCustomDate] = useState("");
  const [customPrep, setCustomPrep] = useState(21);
  const [savingCustom, setSavingCustom] = useState(false);

  const filteredItems = useMemo(() => {
    return items
      .filter((it) => (roleFilter === "all" ? true : it.role_family === roleFilter))
      .sort((a, b) => a.scheduled_date.localeCompare(b.scheduled_date) || a.slot_order - b.slot_order);
  }, [items, roleFilter]);

  const itemsByDate = useMemo(() => {
    const map: Record<string, StudioPlanItemRow[]> = {};
    for (const it of filteredItems) {
      if (!map[it.scheduled_date]) map[it.scheduled_date] = [];
      map[it.scheduled_date].push(it);
    }
    return map;
  }, [filteredItems]);

  const eventsByDate = useMemo(() => {
    const map: Record<string, CalendarEventOccurrence[]> = {};
    for (const ev of calendarWindow?.events || []) {
      if (!map[ev.event_date]) map[ev.event_date] = [];
      map[ev.event_date].push(ev);
    }
    return map;
  }, [calendarWindow]);

  // Agrupa os itens em blocos semanais ordenados para a Visão Semana
  const weeksBuckets = useMemo(() => {
    const buckets: Array<{ weekKey: string; label: string; items: StudioPlanItemRow[] }> = [];
    const byMonday: Record<string, StudioPlanItemRow[]> = {};
    for (const it of filteredItems) {
      const d = new Date(`${it.scheduled_date}T12:00:00`);
      const offsetToMon = (d.getDay() + 6) % 7;
      const mon = new Date(d);
      mon.setDate(d.getDate() - offsetToMon);
      const monIso = mon.toISOString().slice(0, 10);
      if (!byMonday[monIso]) byMonday[monIso] = [];
      byMonday[monIso].push(it);
    }
    Object.keys(byMonday)
      .sort()
      .forEach((monIso, idx) => {
        const sun = new Date(`${monIso}T12:00:00`);
        sun.setDate(sun.getDate() + 6);
        const sunIso = sun.toISOString().slice(0, 10);
        buckets.push({
          weekKey: monIso,
          label: `Semana ${idx + 1} (${monIso.slice(8, 10)}/${monIso.slice(5, 7)} a ${sunIso.slice(8, 10)}/${sunIso.slice(5, 7)})`,
          items: byMonday[monIso],
        });
      });
    return buckets;
  }, [filteredItems]);

  const monthCells = useMemo(() => buildMonthGrid(viewYear, viewMonth), [viewYear, viewMonth]);

  const shiftMonth = (delta: number) => {
    const d = new Date(viewYear, viewMonth + delta, 1);
    setViewYear(d.getFullYear());
    setViewMonth(d.getMonth());
  };

  const handleDropOnDay = async (targetDateIso: string) => {
    setDropTargetDate(null);
    if (draggedItemId === null) return;
    const dragged = items.find((i) => i.id === draggedItemId);
    setDraggedItemId(null);
    if (!dragged || dragged.scheduled_date === targetDateIso) return;
    await onRescheduleItem(dragged.id, targetDateIso);
  };

  const handleSaveCustomEvent = async () => {
    if (!customTitle.trim() || !customDate) return;
    setSavingCustom(true);
    try {
      await onAddCustomDate({
        title: customTitle.trim(),
        event_date: customDate,
        prep_days_before: customPrep,
      });
      setCustomTitle("");
      setCustomDate("");
      setShowCustomForm(false);
    } finally {
      setSavingCustom(false);
    }
  };

  const storiesItems = filteredItems.filter((it) => it.format.includes("stor"));
  const feedGridItems = filteredItems.filter((it) => !it.format.includes("stor"));

  return (
    <div className="space-y-5">
      {/* BARRA SUPERIOR DAS 5 VISÕES + FILTRO DE PAPEL + DATA PRÓPRIA */}
      <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col xl:flex-row xl:items-center justify-between gap-3">
        <div
          role="tablist"
          aria-label="Visões do Calendário Estratégico"
          className="flex flex-wrap items-center gap-1.5"
        >
          {(
            [
              { id: "timeline", label: "Linha do Tempo Anual", icon: Clock },
              { id: "month", label: "Mensal (Arrastar)", icon: CalendarIcon },
              { id: "week", label: "Semana", icon: Layers },
              { id: "grid", label: "Grade de Feed", icon: Grid },
              { id: "list", label: "Lista Estratégica", icon: List },
            ] as Array<{ id: CalendarSubView; label: string; icon: React.ComponentType<{ className?: string }> }>
          ).map((v) => {
            const Icon = v.icon;
            const active = subView === v.id;
            return (
              <button
                key={v.id}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => setSubView(v.id)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold inline-flex items-center gap-1.5 border transition-all cursor-pointer focus-visible:ring-2 focus-visible:ring-[#8A6832] ${
                  active
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                    : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border-[var(--mz-rule)]"
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{v.label}</span>
              </button>
            );
          })}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            {(
              [
                { id: "all", label: "Tudo" },
                { id: "brand", label: "Marca" },
                { id: "activation", label: "Ativação" },
              ] as const
            ).map((rf) => (
              <button
                key={rf.id}
                type="button"
                onClick={() => setRoleFilter(rf.id)}
                className={`px-2.5 py-1 rounded-lg text-[11px] font-bold cursor-pointer ${
                  roleFilter === rf.id
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                    : "text-[var(--mz-muted)]"
                }`}
              >
                {rf.label}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => setShowCustomForm((v) => !v)}
            className="mz-btn-secondary px-3 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Plus className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            <span>Data Própria</span>
          </button>
        </div>
      </div>

      {/* FORMULÁRIO RÁPIDO DE DATA PRÓPRIA */}
      {showCustomForm && (
        <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/45 flex flex-col sm:flex-row sm:items-end gap-3">
          <div className="flex-1">
            <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] mb-1">
              Nome do Marco / Evento Próprio
            </label>
            <input
              type="text"
              placeholder="Ex.: Abertura da Mentoria Executiva / Aniversário da Clínica"
              value={customTitle}
              onChange={(e) => setCustomTitle(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
            />
          </div>
          <div>
            <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] mb-1">
              Data
            </label>
            <input
              type="date"
              value={customDate}
              onChange={(e) => setCustomDate(e.target.value)}
              className="px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
            />
          </div>
          <div>
            <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] mb-1">
              Aquecimento (dias)
            </label>
            <input
              type="number"
              min={0}
              max={90}
              value={customPrep}
              onChange={(e) => setCustomPrep(Number(e.target.value))}
              className="w-24 px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
            />
          </div>
          <button
            type="button"
            disabled={savingCustom || !customTitle.trim() || !customDate}
            onClick={handleSaveCustomEvent}
            className="mz-btn-primary px-4 py-2 text-xs font-bold cursor-pointer disabled:opacity-50"
          >
            {savingCustom ? "Salvando..." : "Salvar no Calendário"}
          </button>
        </div>
      )}

      {/* BANNER DE VALIDAÇÃO INTELIGENTE DE REGRAS AO REAGENDAR */}
      {ruleWarnings.length > 0 && (
        <div className="p-4 rounded-2xl bg-amber-500/12 border border-amber-600/40 flex items-start justify-between gap-3">
          <div className="flex items-start gap-2.5">
            <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-amber-800 block">
                Validação do Motor de Planejamento
              </span>
              {ruleWarnings.map((w, idx) => (
                <p key={idx} className="text-xs font-medium text-[var(--mz-text)]">
                  • {w}
                </p>
              ))}
            </div>
          </div>
          <button
            type="button"
            onClick={onClearWarnings}
            className="p-1 text-amber-800 hover:opacity-75 cursor-pointer"
            aria-label="Ocultar aviso"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* =====================================================================
          VISÃO 1: LINHA DO TEMPO ANUAL (12 MESES)
          ===================================================================== */}
      {subView === "timeline" && (
        <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              MAPA MESTRE DE 12 MESES · SAZONALIDADE + CAMPANHAS
            </span>
            <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
              Linha do Tempo Anual do Negócio
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {Object.entries(calendarWindow?.events_by_month || {}).map(([monthKey, monthEvents]) => {
              const [yrStr, moStr] = monthKey.split("-");
              const monthLabel = `${MONTH_NAMES_PT[Number(moStr) - 1] || moStr} ${yrStr}`;
              const monthStart = `${monthKey}-01`;
              const monthEnd = `${monthKey}-31`;
              const overlappingCamps = annualCampaigns.filter(
                (c) => !(c.end_date < monthStart || c.start_date > monthEnd)
              );

              return (
                <div
                  key={monthKey}
                  className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3"
                >
                  <div className="flex items-center justify-between border-b border-[var(--mz-rule)] pb-2">
                    <span className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                      {monthLabel}
                    </span>
                    <span className="font-mono text-[9.5px] font-bold text-[var(--mz-gold-text)]">
                      {overlappingCamps.length} camp. · {monthEvents.length} datas
                    </span>
                  </div>

                  {overlappingCamps.length > 0 && (
                    <div className="space-y-1.5">
                      {overlappingCamps.map((c) => (
                        <div
                          key={`${monthKey}-camp-${c.id}`}
                          className="p-2 rounded-xl bg-[#261810] text-[#FAF8F4] text-xs"
                        >
                          <span className="font-mono text-[9px] uppercase text-[#C7A96F] block">
                            Campanha · {c.sales_cycle_code}
                          </span>
                          <span className="font-bold line-clamp-1">{c.name}</span>
                        </div>
                      ))}
                    </div>
                  )}

                  {monthEvents.length > 0 ? (
                    <div className="space-y-1.5">
                      {monthEvents.map((ev) => (
                        <div
                          key={`${monthKey}-ev-${ev.slug}`}
                          className="p-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/35 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-bold text-[var(--mz-text)]">
                              {ev.title}
                            </span>
                            <span className="font-mono text-[9.5px] font-bold text-[var(--mz-gold-text)] shrink-0">
                              {ev.event_date.slice(8, 10)}/{ev.event_date.slice(5, 7)}
                            </span>
                          </div>
                          <span className="text-[10.5px] text-[var(--mz-muted)] block mt-0.5">
                            Preparar desde {ev.prep_window_start.slice(8, 10)}/{ev.prep_window_start.slice(5, 7)} ({ev.prep_days_before}d antes)
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-[11px] text-[var(--mz-muted)] italic">
                      Mês de execução contínua sem feriado setorial crítico.
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* =====================================================================
          VISÃO 2: CALENDÁRIO MENSAL COM ARRASTAR E SOLTAR (DRAG & DROP)
          ===================================================================== */}
      {subView === "month" && (
        <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => shiftMonth(-1)}
                className="p-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)] cursor-pointer"
              >
                <ChevronLeft className="w-4 h-4 text-[var(--mz-text)]" />
              </button>
              <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] min-w-[200px] text-center">
                {MONTH_NAMES_PT[viewMonth]} {viewYear}
              </h3>
              <button
                type="button"
                onClick={() => shiftMonth(1)}
                className="p-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)] cursor-pointer"
              >
                <ChevronRight className="w-4 h-4 text-[var(--mz-text)]" />
              </button>
            </div>

            <div className="flex items-center gap-3 text-[11px] text-[var(--mz-muted)]">
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#C7A96F]" /> Construção de Marca
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#261810]" /> Ativação Comercial
              </span>
              <span className="hidden sm:inline font-mono text-[10px] text-[var(--mz-gold-text)]">
                Arraste qualquer peça entre os dias para reagendar
              </span>
            </div>
          </div>

          <div className="grid grid-cols-7 gap-2 text-center">
            {WEEKDAY_HEADERS.map((wd) => (
              <div
                key={wd}
                className="py-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)]"
              >
                {wd}
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-7 gap-2">
            {monthCells.map((cell) => {
              const dayItems = itemsByDate[cell.dateIso] || [];
              const dayEvents = eventsByDate[cell.dateIso] || [];
              const isDropHover = dropTargetDate === cell.dateIso;

              return (
                <div
                  key={cell.dateIso}
                  onDragOver={(e) => {
                    e.preventDefault();
                    if (dropTargetDate !== cell.dateIso) setDropTargetDate(cell.dateIso);
                  }}
                  onDragLeave={() => {
                    if (dropTargetDate === cell.dateIso) setDropTargetDate(null);
                  }}
                  onDrop={(e) => {
                    e.preventDefault();
                    handleDropOnDay(cell.dateIso);
                  }}
                  className={`min-h-[128px] p-2 rounded-xl border transition-all flex flex-col gap-1.5 ${
                    isDropHover
                      ? "bg-[var(--mz-gold)]/20 border-[var(--mz-gold)] ring-2 ring-[var(--mz-gold)]/40"
                      : cell.inMonth
                        ? "bg-[var(--mz-subtle)]/55 border-[var(--mz-rule)]"
                        : "bg-[var(--mz-subtle)]/20 border-[var(--mz-rule-subtle)] opacity-50"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[11px] font-bold text-[var(--mz-text)]">
                      {cell.dayNum}
                    </span>
                    {dayEvents.length > 0 && (
                      <span
                        title={dayEvents.map((e) => e.title).join(" · ")}
                        className="px-1.5 py-0.5 rounded bg-[var(--mz-gold)]/25 text-[var(--mz-gold-text)] font-mono text-[8.5px] font-bold truncate max-w-[105px]"
                      >
                        {dayEvents[0].title}
                      </span>
                    )}
                  </div>

                  <div className="space-y-1.5 flex-1">
                    {dayItems.map((it) => {
                      const isBrand = it.role_family === "brand";
                      return (
                        <div
                          key={it.id}
                          draggable
                          onDragStart={() => setDraggedItemId(it.id)}
                          onDragEnd={() => {
                            setDraggedItemId(null);
                            setDropTargetDate(null);
                          }}
                          className={`p-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] border-l-4 ${
                            isBrand ? "border-l-[#C7A96F]" : "border-l-[#261810]"
                          } shadow-2xs cursor-grab active:cursor-grabbing space-y-1 group`}
                        >
                          <div className="flex items-center justify-between gap-1">
                            <span className="font-mono text-[8.5px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-0.5">
                              <GripVertical className="w-2.5 h-2.5 opacity-60" />
                              {formatLabelShort(it.format)}
                            </span>
                            <span className="font-mono text-[8px] uppercase text-[var(--mz-muted)]">
                              {it.content_tier}
                            </span>
                          </div>
                          <p className="text-[11px] font-bold text-[var(--mz-text)] line-clamp-2 leading-snug">
                            {it.title}
                          </p>
                          <button
                            type="button"
                            onClick={() => onOpenItemInProduction(it)}
                            className="w-full mt-1 py-1 rounded bg-[var(--mz-subtle)] hover:bg-[var(--mz-action-bg)] hover:text-[var(--mz-action-text)] font-mono text-[9px] font-bold text-[var(--mz-text)] transition-colors cursor-pointer"
                          >
                            Produzir →
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* =====================================================================
          VISÃO 3: SEMANA DETALHADA
          ===================================================================== */}
      {subView === "week" && (
        <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-center gap-2 flex-wrap">
              {weeksBuckets.map((wb, idx) => (
                <button
                  key={wb.weekKey}
                  type="button"
                  onClick={() => setSelectedWeekIndex(idx)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-bold border cursor-pointer ${
                    selectedWeekIndex === idx
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                  }`}
                >
                  {wb.label}
                </button>
              ))}
            </div>

            {weeksBuckets[selectedWeekIndex] && (
              <span className="font-mono text-xs font-bold text-[var(--mz-gold-text)]">
                Carga da Semana: {weeksBuckets[selectedWeekIndex].items.length} / {cadencePerWeek} peças
              </span>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(weeksBuckets[selectedWeekIndex]?.items || []).map((it) => {
              const stMeta = STATUS_LABELS[it.status] || STATUS_LABELS.planned;
              return (
                <div
                  key={it.id}
                  className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col justify-between gap-4"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2 flex-wrap">
                      <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                        {it.scheduled_date} · {formatLabelShort(it.format)} · {it.content_tier.toUpperCase()}
                      </span>
                      <span className={`px-2 py-0.5 rounded-full font-mono text-[9.5px] font-bold ${stMeta.badgeClass}`}>
                        {stMeta.label}
                      </span>
                    </div>

                    <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                      {it.title}
                    </h4>

                    <div className="flex flex-wrap gap-1.5 pt-1">
                      <span className="px-2 py-0.5 rounded bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-[9.5px] text-[var(--mz-text)]">
                        Schwartz: {AWARENESS_LABELS[it.awareness_stage] || it.awareness_stage}
                      </span>
                      <span className="px-2 py-0.5 rounded bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-[9.5px] text-[var(--mz-text)]">
                        Cialdini: {CIALDINI_LABELS[it.cialdini_lever] || it.cialdini_lever}
                      </span>
                      <span className="px-2 py-0.5 rounded bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-[9.5px] text-[var(--mz-gold-text)]">
                        KPI: {it.target_kpi}
                      </span>
                    </div>

                    {it.cep_trigger && (
                      <p className="text-xs text-[var(--mz-muted)]">
                        <strong className="text-[var(--mz-text)]">CEP:</strong> {it.cep_trigger}
                      </p>
                    )}
                    {it.swipe_study_label && (
                      <p className="text-xs text-[var(--mz-muted)]">
                        <strong className="text-[var(--mz-text)]">Swipe File:</strong> {it.swipe_study_label}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center justify-between gap-3 pt-3 border-t border-[var(--mz-rule)]">
                    <input
                      type="date"
                      value={it.scheduled_date}
                      onChange={(e) => e.target.value && onRescheduleItem(it.id, e.target.value)}
                      className="px-2.5 py-1.5 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-xs text-[var(--mz-text)]"
                    />
                    <button
                      type="button"
                      onClick={() => onOpenItemInProduction(it)}
                      className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <PenTool className="w-3.5 h-3.5" />
                      <span>Abrir na Produção →</span>
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* =====================================================================
          VISÃO 4: GRADE VISUAL DE FEED (INSTAGRAM 3 COLUNAS + FAIXA STORIES)
          ===================================================================== */}
      {subView === "grid" && (
        <div className="space-y-5">
          {storiesItems.length > 0 && (
            <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-2.5">
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                SEQUÊNCIAS DE STORIES NO PERÍODO ({storiesItems.length})
              </span>
              <div className="flex gap-3 overflow-x-auto pb-1 custom-scrollbar">
                {storiesItems.map((st) => (
                  <button
                    key={st.id}
                    type="button"
                    onClick={() => onOpenItemInProduction(st)}
                    className="shrink-0 w-48 p-3 rounded-2xl bg-[var(--mz-subtle)] border-2 border-[var(--mz-gold)] text-left cursor-pointer hover:shadow-sm"
                  >
                    <span className="font-mono text-[9px] font-bold text-[var(--mz-gold-text)] block">
                      {st.scheduled_date} · STORIES
                    </span>
                    <p className="text-xs font-bold text-[var(--mz-text)] line-clamp-2 mt-1">
                      {st.title}
                    </p>
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="max-w-4xl mx-auto p-6 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                  SIMULAÇÃO DE VITRINE · PROPORÇÃO VISUAL MARCA VS. ATIVAÇÃO
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  Grade do Feed Instagram (3 Colunas)
                </h3>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {[...feedGridItems].reverse().map((it) => {
                const isBrand = it.role_family === "brand";
                return (
                  <button
                    key={it.id}
                    type="button"
                    onClick={() => onOpenItemInProduction(it)}
                    className={`aspect-[4/5] p-4 rounded-2xl border text-left flex flex-col justify-between transition-all hover:-translate-y-0.5 cursor-pointer ${
                      isBrand
                        ? "bg-[#FAF8F4] border-[#C7A96F] text-[#261810]"
                        : "bg-[#261810] border-[#261810] text-[#FAF8F4]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 w-full">
                      <span
                        className={`px-2 py-0.5 rounded font-mono text-[9px] font-bold uppercase ${
                          isBrand
                            ? "bg-[#C7A96F]/25 text-[#8A6832]"
                            : "bg-[#C7A96F] text-[#261810]"
                        }`}
                      >
                        {formatLabelShort(it.format)}
                      </span>
                      <span className="font-mono text-[9px] opacity-75">
                        {it.scheduled_date.slice(8, 10)}/{it.scheduled_date.slice(5, 7)}
                      </span>
                    </div>

                    <div className="my-auto py-2">
                      <p className="font-abhaya text-lg sm:text-xl font-bold leading-snug line-clamp-4">
                        {it.title}
                      </p>
                    </div>

                    <div className="flex items-center justify-between w-full pt-2 border-t border-current/15 font-mono text-[9px] uppercase">
                      <span>{isBrand ? "60% Marca" : "40% Ativação"}</span>
                      <span>{it.content_tier}</span>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          VISÃO 5: LISTA ESTRATÉGICA COMPLETA
          ===================================================================== */}
      {subView === "list" && (
        <div className="rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-[var(--mz-subtle)] border-b border-[var(--mz-rule)] font-mono text-[10px] uppercase text-[var(--mz-muted)]">
                  <th className="p-3.5">Data</th>
                  <th className="p-3.5">Formato &amp; Papel</th>
                  <th className="p-3.5">Pauta &amp; Racional Estratégico</th>
                  <th className="p-3.5">CEP &amp; Swipe File</th>
                  <th className="p-3.5">Status</th>
                  <th className="p-3.5 text-right">Ação</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--mz-rule)]">
                {filteredItems.map((it) => {
                  const stMeta = STATUS_LABELS[it.status] || STATUS_LABELS.planned;
                  return (
                    <tr key={it.id} className="hover:bg-[var(--mz-subtle)]/45">
                      <td className="p-3.5 whitespace-nowrap">
                        <input
                          type="date"
                          value={it.scheduled_date}
                          onChange={(e) => e.target.value && onRescheduleItem(it.id, e.target.value)}
                          className="px-2 py-1 rounded bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[11px] font-bold text-[var(--mz-text)]"
                        />
                      </td>
                      <td className="p-3.5 whitespace-nowrap">
                        <span className="font-mono text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] block w-fit">
                          {formatLabelShort(it.format)}
                        </span>
                        <span className="text-[10.5px] text-[var(--mz-gold-text)] font-semibold block mt-1">
                          {it.role_family === "brand" ? "Marca" : "Ativação"} · {it.content_tier.toUpperCase()}
                        </span>
                      </td>
                      <td className="p-3.5 max-w-md">
                        <p className="font-bold text-[var(--mz-text)]">{it.title}</p>
                        {it.strategic_rationale && (
                          <p className="text-[11px] text-[var(--mz-muted)] line-clamp-2 mt-0.5">
                            {it.strategic_rationale}
                          </p>
                        )}
                      </td>
                      <td className="p-3.5 max-w-xs">
                        {it.cep_trigger && (
                          <p className="text-[11px] text-[var(--mz-text)] line-clamp-1">
                            <strong>CEP:</strong> {it.cep_trigger}
                          </p>
                        )}
                        <p className="text-[10.5px] text-[var(--mz-muted)] line-clamp-1 mt-0.5">
                          {it.swipe_study_label}
                        </p>
                      </td>
                      <td className="p-3.5 whitespace-nowrap">
                        <span className={`px-2.5 py-0.5 rounded-full font-mono text-[9.5px] font-bold ${stMeta.badgeClass}`}>
                          {stMeta.label}
                        </span>
                      </td>
                      <td className="p-3.5 text-right whitespace-nowrap">
                        <button
                          type="button"
                          onClick={() => onOpenItemInProduction(it)}
                          className="mz-btn-primary px-3 py-1.5 text-[11px] font-bold cursor-pointer"
                        >
                          Produzir →
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
