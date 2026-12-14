"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowUpRight,
  CheckCircle2,
  Instagram,
  Link2,
  RefreshCw,
  ShieldCheck,
  Unlink,
} from "lucide-react";
import { apiFetch } from "@/components/dashboard/marco-zero/api";
import { Badge } from "@/components/dashboard/marco-zero/ui";
import { useActiveClient } from "@/contexts/ActiveClientContext";

interface IntegrationItem {
  provider: string;
  name: string;
  description: string;
  type: string;
  is_connected: boolean;
  status: string;
  scopes: string[];
  account_identifier: string | null;
  last_sync_at: string | null;
  last_error: string | null;
}

interface IntegrationsResponse {
  tenant_id: number;
  integrations: IntegrationItem[];
}

function formatSyncDate(iso: string | null): string | null {
  if (!iso) return null;
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return null;
  return dt.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

export default function IntegracoesPage() {
  const { activeTenantId } = useActiveClient();
  const [integrations, setIntegrations] = useState<IntegrationItem[]>([]);
  const [instagramHandle, setInstagramHandle] = useState("");
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [disconnecting, setDisconnecting] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const tenantQs = activeTenantId ? `?tenant_id=${activeTenantId}` : "";

  const loadIntegrations = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    setFeedback(null);
    setActionError(null);
    try {
      const data = await apiFetch<IntegrationsResponse>(`/api/integrations${tenantQs}`);
      const list = Array.isArray(data?.integrations) ? data.integrations : [];
      setIntegrations(list);
      const ig = list.find((item) => item.provider === "meta_instagram");
      setInstagramHandle(ig?.account_identifier || "");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Não foi possível carregar as integrações.";
      setLoadError(msg);
    } finally {
      setLoading(false);
    }
  }, [tenantQs]);

  useEffect(() => {
    try {
      localStorage.removeItem("marco_zero_integrations_v2");
    } catch {
      // Ignora restrições de storage do navegador
    }
    loadIntegrations();
  }, [loadIntegrations]);

  const handleSaveInstagram = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);
    setActionError(null);

    const rawHandle = instagramHandle.trim();
    if (!rawHandle) {
      setActionError("Informe o @ da conta profissional do Instagram antes de conectar.");
      return;
    }
    const normalizedHandle = rawHandle.startsWith("@") ? rawHandle : `@${rawHandle}`;

    setSaving(true);
    try {
      await apiFetch(`/api/integrations/meta_instagram/connect${tenantQs}`, {
        method: "POST",
        body: JSON.stringify({
          account_identifier: normalizedHandle,
          scopes: ["instagram_basic", "instagram_manage_insights"],
        }),
      });
      await loadIntegrations();
      setFeedback("Integração do Instagram registrada no backend com sucesso.");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Falha ao conectar o Instagram.";
      setActionError(msg);
    } finally {
      setSaving(false);
    }
  };

  const handleDisconnectInstagram = async () => {
    setFeedback(null);
    setActionError(null);
    setDisconnecting(true);
    try {
      await apiFetch(`/api/integrations/meta_instagram/disconnect${tenantQs}`, {
        method: "DELETE",
      });
      await loadIntegrations();
      setFeedback("Integração do Instagram desconectada e credenciais revogadas.");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Falha ao desconectar o Instagram.";
      setActionError(msg);
    } finally {
      setDisconnecting(false);
    }
  };

  const igItem = integrations.find((item) => item.provider === "meta_instagram");
  const otherProviders = integrations.filter((item) => item.provider !== "meta_instagram");
  const igConnected = Boolean(igItem?.is_connected);
  const igSyncLabel = formatSyncDate(igItem?.last_sync_at || null);

  return (
    <div className="space-y-7 animate-fade-in-up">
      {/* PALCO SUPERIOR */}
      <div className="mz-stage p-6 sm:p-8">
        <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] block mb-1.5">
          Conexões Oficiais do Workspace
        </span>
        <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
          Integrações &amp; Conexões Externas
        </h1>
        <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-2.5 max-w-2xl leading-relaxed">
          Status real das integrações autenticadas no servidor para alimentar o painel e a
          telemetria do seu negócio.
        </p>
      </div>

      {feedback && (
        <div className="mz-stage px-5 py-3.5 text-xs font-bold text-[var(--mz-text)] flex items-center gap-2 border border-[var(--mz-gold)]/40">
          <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
          <span>{feedback}</span>
        </div>
      )}

      {(loadError || actionError) && (
        <div className="mz-stage px-5 py-4 text-xs text-red-700 bg-red-50/90 border border-red-200 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2 font-semibold">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{actionError || loadError}</span>
          </div>
          {loadError && (
            <button
              type="button"
              onClick={loadIntegrations}
              className="mz-btn-secondary px-3.5 py-1.5 text-xs font-bold cursor-pointer"
            >
              Tentar novamente
            </button>
          )}
        </div>
      )}

      {loading ? (
        <div className="mz-stage p-8 flex items-center gap-3 text-xs text-[var(--mz-muted)]">
          <RefreshCw className="w-4 h-4 animate-spin text-[var(--mz-gold-text)]" />
          <span>Carregando status real das integrações no servidor...</span>
        </div>
      ) : (
        <div className="mz-stage p-6 sm:p-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:divide-x lg:divide-[var(--mz-rule)]">
            {/* 01. META / INSTAGRAM PROFISSIONAL */}
            <div className="lg:col-span-6 space-y-6 min-w-0">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] flex items-center gap-2.5">
                    <Instagram className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0" />
                    <span>Meta / Instagram Profissional</span>
                  </h2>
                  <p className="text-xs text-[var(--mz-muted)] mt-1">
                    {igItem?.description ||
                      "Sincroniza métricas autorizadas da conta profissional no backend."}
                  </p>
                </div>
                <Badge tone={igConnected ? "gold" : "muted"}>
                  {igConnected ? "Ativo" : "Desconectado"}
                </Badge>
              </div>

              <form onSubmit={handleSaveInstagram} className="space-y-4">
                <div>
                  <label
                    htmlFor="instagram-account-identifier"
                    className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5"
                  >
                    @ da Conta Profissional
                  </label>
                  <input
                    id="instagram-account-identifier"
                    type="text"
                    value={instagramHandle}
                    onChange={(e) => setInstagramHandle(e.target.value)}
                    placeholder="@sua.marca"
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-2.5 text-sm text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-2.5 text-[11px] text-[var(--mz-muted)]">
                  <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                  <span>
                    Credenciais OAuth e chaves de API são gerenciadas exclusivamente no servidor.
                    Nenhum token é armazenado no navegador.
                  </span>
                </div>

                {igSyncLabel && (
                  <p className="text-[11px] text-[var(--mz-muted)]">
                    Última atualização registrada: <strong>{igSyncLabel}</strong>
                  </p>
                )}

                {igItem?.last_error && (
                  <p className="text-[11px] text-red-700 font-medium">
                    Último aviso do servidor: {igItem.last_error}
                  </p>
                )}

                <div className="flex flex-wrap items-center gap-3">
                  <button
                    type="submit"
                    disabled={saving || disconnecting}
                    className="mz-btn-primary inline-flex items-center gap-2 px-6 py-3 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer disabled:opacity-60"
                  >
                    <RefreshCw
                      className={`w-3.5 h-3.5 text-[var(--mz-action-accent)] ${
                        saving ? "animate-spin" : ""
                      }`}
                    />
                    {saving ? "Conectando..." : igConnected ? "Atualizar Conexão" : "Conectar Instagram"}
                  </button>

                  {igConnected && (
                    <button
                      type="button"
                      disabled={saving || disconnecting}
                      onClick={handleDisconnectInstagram}
                      className="mz-btn-secondary inline-flex items-center gap-2 px-4 py-3 text-xs font-semibold cursor-pointer disabled:opacity-60"
                    >
                      <Unlink className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                      {disconnecting ? "Desconectando..." : "Desconectar"}
                    </button>
                  )}
                </div>
              </form>
            </div>

            {/* 02. CONEXÕES & TELEMETRIA DO SERVIDOR */}
            <div className="lg:col-span-6 lg:pl-8 flex flex-col justify-between space-y-6 min-w-0">
              <div className="space-y-4">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] flex items-center gap-2.5">
                      <Link2 className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0" />
                      <span>Provedores &amp; Telemetria</span>
                    </h2>
                    <p className="text-xs text-[var(--mz-muted)] mt-1">
                      Estado retornado em tempo real por <code className="text-[var(--mz-text)]">/api/integrations</code>.
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={loadIntegrations}
                    className="mz-btn-secondary px-3 py-1.5 text-[11px] font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <RefreshCw className="w-3 h-3 text-[var(--mz-gold-text)]" />
                    Atualizar
                  </button>
                </div>

                {otherProviders.length === 0 ? (
                  <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] text-xs text-[var(--mz-muted)]">
                    Nenhum provedor adicional retornado pelo backend para este workspace.
                  </div>
                ) : (
                  <div className="space-y-3">
                    {otherProviders.map((prov) => (
                      <div
                        key={prov.provider}
                        className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start justify-between gap-3"
                      >
                        <div className="min-w-0 space-y-1">
                          <div className="text-xs sm:text-sm font-bold text-[var(--mz-text)]">
                            {prov.name}
                          </div>
                          <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                            {prov.description}
                          </p>
                          {prov.account_identifier && (
                            <p className="text-[11px] font-mono text-[var(--mz-text)] truncate">
                              Conta: {prov.account_identifier}
                            </p>
                          )}
                          {prov.last_error && (
                            <p className="text-[11px] text-red-700">{prov.last_error}</p>
                          )}
                        </div>
                        <Badge tone={prov.is_connected ? "gold" : "muted"}>
                          {prov.is_connected ? "Ativo" : "Desconectado"}
                        </Badge>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <Link
                href="/dashboard"
                className="mz-btn-secondary w-fit inline-flex items-center gap-2 px-5 py-2.5 text-xs font-semibold"
              >
                Voltar à Visão Geral
                <ArrowUpRight className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              </Link>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
