// frontend/lib/gtm.ts

export const GTM_ID = "G-THWRY46SCN";

declare global {
  interface Window {
    dataLayer: any[];
    gtag?: (...args: any[]) => void;
  }
}

const PII_KEYS_BLACKLIST = [
  "email",
  "whatsapp",
  "phone",
  "telefone",
  "name",
  "nome",
  "instagram",
  "ip",
];

function sanitizeParams(params: Record<string, any>): Record<string, any> {
  const sanitized: Record<string, any> = {};
  for (const [key, value] of Object.entries(params)) {
    const keyLower = key.toLowerCase();
    const isPii = PII_KEYS_BLACKLIST.some((pii) => keyLower.includes(pii));
    if (!isPii) {
      sanitized[key] = value;
    }
  }
  return sanitized;
}

/**
 * Dispara eventos para o Google Tag Manager / GA4 com filtro estrito de PII (D1 §6.2)
 */
export function sendGTMEvent(eventName: string, eventParams: Record<string, any> = {}) {
  if (typeof window === "undefined") return;

  const cleanParams = sanitizeParams(eventParams);

  window.dataLayer = window.dataLayer || [];

  const payload = {
    event: eventName,
    timestamp: new Date().toISOString(),
    ...cleanParams,
  };

  window.dataLayer.push(payload);

  if (typeof window.gtag === "function") {
    try {
      window.gtag("event", eventName, cleanParams);
    } catch (e) {
      console.warn("[GTM] Fallback gtag error:", e);
    }
  }

  if (process.env.NODE_ENV !== "production") {
    console.log(`[GTM Event: ${eventName}]`, payload);
  }
}
