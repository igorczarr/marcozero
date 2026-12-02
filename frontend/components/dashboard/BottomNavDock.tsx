"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Compass,
  Briefcase,
  Layers,
  Users,
  PenTool,
  BookOpen,
  BarChart3,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

type DockItem = {
  id: string;
  label: string;
  title?: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  matchPrefixes: string[];
};

const DOCK_ITEMS: DockItem[] = [
  {
    id: "comando",
    label: "Início",
    title: "Início · Visão Geral e Oportunidades",
    href: "/dashboard",
    icon: Compass,
    matchPrefixes: ["/dashboard"],
  },
  {
    id: "meu-negocio",
    label: "Meu Negócio",
    title: "Meu Negócio · Dados, Perfil e Página de Links",
    href: "/dashboard/meu-negocio",
    icon: Briefcase,
    matchPrefixes: ["/dashboard/meu-negocio", "/dashboard/pagina"],
  },
  {
    id: "estudo",
    label: "Público",
    title: "Público e Estratégia · Pesquisa de Público, Mercado, Posicionamento e Linha Editorial",
    href: "/dashboard/persona",
    icon: Layers,
    matchPrefixes: ["/dashboard/persona", "/dashboard/estrategia"],
  },
  {
    id: "comunidade",
    label: "Comunidade",
    title: "Comunidade Marco Zero",
    href: "/dashboard/comunidade",
    icon: Users,
    matchPrefixes: ["/dashboard/comunidade"],
  },
  {
    id: "estudio",
    label: "Estúdio",
    title: "Estúdio de Conteúdo · Moldagem de Roteiros, Legendas e Acompanhamento",
    href: "/dashboard/conteudo",
    icon: PenTool,
    matchPrefixes: ["/dashboard/conteudo"],
  },
  {
    id: "biblioteca",
    label: "Swipe File",
    title: "Biblioteca & Swipe File · Modelos Testados e Estruturas Comentadas",
    href: "/dashboard/biblioteca",
    icon: BookOpen,
    matchPrefixes: ["/dashboard/biblioteca"],
  },
  {
    id: "resultados",
    label: "Resultados",
    title: "Resultados, Calendário e Acompanhamento",
    href: "/dashboard/resultados",
    icon: BarChart3,
    matchPrefixes: [
      "/dashboard/resultados",
      "/dashboard/projetos",
      "/dashboard/partner",
      "/dashboard/consultoria",
    ],
  },
];

export function BottomNavDock() {
  const pathname = usePathname();
  const router = useRouter();

  const isActive = (item: DockItem) => {
    if (item.id === "comando") {
      return pathname === "/dashboard";
    }
    return item.matchPrefixes.some(
      (prefix) => pathname === prefix || pathname.startsWith(prefix + "/")
    );
  };

  return (
    <div className="fixed bottom-5 left-1/2 -translate-x-1/2 z-[70] pointer-events-none px-4 w-full max-w-fit">
      <nav
        aria-label="Navegação Principal Marco Zero"
        className="pointer-events-auto flex items-center gap-1.5 p-1.5 rounded-full bg-[#1C120B]/92 backdrop-blur-2xl border border-[#C7A96F]/35 shadow-[0_24px_50px_-12px_rgba(0,0,0,0.45),inset_0_1px_0_rgba(255,255,255,0.12)]"
      >
        {DOCK_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = isActive(item);

          return (
            <Link
              key={item.id}
              href={item.href}
              prefetch={true}
              onClick={(e) => {
                e.stopPropagation();
                router.push(item.href);
              }}
              title={item.title || item.label}
              className={`relative z-10 flex items-center justify-center rounded-full transition-all duration-300 select-none cursor-pointer ${
                active
                  ? "px-4 py-2 text-[#090909] font-bold"
                  : "p-2.5 text-[#FAF8F4]/75 hover:text-[#FAF8F4] hover:bg-white/5 font-medium"
              }`}
            >
              {active && (
                <motion.span
                  layoutId="bottom-dock-active-pill"
                  transition={{ type: "spring", stiffness: 420, damping: 32 }}
                  className="absolute inset-0 rounded-full bg-gradient-to-r from-[#DFC58E] via-[#C7A96F] to-[#B89555] shadow-[0_4px_14px_rgba(199,169,111,0.4)] -z-10 pointer-events-none"
                />
              )}
              <Icon
                className={`w-4 h-4 shrink-0 transition-transform duration-200 pointer-events-none ${
                  active ? "text-[#090909] scale-105" : "text-[#C7A96F]/80"
                }`}
              />
              <AnimatePresence initial={false}>
                {active && (
                  <motion.span
                    initial={{ opacity: 0, width: 0, marginLeft: 0 }}
                    animate={{ opacity: 1, width: "auto", marginLeft: 8 }}
                    exit={{ opacity: 0, width: 0, marginLeft: 0 }}
                    transition={{ type: "spring", stiffness: 450, damping: 32 }}
                    className="text-xs tracking-wide whitespace-nowrap overflow-hidden pointer-events-none"
                  >
                    {item.label}
                  </motion.span>
                )}
              </AnimatePresence>
            </Link>
          );
        })}
      </nav>
    </div>
  );
}
