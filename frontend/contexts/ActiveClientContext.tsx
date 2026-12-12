"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import type { PortfolioInstagramProfile } from "@/components/dashboard/marco-zero/ClientInstagramStrip";

const ACTIVE_TENANT_STORAGE_KEY = "marco_zero_active_tenant_id";

interface ActiveClientContextValue {
  profiles: PortfolioInstagramProfile[];
  activeTenantId: number | null;
  activeClient: PortfolioInstagramProfile | null;
  loadingClients: boolean;
  selectClient: (tenantId: number) => void;
  refreshClients: (preferredTenantId?: number | null) => Promise<void>;
}

const ActiveClientContext = createContext<ActiveClientContextValue>({
  profiles: [],
  activeTenantId: null,
  activeClient: null,
  loadingClients: false,
  selectClient: () => {},
  refreshClients: async () => {},
});

function readAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
}

export function ActiveClientProvider({ children }: { children: React.ReactNode }) {
  const [profiles, setProfiles] = useState<PortfolioInstagramProfile[]>([]);
  const [activeTenantId, setActiveTenantId] = useState<number | null>(null);
  const [loadingClients, setLoadingClients] = useState(true);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const selectClient = useCallback((tenantId: number) => {
    setActiveTenantId(tenantId);
    if (typeof window !== "undefined") {
      localStorage.setItem(ACTIVE_TENANT_STORAGE_KEY, String(tenantId));
      window.dispatchEvent(
        new CustomEvent("marco_zero_active_client_changed", { detail: { tenantId } })
      );
    }
  }, []);

  const refreshClients = useCallback(
    async (preferredTenantId?: number | null) => {
      const token = readAuthToken();
      if (!token) {
        setLoadingClients(false);
        return;
      }
      setLoadingClients(true);
      try {
        const res = await fetch(`${API_URL}/api/instagram/portfolio-profiles`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) return;
        const data = await res.json();
        const list: PortfolioInstagramProfile[] = Array.isArray(data.profiles)
          ? data.profiles
          : [];
        setProfiles(list);

        const storedRaw =
          typeof window !== "undefined"
            ? localStorage.getItem(ACTIVE_TENANT_STORAGE_KEY)
            : null;
        const candidateId = preferredTenantId ?? (storedRaw ? Number(storedRaw) || null : null);
        const matched = candidateId
          ? list.find((p) => p.tenant_id === candidateId)
          : undefined;
        const resolvedId = matched ? matched.tenant_id : list[0]?.tenant_id ?? null;

        setActiveTenantId(resolvedId);
        if (resolvedId !== null && typeof window !== "undefined") {
          localStorage.setItem(ACTIVE_TENANT_STORAGE_KEY, String(resolvedId));
        }
      } catch {
        // Fallback silencioso caso o backend esteja indisponível
      } finally {
        setLoadingClients(false);
      }
    },
    [API_URL]
  );

  useEffect(() => {
    refreshClients();
    const onProfileUpdated = () => refreshClients();
    window.addEventListener("marco_zero_profile_updated", onProfileUpdated);
    return () => window.removeEventListener("marco_zero_profile_updated", onProfileUpdated);
  }, [refreshClients]);

  const activeClient =
    profiles.find((p) => p.tenant_id === activeTenantId) || profiles[0] || null;

  return (
    <ActiveClientContext.Provider
      value={{
        profiles,
        activeTenantId,
        activeClient,
        loadingClients,
        selectClient,
        refreshClients,
      }}
    >
      {children}
    </ActiveClientContext.Provider>
  );
}

export function useActiveClient() {
  return useContext(ActiveClientContext);
}
