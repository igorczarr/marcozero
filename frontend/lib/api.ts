// frontend/lib/api.ts

// O endereço do nosso Motor Lógico (Python/FastAPI) com apontamento Cloud-Native
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

// Função tática para resgatar o Crachá de Segurança (Token)
const getAuthToken = () => {
  if (typeof window !== "undefined") {
    return sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token");
  }
  return null;
};

async function fetchAPI(
  endpoint: string,
  options: RequestInit & { timeoutMs?: number } = {},
  retries?: number
) {
  const token = getAuthToken();
  const method = (options.method || "GET").toUpperCase();
  const maxRetries = retries ?? (method === "GET" ? 1 : 0);
  const timeoutMs = options.timeoutMs ?? 15_000;

  const defaultHeaders: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (token) {
    defaultHeaders["Authorization"] = `Bearer ${token}`;
  }

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    const controller = new AbortController();
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, timeoutMs);

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        signal: controller.signal,
        headers: {
          ...defaultHeaders,
          ...options.headers,
        },
      });

      if (response.status === 401) {
        if (typeof window !== "undefined") {
          localStorage.removeItem("orion_token");
          sessionStorage.removeItem("orion_token");
          window.location.href = "/";
        }
        const authErr: any = new Error("Sessão expirada ou acesso negado.");
        authErr.status = 401;
        throw authErr;
      }

      let data: any = null;
      try {
        const rawText = await response.text();
        if (rawText && rawText.trim().length > 0) {
          data = JSON.parse(rawText);
        }
      } catch {
        data = null;
      }

      if (response.status === 402) {
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("marco_zero_billing_suspended", {
              detail: {
                code: data?.code || "BILLING_SUSPENDED",
                detail: data?.detail || "Assinatura suspensa.",
                invoice_url: data?.invoice_url || null,
              },
            })
          );
        }
        const billingErr: any = new Error(
          typeof data?.detail === "string"
            ? data.detail
            : "Assinatura suspensa. Regularize para continuar."
        );
        billingErr.status = 402;
        throw billingErr;
      }

      if (!response.ok) {
        const msg =
          typeof data?.detail === "string"
            ? data.detail
            : data?.message || `Falha na requisição (${response.status}).`;
        const httpErr: any = new Error(msg);
        httpErr.status = response.status;
        throw httpErr;
      }

      return data;
    } catch (error: any) {
      const isHttpError = typeof error?.status === "number" && error.status >= 400 && error.status < 600;
      const errToThrow = timedOut
        ? Object.assign(new Error("Tempo limite excedido ao comunicar com o servidor."), { status: 408 })
        : error;
      if (attempt >= maxRetries || isHttpError || timedOut) {
        console.warn(`[Marco Zero API] Falha na rota ${endpoint}: ${errToThrow?.message || String(errToThrow)}`);
        throw errToThrow;
      }
      await new Promise((res) => setTimeout(res, 500 * (attempt + 1)));
    } finally {
      clearTimeout(timer);
    }
  }
}

// === O CATÁLOGO DE SERVIÇOS (As armas que a tela pode puxar) ===

export const OrionAPI = {
  
  // 1. Aciona o nosso radar em tempo real
  getTrendRadar: (username: string) => 
    fetchAPI(`/api/scout/trend-radar/${username}`, { method: "GET" }),

  // 2. GERAÇÃO DE ESTRATÉGIA (O Motor de IA)
  generateBriefing: (trendTopic: string, competitor: string) =>
    fetchAPI(`/api/ai/generate-briefing`, {
      method: "POST",
      body: JSON.stringify({ trend_topic: trendTopic, competitor: competitor })
    }),

  // === FLUXO DE 2FA / TOTP ===
  setupTotp: () =>
    fetchAPI(`/api/auth/totp/setup`, { method: "POST" }),
    
  verifyTotp: (code: string) =>
    fetchAPI(`/api/auth/totp/verify-enable`, { method: "POST", body: JSON.stringify({ code }) }),

  getProfile: () =>
    fetchAPI(`/api/auth/me`, { method: "GET" }),

  updateProfile: (data: { name?: string; email?: string; password?: string; avatar_url?: string }) =>
    fetchAPI(`/api/auth/profile`, { method: "PUT", body: JSON.stringify(data) }),
    
  // Garanta que o nome seja 'force-sync' para bater com o backend acima
  // Nota: Rota removida pois não há endpoint de force-sync no backend.

  // === NOVAS ARMAS LIGADAS AO MOTOR MULTI-TENANT E NOVAS TELAS ===

  // 3. GESTÃO DE CLIENTES (TENANTS)
  getTenants: () => 
    fetchAPI(`/api/tenants`, { method: "GET" }),
  
  // CORREÇÃO: Adicionado 'keywords' na tipagem, pois o schema TenantCreate no backend o exige.
  createTenant: (tenantData: { name: string, social_handle: string, niche: string, personas: string, competitors: string, keywords: string }) => 
    fetchAPI(`/api/tenants`, {
      method: "POST",
      body: JSON.stringify(tenantData),
    }),

  updateTenant: (tenantId: number, tenantData: { name?: string, social_handle?: string, niche?: string, personas?: string, competitors?: string, keywords?: string }) => 
    fetchAPI(`/api/tenants/${tenantId}`, {
      method: "PUT",
      body: JSON.stringify(tenantData),
    }),

  // 4. A ARENA (CONCORRENTES E AD INTEL)
  getArenaData: (tenantId: number) => 
    fetchAPI(`/api/scout/arena/${tenantId}`, { method: "GET" }),

  // 5. SCOUT (OUVIDORIA SOCIAL)
  getSocialListening: (tenantId: number) => 
    fetchAPI(`/api/scout/social-listening/${tenantId}`, { method: "GET" }),

  // 6. GAMIFICAÇÃO
  getGamificationStatus: () => 
    fetchAPI(`/api/gamification/dashboard`, { method: "GET" }),

  // 7. GERAÇÃO DE DOSSIÊ COMPLETO
  generateDossier: (tenantId: number) => 
    fetchAPI(`/api/reports/dossier/${tenantId}`, { method: "GET" }),

  // 8. GERAÇÃO TÁTICA SOB DEMANDA (NOVA ARMA: RADAR TRÍPLICE)
  generateTacticalCopy: (tenantId: number, sourceType: 'trend' | 'proof', content: string) =>
    fetchAPI(`/api/copy-chief/generate/${tenantId}`, {
      method: "POST",
      body: JSON.stringify({ 
        request_type: sourceType, 
        brief: content,
        parameters: {}
      }),
    }),

  // === NOVAS ARMAS PARA O DASHBOARD (MIGRAÇÃO FASE 1.3) ===
  getDashboardGlobal: (timeframe: string) =>
    fetchAPI(`/api/dashboard/global?timeframe=${timeframe}`, { method: "GET" }),

  getBranding: (tenantId: number) =>
    fetchAPI(`/api/branding/${tenantId}`, { method: "GET" }),

  updateBranding: (tenantId: number, data: any) =>
    fetchAPI(`/api/branding/${tenantId}`, { method: "POST", body: JSON.stringify(data) }),


  getOracle: (tenantId: number) =>
    fetchAPI(`/api/oracle/${tenantId}`, { method: "GET" }),

  getShowrunner: (tenantId: number) =>
    fetchAPI(`/api/showrunner/${tenantId}`, { method: "GET" }),

  getCopyChiefStatus: (taskId: string) =>
    fetchAPI(`/api/copy-chief/status/${taskId}`, { method: "GET" }),

  // === TESSERA (KANBAN) ===
  getTesseraColumns: (tenantId: number) =>
    fetchAPI(`/api/tessera/${tenantId}/columns`, { method: "GET" }),

  createTesseraColumn: (tenantId: number, data: any) =>
    fetchAPI(`/api/tessera/${tenantId}/columns`, { method: "POST", body: JSON.stringify(data) }),

  updateTesseraColumn: (columnId: number, data: any) =>
    fetchAPI(`/api/tessera/columns/${columnId}`, { method: "PATCH", body: JSON.stringify(data) }),

  deleteTesseraColumn: (columnId: number) =>
    fetchAPI(`/api/tessera/columns/${columnId}`, { method: "DELETE" }),

  createTesseraTask: (columnId: number, data: any) =>
    fetchAPI(`/api/tessera/columns/${columnId}/tasks`, { method: "POST", body: JSON.stringify(data) }),

  updateTesseraTask: (taskId: number, data: any) =>
    fetchAPI(`/api/tessera/tasks/${taskId}`, { method: "PATCH", body: JSON.stringify(data) }),

  deleteTesseraTask: (taskId: number) =>
    fetchAPI(`/api/tessera/tasks/${taskId}`, { method: "DELETE" }),

  // === CONTENT FORGE (ORGÂNICO) ===
  cfGenerateScripts: (tenantId: number) =>
    fetchAPI(`/api/content-forge/scripts/generate/${tenantId}`, { method: "POST" }),
    
  cfGetScripts: (tenantId: number) =>
    fetchAPI(`/api/content-forge/scripts/${tenantId}`, { method: "GET" }),
    
  cfDeepDive: (tenantId: number) =>
    fetchAPI(`/api/content-forge/audience/${tenantId}/deep-dive`, { method: "POST" }),
    
  cfTrendingRadar: (tenantId: number) =>
    fetchAPI(`/api/content-forge/audience/${tenantId}/trending`, { method: "POST" }),
    
  cfGetAudienceIntel: (tenantId: number) =>
    fetchAPI(`/api/content-forge/audience/${tenantId}`, { method: "GET" }),
    
  cfGeneratePlan: (tenantId: number, data: { period_type: string, period_label: string }) =>
    fetchAPI(`/api/content-forge/plan/${tenantId}`, { method: "POST", body: JSON.stringify(data) }),
    
  cfGetPlans: (tenantId: number) =>
    fetchAPI(`/api/content-forge/plan/${tenantId}`, { method: "GET" }),
    
  cfGeneratePieces: (planId: number) =>
    fetchAPI(`/api/content-forge/pieces/${planId}/generate`, { method: "POST" }),
    
  cfGetPieces: (planId: number) =>
    fetchAPI(`/api/content-forge/pieces/${planId}`, { method: "GET" }),
    
  cfExportPDF: (planId: number) =>
    fetchAPI(`/api/content-forge/export/${planId}/pdf`, { method: "GET" }),

};