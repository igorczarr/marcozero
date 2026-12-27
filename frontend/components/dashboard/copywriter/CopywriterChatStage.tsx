"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  CalendarPlus,
  Check,
  CheckCircle2,
  Copy,
  Edit3,
  Send,
  ShieldCheck,
  SlidersHorizontal,
} from "lucide-react";
import {
  FORMAT_PRESETS,
  type CopywriterMessageItem,
  type CopywriterThreadItem,
} from "./types";

interface CopywriterChatStageProps {
  clientName: string;
  activeThread: CopywriterThreadItem | null;
  messages: CopywriterMessageItem[];
  selectedFormat: string;
  sending: boolean;
  showContextDrawer: boolean;
  onToggleContextDrawer: () => void;
  onSelectFormat: (fmt: string) => void;
  onSendMessage: (content: string) => Promise<void>;
  onSubmitFeedback: (
    messageId: number,
    verdict: "approved" | "edited",
    notes: string,
    editedCopy: string
  ) => Promise<void>;
  onSaveToCalendar: (messageId: number, scheduledDate: string) => Promise<void>;
}

const STARTER_PROMPTS = [
  "Crie um Reels derrubando a maior objeção de preço sem parecer defesa comercial.",
  "Estruture um Carrossel 50/50 provando nosso mecanismo único com base nas evidências reais.",
  "Monte uma sequência de 4 Stories para gerar conversas qualificadas no Direct hoje.",
];

export function CopywriterChatStage({
  clientName,
  activeThread,
  messages,
  selectedFormat,
  sending,
  showContextDrawer,
  onToggleContextDrawer,
  onSelectFormat,
  onSendMessage,
  onSubmitFeedback,
  onSaveToCalendar,
}: CopywriterChatStageProps) {
  const [draft, setDraft] = useState("");
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [editingMsgId, setEditingMsgId] = useState<number | null>(null);
  const [diffNotes, setDiffNotes] = useState("");
  const [editedText, setEditedText] = useState("");
  const [calendarDateByMsg, setCalendarDateByMsg] = useState<Record<number, string>>({});
  const [busyMsgId, setBusyMsgId] = useState<number | null>(null);

  const todayIso = new Date().toISOString().slice(0, 10);

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!draft.trim() || sending) return;
    const text = draft.trim();
    setDraft("");
    await onSendMessage(text);
  };

  const handleCopy = async (msg: CopywriterMessageItem) => {
    await navigator.clipboard.writeText(msg.content);
    setCopiedId(msg.id);
    setTimeout(() => setCopiedId(null), 1800);
  };

  const handleOpenEdit = (msg: CopywriterMessageItem) => {
    setEditingMsgId(msg.id);
    setDiffNotes("");
    setEditedText(msg.content);
  };

  const handleSaveEdit = async (msgId: number) => {
    setBusyMsgId(msgId);
    try {
      await onSubmitFeedback(msgId, "edited", diffNotes, editedText);
      setEditingMsgId(null);
    } finally {
      setBusyMsgId(null);
    }
  };

  return (
    <section className="mz-stage p-4 sm:p-5 flex flex-col gap-4 h-full min-h-[540px]">
      <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-[var(--mz-rule)]">
        <div className="min-w-0">
          <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
            {activeThread ? `Thread Ativa · ${activeThread.format_focus.toUpperCase()}` : "Novo Pedido Direto"}
          </span>
          <h2 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] truncate">
            {activeThread ? activeThread.title : `Copywriter · ${clientName}`}
          </h2>
        </div>

        <button
          type="button"
          onClick={onToggleContextDrawer}
          className="mz-btn-secondary px-3 py-1.5 text-xs font-bold inline-flex items-center gap-1.5"
        >
          <SlidersHorizontal className="w-3.5 h-3.5 text-[#C7A86F]" />
          <span>{showContextDrawer ? "Ocultar Contexto" : "Ver Contexto Vivo"}</span>
        </button>
      </div>

      <div
        role="tablist"
        aria-label="Formato da peça"
        className="flex flex-wrap items-center gap-1.5"
      >
        {FORMAT_PRESETS.map((fmt) => {
          const isSelected = selectedFormat === fmt.id;
          return (
            <button
              key={fmt.id}
              type="button"
              role="tab"
              aria-selected={isSelected}
              title={fmt.hint}
              onClick={() => onSelectFormat(fmt.id)}
              className={`px-3 py-1.5 rounded-full text-xs font-bold transition border ${
                isSelected
                  ? "bg-[#131E34] text-[#EFEBE0] border-[#C7A86F]"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border-[var(--mz-rule)] hover:text-[var(--mz-text)]"
              }`}
            >
              {fmt.label}
            </button>
          );
        })}
      </div>

      <div className="flex-1 overflow-y-auto space-y-4 pr-1 max-h-[560px]">
        {messages.length === 0 ? (
          <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3">
            <p className="text-xs font-bold text-[var(--mz-text)]">
              Peças geradas dentro da realidade de {clientName} (Padrão Estúdio 50/50)
            </p>
            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
              O agente já carregou o briefing do negócio, perfil do Instagram, Big Idea e memória de estilo. Escolha um
              atalho abaixo ou descreva a campanha/peça desejada:
            </p>
            <div className="grid grid-cols-1 gap-2">
              {STARTER_PROMPTS.map((sp) => (
                <button
                  key={sp}
                  type="button"
                  onClick={() => setDraft(sp)}
                  className="text-left p-2.5 rounded-xl bg-white border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] hover:border-[#C7A86F] transition"
                >
                  {sp}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => {
            if (msg.role === "user") {
              return (
                <div key={msg.id} className="flex justify-end">
                  <div className="max-w-[82%] rounded-2xl px-4 py-3 bg-[#131E34] text-[#EFEBE0] text-xs sm:text-sm leading-relaxed">
                    <span className="font-mono text-[9px] uppercase text-[#C7A86F] block mb-1">
                      Pedido · {msg.format_requested}
                    </span>
                    {msg.content}
                  </div>
                </div>
              );
            }

            const piece = msg.structured_piece || {};
            const guard = msg.guardrail_report || {};
            const blocks = Array.isArray(piece.blocks_50_50) ? piece.blocks_50_50 : [];
            const calDate = calendarDateByMsg[msg.id] || todayIso;

            return (
              <article
                key={msg.id}
                className="rounded-2xl bg-white border border-[var(--mz-rule)] p-4 sm:p-5 space-y-3.5 shadow-sm"
              >
                <div className="flex flex-wrap items-center justify-between gap-2 pb-2.5 border-b border-[var(--mz-rule)]">
                  <div>
                    <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                      {piece.format || msg.format_requested} · Entrega 50/50
                    </span>
                    <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                      {piece.title || "Peça Autoral"}
                    </h3>
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5">
                    <span
                      className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[10px] font-bold ${
                        guard.passed
                          ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                          : "bg-amber-50 text-amber-800 border border-amber-200"
                      }`}
                    >
                      <ShieldCheck className="w-3 h-3" />
                      <span>{guard.passed ? "Guardrails OK" : "Revisar Alertas"}</span>
                    </span>
                    {msg.cited_evidence_ids.map((code) => (
                      <span
                        key={code}
                        className="px-2 py-0.5 rounded-full bg-[#EFEBE0] text-[#3E2B1D] font-mono text-[10px] font-bold"
                      >
                        [{code}]
                      </span>
                    ))}
                  </div>
                </div>

                {piece.hook && (
                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border-l-4 border-[#C7A86F]">
                    <span className="font-mono text-[9px] font-bold uppercase text-[var(--mz-gold-text)] block">
                      Gancho Inicial
                    </span>
                    <p className="text-sm font-bold text-[var(--mz-text)] mt-0.5">{piece.hook}</p>
                  </div>
                )}

                <div className="space-y-2.5">
                  {blocks.map((blk, i) => {
                    const isAutoral = blk.type === "autoral";
                    return (
                      <div
                        key={`${msg.id}-blk-${i}`}
                        className={`p-3 rounded-xl text-xs leading-relaxed ${
                          isAutoral
                            ? "bg-[#EFEBE0]/70 border border-[#C7A86F] text-[#3E2B1D]"
                            : "bg-white border border-[var(--mz-rule)] text-[var(--mz-text)]"
                        }`}
                      >
                        <span className="font-mono text-[10px] font-bold uppercase block mb-1 text-[var(--mz-gold-text)]">
                          {blk.label}
                        </span>
                        <p className="whitespace-pre-line">{blk.text}</p>
                      </div>
                    );
                  })}
                </div>

                {piece.caption && (
                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]">
                    <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                      Legenda
                    </span>
                    <p className="whitespace-pre-line leading-relaxed">{piece.caption}</p>
                  </div>
                )}

                {piece.cta && (
                  <p className="text-xs font-semibold text-[#131E34]">
                    <span className="font-mono uppercase text-[10px] text-[var(--mz-gold-text)] mr-1.5">
                      CTA:
                    </span>
                    {piece.cta}
                  </p>
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-[var(--mz-rule)]">
                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      onClick={() => handleCopy(msg)}
                      className="mz-btn-secondary px-2.5 py-1.5 text-[11px] font-bold inline-flex items-center gap-1"
                    >
                      {copiedId === msg.id ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                      <span>{copiedId === msg.id ? "Copiado" : "Copiar"}</span>
                    </button>
                    <button
                      type="button"
                      disabled={busyMsgId === msg.id}
                      onClick={async () => {
                        setBusyMsgId(msg.id);
                        try {
                          await onSubmitFeedback(msg.id, "approved", "", "");
                        } finally {
                          setBusyMsgId(null);
                        }
                      }}
                      className={`px-2.5 py-1.5 rounded-full text-[11px] font-bold border inline-flex items-center gap-1 ${
                        msg.feedback_verdict === "approved"
                          ? "bg-emerald-700 text-white border-emerald-700"
                          : "bg-white text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-emerald-600"
                      }`}
                    >
                      <CheckCircle2 className="w-3 h-3" />
                      <span>{msg.feedback_verdict === "approved" ? "Aprovado" : "Aprovar"}</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => handleOpenEdit(msg)}
                      className="px-2.5 py-1.5 rounded-full text-[11px] font-bold border bg-white text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[#C7A86F] inline-flex items-center gap-1"
                    >
                      <Edit3 className="w-3 h-3 text-[#C7A86F]" />
                      <span>Ajustar Tom</span>
                    </button>
                  </div>

                  {msg.saved_content_asset_id ? (
                    <Link
                      href="/dashboard/conteudo"
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-[11px] font-bold"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Salvo no Calendário</span>
                    </Link>
                  ) : (
                    <div className="flex items-center gap-1.5">
                      <input
                        type="date"
                        value={calDate}
                        onChange={(e) =>
                          setCalendarDateByMsg((prev) => ({ ...prev, [msg.id]: e.target.value }))
                        }
                        className="px-2 py-1 rounded-lg border border-[var(--mz-rule)] text-[11px] bg-white"
                      />
                      <button
                        type="button"
                        disabled={busyMsgId === msg.id}
                        onClick={async () => {
                          setBusyMsgId(msg.id);
                          try {
                            await onSaveToCalendar(msg.id, calDate);
                          } finally {
                            setBusyMsgId(null);
                          }
                        }}
                        className="mz-btn-primary px-3 py-1.5 text-[11px] font-bold inline-flex items-center gap-1"
                      >
                        <CalendarPlus className="w-3.5 h-3.5" />
                        <span>Enviar para o Calendário</span>
                      </button>
                    </div>
                  )}
                </div>

                {editingMsgId === msg.id && (
                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[#C7A86F] space-y-2">
                    <label className="text-[11px] font-bold text-[var(--mz-text)] block">
                      O que ajustar na voz do cliente? (ensina a Memória de Estilo)
                    </label>
                    <input
                      type="text"
                      value={diffNotes}
                      onChange={(e) => setDiffNotes(e.target.value)}
                      placeholder="Ex.: Seja mais direto na abertura, sem jargões técnicos"
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-[var(--mz-rule)] text-xs"
                    />
                    <textarea
                      rows={4}
                      value={editedText}
                      onChange={(e) => setEditedText(e.target.value)}
                      className="w-full px-3 py-2 rounded-lg bg-white border border-[var(--mz-rule)] text-xs"
                    />
                    <div className="flex justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => setEditingMsgId(null)}
                        className="px-2.5 py-1 text-xs text-[var(--mz-muted)]"
                      >
                        Cancelar
                      </button>
                      <button
                        type="button"
                        disabled={busyMsgId === msg.id}
                        onClick={() => handleSaveEdit(msg.id)}
                        className="mz-btn-primary px-3 py-1 text-xs font-bold"
                      >
                        Registrar Ajuste de Voz
                      </button>
                    </div>
                  </div>
                )}
              </article>
            );
          })
        )}
      </div>

      <form onSubmit={handleSend} className="pt-2 border-t border-[var(--mz-rule)] flex items-end gap-2">
        <textarea
          rows={2}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder={`Peça um ${selectedFormat.toUpperCase()} para ${clientName} com base no briefing do negócio...`}
          className="flex-1 px-3.5 py-2.5 rounded-2xl bg-white border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)] focus:outline-none focus:border-[#C7A86F] resize-none"
        />
        <button
          type="submit"
          disabled={sending || !draft.trim()}
          className="mz-btn-primary px-4 py-3 text-xs font-bold inline-flex items-center gap-1.5 disabled:opacity-60"
        >
          <Send className="w-3.5 h-3.5" />
          <span>{sending ? "Criando..." : "Gerar Peça"}</span>
        </button>
      </form>
    </section>
  );
}
