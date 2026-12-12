"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ChevronDown, Instagram, Check, Users } from "lucide-react";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { getSafeAvatarUrl } from "@/lib/avatar";

export function GlobalClientSelector() {
  const { profiles, activeClient, activeTenantId, selectClient, loadingClients } =
    useActiveClient();
  const [open, setOpen] = useState(false);

  if (loadingClients && !activeClient) {
    return (
      <div className="hidden lg:flex items-center px-3 py-1.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[11px] text-[var(--mz-muted)]">
        Carregando cliente...
      </div>
    );
  }

  if (!activeClient) return null;

  const avatar = getSafeAvatarUrl(activeClient.avatar_url);
  const initial = (activeClient.name || "C").charAt(0).toUpperCase();

  return (
    <div className="relative hidden md:block">
      <button
        type="button"
        onClick={() => setOpen((p) => !p)}
        className="flex items-center gap-2 pl-1.5 pr-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[#C7A86F] transition-colors cursor-pointer"
        title="Selecionar cliente ativo"
      >
        {avatar ? (
          <img
            src={avatar}
            alt={activeClient.name}
            className="w-6 h-6 rounded-full object-cover border border-[#C7A86F]/60 shrink-0"
          />
        ) : (
          <span className="w-6 h-6 rounded-full bg-[#131E34] text-[#EFEBE0] flex items-center justify-center font-abhaya text-xs font-bold shrink-0">
            {initial}
          </span>
        )}
        <div className="text-left leading-none max-w-[155px]">
          <span className="block text-[11px] font-bold text-[var(--mz-text)] truncate">
            {activeClient.name}
          </span>
          <span className="block text-[9.5px] font-semibold text-[var(--mz-gold-text)] truncate mt-0.5">
            {activeClient.social_handle || "Sem @"}
          </span>
        </div>
        <ChevronDown
          className={`w-3 h-3 text-[var(--mz-muted)] transition-transform ${
            open ? "rotate-180" : ""
          }`}
        />
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} />
          <div className="absolute left-0 mt-2 w-72 rounded-2xl p-2 z-50 shadow-2xl border border-[var(--mz-rule)] bg-[var(--mz-surface-solid)]/95 backdrop-blur-2xl space-y-1">
            <div className="px-2.5 py-1.5 border-b border-[var(--mz-rule-subtle)] flex items-center justify-between">
              <span className="font-mono text-[9.5px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                Cliente Ativo ({profiles.length})
              </span>
              <Link
                href="/dashboard"
                onClick={() => setOpen(false)}
                className="text-[10px] font-bold text-[var(--mz-text)] hover:text-[var(--mz-gold-text)] inline-flex items-center gap-1"
              >
                <Users className="w-3 h-3" /> Carteira
              </Link>
            </div>

            <div className="max-h-64 overflow-y-auto space-y-1 py-1">
              {profiles.map((prof) => {
                const isSelected = prof.tenant_id === activeTenantId;
                const pAvatar = getSafeAvatarUrl(prof.avatar_url);
                const pInit = (prof.name || "C").charAt(0).toUpperCase();
                return (
                  <button
                    key={prof.tenant_id}
                    type="button"
                    onClick={() => {
                      selectClient(prof.tenant_id);
                      setOpen(false);
                    }}
                    className={`w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl text-left transition-colors cursor-pointer ${
                      isSelected
                        ? "bg-[#131E34] text-[#EFEBE0]"
                        : "hover:bg-[var(--mz-subtle)] text-[var(--mz-text)]"
                    }`}
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      {pAvatar ? (
                        <img
                          src={pAvatar}
                          alt={prof.name}
                          className="w-7 h-7 rounded-full object-cover shrink-0 border border-[#C7A86F]/60"
                        />
                      ) : (
                        <span className="w-7 h-7 rounded-full bg-[#C7A86F] text-[#090909] flex items-center justify-center font-abhaya text-xs font-bold shrink-0">
                          {pInit}
                        </span>
                      )}
                      <div className="min-w-0">
                        <p className="text-xs font-bold truncate">{prof.name}</p>
                        <p className="text-[10px] opacity-80 flex items-center gap-1 truncate">
                          <Instagram className="w-2.5 h-2.5 text-[#C7A86F]" />
                          {prof.social_handle || "Sem @"}
                        </p>
                      </div>
                    </div>
                    {isSelected && <Check className="w-3.5 h-3.5 text-[#C7A86F] shrink-0" />}
                  </button>
                );
              })}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
