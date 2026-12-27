"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Check, Sparkles, X } from "lucide-react";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "./api";
import { cleanTechnicalCopy } from "./cockpit/copyTranslator";

interface BrandMemoryPendingEntry {
  id: number;
  tenant_id: number;
  block: string;
  field_key: string;
  value_json: unknown;
  origin: string;
  validation_status: string;
  confidence_level: string;
  confidence_reason?: string | null;
  evidences?: string[];
}

const BLOCK_LABELS: Record<string, string> = {
  essence: "Essência",
  identity: "Identidade Verbal",
  positioning: "Posicionamento",
  audience: "Público & Dores",
  offer: "Oferta",
  communication: "Comunicação",
  proofs_lgpd: "Provas & Cases",
  channels: "Canais",
};

function extractReadableValue(valueJson: unknown): string {
  if (typeof valueJson === "string") return cleanTechnicalCopy(valueJson.trim());
  if (valueJson && typeof valueJson === "object") {
    const obj = valueJson as Record<string, unknown>;
    for (const key of ["text", "value", "summary", "label", "description"]) {
      const candidate = obj[key];
      if (typeof candidate === "string" && candidate.trim()) {
        return cleanTechnicalCopy(candidate.trim());
      }
    }
    const firstStr = Object.values(obj).find((v) => typeof v === "string" && v.trim());
    if (typeof firstStr === "string") return cleanTechnicalCopy(firstStr.trim());
  }
  return cleanTechnicalCopy(String(valueJson || "").trim());
}

function formatFieldLabel(fieldKey: string): string {
  return fieldKey
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

interface BrandIdentityCurationBannerProps {
  onReviewed?: () => Promise<void> | void;
}

export function BrandIdentityCurationBanner({ onReviewed }: BrandIdentityCurationBannerProps) {
  const { activeTenantId } = useActiveClient();
  const [entries, setEntries] = useState<BrandMemoryPendingEntry[]>([]);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadPending = useCallback(
    async (signal?: AbortSignal) => {
      if (!activeTenantId) {
        setEntries([]);
        return;
      }
      try {
        const res = await apiFetch<{ entries?: BrandMemoryPendingEntry[] }>(
          `/api/brand-memory/entries?tenant_id=${activeTenantId}&status=pending`,
          { signal }
        );
        if (!signal?.aborted) {
          setEntries(Array.isArray(res?.entries) ? res.entries : []);
          setErrorMsg(null);
        }
      } catch {
        if (!signal?.aborted) setEntries([]);
      }
    },
    [activeTenantId]
  );

  useEffect(() => {
    const controller = new AbortController();
    loadPending(controller.signal);
    return () => controller.abort();
  }, [loadPending]);

  const handleReview = async (entryId: number, action: "approve" | "reject") => {
    if (!activeTenantId) return;
    setBusyId(entryId);
    setErrorMsg(null);
    try {
      await apiFetch(`/api/brand-memory/entries/${entryId}/review?tenant_id=${activeTenantId}`, {
        method: "POST",
        body: JSON.stringify({ action }),
      });
      setEntries((prev) => prev.filter((item) => item.id !== entryId));
      await onReviewed?.();
    } catch (err: any) {
      setErrorMsg(err?.message || "Não foi possível registrar sua validação agora.");
    } finally {
      setBusyId(null);
    }
  };

  if (entries.length === 0) return null;

  return (
    <section
      aria-label="Curadoria de Identidade da Marca"
      className="shrink-0 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/40 px-4 py-3.5 space-y-2.5 shadow-[0_12px_30px_-18px_rgba(38,24,16,0.28)]"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Sparkles className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0" />
          <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            Curadoria de Identidade ({entries.length})
          </span>
          <span className="hidden sm:inline text-xs text-[var(--mz-muted)]">
            — Descobertas aguardando sua palavra final antes de guiar o Estúdio.
          </span>
        </div>
      </div>

      {errorMsg && <p className="text-xs font-medium text-[#B83B32]">{errorMsg}</p>}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        {entries.slice(0, 4).map((entry) => {
          const isBusy = busyId === entry.id;
          const blockLabel = BLOCK_LABELS[entry.block] || entry.block;
          const readable = extractReadableValue(entry.value_json);

          return (
            <div
              key={entry.id}
              className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule-subtle)] flex flex-col justify-between gap-2.5"
            >
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="px-2 py-0.5 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] text-[9.5px] font-bold uppercase tracking-wider">
                    {blockLabel}
                  </span>
                  <span className="text-[10.5px] font-semibold text-[var(--mz-muted)]">
                    {formatFieldLabel(entry.field_key)}
                  </span>
                  {entry.evidences?.slice(0, 2).map((ev) => (
                    <span
                      key={ev}
                      className="px-1.5 py-0.5 rounded bg-[var(--mz-elevated)] border border-[var(--mz-rule)] font-mono text-[9.5px] font-bold text-[var(--mz-gold-text)]"
                    >
                      {ev}
                    </span>
                  ))}
                </div>
                <p className="text-xs text-[var(--mz-text)] leading-snug line-clamp-2">
                  {readable}
                </p>
              </div>

              <div className="flex items-center justify-end gap-2">
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => handleReview(entry.id, "reject")}
                  className="mz-btn-secondary inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-semibold disabled:opacity-50 cursor-pointer"
                >
                  <X className="w-3 h-3" />
                  <span>Descartar</span>
                </button>
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => handleReview(entry.id, "approve")}
                  className="mz-btn-primary inline-flex items-center gap-1 px-3 py-1 text-[11px] font-bold disabled:opacity-50 cursor-pointer"
                >
                  <Check className="w-3 h-3 text-[var(--mz-action-accent)]" />
                  <span>{isBusy ? "Salvando..." : "Aprovar na Identidade"}</span>
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
