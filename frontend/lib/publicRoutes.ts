const PUBLIC_EXACT_ROUTES = new Set<string>([
  "/",
  "/login",
  "/trial",
  "/ativar",
  "/reset-password",
  "/seguranca",
  "/changelog",
  "/privacidade",
  "/termos",
  "/raio-x",
  "/mercado",
]);

const PUBLIC_PREFIXES: readonly string[] = [
  "/login/sso-callback",
  "/trial/",
  "/ativar/",
  "/p/",
  "/r/",
  "/aprovacao/",
  "/mercado/",
  "/raio-x/",
];

export function isPublicPathname(pathname: string | null | undefined): boolean {
  if (!pathname) return false;
  const normalized = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  if (PUBLIC_EXACT_ROUTES.has(normalized)) return true;
  return PUBLIC_PREFIXES.some((prefix) => normalized.startsWith(prefix));
}
