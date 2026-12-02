"use client";

import React, { createContext, useContext, useState, useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";
import { OrionAPI } from "@/lib/api";

// Estrutura de Elite para os dados do cliente
export interface TenantData {
  id: number;
  name: string;
  initials: string;
  social_handle: string;
  niche: string;
}

interface TenantContextProps {
  tenantInfo: TenantData | null;
  setTenantInfo: React.Dispatch<React.SetStateAction<TenantData | null>>;
  isLoading: boolean;
}

const TenantContext = createContext<TenantContextProps | undefined>(undefined);

export function TenantProvider({ children }: { children: React.ReactNode }) {
  const [tenantInfo, setTenantInfo] = useState<TenantData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    // Rotas públicas que nunca exigem token de sessão
    const isPublicRoute =
      pathname === "/" ||
      pathname === "/login" ||
      pathname.startsWith("/login/sso-callback") ||
      pathname === "/trial" ||
      pathname === "/ativar" ||
      pathname === "/reset-password" ||
      pathname === "/seguranca" ||
      pathname === "/changelog" ||
      pathname === "/privacidade" ||
      pathname.startsWith("/p/");

    if (isPublicRoute) {
      setIsLoading(false);
      return;
    }

    // 🛡️ PROTOCOLO DE SEGURANÇA: Se não há token ativo de sessão ou autenticação,
    // invalida as credenciais salvas e redireciona obrigatoriamente para a tela de login.
    const token = typeof window !== "undefined"
      ? (sessionStorage.getItem("orion_token") || localStorage.getItem("orion_token"))
      : null;

    if (!token) {
      if (typeof window !== "undefined") {
        localStorage.removeItem("orion_token");
        sessionStorage.removeItem("orion_token");
      }
      setTenantInfo(null);
      setIsLoading(false);
      router.replace("/login");
      return;
    }

    // Garante sincronização em ambos os storages durante a sessão
    if (typeof window !== "undefined") {
      if (!sessionStorage.getItem("orion_token")) sessionStorage.setItem("orion_token", token);
      if (!localStorage.getItem("orion_token")) localStorage.setItem("orion_token", token);
    }

    // Busca o primeiro tenant real da API se nenhum estiver selecionado
    const fetchInitialTenant = async () => {
      try {
        const tenants = await OrionAPI.getTenants();
        if (tenants && tenants.length > 0) {
          setTenantInfo((current) => current || tenants[0]);
        }
      } catch (err: any) {
        console.warn("Aviso ao carregar tenants do backend:", err?.message || String(err));
      } finally {
        setIsLoading(false);
      }
    };

    fetchInitialTenant();
  }, [pathname, router]);

  return (
    <TenantContext.Provider value={{ tenantInfo, setTenantInfo, isLoading }}>
      {isLoading ? (
        <div className="w-screen h-screen flex flex-col items-center justify-center bg-[#020202] text-[#d4af37] font-mono text-[10px] tracking-[0.3em] uppercase">
          <div className="w-16 h-16 border border-[#d4af37]/30 rounded-full border-t-[#d4af37] animate-spin mb-6 shadow-[0_0_15px_rgba(212,175,55,0.2)]"></div>
          Sincronizando Motor Lógico...
        </div>
      ) : (
        children
      )}
    </TenantContext.Provider>
  );
}

export function useTenant() {
  const context = useContext(TenantContext);
  if (!context) throw new Error("useTenant deve ser usado dentro de um TenantProvider");
  return context;
}