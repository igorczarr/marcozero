"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";

// =========================================================================
// DICIONÁRIO DE ROTAS (Mapeia a URL para o Nome da Aba)
// =========================================================================
const routeMap: Record<string, string> = {
  "/": "Início",
  "/login": "Entrar",
  "/trial": "Teste Grátis",
  "/seguranca": "Segurança e Privacidade",
  "/changelog": "Atualizações",
  "/dashboard": "Início",
  "/dashboard/persona": "Público e Estratégia",
  "/dashboard/consultoria": "Consultoria",
  "/dashboard/partner": "Agências e Consultorias",
  "/dashboard/meu-negocio": "Meu Negócio",
  "/dashboard/radar": "Radar de Mercado",
  "/dashboard/projetos": "Calendário de Conteúdo",
  "/dashboard/conteudo": "Estúdio de Conteúdo",
  "/dashboard/pagina": "Página de Links",
  "/dashboard/biblioteca": "Biblioteca & Swipe File",
  "/dashboard/comunidade": "Comunidade",
  "/dashboard/configuracoes": "Configurações",
  "/dashboard/resultados": "Resultados",
  "/dashboard/integracoes": "Integrações",
  "/dashboard/mapa": "Meu Mapa",
  "/dashboard/plano": "Plano de 30 Dias",
  "/dashboard/comunicacao": "Suporte",
  "/checkup": "Diagnóstico",
  "/checkup/como-calculamos": "Como Calculamos",
  "/ativar": "Ativação",
  "/privacidade": "Privacidade",
  "/orion": "Apresentação"
};

export function DynamicTitleWatcher() {
  const pathname = usePathname();

  useEffect(() => {
    // 1. Identifica a aba atual a partir da rota
    let tabName = routeMap[pathname];

    // Fallback para subrotas dinâmicas
    if (!tabName) {
      if (pathname.startsWith("/dashboard/meu-negocio")) tabName = "Meu Negócio";
      else if (pathname.startsWith("/dashboard/persona")) tabName = "Público e Estratégia";
      else if (pathname.startsWith("/dashboard/radar")) tabName = "Radar de Mercado";
      else if (pathname.startsWith("/dashboard/projetos")) tabName = "Calendário de Conteúdo";
      else if (pathname.startsWith("/dashboard/conteudo")) tabName = "Estúdio de Conteúdo";
      else if (pathname.startsWith("/dashboard/pagina")) tabName = "Página de Links";
      else if (pathname.startsWith("/dashboard/biblioteca")) tabName = "Biblioteca & Swipe File";
      else if (pathname.startsWith("/dashboard/comunidade")) tabName = "Comunidade";
      else if (pathname.startsWith("/dashboard/configuracoes")) tabName = "Configurações";
      else if (pathname.startsWith("/dashboard/resultados")) tabName = "Resultados";
      else if (pathname.startsWith("/dashboard/integracoes")) tabName = "Integrações";
      else if (pathname.startsWith("/dashboard")) tabName = "Início";
      else if (pathname.startsWith("/p/")) tabName = "Página Pública";
      else tabName = "Painel";
    }

    // 2. Define dinamicamente o título na aba do navegador: "marco zero. • [Nome da Aba]"
    document.title = `marco zero. • ${tabName}`;
  }, [pathname]);

  // Componente invisível que controla a aba do navegador
  return null;
}
