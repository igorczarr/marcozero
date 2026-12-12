"use client";

import { TopBar } from "@/components/dashboard/TopBar";
import { SubNavPills } from "@/components/dashboard/SubNavPills";
import { BottomNavDock } from "@/components/dashboard/BottomNavDock";
import { SupportChatWidget } from "@/components/dashboard/SupportChatWidget";
import { MarcoZeroThemeProvider } from "@/components/dashboard/ThemeContext";
import { BillingGateProvider } from "@/components/dashboard/BillingGate";
import { ActiveClientProvider } from "@/contexts/ActiveClientContext";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <MarcoZeroThemeProvider>
      <BillingGateProvider>
        <ActiveClientProvider>
          <div className="min-h-screen w-full text-[var(--mz-text)] font-montserrat relative flex flex-col selection:bg-[var(--mz-gold)] selection:text-[#090909] transition-colors duration-300">
            {/* Topo Institucional */}
            <TopBar />

            {/* Sub-navegação contextual */}
            <SubNavPills />

            {/* Área Principal de Conteúdo */}
            <main className="flex-1 mz-shell pb-32 pt-6 relative z-10">
              {children}
            </main>

            {/* Barra de Navegação Inferior */}
            <BottomNavDock />

            {/* Botão Flutuante de Atendimento Direto (Canto Inferior Direito) */}
            <SupportChatWidget />
          </div>
        </ActiveClientProvider>
      </BillingGateProvider>
    </MarcoZeroThemeProvider>
  );
}
