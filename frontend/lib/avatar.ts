/**
 * Utilitário soberano para URLs de Avatar e Identidade Visual.
 * 
 * Contorna bloqueios de CORS e CORP (Cross-Origin-Resource-Policy) da Meta/Instagram
 * (ex: net::ERR_BLOCKED_BY_RESPONSE.NotSameOrigin) direcionando qualquer URL do CDN
 * do Instagram através do proxy com cabeçalhos cross-origin abertos da nossa API.
 */

export function getSafeAvatarUrl(url?: string | null): string | null {
  if (!url) return null;
  const trimmed = url.trim();
  if (!trimmed) return null;

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const withBust = (raw: string): string => {
    if (!raw.includes("/api/instagram/avatar/") || raw.includes("v=")) return raw;
    return `${raw}${raw.includes("?") ? "&" : "?"}v=ig3`;
  };

  // Se já for uma rota relativa da API
  if (trimmed.startsWith("/api/")) {
    return `${API_URL}${withBust(trimmed)}`;
  }

  // Se for uma rota que já é o proxy da nossa API com domínio completo
  if (trimmed.includes("/api/instagram/avatar")) {
    if (trimmed.startsWith("http://") || trimmed.startsWith("https://")) {
      return withBust(trimmed);
    }
    return `${API_URL}${trimmed.startsWith("/") ? "" : "/"}${withBust(trimmed)}`;
  }

  // Se for URL externa do Instagram ou Facebook CDN sujeita a bloqueio CORP (NotSameOrigin)
  if (
    trimmed.includes("cdninstagram.com") ||
    trimmed.includes("fbcdn.net") ||
    trimmed.includes("instagram.com")
  ) {
    return `${API_URL}/api/instagram/avatar-proxy?url=${encodeURIComponent(trimmed)}`;
  }

  // Se for URL absoluta segura externa
  if (trimmed.startsWith("http://") || trimmed.startsWith("https://")) {
    return trimmed;
  }

  // Se for caminho relativo genérico
  return `${API_URL}${trimmed.startsWith("/") ? "" : "/"}${trimmed}`;
}
