"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { apiFetch, getToken } from "../api";
import type { PortfolioInstagramProfile } from "../ClientInstagramStrip";
import type { DeepInstagramProfile } from "../InstagramDeepPanel";
import type { OpportunityItem, SwipeReferenceItem } from "../MarketRadar";
import type { CockpitTaskItem } from "./ActiveDecisionsAndOlavoCard";
import type {
  BrandDecisionItem,
  BrandHealthSummaryPayload,
  OverviewCockpitPayload,
} from "./types";

export interface PortalStatus {
  client_name?: string;
  project_name?: string;
  niche?: string;
  has_briefing?: boolean;
  has_strategy?: boolean;
  has_landing_page?: boolean;
  strategy_summary?: { positioning?: string; promise?: string; pillars?: string[] };
  metrics?: { completed_tasks?: number; pending_tasks?: number };
}

const ACTIVE_TENANT_KEY = "marco_zero_active_tenant_id";

function readStoredSwipeReferences(): SwipeReferenceItem[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem("marco_zero_swipe_v2");
    const parsed = raw ? JSON.parse(raw) : [];
    if (!Array.isArray(parsed)) return [];
    return parsed.map((item: any, idx: number) => ({
      id: String(item.id || `swipe-${idx}`),
      title: item.title || "Referência Estratégica",
      category: item.category || "Swipe File",
      hook: item.hook || "",
      whyItWorked: item.whyItWorked || "",
      format: item.format || "Conteúdo",
      sourceUrl: item.sourceUrl || "",
    }));
  } catch {
    return [];
  }
}

export function useCockpitDashboard(selectGlobalClient: (tenantId: number) => void) {
  const [loading, setLoading] = useState(true);
  const [activeTenantId, setActiveTenantId] = useState<number | null>(null);
  const activeTenantIdRef = useRef<number | null>(null);
  const fetchAbortRef = useRef<AbortController | null>(null);

  const [portfolioProfiles, setPortfolioProfiles] = useState<PortfolioInstagramProfile[]>([]);
  const [deepProfile, setDeepProfile] = useState<DeepInstagramProfile | null>(null);
  const [status, setStatus] = useState<PortalStatus | null>(null);
  const [cockpit, setCockpit] = useState<OverviewCockpitPayload | null>(null);
  const [brandHealth, setBrandHealth] = useState<BrandHealthSummaryPayload | null>(null);
  const [decisions, setDecisions] = useState<BrandDecisionItem[]>([]);
  const [opportunities, setOpportunities] = useState<OpportunityItem[]>([]);
  const [references, setReferences] = useState<SwipeReferenceItem[]>([]);
  const [tasks, setTasks] = useState<CockpitTaskItem[]>([]);

  const getHeaders = useCallback((): Record<string, string> => {
    const token = getToken();
    return token ? { Authorization: `Bearer ${token}` } : {};
  }, []);

  const loadTenantCockpitSlices = useCallback(
    async (tenantId: number, signal?: AbortSignal) => {
      const qs = `?tenant_id=${tenantId}`;
      const [cockpitRes, healthRes, decisionsRes] = await Promise.allSettled([
        apiFetch<OverviewCockpitPayload>(`/api/overview/cockpit${qs}`, { signal }),
        apiFetch<BrandHealthSummaryPayload>(`/api/brand-health/summary${qs}`, { signal }),
        apiFetch<{ decisions?: BrandDecisionItem[] }>(`/api/decisions${qs}&status=active`, { signal }),
      ]);
      if (signal?.aborted) return;

      setCockpit(cockpitRes.status === "fulfilled" ? cockpitRes.value : null);
      setBrandHealth(healthRes.status === "fulfilled" ? healthRes.value : null);
      setDecisions(
        decisionsRes.status === "fulfilled" && Array.isArray(decisionsRes.value?.decisions)
          ? decisionsRes.value.decisions
          : []
      );
    },
    []
  );

  const fetchDashboardData = useCallback(
    async (preferredTenantId?: number | null) => {
      fetchAbortRef.current?.abort();
      const controller = new AbortController();
      fetchAbortRef.current = controller;
      const { signal } = controller;

      setLoading(true);
      const savedTid =
        preferredTenantId ??
        (typeof window !== "undefined"
          ? Number(localStorage.getItem(ACTIVE_TENANT_KEY) || "") || null
          : null);

      try {
        const deepQs = savedTid ? `?tenant_id=${savedTid}` : "";
        const [profilesRes, deepRes, statusRes, radarRes, tasksRes, swipeApiRes] =
          await Promise.allSettled([
            apiFetch<{ profiles?: PortfolioInstagramProfile[] }>(`/api/instagram/portfolio-profiles`, { signal }),
            apiFetch<DeepInstagramProfile>(`/api/instagram/deep-profile${deepQs}`, { signal }),
            apiFetch<any>(`/api/client-portal/status${deepQs}`, { signal }),
            apiFetch<any>(`/api/radar/opportunities`, { signal }),
            apiFetch<any>(`/api/projects/tasks`, { signal }),
            apiFetch<any>(`/api/library/items?limit=10`, { signal }),
          ]);
        if (signal.aborted) return;

        if (profilesRes.status === "fulfilled") {
          setPortfolioProfiles(Array.isArray(profilesRes.value?.profiles) ? profilesRes.value.profiles : []);
        }

        let resolvedTenantId = savedTid;
        if (deepRes.status === "fulfilled" && deepRes.value) {
          setDeepProfile(deepRes.value);
          resolvedTenantId = deepRes.value.tenant_id;
          setActiveTenantId(resolvedTenantId);
          if (typeof window !== "undefined") {
            localStorage.setItem(ACTIVE_TENANT_KEY, String(resolvedTenantId));
          }
        } else if (savedTid) {
          const fallbackDeep = await apiFetch<DeepInstagramProfile>(`/api/instagram/deep-profile`, { signal }).catch(
            () => null
          );
          if (!signal.aborted && fallbackDeep) {
            setDeepProfile(fallbackDeep);
            resolvedTenantId = fallbackDeep.tenant_id;
            setActiveTenantId(resolvedTenantId);
            if (typeof window !== "undefined") {
              localStorage.setItem(ACTIVE_TENANT_KEY, String(resolvedTenantId));
            }
          }
        }

        if (statusRes.status === "fulfilled" && statusRes.value) {
          const d = statusRes.value;
          setStatus({
            client_name: d.client_name || d.name || "Estrategista",
            project_name: d.project_name || "Sua Marca",
            niche: d.niche || "Negócios & Autoridade",
            has_briefing: Boolean(d.has_briefing || d.briefing_completed),
            has_strategy: Boolean(d.has_strategy || d.study_status === "ready" || d.study_status === "completed"),
            has_landing_page: Boolean(d.has_landing_page),
            strategy_summary: d.strategy_summary,
            metrics: d.metrics || {},
          });
        }

        if (radarRes.status === "fulfilled") {
          const raw = radarRes.value;
          const list = Array.isArray(raw) ? raw : raw?.opportunities || raw?.trends || raw?.items || [];
          setOpportunities(
            list.map((item: any, idx: number) => ({
              id: item.id || `opp-${idx}`,
              title: item.title || item.headline || "Oportunidade de Mercado",
              summary: item.summary || "",
              angle: item.angle || item.recommended_action?.editorial_angle || item.description || "",
              suggestedFormat: item.suggestedFormat || item.recommended_action?.format || item.format || "Carrossel",
              urgency: item.urgency || "ALTA",
              whyItMatters: item.whyItMatters || item.why_matters || "",
              url: item.url || item.evidence_sources?.[0]?.url || "",
              newsType: item.recommended_action?.news_type || item.opportunity_type || "materia_jornal",
              newsSource:
                item.recommended_action?.news_source || item.evidence_sources?.[0]?.source || item.source || "Imprensa",
              seoData: item.recommended_action?.seo_data,
              audienceDemand: item.recommended_action?.audience_demand,
              editorialAngle: item.recommended_action?.editorial_angle || item.angle,
              contentHook: item.recommended_action?.content_hook,
              viralScore: Math.round(item.relevance_score || item.viralScore || 92),
            }))
          );
        }

        if (tasksRes.status === "fulfilled") {
          const tData = tasksRes.value;
          setTasks(Array.isArray(tData) ? tData : tData?.tasks || []);
        }

        const localRefs = readStoredSwipeReferences();
        if (localRefs.length > 0) {
          setReferences(localRefs);
        } else if (swipeApiRes.status === "fulfilled") {
          const swData = swipeApiRes.value;
          const list = Array.isArray(swData) ? swData : swData?.items || [];
          setReferences(
            list.map((item: any, idx: number) => ({
              id: String(item.id || `swipe-api-${idx}`),
              title: item.title || item.title_or_hook || "Referência de Acervo",
              category: item.category || "Swipe File",
              hook: item.title_or_hook || item.hook || "",
              whyItWorked: item.whyItWorked || item.content || "",
              format: item.format || "Conteúdo",
              sourceUrl: item.sourceUrl || "",
            }))
          );
        }

        if (resolvedTenantId) {
          await loadTenantCockpitSlices(resolvedTenantId, signal);
        }
      } finally {
        if (!signal.aborted) setLoading(false);
      }
    },
    [loadTenantCockpitSlices]
  );

  useEffect(() => {
    activeTenantIdRef.current = activeTenantId;
  }, [activeTenantId]);

  useEffect(() => {
    fetchDashboardData();
    const onUpdated = () => fetchDashboardData(activeTenantIdRef.current);
    const onGlobalClientChanged = (ev: Event) => {
      const tid = (ev as CustomEvent<{ tenantId?: number }>).detail?.tenantId;
      if (tid && tid !== activeTenantIdRef.current) {
        fetchDashboardData(tid);
      }
    };
    window.addEventListener("marco_zero_profile_updated", onUpdated);
    window.addEventListener("marco_zero_active_client_changed", onGlobalClientChanged);
    return () => {
      fetchAbortRef.current?.abort();
      window.removeEventListener("marco_zero_profile_updated", onUpdated);
      window.removeEventListener("marco_zero_active_client_changed", onGlobalClientChanged);
    };
  }, [fetchDashboardData]);

  const handleSelectTenant = useCallback(
    async (tenantId: number) => {
      if (tenantId === activeTenantIdRef.current) return;
      setActiveTenantId(tenantId);
      selectGlobalClient(tenantId);
      await fetchDashboardData(tenantId);
    },
    [fetchDashboardData, selectGlobalClient]
  );

  const handleSaveOpportunityToSwipe = useCallback((item: OpportunityItem) => {
    if (typeof window === "undefined") return;
    try {
      const raw = localStorage.getItem("marco_zero_swipe_v2");
      const current = raw ? JSON.parse(raw) : [];
      const updated = [
        {
          id: `opp-${item.id}-${Date.now()}`,
          title: item.title,
          category: "Ganchos",
          format: item.suggestedFormat || "Reels / Carrossel",
          hook: item.title,
          whyItWorked: item.whyItMatters || item.angle || "Pauta salva do Radar de Mercado.",
          sourceUrl: item.url || "",
          savedAt: "Agora",
          favorite: true,
        },
        ...current,
      ];
      localStorage.setItem("marco_zero_swipe_v2", JSON.stringify(updated));
      setReferences(readStoredSwipeReferences());
    } catch {
      // ignore
    }
  }, []);

  return {
    loading,
    activeTenantId,
    portfolioProfiles,
    deepProfile,
    status,
    cockpit,
    brandHealth,
    decisions,
    opportunities,
    references,
    tasks,
    getHeaders,
    fetchDashboardData,
    loadTenantCockpitSlices,
    handleSelectTenant,
    handleSaveOpportunityToSwipe,
  };
}
