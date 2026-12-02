"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AlertTriangle, Check, Edit3, RefreshCw, ShieldAlert, ShieldCheck, Sparkles, X } from "lucide-react";

export interface PrismaSuggestionItem {
  id: number;
  study_id: number;
  field: string;
  field_label: string;
  current_value: string | null;
  proposed_value: string;
  final_value: string | null;
  rationale: string | null;
  claim_ids: string[];
  evidence_codes: string[];
  confidence: number;
  red_team_status?: "survived" | "challenged" | "hypothesis_untested" | "pending";
  status: "pending" | "accepted" | "edited" | "rejected";
}

interface PrismaMemoryState {
  status: string;
  study_id: number | null;
  confidence: number;
  last_study_at: string | null;
  stale: boolean;
  stale_changed_fields?: string[];
  pending_suggestions: number;
}

interface PrismaSuggestionsBannerProps {
  onUpdated?: () => void;
}

export function PrismaSuggestionsBanner({ onUpdated }: PrismaSuggestionsBannerProps) {
  const [items, setItems] = useState<PrismaSuggestionItem[]>([]);
  const [prismaState, setPrismaState] = useState<PrismaMemoryState | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editDraft, setEditDraft] = useState<string>("");
  const [busyId, setBusyId] = useState<number | null>(null);
  const [launchingDelta, setLaunchingDelta] = useState<boolean>(false);
  const [deltaFeedback, setDeltaFeedback] = useState<string | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getToken = () => {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
  };

  const loadSuggestions = useCallback(async () => {
    const token = getToken();
    if (!token) return;
    try {
      const res = await fetch(`${API_URL}/api/business-memory/prisma-suggestions?status=pending`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const data = await res.json();
        setItems(Array.isArray(data.items) ? data.items : []);
        setPrismaState(data.prisma || null);
      }
    } catch {
      // silencioso
    }
  }, [API_URL]);

  useEffect(() => {
    loadSuggestions();
  }, [loadSuggestions]);

  const handleDecision = async (id: number, action: "accept" | "edit" | "reject") => {
    const token = getToken();
    if (!token) return;
    setBusyId(id);
    try {
      const endpoint = `${API_URL}/api/business-memory/prisma-suggestions/${id}/${action}`;
      const res = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: action === "edit" ? JSON.stringify({ edited_value: editDraft }) : undefined,
      });
      if (res.ok) {
        setEditingId(null);
        setEditDraft("");
        await loadSuggestions();
        if (onUpdated) onUpdated();
      }
    } finally {
      setBusyId(null);
    }
  };

  const handleLaunchDelta = async () => {
    const token = getToken();
    if (!token) return;
    setLaunchingDelta(true);
    setDeltaFeedback(null);
    try {
      const res = await fetch(`${API_URL}/api/prisma/studies/delta`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ run_inline: false }),
      });
      if (res.ok) {
        setDeltaFeedback("Estudo Delta iniciado na fila! Reaproveitando sinais Silver e atualizando novos campos.");
        await loadSuggestions();
        if (onUpdated) onUpdated();
      } else {
        setDeltaFeedback("Não foi possível disparar o Estudo Delta neste momento.");
      }
    } finally {
      setLaunchingDelta(false);
    }
  };

  if (!items.length && !prismaState?.stale && !deltaFeedback) {
    return null;
  }

  return (
    <div className="mz-stage p-4 sm:p-5 rounded-2xl border border-[var(--mz-gold)]/35 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className="w-7 h-7 rounded-xl bg-[var(--mz-action-bg)] text-[var(--mz-action-accent)] flex items-center justify-center shrink-0">
            <Sparkles className="w-3.5 h-3.5" />
          </span>
          <div>
            <h3 className="text-xs font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
              O PRISMA Descobriu · Propostas para Meu Negócio
            </h3>
            <p className="text-xs text-[var(--mz-muted)]">
              O PRISMA nunca sobrescreve seus dados declarados. Aceite, ajuste ou recuse cada descoberta.
            </p>
          </div>
        </div>
        {prismaState?.stale && (
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-semibold bg-amber-500/15 text-amber-600 border border-amber-500/30">
              <AlertTriangle className="w-3.5 h-3.5" />
              Estudo defasado ({prismaState.stale_changed_fields?.length ? prismaState.stale_changed_fields.join(", ") : "dados alterados"})
            </span>
            <button
              type="button"
              disabled={launchingDelta}
              onClick={handleLaunchDelta}
              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] cursor-pointer disabled:opacity-50"
            >
              <RefreshCw className={`w-3 h-3 ${launchingDelta ? "animate-spin" : ""}`} />
              <span>{launchingDelta ? "Disparando Delta..." : "Rodar Estudo Delta"}</span>
            </button>
          </div>
        )}
      </div>

      {deltaFeedback && (
        <div className="text-xs font-medium text-emerald-600 bg-emerald-500/10 border border-emerald-500/25 rounded-xl px-3 py-2">
          {deltaFeedback}
        </div>
      )}

      {items.length > 0 && (
        <div className="grid gap-3 md:grid-cols-2">
          {items.map((sug) => {
            const isEditing = editingId === sug.id;
            const isBusy = busyId === sug.id;
            return (
              <div
                key={sug.id}
                className="rounded-xl border border-[var(--mz-rule)] bg-[var(--mz-surface-solid)] p-3.5 space-y-2.5 flex flex-col justify-between"
              >
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <span className="text-xs font-bold text-[var(--mz-text)]">{sug.field_label}</span>
                    <div className="flex items-center gap-1.5 text-[10px] font-mono flex-wrap">
                      <span className="px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 font-bold">
                        Confiança {Math.round((sug.confidence || 0.5) * 100)}%
                      </span>
                      {sug.red_team_status === "survived" && (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 border border-emerald-500/30 font-bold">
                          <ShieldCheck className="w-2.5 h-2.5" /> Red Team: Sobreviveu
                        </span>
                      )}
                      {sug.red_team_status === "challenged" && (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-600 border border-amber-500/30 font-bold">
                          <ShieldAlert className="w-2.5 h-2.5" /> Red Team: Contestado
                        </span>
                      )}
                      {sug.claim_ids?.length > 0 && (
                        <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-muted)] border border-[var(--mz-rule)]">
                          {sug.claim_ids.join(", ")}
                        </span>
                      )}
                    </div>
                  </div>

                  {isEditing ? (
                    <textarea
                      rows={3}
                      value={editDraft}
                      onChange={(e) => setEditDraft(e.target.value)}
                      className="w-full rounded-lg border border-[var(--mz-gold)] bg-[var(--mz-subtle)] p-2 text-xs text-[var(--mz-text)] focus:outline-none"
                    />
                  ) : (
                    <p className="text-xs text-[var(--mz-text)] leading-relaxed font-medium">
                      “{sug.proposed_value}”
                    </p>
                  )}

                  {sug.rationale && (
                    <p className="text-[11px] text-[var(--mz-muted)] leading-snug">{sug.rationale}</p>
                  )}
                </div>

                <div className="flex items-center gap-2 pt-1.5 border-t border-[var(--mz-rule-subtle)]">
                  {isEditing ? (
                    <>
                      <button
                        type="button"
                        disabled={isBusy || !editDraft.trim()}
                        onClick={() => handleDecision(sug.id, "edit")}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-bold bg-emerald-600 text-white cursor-pointer disabled:opacity-50"
                      >
                        <Check className="w-3 h-3" />
                        Salvar Edição
                      </button>
                      <button
                        type="button"
                        onClick={() => setEditingId(null)}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-[11px] text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
                      >
                        Cancelar
                      </button>
                    </>
                  ) : (
                    <>
                      <button
                        type="button"
                        disabled={isBusy}
                        onClick={() => handleDecision(sug.id, "accept")}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-bold bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] cursor-pointer disabled:opacity-50"
                      >
                        <Check className="w-3 h-3 text-[var(--mz-action-accent)]" />
                        Aceitar
                      </button>
                      <button
                        type="button"
                        disabled={isBusy}
                        onClick={() => {
                          setEditingId(sug.id);
                          setEditDraft(sug.proposed_value);
                        }}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-[var(--mz-rule)] text-[var(--mz-text)] hover:border-[var(--mz-gold)] cursor-pointer"
                      >
                        <Edit3 className="w-3 h-3" />
                        Editar
                      </button>
                      <button
                        type="button"
                        disabled={isBusy}
                        onClick={() => handleDecision(sug.id, "reject")}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-[11px] text-[var(--mz-muted)] hover:text-rose-500 cursor-pointer ml-auto"
                      >
                        <X className="w-3 h-3" />
                        Recusar
                      </button>
                    </>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
