"use client";

import React, { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import {
  KanbanSquare,
  List,
  Calendar as CalendarIcon,
  Plus,
  Search,
  Clock,
  CheckCircle2,
  X,
  PenTool,
  ArrowRight,
  ChevronRight,
  Target,
  Layers,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "@/components/dashboard/marco-zero/api";

export type CanonicalStatus =
  | "inbox"
  | "ready"
  | "in_progress"
  | "waiting"
  | "completed";

export interface ProjectTask {
  id: number;
  code?: string;
  area: string;
  week: number;
  month: number;
  title: string;
  why_it_matters: string;
  summary?: string;
  status: CanonicalStatus;
  raw_status: string;
  priority: "low" | "normal" | "high" | "critical";
  estimated_minutes: number;
  instructions: string[];
  checklist_state: number[];
  resource?: { title?: string; body?: string };
  success_criteria: string;
  expected_result?: string;
  due_at?: string | null;
  completed_at?: string | null;
  evidence_url?: string | null;
  completion_note?: string | null;
}

const COLUMNS: { id: CanonicalStatus; roman: string; label: string; desc: string }[] = [
  { id: "inbox", roman: "I", label: "Caixa de Entrada", desc: "Ideias e Rascunhos" },
  { id: "ready", roman: "II", label: "Próximas", desc: "Prontas para Iniciar" },
  { id: "in_progress", roman: "III", label: "Em Andamento", desc: "Em Produção" },
  { id: "waiting", roman: "IV", label: "Aguardando", desc: "Revisão ou Aprovação" },
  { id: "completed", roman: "V", label: "Concluídas", desc: "Finalizadas e Salvas" },
];

export default function ProjetosPage() {
  const { activeTenantId } = useActiveClient();
  const [viewMode, setViewMode] = useState<"kanban" | "list" | "calendar">("kanban");
  const [searchQuery, setSearchQuery] = useState("");
  const [tasks, setTasks] = useState<ProjectTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [showNewModal, setShowNewModal] = useState(false);
  const [selectedTask, setSelectedTask] = useState<ProjectTask | null>(null);

  // Form de Nova Tarefa
  const [newTitle, setNewTitle] = useState("");
  const [newWhy, setNewWhy] = useState("");
  const [newMinutes, setNewMinutes] = useState(20);
  const [newPriority, setNewPriority] = useState<"low" | "normal" | "high" | "critical">("normal");
  const [newStatus, setNewStatus] = useState<CanonicalStatus>("ready");
  const [newInstructions, setNewInstructions] = useState("");
  const [creating, setCreating] = useState(false);

  // Form de Conclusão no Modal
  const [completionNote, setCompletionNote] = useState("");
  const [submittingComplete, setSubmittingComplete] = useState(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getHeaders = (): Record<string, string> => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    return {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };
  };

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    const tenantAmp = activeTenantId ? `&tenant_id=${activeTenantId}` : "";
    try {
      const data = await apiFetch<{ tasks?: ProjectTask[] }>(
        `/api/projects/tasks?view=list${tenantAmp}`
      );
      const list = Array.isArray(data?.tasks) ? data.tasks : [];
      setTasks(list);
    } catch (err: any) {
      setLoadError(err?.message || "Não foi possível carregar as tarefas.");
    } finally {
      setLoading(false);
    }
  }, [activeTenantId]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  const moveTask = async (taskId: number, nextStatus: CanonicalStatus) => {
    // Atualização otimista
    setTasks((prev) =>
      prev.map((t) => (t.id === taskId ? { ...t, status: nextStatus } : t))
    );
    if (selectedTask && selectedTask.id === taskId) {
      setSelectedTask((prev) => (prev ? { ...prev, status: nextStatus } : null));
    }

    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    try {
      await apiFetch(`/api/projects/tasks/${taskId}${tenantQuery}`, {
        method: "PATCH",
        body: JSON.stringify({ status: nextStatus }),
      });
      fetchTasks();
    } catch {
      fetchTasks();
    }
  };

  const toggleChecklistItem = async (taskId: number, stepIndex: number) => {
    const task = tasks.find((t) => t.id === taskId);
    if (!task) return;

    const currentChecklist = Array.isArray(task.checklist_state) ? [...task.checklist_state] : [];
    const exists = currentChecklist.includes(stepIndex);
    const updated = exists
      ? currentChecklist.filter((i) => i !== stepIndex)
      : [...currentChecklist, stepIndex];

    setTasks((prev) =>
      prev.map((t) => (t.id === taskId ? { ...t, checklist_state: updated } : t))
    );
    if (selectedTask && selectedTask.id === taskId) {
      setSelectedTask((prev) => (prev ? { ...prev, checklist_state: updated } : null));
    }

    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    try {
      await apiFetch(`/api/projects/tasks/${taskId}${tenantQuery}`, {
        method: "PATCH",
        body: JSON.stringify({ checklist_state: updated }),
      });
    } catch {
      // ignora erro silencioso
    }
  };

  const handleCompleteTask = async (taskId: number) => {
    setSubmittingComplete(true);
    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    try {
      await apiFetch(`/api/projects/tasks/${taskId}/complete${tenantQuery}`, {
        method: "POST",
        body: JSON.stringify({
          completion_note: completionNote.trim() || "Missão concluída com verificação no Kanban.",
        }),
      });
      setCompletionNote("");
      setSelectedTask(null);
      fetchTasks();
    } catch {
      // fallback
    } finally {
      setSubmittingComplete(false);
    }
  };

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    setCreating(true);

    const steps = newInstructions
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);

    const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
    try {
      await apiFetch(`/api/projects/tasks${tenantQuery}`, {
        method: "POST",
        body: JSON.stringify({
          title: newTitle.trim(),
          why_it_matters: newWhy.trim(),
          priority: newPriority,
          estimated_minutes: Number(newMinutes) || 20,
          status: newStatus,
          instructions: steps.length > 0 ? steps : ["Executar ação planejada.", "Registrar resultado."],
          success_criteria: "Ação concluída e registrada com sucesso.",
        }),
      });

      setNewTitle("");
      setNewWhy("");
      setNewInstructions("");
      setShowNewModal(false);
      fetchTasks();
    } catch {
      // fallback
    } finally {
      setCreating(false);
    }
  };

  const filteredTasks = tasks.filter((t) => {
    const q = searchQuery.toLowerCase();
    return (
      t.title.toLowerCase().includes(q) ||
      (t.area && t.area.toLowerCase().includes(q)) ||
      (t.why_it_matters && t.why_it_matters.toLowerCase().includes(q))
    );
  });

  const totalDone = tasks.filter((t) => t.status === "completed").length;

  return (
    <div className="space-y-7 animate-fade-in-up">
      {loadError && (
        <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-xs text-rose-200 flex items-center justify-between gap-3">
          <span>{loadError}</span>
          <button
            type="button"
            onClick={fetchTasks}
            className="px-3 py-1 rounded-full bg-rose-500/20 hover:bg-rose-500/30 font-semibold cursor-pointer"
          >
            Tentar novamente
          </button>
        </div>
      )}
      {/* PALCO SUPERIOR: Título + Alternador + Segmented View + Nova Tarefa */}
      <div className="mz-stage p-6 sm:p-8 flex flex-col xl:flex-row xl:items-center justify-between gap-6">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-3.5">
            <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
              Calendário de Conteúdo
            </h1>

            <div className="inline-flex items-center p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="px-3.5 py-1.5 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] text-xs font-bold flex items-center gap-1.5 shadow-xs">
                <KanbanSquare className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                Quadro de Tarefas
              </span>
              <Link
                href="/dashboard/meu-negocio"
                className="px-3.5 py-1.5 rounded-full text-xs font-semibold text-[var(--mz-muted)] hover:text-[var(--mz-text)] flex items-center gap-1.5 transition-colors"
              >
                <Layers className="w-3.5 h-3.5" />
                Plano de 12 Meses
              </Link>
            </div>
          </div>

          <p className="text-xs sm:text-sm text-[var(--mz-muted)]">
            Tarefas e conteúdos sincronizados com o Plano de Ação e o Estúdio de Conteúdo.
          </p>
        </div>

        {/* Segmented Control + Nova Tarefa */}
        <div className="flex flex-wrap items-center gap-3.5 shrink-0">
          <div className="inline-flex items-center p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
            {(
              [
                { id: "kanban", label: "Quadro", icon: KanbanSquare },
                { id: "list", label: "Lista", icon: List },
                { id: "calendar", label: "Calendário", icon: CalendarIcon },
              ] as const
            ).map((v) => {
              const Icon = v.icon;
              const active = viewMode === v.id;
              return (
                <button
                  key={v.id}
                  type="button"
                  onClick={() => setViewMode(v.id)}
                  className={`relative z-10 px-4 py-1.5 rounded-full flex items-center gap-1.5 text-xs font-semibold transition-colors cursor-pointer ${
                    active ? "text-[var(--mz-action-text)]" : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                  }`}
                >
                  {active && (
                    <motion.span
                      layoutId="projects-view-segmented"
                      transition={{ type: "spring", stiffness: 450, damping: 34 }}
                      className="absolute inset-0 rounded-full bg-[var(--mz-action-bg)] shadow-xs -z-10"
                    />
                  )}
                  <Icon
                    className={`w-3.5 h-3.5 ${
                      active ? "text-[var(--mz-action-accent)]" : "text-[var(--mz-gold-text)]"
                    }`}
                  />
                  <span>{v.label}</span>
                </button>
              );
            })}
          </div>

          <button
            type="button"
            onClick={() => setShowNewModal(true)}
            className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer"
          >
            <Plus className="w-4 h-4 text-[var(--mz-action-accent)]" /> Nova Tarefa
          </button>
        </div>
      </div>

      {/* PALCO PRINCIPAL */}
      <div className="mz-stage p-6 sm:p-8 space-y-6">
        {/* Barra de Busca + Contadores */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-[var(--mz-rule)]">
          <div className="relative flex-1 max-w-md">
            <Search className="w-4 h-4 text-[var(--mz-muted)] absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Buscar tarefas por título, área ou objetivo..."
              className="w-full rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] pl-10 pr-4 py-2 text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)]"
            />
          </div>

          <div className="flex items-center gap-6 text-xs tabular-nums">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mr-2">
                Total
              </span>
              <strong className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                {tasks.length}
              </strong>
            </div>
            <div className="h-4 w-[1px] bg-[var(--mz-rule)]" />
            <div>
              <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] mr-2">
                Concluídas
              </span>
              <strong className="font-abhaya text-2xl font-bold text-[var(--mz-gold-text)]">
                {totalDone}
              </strong>
            </div>
          </div>
        </div>

        {/* VISÃO KANBAN COM 5 COLUNAS CANÔNICAS */}
        {viewMode === "kanban" && (
          <div className="grid grid-cols-1 md:grid-cols-3 xl:grid-cols-5 divide-y md:divide-y-0 md:divide-x divide-[var(--mz-rule)]">
            {COLUMNS.map((col, colIdx) => {
              const colTasks = filteredTasks.filter((t) => t.status === col.id);
              return (
                <div
                  key={col.id}
                  className={`py-4 md:py-0 flex flex-col min-h-[460px] ${
                    colIdx === 0
                      ? "md:pr-4"
                      : colIdx === COLUMNS.length - 1
                      ? "md:pl-4"
                      : "md:px-4"
                  }`}
                >
                  <div className="pb-3 mb-3 border-b border-[var(--mz-rule)] flex items-center justify-between gap-2">
                    <div>
                      <div className="flex items-baseline gap-1.5">
                        <span className="font-abhaya italic text-sm font-bold text-[var(--mz-gold-text)]">
                          {col.roman}.
                        </span>
                        <h3 className="font-abhaya text-lg font-bold text-[var(--mz-text)]">
                          {col.label}
                        </h3>
                      </div>
                      <p className="text-[10px] text-[var(--mz-muted)]">{col.desc}</p>
                    </div>
                    <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[11px] font-bold text-[var(--mz-muted)] tabular-nums">
                      {colTasks.length}
                    </span>
                  </div>

                  <div className="space-y-3 flex-1">
                    {colTasks.length === 0 ? (
                      <div className="py-10 px-2 text-center">
                        <p className="text-xs text-[var(--mz-muted)]">Nenhuma tarefa nesta coluna.</p>
                      </div>
                    ) : (
                      colTasks.map((task) => {
                        const nextColIdx = COLUMNS.findIndex((c) => c.id === task.status) + 1;
                        const nextCol = COLUMNS[nextColIdx];

                        return (
                          <article
                            key={task.id}
                            onClick={() => setSelectedTask(task)}
                            className="rounded-2xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)] p-4 cursor-pointer hover:border-[var(--mz-gold)] transition-all group shadow-xs hover:shadow-md"
                          >
                            <div className="flex items-center justify-between gap-2 mb-2">
                              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                                {task.area} · Mês {task.month}
                              </span>
                              {task.priority === "high" || task.priority === "critical" ? (
                                <span className="w-2 h-2 rounded-full bg-[#B83B32]" title="Alta Prioridade" />
                              ) : null}
                            </div>

                            <h4 className="font-abhaya text-base font-bold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] transition-colors leading-snug">
                              {task.title}
                            </h4>

                            {task.why_it_matters && (
                              <p className="mt-1 text-xs text-[var(--mz-muted)] line-clamp-2 leading-relaxed">
                                {task.why_it_matters}
                              </p>
                            )}

                            {/* Checklist mini preview */}
                            {task.instructions && task.instructions.length > 0 && (
                              <div className="mt-3 flex items-center gap-2 text-[11px] text-[var(--mz-muted)]">
                                <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                                <span>
                                  {task.checklist_state?.length || 0} de {task.instructions.length} passos
                                </span>
                              </div>
                            )}

                            <div
                              className="mt-3.5 pt-3 border-t border-[var(--mz-rule)] flex items-center justify-between gap-2"
                              onClick={(e) => e.stopPropagation()}
                            >
                              <span className="text-[11px] text-[var(--mz-muted)] flex items-center gap-1">
                                <Clock className="w-3 h-3 text-[var(--mz-gold-text)]" />
                                {task.estimated_minutes} min
                              </span>

                              <div className="flex items-center gap-2">
                                {nextCol && task.status !== "completed" && (
                                  <button
                                    type="button"
                                    onClick={() => moveTask(task.id, nextCol.id)}
                                    className="inline-flex items-center gap-0.5 text-[11px] font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] cursor-pointer"
                                    title={`Avançar para ${nextCol.label}`}
                                  >
                                    Avançar <ChevronRight className="w-3 h-3" />
                                  </button>
                                )}
                              </div>
                            </div>
                          </article>
                        );
                      })
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* VISÃO LISTA */}
        {viewMode === "list" && (
          <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
            {filteredTasks.length === 0 ? (
              <div className="py-12 px-4 text-center">
                <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">Nenhuma tarefa encontrada</p>
              </div>
            ) : (
              filteredTasks.map((task) => (
                <div
                  key={task.id}
                  onClick={() => setSelectedTask(task)}
                  className="py-4 px-3 flex flex-col sm:flex-row sm:items-center justify-between gap-4 mz-row-hover cursor-pointer group"
                >
                  <div className="min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                        {task.area} · Mês {task.month} · Sem. {task.week}
                      </span>
                      <span className="text-[11px] text-[var(--mz-muted)]">· {task.estimated_minutes} min</span>
                    </div>
                    <h4 className="font-abhaya text-xl font-bold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] transition-colors">
                      {task.title}
                    </h4>
                    {task.why_it_matters && (
                      <p className="text-xs text-[var(--mz-muted)] line-clamp-1 mt-0.5">
                        {task.why_it_matters}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center gap-3 shrink-0" onClick={(e) => e.stopPropagation()}>
                    <select
                      value={task.status}
                      onChange={(e) => moveTask(task.id, e.target.value as CanonicalStatus)}
                      className="rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3 py-1.5 text-xs font-semibold text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                    >
                      {COLUMNS.map((c) => (
                        <option key={c.id} value={c.id} className="bg-[var(--mz-elevated)] text-[var(--mz-text)]">
                          {c.label}
                        </option>
                      ))}
                    </select>

                    <button
                      type="button"
                      onClick={() => setSelectedTask(task)}
                      className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold"
                    >
                      Detalhes
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* VISÃO CALENDÁRIO */}
        {viewMode === "calendar" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-[var(--mz-rule)]">
            {[
              { label: "Mês 1 (Fundação)", month: 1 },
              { label: "Mês 2 (Posicionamento)", month: 2 },
              { label: "Mês 3 (Sistema Editorial)", month: 3 },
              { label: "Meses Seguintes", month: 4 },
            ].map((slot, sIdx) => {
              const slotTasks = filteredTasks.filter((t) =>
                slot.month === 4 ? t.month >= 4 : t.month === slot.month
              );

              return (
                <div
                  key={slot.label}
                  className={`py-4 sm:py-0 ${
                    sIdx === 0 ? "sm:pr-5" : sIdx === 3 ? "sm:pl-5" : "sm:px-5"
                  }`}
                >
                  <div className="pb-3 mb-3 border-b border-[var(--mz-rule)] flex items-center justify-between">
                    <h3 className="font-abhaya text-lg font-bold text-[var(--mz-text)]">{slot.label}</h3>
                    <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[11px] font-bold text-[var(--mz-gold-text)]">
                      {slotTasks.length}
                    </span>
                  </div>

                  <div className="space-y-2.5">
                    {slotTasks.length === 0 ? (
                      <p className="text-xs text-[var(--mz-muted)] py-6">Sem missões alocadas.</p>
                    ) : (
                      slotTasks.map((t) => (
                        <div
                          key={t.id}
                          onClick={() => setSelectedTask(t)}
                          className="p-3 rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)] cursor-pointer group hover:border-[var(--mz-gold)]"
                        >
                          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                            Semana {t.week} · {t.area}
                          </span>
                          <p className="font-abhaya text-base font-bold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] mt-0.5 leading-snug">
                            {t.title}
                          </p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* MODAL DETALHADO DO CARD COM CHECKLIST & CONTEXTO DE MARKETING */}
      <AnimatePresence>
        {selectedTask && (
          <div className="fixed inset-0 z-50 bg-[#090909]/60 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              className="w-full max-w-2xl mz-stage p-7 space-y-6 max-h-[90vh] overflow-y-auto custom-scrollbar"
            >
              <div className="flex items-start justify-between gap-4 border-b border-[var(--mz-rule)] pb-4">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block mb-1">
                    {selectedTask.area} · Mês {selectedTask.month} · Semana {selectedTask.week} · {selectedTask.estimated_minutes} min
                  </span>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
                    {selectedTask.title}
                  </h3>
                </div>
                <button
                  onClick={() => setSelectedTask(null)}
                  className="w-8 h-8 rounded-full bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer shrink-0"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              {/* Por que isso importa */}
              {selectedTask.why_it_matters && (
                <div className="rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)] p-4 space-y-1">
                  <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    Por que isso importa
                  </p>
                  <p className="text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed">
                    {selectedTask.why_it_matters}
                  </p>
                </div>
              )}

              {/* Checklist Interativo */}
              {selectedTask.instructions && selectedTask.instructions.length > 0 && (
                <div className="space-y-3">
                  <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)]">
                    Passo a Passo da Tarefa
                  </p>
                  <div className="space-y-2">
                    {selectedTask.instructions.map((step, sIdx) => {
                      const isChecked = selectedTask.checklist_state?.includes(sIdx);
                      return (
                        <label
                          key={sIdx}
                          className={`flex items-start gap-3 p-3 rounded-xl border transition-all cursor-pointer ${
                            isChecked
                              ? "border-[var(--mz-gold)] bg-[var(--mz-gold)]/10"
                              : "border-[var(--mz-rule)] bg-[var(--mz-subtle)] hover:border-[var(--mz-rule-accent)]"
                          }`}
                        >
                          <input
                            type="checkbox"
                            checked={isChecked || false}
                            onChange={() => toggleChecklistItem(selectedTask.id, sIdx)}
                            className="mt-0.5 h-4 w-4 rounded accent-[#C7A96F]"
                          />
                          <span
                            className={`text-xs leading-relaxed ${
                              isChecked ? "line-through text-[var(--mz-muted)]" : "text-[var(--mz-text)]"
                            }`}
                          >
                            {step}
                          </span>
                        </label>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Critério de Conclusão */}
              {selectedTask.success_criteria && (
                <div className="rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-subtle)] p-3.5 flex items-start gap-3">
                  <Target className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      Critério de Conclusão Observável
                    </p>
                    <p className="text-xs text-[var(--mz-text)] mt-0.5">
                      {selectedTask.success_criteria}
                    </p>
                  </div>
                </div>
              )}

              {/* Status Selector */}
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-2.5">
                  Mover no Quadro
                </p>
                <div className="flex flex-wrap gap-2">
                  {COLUMNS.map((c) => (
                    <button
                      key={c.id}
                      type="button"
                      onClick={() => moveTask(selectedTask.id, c.id)}
                      className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                        selectedTask.status === c.id ? "mz-btn-primary" : "mz-btn-secondary"
                      }`}
                    >
                      {c.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Registro de Conclusão */}
              {selectedTask.status !== "completed" && (
                <div className="pt-4 border-t border-[var(--mz-rule)] space-y-3">
                  <label className="block text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)]">
                    Evidência / Nota de Conclusão (Opcional)
                  </label>
                  <textarea
                    rows={2}
                    value={completionNote}
                    onChange={(e) => setCompletionNote(e.target.value)}
                    placeholder="Descreva o que foi publicado, link ou evidência de conclusão..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                  <div className="flex justify-end gap-3">
                    <Link
                      href={`/dashboard/conteudo?pauta=${encodeURIComponent(selectedTask.title)}`}
                      className="mz-btn-secondary inline-flex items-center gap-2 px-4 py-2 text-xs font-bold"
                    >
                      <PenTool className="w-3.5 h-3.5" /> Abrir no Estúdio
                    </Link>
                    <button
                      type="button"
                      disabled={submittingComplete}
                      onClick={() => handleCompleteTask(selectedTask.id)}
                      className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2 text-xs font-bold cursor-pointer disabled:opacity-50"
                    >
                      <CheckCircle2 className="w-4 h-4 text-[var(--mz-action-accent)]" />
                      {submittingComplete ? "Concluindo..." : "Concluir Tarefa e Salvar Entrega"}
                    </button>
                  </div>
                </div>
              )}
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* MODAL: NOVA TAREFA PERSONALIZADA */}
      <AnimatePresence>
        {showNewModal && (
          <div className="fixed inset-0 z-50 bg-[#090909]/60 backdrop-blur-md flex items-center justify-center p-4">
            <motion.form
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              onSubmit={handleCreateTask}
              className="w-full max-w-lg mz-stage p-7 space-y-5"
            >
              <div className="flex items-center justify-between border-b border-[var(--mz-rule)] pb-4">
                <div className="flex items-center gap-2.5">
                  <Target className="w-5 h-5 text-[var(--mz-gold-text)]" />
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
                    Nova Tarefa Estratégica
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() => setShowNewModal(false)}
                  className="w-8 h-8 rounded-full bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                    Título da Tarefa / Ação *
                  </label>
                  <input
                    type="text"
                    required
                    value={newTitle}
                    onChange={(e) => setNewTitle(e.target.value)}
                    placeholder="Ex: Entrevistar 3 clientes sobre a principal dúvida..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-2.5 text-sm text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                    Por que isso importa (Contexto de Negócio)
                  </label>
                  <textarea
                    rows={2}
                    value={newWhy}
                    onChange={(e) => setNewWhy(e.target.value)}
                    placeholder="Explique o objetivo comercial ou a hipótese que esta tarefa coloca em contato com a realidade..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                      Tempo Estimado (minutos)
                    </label>
                    <input
                      type="number"
                      value={newMinutes}
                      onChange={(e) => setNewMinutes(Number(e.target.value))}
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2 text-xs font-semibold text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                    />
                  </div>

                  <div>
                    <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                      Coluna Inicial
                    </label>
                    <select
                      value={newStatus}
                      onChange={(e) => setNewStatus(e.target.value as CanonicalStatus)}
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2 text-xs font-semibold text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                    >
                      <option value="inbox">Caixa de Entrada</option>
                      <option value="ready">Próximas</option>
                      <option value="in_progress">Em Andamento</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                    Passos / Instruções (um por linha)
                  </label>
                  <textarea
                    rows={3}
                    value={newInstructions}
                    onChange={(e) => setNewInstructions(e.target.value)}
                    placeholder="Passo 1&#10;Passo 2&#10;Passo 3..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-3 border-t border-[var(--mz-rule)]">
                <button
                  type="button"
                  onClick={() => setShowNewModal(false)}
                  className="mz-btn-secondary px-5 py-2.5 text-xs font-semibold cursor-pointer"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={creating}
                  className="mz-btn-primary px-6 py-2.5 text-xs font-bold cursor-pointer disabled:opacity-50"
                >
                  {creating ? "Criando..." : "Criar Tarefa"}
                </button>
              </div>
            </motion.form>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
