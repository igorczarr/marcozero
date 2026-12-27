"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Compass,
  Layers,
  Calendar,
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
    id: "inicio",
    label: "Início",
    title: "Início · Perfis de Instagram, Metas e Próximos Passos",
    href: "/dashboard",
    icon: Compass,
    matchPrefixes: ["/dashboard"],
  },
  {
    id: "negocio",
    label: "Meu Negócio",
    title: "Meu Negócio · Briefing, Identidade e Página de Links",
    href: "/dashboard/meu-negocio",
    icon: Layers,
    matchPrefixes: [
      "/dashboard/meu-negocio",
      "/dashboard/estrategia",
      "/dashboard/radar",
      "/dashboard/pagina",
    ],
  },
  {
    id: "plano",
    label: "Plano & Calendário",
    title: "Plano & Calendário · Horizontes, Estúdio com Olavo e Aprovações",
    href: "/dashboard/conteudo",
    icon: Calendar,
    matchPrefixes: [
      "/dashboard/conteudo",
      "/dashboard/plano",
      "/dashboard/mapa",
      "/dashboard/projetos",
      "/dashboard/biblioteca",
      "/dashboard/copywriter",
    ],
  },
  {
    id: "resultados",
    label: "Resultados",
    title: "Resultados · Atribuição, Consultoria e Comunidade",
    href: "/dashboard/resultados",
    icon: BarChart3,
    matchPrefixes: [
      "/dashboard/resultados",
      "/dashboard/consultoria",
      "/dashboard/comunidade",
      "/dashboard/partner",
    ],
  },
];

export function BottomNavDock() {
  const pathname = usePathname();
  const router = useRouter();

  const isActive = (item: DockItem) => {
    if (item.id === "inicio") {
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
                  : "p-2.5 sm:px-3.5 sm:py-2 text-[#FAF8F4]/75 hover:text-[#FAF8F4] hover:bg-white/5 font-medium"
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
              {active ? (
                <AnimatePresence initial={false}>
                  <motion.span
                    initial={{ opacity: 0, width: 0, marginLeft: 0 }}
                    animate={{ opacity: 1, width: "auto", marginLeft: 8 }}
                    exit={{ opacity: 0, width: 0, marginLeft: 0 }}
                    transition={{ type: "spring", stiffness: 450, damping: 32 }}
                    className="text-xs tracking-wide whitespace-nowrap overflow-hidden pointer-events-none"
                  >
                    {item.label}
                  </motion.span>
                </AnimatePresence>
              ) : (
                <span className="hidden sm:inline text-xs tracking-wide whitespace-nowrap ml-2 pointer-events-none">
                  {item.label}
                </span>
              )}
            </Link>
          );
        })}
      </nav>
    </div>
  );
}
