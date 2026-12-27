"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  KanbanSquare,
  PenTool,
  Bookmark,
  Briefcase,
  Share2,
  Users,
  TrendingUp,
  Building2,
  Layers,
} from "lucide-react";
import { motion } from "framer-motion";

type SubItem = {
  name: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: string;
};

type PillarGroup = {
  id: string;
  label: string;
  matchPrefixes: string[];
  items: SubItem[];
};

const GROUPS: PillarGroup[] = [
  {
    id: "negocio",
    label: "Meu Negócio",
    matchPrefixes: [
      "/dashboard/meu-negocio",
      "/dashboard/estrategia",
      "/dashboard/radar",
      "/dashboard/pagina",
    ],
    items: [
      {
        name: "Dados do Negócio",
        href: "/dashboard/meu-negocio",
        icon: Briefcase,
      },
      {
        name: "Página de Links",
        href: "/dashboard/pagina",
        icon: Share2,
      },
    ],
  },
  {
    id: "plano",
    label: "Plano & Calendário",
    matchPrefixes: [
      "/dashboard/conteudo",
      "/dashboard/plano",
      "/dashboard/mapa",
      "/dashboard/projetos",
      "/dashboard/biblioteca",
    ],
    items: [
      {
        name: "Plano & Estúdio",
        href: "/dashboard/conteudo",
        icon: PenTool,
      },
      {
        name: "Swipe File",
        href: "/dashboard/biblioteca",
        icon: Bookmark,
      },
      {
        name: "Fila de Tarefas",
        href: "/dashboard/projetos",
        icon: KanbanSquare,
      },
    ],
  },
  {
    id: "resultados",
    label: "Resultados",
    matchPrefixes: [
      "/dashboard/resultados",
      "/dashboard/consultoria",
      "/dashboard/comunidade",
      "/dashboard/partner",
    ],
    items: [
      {
        name: "Resultados & Provas",
        href: "/dashboard/resultados",
        icon: TrendingUp,
      },
      {
        name: "Consultoria",
        href: "/dashboard/consultoria",
        icon: Building2,
      },
      {
        name: "Comunidade",
        href: "/dashboard/comunidade",
        icon: Users,
      },
    ],
  },
];

export function SubNavPills() {
  const pathname = usePathname();

  const activeGroup = GROUPS.find((g) =>
    g.matchPrefixes.some((p) => pathname === p || pathname.startsWith(p + "/"))
  );

  if (!activeGroup || activeGroup.items.length <= 1) return null;

  return (
    <div className="mz-shell pt-4">
      <div className="inline-flex items-center gap-1 p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] overflow-x-auto no-scrollbar max-w-full">
        <span className="hidden sm:inline-flex items-center pl-3 pr-2.5 py-1 text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] border-r border-[var(--mz-rule)] shrink-0">
          {activeGroup.label}
        </span>
        {activeGroup.items.map((item) => {
          const Icon = item.icon;
          const isActive =
            pathname === item.href || pathname.startsWith(item.href + "/");

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`relative px-4 py-1.5 rounded-full text-xs font-semibold flex items-center gap-2 whitespace-nowrap transition-colors ${
                isActive
                  ? "text-[var(--mz-action-text)]"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              {isActive && (
                <motion.span
                  layoutId={`subnav-pill-${activeGroup.id}`}
                  transition={{ type: "spring", stiffness: 450, damping: 34 }}
                  className="absolute inset-0 rounded-full bg-[var(--mz-action-bg)] -z-10"
                />
              )}
              <Icon className="w-3.5 h-3.5 shrink-0" />
              <span>{item.name}</span>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
