"use client";

import React, { useState } from "react";
import { Instagram, Plus, X, AlertTriangle } from "lucide-react";
import { getSafeAvatarUrl } from "@/lib/avatar";

export interface PortfolioInstagramProfile {
  tenant_id: number;
  name: string;
  niche: string;
  social_handle: string;
  clean_handle: string;
  avatar_url: string;
  followers: number | null;
  posts_count: number | null;
  engagement_rate: number | null;
  sync_status: "synced" | "pending_sync" | "missing_handle" | string;
  last_synced_at: string | null;
}

interface ClientInstagramStripProps {
  profiles: PortfolioInstagramProfile[];
  activeTenantId: number | null;
  apiUrl: string;
  headers: Record<string, string>;
  onSelectTenant: (tenantId: number) => void;
  onClientCreated: (newTenantId: number) => Promise<void>;
}

const IG_HANDLE_RE = /^[a-zA-Z0-9._]{1,30}$/;

export function ClientInstagramStrip({
  profiles,
  activeTenantId,
  apiUrl,
  headers,
  onSelectTenant,
  onClientCreated,
}: ClientInstagramStripProps) {
  const [modalOpen, setModalOpen] = useState(false);
  const [name, setName] = useState("");
  const [niche, setNiche] = useState("Consultoria & Serviços");
  const [handle, setHandle] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanName = name.trim();
    const cleanHandle = handle.trim().replace(/^@+/, "").toLowerCase();
    if (cleanName.length < 2) {
      setError("Informe o nome do cliente ou marca.");
      return;
    }
    if (!cleanHandle || !IG_HANDLE_RE.test(cleanHandle) || cleanHandle.includes("..")) {
      setError("Informe um @ do Instagram válido e obrigatório (ex.: @suamarca).");
      return;
    }

    setSubmitting(true);
    setError("");
    try {
      const res = await fetch(`${apiUrl}/api/studio/agency/workspaces`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({
          name: cleanName,
          niche: niche.trim() || "Consultoria & Serviços",
          social_handle: `@${cleanHandle}`,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(data?.detail || "Não foi possível cadastrar o cliente.");
        return;
      }
      setName("");
      setHandle("");
      setModalOpen(false);
      await onClientCreated(Number(data.tenant_id));
    } catch {
      setError("Erro de conexão ao cadastrar cliente.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <span className="font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
            Perfis de Instagram da Carteira ({profiles.length})
          </span>
          <p className="text-xs text-[var(--mz-muted)]">
            Todo cliente do estúdio opera conectado a um @ real do Instagram.
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            setError("");
            setModalOpen((prev) => !prev);
          }}
          className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
        >
          {modalOpen ? <X className="w-3.5 h-3.5" /> : <Plus className="w-3.5 h-3.5" />}
          <span>{modalOpen ? "Fechar" : "+ Novo Cliente"}</span>
        </button>
      </div>

      {modalOpen && (
        <form
          onSubmit={handleSubmit}
          className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[#C7A86F] space-y-3"
        >
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                Nome do Cliente *
              </label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Ex.: Clínica Kwan"
                className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              />
            </div>
            <div>
              <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                Nicho / Segmento *
              </label>
              <input
                type="text"
                required
                value={niche}
                onChange={(e) => setNiche(e.target.value)}
                placeholder="Ex.: Odontologia Estética"
                className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              />
            </div>
            <div>
              <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
                @ Instagram Obrigatório *
              </label>
              <input
                type="text"
                required
                value={handle}
                onChange={(e) => setHandle(e.target.value)}
                placeholder="@perfil_do_cliente"
                className="w-full px-3 py-2 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              />
            </div>
          </div>

          {error && (
            <div className="flex items-center gap-2 text-xs text-[#3E2B1D] bg-[#EFEBE0] border border-[#3E2B1D]/40 rounded-xl px-3 py-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="flex justify-end gap-2">
            <button
              type="submit"
              disabled={submitting}
              className="mz-btn-primary px-4 py-2 text-xs font-bold cursor-pointer disabled:opacity-50"
            >
              {submitting ? "Vinculando..." : "Salvar Cliente e Vincular @"}
            </button>
          </div>
        </form>
      )}

      {profiles.length > 0 && (
        <div className="flex items-center gap-2.5 overflow-x-auto pb-1">
          {profiles.map((prof) => {
            const isActive = prof.tenant_id === activeTenantId;
            const avatar = getSafeAvatarUrl(prof.avatar_url);
            const initial = (prof.name || "C").charAt(0).toUpperCase();

            return (
              <button
                key={prof.tenant_id}
                type="button"
                onClick={() => onSelectTenant(prof.tenant_id)}
                className={`shrink-0 flex items-center gap-2.5 px-3.5 py-2 rounded-2xl border text-left transition-all cursor-pointer ${
                  isActive
                    ? "bg-[#131E34] text-[#EFEBE0] border-[#C7A86F] shadow-md"
                    : "bg-[var(--mz-surface)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[#C7A86F]"
                }`}
              >
                {avatar ? (
                  <img
                    src={avatar}
                    alt={prof.name}
                    className="w-8 h-8 rounded-full object-cover border border-[#C7A86F]/60 shrink-0"
                  />
                ) : (
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center font-abhaya text-base font-bold shrink-0 ${
                      isActive ? "bg-[#C7A86F] text-[#090909]" : "bg-[#131E34] text-[#EFEBE0]"
                    }`}
                  >
                    {initial}
                  </div>
                )}
                <div className="min-w-0">
                  <p className="text-xs font-bold leading-tight truncate max-w-[140px]">
                    {prof.name}
                  </p>
                  <div className="flex items-center gap-1 text-[10px] opacity-85 mt-0.5">
                    <Instagram className="w-2.5 h-2.5 text-[#C7A86F]" />
                    <span className="truncate max-w-[110px]">
                      {prof.social_handle || "Sem @"}
                    </span>
                    <span className="opacity-70">
                      ·{" "}
                      {typeof prof.followers === "number" && prof.followers > 0
                        ? `${prof.followers.toLocaleString("pt-BR")} seg.`
                        : "Sincronizar"}
                    </span>
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
