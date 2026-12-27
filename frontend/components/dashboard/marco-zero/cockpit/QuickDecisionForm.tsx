"use client";

import React, { useState } from "react";
import { apiFetch } from "../api";

interface QuickDecisionFormProps {
  tenantId: number | null;
  onCancel: () => void;
  onCreated: () => Promise<void>;
}

export function QuickDecisionForm({
  tenantId,
  onCancel,
  onCreated,
}: QuickDecisionFormProps) {
  const [title, setTitle] = useState("");
  const [objective, setObjective] = useState("");
  const [rationale, setRationale] = useState("");
  const [successCriteria, setSuccessCriteria] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tenantId) {
      setFormError("Selecione uma marca ativa antes de registrar a decisão.");
      return;
    }
    if (!title.trim() || !objective.trim() || !rationale.trim() || !successCriteria.trim()) {
      setFormError("Preencha título, objetivo, justificativa e critério de sucesso.");
      return;
    }

    setSubmitting(true);
    setFormError(null);
    try {
      await apiFetch(`/api/decisions?tenant_id=${tenantId}`, {
        method: "POST",
        body: JSON.stringify({
          title: title.trim(),
          objective: objective.trim(),
          rationale: rationale.trim(),
          success_criteria: successCriteria.trim(),
        }),
      });
      setTitle("");
      setObjective("");
      setRationale("");
      setSuccessCriteria("");
      await onCreated();
    } catch (err: any) {
      setFormError(err?.message || "Não foi possível registrar a decisão agora.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="mb-6 p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/35 space-y-3.5"
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
          Registrar Decisão Rápida
        </span>
        <span className="text-[11px] text-[var(--mz-muted)]">
          Orienta pautas e roteiros do Olavo neste ciclo
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Título da decisão (ex.: Atacar objeção de prazo com prova de obra)"
          className="px-3.5 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
        />
        <input
          type="text"
          value={objective}
          onChange={(e) => setObjective(e.target.value)}
          placeholder="Objetivo prático (ex.: Gerar 8 pedidos de diagnóstico qualificados)"
          className="px-3.5 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
        />
        <input
          type="text"
          value={rationale}
          onChange={(e) => setRationale(e.target.value)}
          placeholder="Por que agora (sinal de mercado, diagnóstico do negócio ou feedback real)"
          className="px-3.5 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
        />
        <input
          type="text"
          value={successCriteria}
          onChange={(e) => setSuccessCriteria(e.target.value)}
          placeholder="Critério de sucesso em 30 dias (ex.: 15 cliques no WhatsApp + 4 reuniões)"
          className="px-3.5 py-2.5 rounded-xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
        />
      </div>

      {formError && <p className="text-xs font-medium text-[#B83B32]">{formError}</p>}

      <div className="flex items-center justify-end gap-2 pt-1">
        <button
          type="button"
          onClick={onCancel}
          className="mz-btn-secondary px-4 py-1.5 text-xs font-semibold cursor-pointer"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={submitting}
          className="mz-btn-primary px-5 py-1.5 text-xs font-bold disabled:opacity-60 cursor-pointer"
        >
          {submitting ? "Salvando..." : "Cravar Decisão"}
        </button>
      </div>
    </form>
  );
}
