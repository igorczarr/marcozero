"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import { useTenant } from "@/contexts/TenantContext";

// =========================================================================
// DICIONÁRIO DE ROTAS (Mapeia a URL para o Nome da Aba)
// =========================================================================
const routeMap: Record<string, string> = {
  "/": "Autenticação",
  "/dashboard": "Trackrecord",
  "/dashboard/scout": "Scout & Persona",
  "/dashboard/branding": "Brand Equity",
  "/dashboard/competitors": "A Arena",
  "/dashboard/oracle": "Oráculo",
  "/dashboard/showrunner": "Showrunner",
  "/dashboard/conversion": "O Fechador",
  "/dashboard/settings": "System Config"
};

export function DynamicTitleWatcher() {
  const pathname = usePathname();
  const { tenantInfo } = useTenant() as any;

  useEffect(() => {
    // 1. Identifica a página atual
    const pageName = routeMap[pathname] || "Sistema";
    
    // 2. Extrai o nome do Lead (se houver algum selecionado no Contexto)
    const leadName = tenantInfo?.name ? ` | ${tenantInfo.name}` : "";

    // 3. Reescreve o Título do Navegador no formato: ORION | Nome do Lead | Nome da Aba
    if (pathname === "/") {
      document.title = "Orion | Login";
    } else {
      document.title = `Orion | ${pageName}`;
    }
  }, [pathname, tenantInfo]);

  // Este componente é invisível. Apenas manipula a DOM do Navegador.
  return null;
}