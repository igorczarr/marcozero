"use client";

import React, { useEffect, useState } from "react";
import {
  Instagram,
  ExternalLink,
  RotateCw,
  Heart,
  MessageCircle,
  TrendingUp,
  AlertTriangle,
} from "lucide-react";
import { getSafeAvatarUrl } from "@/lib/avatar";

export interface DeepInstagramFormatRow {
  format: string;
  count: number;
  share_pct: number;
  avg_likes: number;
  avg_comments: number;
  avg_engagement_rate_pct: number | null;
  is_top_format: boolean;
}

export interface DeepInstagramPost {
  shortcode?: string;
  url?: string;
  display_url?: string;
  published_at?: string | null;
  media_type?: string;
  caption?: string;
  likes: number;
  comments: number;
  views?: number;
}

export interface DeepInstagramProfile {
  tenant_id: number;
  client_name: string;
  niche: string;
  handle: string;
  clean_handle: string;
  full_name: string;
  biography: string;
  avatar_url: string;
  followers: number | null;
  following: number | null;
  posts_count: number | null;
  last_synced_at: string | null;
  sync_status: "synced" | "pending_sync" | "missing_handle" | string;
  apify_configured: boolean;
  growth: {
    followers_delta_7d: number | null;
    followers_delta_30d: number | null;
    followers_growth_pct_30d: number | null;
    history_points_count: number;
  };
  engagement: {
    audited_posts_count: number;
    avg_likes: number | null;
    avg_comments: number | null;
    engagement_rate_pct: number | null;
    comment_to_like_ratio_pct: number | null;
    posts_per_week_30d: number | null;
    days_since_last_post: number | null;
    linkpage_clicks_30d: number;
  };
  format_breakdown: DeepInstagramFormatRow[];
  recent_posts: DeepInstagramPost[];
  top_posts: DeepInstagramPost[];
  goals: {
    has_active_plan: boolean;
    plan_id: number | null;
    plan_name: string | null;
    period_label: string | null;
    long_term_brand: Array<{
      id: number;
      metric_code: string;
      family: string;
      label: string;
      actual: number;
      target: number;
      unit: string;
      pct: number;
      pace_status: string;
      primary_source: string;
    }>;
    short_term_activation: Array<{
      id: number;
      metric_code: string;
      family: string;
      label: string;
      actual: number;
      target: number;
      unit: string;
      pct: number;
      pace_status: string;
      primary_source: string;
    }>;
  };
}

interface InstagramDeepPanelProps {
  profile: DeepInstagramProfile | null;
  apiUrl: string;
  headers: Record<string, string>;
  onSynced: () => Promise<void>;
}

export function InstagramDeepPanel({
  profile,
  apiUrl,
  headers,
  onSynced,
}: InstagramDeepPanelProps) {
  const [postTab, setPostTab] = useState<"recent" | "top">("recent");
  const [syncing, setSyncing] = useState(false);
  const [handleInput, setHandleInput] = useState("");
  const [syncMsg, setSyncMsg] = useState("");
  const [avatarFailed, setAvatarFailed] = useState(false);

  const rawAvatarUrl = profile?.avatar_url;
  const resolvedAvatarSrc = getSafeAvatarUrl(rawAvatarUrl);

  useEffect(() => {
    setAvatarFailed(false);
  }, [resolvedAvatarSrc]);

  if (!profile) {
    return (
      <div className="mz-stage p-6 text-center space-y-2">
        <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
          Nenhum perfil carregado
        </p>
        <p className="text-xs text-[var(--mz-muted)]">
          Cadastre um cliente com @ do Instagram acima para iniciar a leitura real.
        </p>
      </div>
    );
  }

  const avatarSrc = resolvedAvatarSrc;
  const initial = (profile.client_name || "M").charAt(0).toUpperCase();
  const isSynced = profile.sync_status === "synced";
  const postsToShow =
    postTab === "top" && profile.top_posts.length > 0
      ? profile.top_posts
      : profile.recent_posts.slice(0, 3);

  const handleSyncNow = async (overrideHandle?: string) => {
    const targetHandle = (overrideHandle || profile.handle || "").trim();
    if (!targetHandle) {
      setSyncMsg("Informe um @ do Instagram válido para sincronizar.");
      return;
    }
    setSyncing(true);
    setSyncMsg("");
    try {
      if (overrideHandle) {
        const patchRes = await fetch(
          `${apiUrl}/api/studio/agency/workspaces/${profile.tenant_id}/instagram`,
          {
            method: "PATCH",
            headers: { ...headers, "Content-Type": "application/json" },
            body: JSON.stringify({ social_handle: targetHandle }),
          }
        );
        if (!patchRes.ok) {
          const pErr = await patchRes.json().catch(() => ({}));
          setSyncMsg(pErr?.detail || "Falha ao vincular @ do Instagram.");
          return;
        }
      }
      const res = await fetch(`${apiUrl}/api/instagram/sync`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({
          handle: targetHandle,
          run_apify_live: true,
          tenant_id: profile.tenant_id,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setSyncMsg(data?.detail || "Falha ao sincronizar perfil.");
        return;
      }
      setHandleInput("");
      await onSynced();
    } catch {
      setSyncMsg("Erro de rede ao sincronizar perfil.");
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="mz-stage p-6 sm:p-7 space-y-6">
      {/* Cabeçalho do Perfil */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4 min-w-0">
          <div className="p-[3px] rounded-full bg-gradient-to-tr from-[#3E2B1D] via-[#C7A86F] to-[#EFEBE0] shrink-0">
            <div className="p-[2px] rounded-full bg-[var(--mz-surface)]">
              {avatarSrc && !avatarFailed ? (
                <img
                  key={avatarSrc}
                  src={avatarSrc}
                  alt={profile.client_name}
                  referrerPolicy="no-referrer"
                  onError={() => setAvatarFailed(true)}
                  className="w-16 h-16 sm:w-20 sm:h-20 rounded-full object-cover"
                />
              ) : (
                <div className="w-16 h-16 sm:w-20 sm:h-20 rounded-full bg-[#131E34] text-[#EFEBE0] flex items-center justify-center font-abhaya text-3xl font-bold">
                  {initial}
                </div>
              )}
            </div>
          </div>

          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight truncate">
                {profile.full_name || profile.client_name}
              </h2>
              {profile.handle && (
                <a
                  href={`https://instagram.com/${profile.clean_handle}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)] hover:border-[#C7A86F]"
                >
                  <Instagram className="w-3.5 h-3.5 text-[#C7A86F]" />
                  <span>{profile.handle}</span>
                  <ExternalLink className="w-3 h-3 text-[var(--mz-gold-text)]" />
                </a>
              )}
            </div>
            <p className="text-xs text-[var(--mz-gold-text)] font-semibold mt-1">
              {profile.niche}
              {profile.last_synced_at
                ? ` · Última leitura: ${new Date(profile.last_synced_at).toLocaleDateString("pt-BR")}`
                : " · Aguardando sincronização"}
            </p>
          </div>
        </div>

        <button
          type="button"
          disabled={syncing || !profile.handle}
          onClick={() => handleSyncNow()}
          className="mz-btn-secondary px-4 py-2 text-xs font-bold inline-flex items-center gap-2 shrink-0 self-start sm:self-center cursor-pointer disabled:opacity-45"
        >
          <RotateCw className={`w-3.5 h-3.5 ${syncing ? "animate-spin" : ""}`} />
          <span>{syncing ? "Sincronizando..." : "Sincronizar Agora"}</span>
        </button>
      </div>

      {syncMsg && (
        <div className="flex items-center gap-2 text-xs text-amber-800 bg-amber-500/10 border border-amber-500/30 rounded-xl px-3 py-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{syncMsg}</span>
        </div>
      )}

      {/* Estado sem @ ou sem sync ainda (Zero números inventados) */}
      {!profile.handle ? (
        <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-dashed border-[#C7A86F] space-y-3">
          <p className="text-xs font-semibold text-[var(--mz-text)]">
            Este cliente ainda não possui um @ do Instagram vinculado. Informe o perfil abaixo para liberar o painel:
          </p>
          <div className="flex flex-col sm:flex-row gap-2">
            <input
              type="text"
              value={handleInput}
              onChange={(e) => setHandleInput(e.target.value)}
              placeholder="@perfil_do_cliente"
              className="flex-1 px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
            <button
              type="button"
              disabled={syncing}
              onClick={() => handleSyncNow(handleInput)}
              className="mz-btn-primary px-4 py-2 text-xs font-bold cursor-pointer"
            >
              Vincular e Sincronizar
            </button>
          </div>
        </div>
      ) : !isSynced ? (
        <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <p className="text-sm font-bold text-[var(--mz-text)]">
              Perfil {profile.handle} vinculado, aguardando primeira coleta real
            </p>
            <p className="text-xs text-[var(--mz-muted)]">
              Não exibimos números simulados. Clique em sincronizar para carregar seguidores, taxa de engajamento real e formatos vencedores.
            </p>
          </div>
          <button
            type="button"
            disabled={syncing}
            onClick={() => handleSyncNow()}
            className="mz-btn-primary px-4 py-2 text-xs font-bold shrink-0 cursor-pointer"
          >
            {syncing ? "Coletando..." : `Sincronizar ${profile.handle}`}
          </button>
        </div>
      ) : (
        <>
          {/* 4 KPIs Reais Profundos */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 border-t border-[var(--mz-rule-subtle)]">
            <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                Seguidores
              </span>
              <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-1 tabular-nums">
                {profile.followers !== null ? profile.followers.toLocaleString("pt-BR") : "—"}
              </p>
              <span className="text-[10px] text-[var(--mz-gold-text)] font-semibold">
                {profile.growth.followers_delta_30d !== null
                  ? `${profile.growth.followers_delta_30d >= 0 ? "+" : ""}${profile.growth.followers_delta_30d.toLocaleString("pt-BR")} em 30d`
                  : "1º snapshot salvo"}
              </span>
            </div>

            <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                Engajamento Real
              </span>
              <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-1 tabular-nums">
                {profile.engagement.engagement_rate_pct !== null
                  ? `${profile.engagement.engagement_rate_pct}%`
                  : "—"}
              </p>
              <span className="text-[10px] text-[var(--mz-muted)]">
                Média {profile.engagement.avg_likes ?? 0} curt. · {profile.engagement.avg_comments ?? 0} com.
              </span>
            </div>

            <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                Cadência (30d)
              </span>
              <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-1 tabular-nums">
                {profile.engagement.posts_per_week_30d !== null
                  ? `${profile.engagement.posts_per_week_30d}/sem`
                  : "—"}
              </p>
              <span className="text-[10px] text-[var(--mz-muted)]">
                {profile.engagement.days_since_last_post !== null
                  ? `Último post há ${profile.engagement.days_since_last_post}d`
                  : `${profile.engagement.audited_posts_count} posts auditados`}
              </span>
            </div>

            <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                Cliques na Bio (30d)
              </span>
              <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] mt-1 tabular-nums">
                {profile.engagement.linkpage_clicks_30d.toLocaleString("pt-BR")}
              </p>
              <span className="text-[10px] text-[var(--mz-muted)]">
                Linkpage verificada
              </span>
            </div>
          </div>

          {profile.biography && (
            <div className="text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed whitespace-pre-line border-l-2 border-[#C7A86F] pl-4 py-1">
              {profile.biography}
            </div>
          )}

          {/* Breakdown por Formato */}
          {profile.format_breakdown.length > 0 && (
            <div className="space-y-2.5">
              <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] flex items-center gap-1.5">
                <TrendingUp className="w-3.5 h-3.5" /> Desempenho Real por Formato
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {profile.format_breakdown.map((fmt) => (
                  <div
                    key={fmt.format}
                    className={`p-3 rounded-xl border ${
                      fmt.is_top_format
                        ? "bg-[#131E34]/5 border-[#C7A86F]"
                        : "bg-[var(--mz-subtle)] border-[var(--mz-rule)]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-[var(--mz-text)]">{fmt.format}</span>
                      {fmt.is_top_format && (
                        <span className="px-2 py-0.5 rounded-full bg-[#C7A86F]/25 text-[#3E2B1D] font-mono text-[9px] font-bold uppercase">
                          Líder
                        </span>
                      )}
                    </div>
                    <div className="mt-1.5 text-[11px] text-[var(--mz-muted)] space-y-0.5">
                      <p>
                        {fmt.count} peças ({fmt.share_pct}%)
                      </p>
                      <p className="font-semibold text-[var(--mz-text)]">
                        {fmt.avg_likes} curt. · {fmt.avg_comments} com./post
                        {fmt.avg_engagement_rate_pct !== null ? ` (${fmt.avg_engagement_rate_pct}%)` : ""}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Posts Reais */}
          {postsToShow.length > 0 && (
            <div className="space-y-3 pt-1">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)]">
                  Publicações Auditadas
                </span>
                <div className="inline-flex rounded-xl bg-[var(--mz-subtle)] p-0.5 border border-[var(--mz-rule)]">
                  <button
                    type="button"
                    onClick={() => setPostTab("recent")}
                    className={`px-2.5 py-1 rounded-lg text-[10px] font-bold cursor-pointer ${
                      postTab === "recent" ? "bg-[#131E34] text-[#EFEBE0]" : "text-[var(--mz-muted)]"
                    }`}
                  >
                    Mais Recentes
                  </button>
                  <button
                    type="button"
                    onClick={() => setPostTab("top")}
                    className={`px-2.5 py-1 rounded-lg text-[10px] font-bold cursor-pointer ${
                      postTab === "top" ? "bg-[#131E34] text-[#EFEBE0]" : "text-[var(--mz-muted)]"
                    }`}
                  >
                    Top Performance
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {postsToShow.slice(0, 3).map((post, idx) => {
                  const img = post.display_url ? getSafeAvatarUrl(post.display_url) : null;
                  return (
                    <a
                      key={post.shortcode || idx}
                      href={post.url || `https://instagram.com/${profile.clean_handle}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="group relative aspect-[4/5] rounded-2xl overflow-hidden bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[#C7A86F] transition-all block"
                    >
                      {img ? (
                        <img
                          src={img}
                          alt={post.caption || "Publicação"}
                          referrerPolicy="no-referrer"
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                        />
                      ) : (
                        <div className="w-full h-full flex flex-col justify-between p-4">
                          <span className="text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                            {post.media_type || "Post"}
                          </span>
                          <p className="text-xs text-[var(--mz-text)] line-clamp-4 leading-relaxed">
                            {post.caption || "Publicação real do perfil."}
                          </p>
                          <div className="flex items-center gap-3 text-xs text-[var(--mz-muted)] pt-2 border-t border-[var(--mz-rule-subtle)]">
                            <span className="flex items-center gap-1 font-semibold">
                              <Heart className="w-3.5 h-3.5 text-[#C7A86F] fill-current" /> {post.likes}
                            </span>
                            <span className="flex items-center gap-1 font-semibold">
                              <MessageCircle className="w-3.5 h-3.5" /> {post.comments}
                            </span>
                          </div>
                        </div>
                      )}
                      {img && (
                        <div className="absolute inset-x-0 bottom-0 p-3 bg-gradient-to-t from-black/85 via-black/45 to-transparent text-white flex items-center justify-between text-xs font-bold">
                          <span className="uppercase text-[9px] tracking-wider opacity-90">
                            {post.media_type || "Post"}
                          </span>
                          <div className="flex items-center gap-2.5">
                            <span className="flex items-center gap-1">
                              <Heart className="w-3 h-3 text-[#C7A86F] fill-current" /> {post.likes}
                            </span>
                            <span className="flex items-center gap-1">
                              <MessageCircle className="w-3 h-3" /> {post.comments}
                            </span>
                          </div>
                        </div>
                      )}
                    </a>
                  );
                })}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
