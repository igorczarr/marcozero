"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import {
  CheckCircle2,
  AlertTriangle,
  Clock,
  MessageSquare,
  Check,
  ShieldCheck,
  Calendar,
  BookOpen,
} from "lucide-react";
import { PublicApprovalBatchData, PublicApprovalItem } from "@/components/dashboard/estudio-v3/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export default function PublicStudioApprovalPage() {
  const params = useParams<{ token: string }>();
  const token = params?.token || "";

  const [batch, setBatch] = useState<PublicApprovalBatchData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [reviewerName, setReviewerName] = useState<string>("");
  const [commentsByItem, setCommentsByItem] = useState<Record<number, string>>({});
  const [submittingId, setSubmittingId] = useState<number | null>(null);
  const [itemErrors, setItemErrors] = useState<Record<number, string>>({});

  const loadBatch = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await fetch(`${API_URL}/api/public/studio/approval/${encodeURIComponent(token)}`, {
        cache: "no-store",
      });
      if (!res.ok) {
        setErrorMsg("Este link de aprovação é inválido ou não está mais disponível.");
        return;
      }
      const data: PublicApprovalBatchData = await res.json();
      setBatch(data);
      if (data.reviewer_default_name) {
        setReviewerName((prev) => prev || data.reviewer_default_name || "");
      }
    } catch {
      setErrorMsg("Não foi possível carregar os conteúdos para aprovação no momento.");
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    loadBatch();
  }, [loadBatch]);

  const handleDecision = async (item: PublicApprovalItem, decision: "approved" | "changes_requested") => {
    const draftComment = (commentsByItem[item.item_id] || "").trim();
    if (decision === "changes_requested" && !draftComment) {
      setItemErrors((prev) => ({
        ...prev,
        [item.item_id]: "Descreva o ajuste desejado no campo de observações antes de solicitar alterações.",
      }));
      return;
    }

    setItemErrors((prev) => {
      const next = { ...prev };
      delete next[item.item_id];
      return next;
    });
    setSubmittingId(item.item_id);

    try {
      const res = await fetch(
        `${API_URL}/api/public/studio/approval/${encodeURIComponent(token)}/items/${item.item_id}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            decision,
            comment: draftComment || undefined,
            reviewer_name: reviewerName.trim() || undefined,
          }),
        }
      );
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setItemErrors((prev) => ({
          ...prev,
          [item.item_id]:
            typeof data.detail === "string"
              ? data.detail
              : "Não foi possível registrar seu parecer para esta peça.",
        }));
        return;
      }
      await loadBatch();
    } finally {
      setSubmittingId(null);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#FAF8F4] text-[#261810] flex items-center justify-center p-6">
        <div className="text-center space-y-2">
          <div className="font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-[#8A6832]">
            CADERNO DIGITAL DE APROVAÇÃO
          </div>
          <p className="text-sm text-[#6E5D4F]">Carregando peças para revisão...</p>
        </div>
      </div>
    );
  }

  if (errorMsg || !batch) {
    return (
      <div className="min-h-screen bg-[#FAF8F4] text-[#261810] flex items-center justify-center p-6">
        <div className="max-w-md w-full p-8 rounded-3xl bg-white border border-[#E5DEC9] text-center space-y-3 shadow-sm">
          <AlertTriangle className="w-8 h-8 text-[#8A6832] mx-auto" />
          <h1 className="font-serif text-2xl font-bold text-[#261810]">Link Indisponível</h1>
          <p className="text-xs text-[#6E5D4F] leading-relaxed">
            {errorMsg || "Solicite um novo link de aprovação ao estrategista responsável."}
          </p>
        </div>
      </div>
    );
  }

  const agencyLabel = batch.white_label_agency;
  const totalCount = batch.summary.total;
  const decidedCount = batch.summary.decided;
  const progressPct = totalCount > 0 ? Math.round((decidedCount / totalCount) * 100) : 0;

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-[#261810] py-8 px-4 sm:px-8">
      <div className="max-w-4xl mx-auto space-y-6">
        {/* CABEÇALHO EDITORIAL / WHITE-LABEL */}
        <header className="p-6 sm:p-8 rounded-3xl bg-white border border-[#E5DEC9] shadow-sm space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 border-b border-[#EFE9DC] pb-5">
            <div className="flex items-center gap-3.5">
              {agencyLabel ? (
                <div className="w-11 h-11 rounded-xl bg-[#261810] text-[#C7A96F] font-mono text-xs font-bold flex items-center justify-center shrink-0">
                  {agencyLabel.slice(0, 2).toUpperCase()}
                </div>
              ) : (
                <div className="w-11 h-11 rounded-xl bg-[#261810] flex items-center justify-center shrink-0">
                  <svg viewBox="340 360 380 380" width="24" height="24">
                    <g fill="none" stroke="#C7A96F" strokeWidth="20" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z" />
                      <polygon points="483.8,719 536.4,625.2 539.3,625.3 593.4,719" />
                    </g>
                  </svg>
                </div>
              )}
              <div>
                <div className="font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[#8A6832]">
                  {agencyLabel ? `${agencyLabel} · APROVAÇÃO DE CONTEÚDO` : "MARCO ZERO · CADERNO DE APROVAÇÃO"}
                </div>
                <h1 className="font-serif text-2xl sm:text-3xl font-bold text-[#261810]">
                  {batch.brand_name}
                </h1>
              </div>
            </div>

            <div className="text-left sm:text-right space-y-1">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F3EFE6] border border-[#DFD5C0] font-mono text-[10px] font-bold text-[#261810]">
                <ShieldCheck className="w-3.5 h-3.5 text-[#8A6832]" />
                Acesso Seguro sem Login
              </span>
              <p className="text-[11px] text-[#6E5D4F]">
                Validade: {new Date(batch.expires_at).toLocaleDateString("pt-BR")}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-12 gap-4 items-center">
            <div className="md:col-span-7 space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-[#261810]">{batch.plan_title}</span>
                <span className="font-mono text-[11px] text-[#8A6832] font-bold">
                  {decidedCount} de {totalCount} avaliadas ({progressPct}%)
                </span>
              </div>
              <div className="w-full h-2 rounded-full bg-[#F3EFE6] overflow-hidden">
                <div
                  className="h-full bg-[#8A6832] transition-all duration-300"
                  style={{ width: `${progressPct}%` }}
                />
              </div>
            </div>

            <div className="md:col-span-5">
              <label className="font-mono text-[9.5px] font-bold uppercase tracking-[0.12em] text-[#6E5D4F] block mb-1">
                Seu Nome (Responsável pela Aprovação)
              </label>
              <input
                type="text"
                value={reviewerName}
                onChange={(e) => setReviewerName(e.target.value)}
                disabled={batch.expired}
                placeholder="Informe seu nome para registro"
                className="w-full px-3 py-2 rounded-xl bg-[#FAF8F4] border border-[#DFD5C0] text-xs text-[#261810] font-medium"
              />
            </div>
          </div>

          {batch.expired && (
            <div className="p-3.5 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-900 flex items-center gap-2">
              <Clock className="w-4 h-4 shrink-0 text-rose-700" />
              <span>
                Este link expirou. As peças continuam visíveis para consulta, mas novas decisões estão bloqueadas.
              </span>
            </div>
          )}
        </header>

        {/* LISTA DE PEÇAS PARA AVALIAÇÃO */}
        <div className="space-y-6">
          {batch.items.map((item, idx) => {
            const isPending = item.decision === "pending";
            const isApproved = item.decision === "approved";
            const isSubmitting = submittingId === item.item_id;

            return (
              <article
                key={item.item_id}
                className="p-6 sm:p-8 rounded-3xl bg-white border border-[#E5DEC9] shadow-sm space-y-5"
              >
                {/* Cabeçalho da peça */}
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="px-3 py-1 rounded-full bg-[#261810] text-[#C7A96F] font-mono text-[10px] font-bold uppercase tracking-[0.1em]">
                      PEÇA {idx + 1} · {item.format}
                    </span>
                    <span className="px-3 py-1 rounded-full bg-[#F3EFE6] border border-[#DFD5C0] font-mono text-[10px] font-bold text-[#261810] inline-flex items-center gap-1">
                      <Calendar className="w-3 h-3 text-[#8A6832]" />
                      {item.scheduled_date}
                    </span>
                    {item.swipe_study_label && (
                      <span className="px-2.5 py-1 rounded-full bg-[#FAF8F4] border border-[#E5DEC9] font-mono text-[9.5px] text-[#6E5D4F] inline-flex items-center gap-1">
                        <BookOpen className="w-3 h-3 text-[#8A6832]" />
                        Swipe File: {item.swipe_study_label}
                      </span>
                    )}
                  </div>

                  {!isPending && (
                    <span
                      className={`px-3 py-1 rounded-full font-mono text-[10px] font-bold uppercase inline-flex items-center gap-1.5 ${
                        isApproved
                          ? "bg-emerald-600/15 text-emerald-800 border border-emerald-600/35"
                          : "bg-rose-500/15 text-rose-800 border border-rose-500/35"
                      }`}
                    >
                      {isApproved ? (
                        <>
                          <CheckCircle2 className="w-3.5 h-3.5" /> Aprovada para Publicação
                        </>
                      ) : (
                        <>
                          <MessageSquare className="w-3.5 h-3.5" /> Ajustes Solicitados
                        </>
                      )}
                    </span>
                  )}
                </div>

                <div>
                  <h2 className="font-serif text-xl sm:text-2xl font-bold text-[#261810]">
                    {item.title}
                  </h2>
                  {item.strategic_rationale && (
                    <div className="mt-2.5 p-3.5 rounded-2xl bg-[#F3EFE6] border border-[#DFD5C0] text-xs text-[#261810] leading-relaxed">
                      <strong className="text-[#8A6832]">Objetivo estratégico desta pauta:</strong>{" "}
                      {item.strategic_rationale}
                    </div>
                  )}
                </div>

                {/* 1. Roteiro */}
                <div className="space-y-2.5">
                  <h3 className="font-mono text-[10.5px] font-bold uppercase tracking-[0.15em] text-[#8A6832]">
                    1. Roteiro / Lâminas do Conteúdo
                  </h3>
                  {item.script_blocks && item.script_blocks.length > 0 ? (
                    <div className="space-y-2">
                      {item.script_blocks.map((b, bIdx) => (
                        <div
                          key={b.id || bIdx}
                          className="p-3.5 rounded-2xl bg-[#FAF8F4] border border-[#E5DEC9] border-l-4 border-l-[#8A6832]"
                        >
                          <span className="font-mono text-[10px] font-bold uppercase text-[#261810] block mb-1">
                            {bIdx + 1}. {b.tag}
                          </span>
                          <p className="text-xs sm:text-[13px] text-[#261810] whitespace-pre-wrap leading-relaxed">
                            {b.content}
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <pre className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#E5DEC9] text-xs sm:text-[13px] text-[#261810] whitespace-pre-wrap font-serif leading-relaxed">
                      {item.script || "Roteiro em preparação."}
                    </pre>
                  )}
                </div>

                {/* 2. Legenda */}
                <div className="space-y-2">
                  <h3 className="font-mono text-[10.5px] font-bold uppercase tracking-[0.15em] text-[#8A6832]">
                    2. Legenda da Publicação
                  </h3>
                  <div className="p-4 rounded-2xl bg-[#FAF8F4] border border-[#E5DEC9] text-xs sm:text-[13px] text-[#261810] whitespace-pre-wrap leading-relaxed">
                    {item.caption || "Legenda em preparação."}
                  </div>
                </div>

                {/* 3. Direção de Arte */}
                {item.art_direction && (
                  <div className="space-y-2">
                    <h3 className="font-mono text-[10.5px] font-bold uppercase tracking-[0.15em] text-[#8A6832]">
                      3. Direção Visual &amp; Estética
                    </h3>
                    <div className="p-3.5 rounded-2xl bg-[#FAF8F4] border border-[#E5DEC9] text-xs text-[#6E5D4F] whitespace-pre-wrap leading-relaxed">
                      {item.art_direction}
                    </div>
                  </div>
                )}

                {/* 4. Parecer do Aprovador */}
                <div className="pt-4 border-t border-[#EFE9DC]">
                  {isPending && !batch.expired ? (
                    <div className="space-y-3">
                      <label className="font-mono text-[10px] font-bold uppercase tracking-[0.12em] text-[#261810] block">
                        Observações ou Ajustes Desejados (obrigatório apenas se pedir alterações)
                      </label>
                      <textarea
                        rows={3}
                        value={commentsByItem[item.item_id] || ""}
                        onChange={(e) =>
                          setCommentsByItem((prev) => ({ ...prev, [item.item_id]: e.target.value }))
                        }
                        placeholder="Ex.: Ajustar o exemplo da cena 2 ou trocar o CTA final para agendamento..."
                        className="w-full p-3 rounded-2xl bg-[#FAF8F4] border border-[#DFD5C0] text-xs text-[#261810] outline-none focus:border-[#8A6832]"
                      />

                      {itemErrors[item.item_id] && (
                        <p className="text-xs text-rose-700 font-medium">{itemErrors[item.item_id]}</p>
                      )}

                      <div className="flex flex-wrap items-center gap-3">
                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() => handleDecision(item, "approved")}
                          className="py-3 px-5 rounded-xl bg-[#261810] text-[#FAF8F4] text-xs font-bold inline-flex items-center gap-2 hover:opacity-95 transition cursor-pointer disabled:opacity-45"
                        >
                          <Check className="w-4 h-4 text-[#C7A96F]" />
                          <span>{isSubmitting ? "Salvando..." : "Aprovar Peça"}</span>
                        </button>
                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() => handleDecision(item, "changes_requested")}
                          className="py-3 px-5 rounded-xl bg-[#F3EFE6] border border-[#DFD5C0] text-[#261810] text-xs font-bold inline-flex items-center gap-2 hover:border-[#8A6832] transition cursor-pointer disabled:opacity-45"
                        >
                          <MessageSquare className="w-4 h-4 text-[#8A6832]" />
                          <span>Solicitar Ajustes</span>
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="p-4 rounded-2xl bg-[#F3EFE6] border border-[#DFD5C0] space-y-1.5 text-xs">
                      <p className="font-bold text-[#261810]">
                        Parecer registrado:{" "}
                        {isApproved
                          ? "Peça aprovada."
                          : item.decision === "changes_requested"
                          ? "Ajustes solicitados."
                          : "Prazo encerrado sem decisão."}
                      </p>
                      {item.reviewer_name && (
                        <p className="text-[#6E5D4F]">Responsável: {item.reviewer_name}</p>
                      )}
                      {item.comment && (
                        <p className="text-[#261810] pt-1">
                          <strong>Comentário:</strong> “{item.comment}”
                        </p>
                      )}
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </div>

        {/* RODAPÉ */}
        <footer className="py-4 text-center text-[11px] text-[#6E5D4F]">
          {agencyLabel ? (
            <span>Ambiente de aprovação exclusivo · {agencyLabel}</span>
          ) : (
            <span>
              <strong>Marco Zero</strong> · Ordem gera progresso.
            </span>
          )}
        </footer>
      </div>
    </div>
  );
}
