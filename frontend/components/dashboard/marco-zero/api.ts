"use client";

import { useCallback, useEffect, useRef, useState } from "react";

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
export const API_BASE = API_URL;

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");
}
export const getAuthToken = getToken;

export async function apiFetch<T = unknown>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init.headers || {}),
    },
  });

  if (res.status === 401) {
    if (typeof window !== "undefined") {
      localStorage.removeItem("orion_token");
      sessionStorage.removeItem("orion_token");
      window.location.href = "/";
    }
    throw new Error("Sessão expirada.");
  }

  let body: any = null;
  try {
    body = await res.json();
  } catch {
    body = null;
  }

  if (res.status === 402) {
    if (typeof window !== "undefined") {
      window.dispatchEvent(
        new CustomEvent("marco_zero_billing_suspended", {
          detail: {
            code: body?.code || "BILLING_SUSPENDED",
            detail: body?.detail || "Assinatura suspensa.",
            invoice_url: body?.invoice_url || null,
          },
        })
      );
    }
  }

  if (!res.ok) {
    throw new Error(body?.detail || body?.message || `Falha na requisição (${res.status}).`);
  }
  return body as T;
}

export interface ApiSlice<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  reload: (pathOverride?: string) => void;
  setData: (value: T | null) => void;
}

/**
 * Cada bloco da interface carrega de forma independente: se uma fonte falhar,
 * apenas aquele bloco declara a lacuna — o resto do painel continua utilizável.
 */
export function useApi<T>(path: string | null): ApiSlice<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState<boolean>(Boolean(path));
  const [error, setError] = useState<string | null>(null);
  const [nonce, setNonce] = useState(0);
  const override = useRef<string | null>(null);

  useEffect(() => {
    if (!path) {
      setLoading(false);
      return;
    }
    let alive = true;
    const target = override.current ?? path;
    override.current = null;
    setLoading(true);
    setError(null);
    apiFetch<T>(target)
      .then((d) => {
        if (alive) setData(d);
      })
      .catch((e: Error) => {
        if (alive) setError(e.message || "Falha ao carregar.");
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [path, nonce]);

  const reload = useCallback((pathOverride?: string) => {
    override.current = pathOverride ?? null;
    setNonce((n) => n + 1);
  }, []);

  return { data, loading, error, reload, setData };
}
