"use client";

import React, { useState } from "react";
import { MessageSquare, Plus, Trash2 } from "lucide-react";
import { FORMAT_PRESETS, type CopywriterThreadItem } from "./types";

interface ThreadSidebarProps {
  threads: CopywriterThreadItem[];
  activeThreadId: number | null;
  loading: boolean;
  onSelectThread: (threadId: number) => void;
  onCreateThread: (payload: {
    title: string;
    format_focus: string;
    campaign_goal: string;
  }) => Promise<void>;
  onDeleteThread: (threadId: number) => Promise<void>;
}

export function ThreadSidebar({
  threads,
  activeThreadId,
  loading,
  onSelectThread,
  onCreateThread,
  onDeleteThread,
}: ThreadSidebarProps) {
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState("");
  const [formatFocus, setFormatFocus] = useState("reels");
  const [goal, setGoal] = useState("");
  const [creating, setCreating] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || creating) return;
    setCreating(true);
    try {
      await onCreateThread({
        title: title.trim(),
        format_focus: formatFocus,
        campaign_goal: goal.trim(),
      });
      setTitle("");
      setGoal("");
      setShowForm(false);
    } finally {
      setCreating(false);
    }
  };

  return (
    <aside className="mz-stage p-4 flex flex-col gap-3 h-full min-h-[540px]">
      <div className="flex items-center justify-between gap-2 pb-3 border-b border-[var(--mz-rule)]">
        <div>
          <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
            Conversas do Cliente
          </span>
          <p className="text-xs font-bold text-[var(--mz-text)]">
            {threads.length} {threads.length === 1 ? "campanha" : "campanhas"}
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowForm((prev) => !prev)}
          className="mz-btn-primary px-3 py-1.5 text-[11px] font-bold inline-flex items-center gap-1"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Nova Peça</span>
        </button>
      </div>

      {showForm && (
        <form
          onSubmit={handleSubmit}
          className="p-3 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2.5"
        >
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Ex.: Campanha Avaliação Q2"
            required
            className="w-full px-3 py-2 rounded-xl bg-white border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[#C7A86F]"
          />
          <select
            value={formatFocus}
            onChange={(e) => setFormatFocus(e.target.value)}
            className="w-full px-3 py-2 rounded-xl bg-white border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[#C7A86F]"
          >
            {FORMAT_PRESETS.map((f) => (
              <option key={f.id} value={f.id}>
                {f.label}
              </option>
            ))}
          </select>
          <input
            type="text"
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            placeholder="Objetivo (opcional)"
            className="w-full px-3 py-2 rounded-xl bg-white border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] focus:outline-none focus:border-[#C7A86F]"
          />
          <div className="flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={() => setShowForm(false)}
              className="px-2.5 py-1.5 text-[11px] font-semibold text-[var(--mz-muted)]"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={creating}
              className="mz-btn-primary px-3 py-1.5 text-[11px] font-bold disabled:opacity-60"
            >
              {creating ? "Criando..." : "Criar Thread"}
            </button>
          </div>
        </form>
      )}

      <div className="flex-1 overflow-y-auto space-y-2 pr-1">
        {loading ? (
          <p className="text-xs text-[var(--mz-muted)] p-3">Carregando conversas...</p>
        ) : threads.length === 0 ? (
          <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-dashed border-[var(--mz-rule)] text-xs text-[var(--mz-muted)] leading-relaxed">
            Nenhuma conversa criada para este cliente ainda. Clique em <strong>Nova Peça</strong> ou
            envie um pedido direto no chat ao lado.
          </div>
        ) : (
          threads.map((t) => {
            const active = t.id === activeThreadId;
            return (
              <div
                key={t.id}
                className={`group rounded-2xl border transition-all ${
                  active
                    ? "bg-[#131E34] text-[#EFEBE0] border-[#C7A86F]"
                    : "bg-white/70 text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[#C7A86F]"
                }`}
              >
                <div className="flex items-start justify-between gap-2 p-3">
                  <button
                    type="button"
                    onClick={() => onSelectThread(t.id)}
                    className="text-left flex-1 min-w-0 space-y-1"
                  >
                    <div className="flex items-center gap-1.5">
                      <MessageSquare
                        className={`w-3.5 h-3.5 shrink-0 ${
                          active ? "text-[#C7A86F]" : "text-[var(--mz-gold-text)]"
                        }`}
                      />
                      <span className="text-xs font-bold truncate">{t.title}</span>
                    </div>
                    <div className="flex items-center gap-2 text-[10px] font-mono uppercase">
                      <span
                        className={`px-1.5 py-0.5 rounded ${
                          active
                            ? "bg-[#C7A86F]/20 text-[#C7A86F]"
                            : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                        }`}
                      >
                        {t.format_focus}
                      </span>
                      <span className={active ? "text-[#EFEBE0]/70" : "text-[var(--mz-muted)]"}>
                        {t.message_count} msgs
                      </span>
                    </div>
                    {t.preview && (
                      <p
                        className={`text-[11px] line-clamp-2 leading-snug ${
                          active ? "text-[#EFEBE0]/80" : "text-[var(--mz-muted)]"
                        }`}
                      >
                        {t.preview}
                      </p>
                    )}
                  </button>

                  <button
                    type="button"
                    aria-label={`Excluir conversa ${t.title}`}
                    onClick={() => onDeleteThread(t.id)}
                    className={`p-1 rounded-lg opacity-60 hover:opacity-100 transition ${
                      active ? "text-[#EFEBE0]" : "text-[var(--mz-muted)]"
                    }`}
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
}
