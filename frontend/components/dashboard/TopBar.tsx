"use client";

import Link from "next/link";
import { SWIPE_VERIFIED_FLOOR } from "@/lib/swipe-manifest";
import { usePathname, useRouter } from "next/navigation";
import { useClerk } from "@clerk/nextjs";
import {
  Bell,
  RotateCw,
  Settings,
  LogOut,
  Sun,
  Moon,
  Compass,
  Search,
  Command,
  LayoutDashboard,
  PenTool,
  BookOpen,
  Share2,
  FolderKanban,
  CheckCircle2,
  ChevronDown,
  X,
  Sliders,
  ExternalLink,
  UserSearch,
  Radar,
  Briefcase,
} from "lucide-react";
import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence, Variants } from "framer-motion";
import { useMarcoZeroTheme } from "./ThemeContext";
import { getSafeAvatarUrl } from "@/lib/avatar";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { GlobalClientSelector } from "./GlobalClientSelector";

// Animação contínua e sempre ativa em outline para a marca oficial Vértice
const outlineLoopVariants: Variants = {
  animate: {
    pathLength: [0.15, 1, 0.15],
    strokeOpacity: [0.45, 1, 0.45],
    transition: {
      duration: 3.2,
      ease: "easeInOut",
      repeat: Infinity,
      repeatType: "mirror",
    },
  },
};

const HeaderVrticeLogo = ({ className = "" }: { className?: string }) => (
  <svg
    version="1.1"
    xmlns="http://www.w3.org/2000/svg"
    xmlnsXlink="http://www.w3.org/1999/xlink"
    viewBox="340 360 380 380"
    xmlSpace="preserve"
    className={`w-4 h-4 sm:w-[18px] sm:h-[18px] overflow-visible transition-transform duration-300 group-hover:scale-110 ${className}`}
  >
    <g fill="none">
      <motion.path
        variants={outlineLoopVariants}
        initial={{ pathLength: 0.15, strokeOpacity: 0.45 }}
        animate="animate"
        fill="none"
        stroke="#d4af37"
        strokeWidth="16"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="drop-shadow-[0_0_8px_rgba(212,175,55,0.6)]"
        d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z"
      />
      <motion.polygon
        variants={outlineLoopVariants}
        initial={{ pathLength: 0.15, strokeOpacity: 0.45 }}
        animate="animate"
        fill="none"
        stroke="#d4af37"
        strokeWidth="16"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="drop-shadow-[0_0_8px_rgba(212,175,55,0.6)]"
        points="483.8,719 536.4,625.2 539.3,625.3 593.4,719"
      />
    </g>
  </svg>
);

interface CommandAction {
  id: string;
  title: string;
  subtitle: string;
  category: "Navegação" | "Ações Rápidas" | "Sistema";
  icon: any;
  href?: string;
  action?: () => void;
  badge?: string;
}

export function TopBar() {
  const pathname = usePathname();
  const router = useRouter();
  const clerk = useClerk();
  const { theme, toggleTheme } = useMarcoZeroTheme();
  const { activeClient } = useActiveClient();
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  const [isCommandOpen, setIsCommandOpen] = useState(false);
  const [commandQuery, setCommandQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [refreshing, setRefreshing] = useState(false);
  const [clientInfo, setClientInfo] = useState<{
    client_name?: string;
    project_name?: string;
    email?: string;
    avatar_url?: string;
  } | null>(null);
  const [founderName, setFounderName] = useState<string>("");
  const [brandName, setBrandName] = useState<string>("");
  const [localAvatar, setLocalAvatar] = useState<string>("");
  const [avatarFailed, setAvatarFailed] = useState<boolean>(false);

  const commandInputRef = useRef<HTMLInputElement>(null);

  // Comandos e navegações da busca rápida
  const commandActions: CommandAction[] = [
    {
      id: "nav-today",
      title: "Início",
      subtitle: "Resumo do negócio, prioridades do dia e oportunidades de conteúdo",
      category: "Navegação",
      icon: LayoutDashboard,
      href: "/dashboard",
      badge: "Início",
    },
    {
      id: "nav-consultoria",
      title: "Consultoria e Estudos",
      subtitle: "Apresentação em slides e PDFs dos 4 estudos (Público, Posicionamento, Linha Editorial e Roteiros)",
      category: "Navegação",
      icon: Briefcase,
      href: "/dashboard/consultoria",
      badge: "Consultoria",
    },
    {
      id: "nav-persona",
      title: "PRISMA · Estudo Completo",
      subtitle: "Pesquisa de Público, Mercado, Concorrentes, Posicionamento e Plano em 6 Módulos",
      category: "Navegação",
      icon: UserSearch,
      href: "/dashboard/prisma",
      badge: "PRISMA",
    },
    {
      id: "nav-copywriter",
      title: "Copywriter · Agente por Cliente",
      subtitle: "Espaço de criação por cliente com contexto do PRISMA, @Instagram e Swipe File",
      category: "Navegação",
      icon: PenTool,
      href: "/dashboard/copywriter",
      badge: "Copywriter",
    },
    {
      id: "nav-comunidade",
      title: "Comunidade Marco Zero",
      subtitle: "Troca prática entre membros, estudos de caso e experiências reais",
      category: "Navegação",
      icon: Radar,
      href: "/dashboard/comunidade",
      badge: "Comunidade",
    },
    {
      id: "nav-studio",
      title: "Estúdio de Conteúdo",
      subtitle: "Escreva roteiros e legendas usando sua linha editorial e o Swipe File",
      category: "Navegação",
      icon: PenTool,
      href: "/dashboard/conteudo",
      badge: "Estúdio",
    },
    {
      id: "nav-library",
      title: "Biblioteca & Swipe File",
      subtitle: `Acervo com mais de ${SWIPE_VERIFIED_FLOOR} modelos do Swipe File e estruturas comentadas`,
      category: "Navegação",
      icon: BookOpen,
      href: "/dashboard/biblioteca",
      badge: "Swipe File",
    },
    {
      id: "nav-business",
      title: "Meu Negócio",
      subtitle: "Dados do negócio, página de links, tarefas e acompanhamento",
      category: "Navegação",
      icon: Compass,
      href: "/dashboard/meu-negocio",
      badge: "Negócio",
    },
    {
      id: "nav-linkpage",
      title: "Página de Links",
      subtitle: "Página pública personalizada para o link da sua bio",
      category: "Navegação",
      icon: Share2,
      href: "/dashboard/pagina",
      badge: "Página",
    },
    {
      id: "nav-tasks",
      title: "Calendário de Conteúdo",
      subtitle: "Organização das pautas da semana por etapa de produção",
      category: "Navegação",
      icon: FolderKanban,
      href: "/dashboard/projetos",
      badge: "Agenda",
    },
    {
      id: "nav-settings",
      title: "Configurações do Negócio",
      subtitle: "Cadastro do negócio e sincronização do perfil do Instagram",
      category: "Navegação",
      icon: Settings,
      href: "/dashboard/configuracoes",
      badge: "Ajustes",
    },
    {
      id: "act-sync",
      title: "Atualizar Dados do Perfil",
      subtitle: "Sincronizar métricas públicas de seguidores, engajamento e posts do Instagram",
      category: "Ações Rápidas",
      icon: RotateCw,
      action: () => handleRefresh(),
      badge: "Instagram",
    },
    {
      id: "act-theme",
      title: `Alternar Tema: ${theme === "sovereign" ? "Mudar para Escuro" : "Mudar para Claro"}`,
      subtitle: "Alternar entre tema claro (Marfim) e tema escuro",
      category: "Sistema",
      icon: theme === "sovereign" ? Moon : Sun,
      action: () => toggleTheme(),
      badge: theme === "sovereign" ? "Escuro" : "Claro",
    },
  ];

  const filteredCommands = commandActions.filter((cmd) => {
    if (!commandQuery.trim()) return true;
    const q = commandQuery.toLowerCase();
    return (
      cmd.title.toLowerCase().includes(q) ||
      cmd.subtitle.toLowerCase().includes(q) ||
      cmd.category.toLowerCase().includes(q)
    );
  });

  // Atalho global Cmd+K / Ctrl+K e navegação por teclado no Command Palette
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setIsCommandOpen((prev) => !prev);
      } else if (e.key === "Escape" && isCommandOpen) {
        e.preventDefault();
        setIsCommandOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isCommandOpen]);

  useEffect(() => {
    if (isCommandOpen) {
      setSelectedIndex(0);
      setTimeout(() => {
        commandInputRef.current?.focus();
      }, 50);
    } else {
      setCommandQuery("");
    }
  }, [isCommandOpen]);

  const handleCommandKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((prev) => (prev + 1) % (filteredCommands.length || 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((prev) =>
        prev === 0 ? (filteredCommands.length || 1) - 1 : prev - 1
      );
    } else if (e.key === "Enter" && filteredCommands.length > 0) {
      e.preventDefault();
      const selected = filteredCommands[selectedIndex];
      if (selected) {
        executeCommand(selected);
      }
    }
  };

  const executeCommand = (cmd: CommandAction) => {
    setIsCommandOpen(false);
    if (cmd.action) {
      cmd.action();
    } else if (cmd.href) {
      router.push(cmd.href);
    }
  };

  const syncFromLocalStorage = () => {
    if (typeof window === "undefined") return;
    try {
      const bpRaw = localStorage.getItem("marco_zero_business_profile_v2");
      if (bpRaw) {
        const bp = JSON.parse(bpRaw);
        if (bp.founder_name && bp.founder_name.trim()) {
          setFounderName(bp.founder_name.trim());
        }
        if (bp.brand_name && bp.brand_name.trim()) {
          setBrandName(bp.brand_name.trim());
        }
        const pic =
          bp.instagram_real?.profile_pic_url ||
          bp.instagram_real?.profile_pic_raw_hd;
        if (pic) setLocalAvatar(pic);
      }

      const ciRaw = localStorage.getItem("marco_zero_client_info");
      if (ciRaw) {
        const ci = JSON.parse(ciRaw);
        if (ci.name && ci.name.trim()) {
          setFounderName((prev) => prev || ci.name.trim());
        }
        if (ci.project && ci.project.trim()) {
          setBrandName((prev) => prev || ci.project.trim());
        }
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    syncFromLocalStorage();

    const handleProfileUpdate = () => {
      syncFromLocalStorage();
    };

    window.addEventListener("marco_zero_profile_updated", handleProfileUpdate);
    window.addEventListener("storage", handleProfileUpdate);

    const fetchUserData = async () => {
      try {
        const token =
          localStorage.getItem("orion_token") ||
          sessionStorage.getItem("orion_token");
        const API_URL =
          process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
        const res = await fetch(`${API_URL}/api/client-portal/status`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (res.ok) {
          const data = await res.json();
          setClientInfo(data);
          if (data.client_name && data.client_name !== "Estrategista") {
            setFounderName(data.client_name);
          }
          if (data.project_name && data.project_name !== "Presença Autoral") {
            setBrandName(data.project_name);
          }
          const pic =
            data.avatar_url ||
            data.metrics?.profile_pic_url ||
            data.profile_pic_url;
          if (pic) setLocalAvatar(pic);
        }
      } catch {
        // Fallback silencioso
      }
    };
    fetchUserData();

    return () => {
      window.removeEventListener("marco_zero_profile_updated", handleProfileUpdate);
      window.removeEventListener("storage", handleProfileUpdate);
    };
  }, []);

  const displayName = founderName || clientInfo?.client_name || "Estrategista";
  const displayProject = brandName || clientInfo?.project_name || "Sua Marca";
  const initial = displayName.charAt(0).toUpperCase();

  const rawAvatar =
    activeClient?.avatar_url ||
    clientInfo?.avatar_url ||
    (clientInfo as any)?.metrics?.profile_pic_url ||
    localAvatar;
  const avatarSrc = getSafeAvatarUrl(rawAvatar);

  useEffect(() => {
    setAvatarFailed(false);
  }, [avatarSrc]);

  const getSectionTitle = () => {
    if (pathname === "/dashboard") return "Início";
    if (
      pathname.startsWith("/dashboard/prisma") ||
      pathname.startsWith("/dashboard/persona") ||
      pathname.startsWith("/dashboard/radar") ||
      pathname.startsWith("/dashboard/meu-negocio") ||
      pathname.startsWith("/dashboard/estrategia") ||
      pathname.startsWith("/dashboard/pagina")
    ) {
      return "PRISMA";
    }
    if (pathname.startsWith("/dashboard/copywriter") || pathname.startsWith("/dashboard/biblioteca")) {
      return "Copywriter";
    }
    if (
      pathname.startsWith("/dashboard/conteudo") ||
      pathname.startsWith("/dashboard/plano") ||
      pathname.startsWith("/dashboard/mapa") ||
      pathname.startsWith("/dashboard/projetos")
    ) {
      return "Plano & Calendário";
    }
    if (
      pathname.startsWith("/dashboard/resultados") ||
      pathname.startsWith("/dashboard/consultoria") ||
      pathname.startsWith("/dashboard/partner") ||
      pathname.startsWith("/dashboard/comunidade")
    ) {
      return "Resultados";
    }
    if (pathname.startsWith("/dashboard/configuracoes")) return "Configurações";
    return "Painel";
  };

  const handleRefresh = () => {
    setRefreshing(true);
    if (typeof window !== "undefined") {
      window.location.reload();
    }
  };

  return (
    <>
      {/* =====================================================================
          HEADER DO PAINEL
          ===================================================================== */}
      <header className="sticky top-0 z-40 w-full bg-[var(--mz-surface)]/85 backdrop-blur-2xl backdrop-saturate-150 border-b border-[var(--mz-rule)] transition-colors duration-300 shadow-[0_1px_3px_rgba(0,0,0,0.02),0_12px_28px_-12px_rgba(0,0,0,0.04)] relative">
        <div className="absolute inset-x-0 top-0 h-[1px] bg-gradient-to-r from-transparent via-[var(--mz-gold)]/40 to-transparent pointer-events-none" />

        <div className="mz-shell h-[60px] flex items-center justify-between gap-3 sm:gap-6">
          {/* =================================================================
              1. ESQUERDA: IDENTIDADE DA MARCA + BREADCRUMB ARQUITETÔNICO
              ================================================================= */}
          <div className="flex items-center gap-3 shrink-0">
            <Link
              href="/dashboard"
              className="flex items-center gap-2.5 sm:gap-3 group focus:outline-none"
              title="Ir para o Marco Zero"
            >
              <div className="relative flex items-center justify-center shrink-0">
                <HeaderVrticeLogo />
                <span className="absolute -inset-1 rounded-full bg-[var(--mz-gold)]/10 blur-sm opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>

              <div className="flex items-baseline gap-2">
                <span className="font-abhaya text-[20px] sm:text-[22px] font-bold tracking-tight text-[var(--mz-text)] leading-none select-none group-hover:text-[var(--mz-gold-text)] transition-colors lowercase">
                  marco zero.
                </span>
              </div>
            </Link>

            {/* Separador e Contexto de Espaço de Trabalho */}
            <div className="hidden sm:flex items-center pl-2.5 border-l border-[var(--mz-rule)]">
              <span className="text-xs font-semibold text-[var(--mz-muted)] leading-none">
                {getSectionTitle()}
              </span>
            </div>

            <GlobalClientSelector />
          </div>

          {/* =================================================================
              2. CENTRO: SPOTLIGHT COMMAND BAR TRIGGER (RAYCAST / LINEAR GRADE)
              ================================================================= */}
          <div className="flex-1 max-w-sm lg:max-w-md mx-2 hidden md:block">
            <button
              type="button"
              onClick={() => setIsCommandOpen(true)}
              className="w-full h-9 px-3.5 rounded-xl bg-[var(--mz-subtle)]/70 hover:bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/45 text-xs text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-all flex items-center justify-between group shadow-[inset_0_1px_0_rgba(255,255,255,0.06)] cursor-pointer"
            >
              <span className="flex items-center gap-2.5 truncate">
                <Search className="w-3.5 h-3.5 text-[var(--mz-muted)] group-hover:text-[var(--mz-gold)] transition-colors shrink-0" />
                <span className="font-normal truncate">
                  Buscar páginas, modelos ou ações...
                </span>
              </span>

              <kbd className="hidden sm:inline-flex items-center gap-0.5 px-1.5 py-0.5 text-[10px] font-mono font-medium rounded-md bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[var(--mz-muted)] shadow-2xs group-hover:border-[var(--mz-gold)]/30 group-hover:text-[var(--mz-gold-text)] transition-colors shrink-0">
                <span className="text-[9px]">⌘</span>K
              </kbd>
            </button>
          </div>

          {/* =================================================================
              3. DIREITA: CONTROLES TÁTEIS + CLUSTER EXECUTIVO
              ================================================================= */}
          <div className="flex items-center gap-1.5 sm:gap-3">
            {/* Botão de Busca Mobile */}
            <button
              onClick={() => setIsCommandOpen(true)}
              title="Buscar (⌘K)"
              className="w-8 h-8 rounded-xl flex md:hidden items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] transition-all cursor-pointer"
            >
              <Search className="w-4 h-4" />
            </button>

            {/* Notificações */}
            <button
              title="Notificações do Sistema"
              className="w-8 h-8 rounded-xl flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] transition-all relative cursor-pointer"
            >
              <Bell className="w-3.5 h-3.5" />
              <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-[var(--mz-gold)] rounded-full ring-2 ring-[var(--mz-surface)]" />
            </button>

            <div className="h-4 w-[1px] bg-[var(--mz-rule)] mx-0.5 sm:mx-1 hidden sm:block" />

            {/* CLUSTER EXECUTIVO DO CLIENTE (IDENTITY PILL) */}
            <div className="relative">
              <button
                onClick={() => setShowProfileMenu(!showProfileMenu)}
                className="flex items-center gap-2 p-1 pr-2.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/40 hover:bg-[var(--mz-subtle-hover)] transition-all cursor-pointer shadow-2xs group"
                title={`Perfil: ${displayName}`}
              >
                {/* Avatar com Anel Escultural Soberano */}
                <div className="p-[1.5px] rounded-full bg-gradient-to-tr from-[#8C6E38] via-[#DFBE8C] to-[#C7A96F] shrink-0">
                  {avatarSrc && !avatarFailed ? (
                    <img
                      key={avatarSrc}
                      src={avatarSrc}
                      alt={displayName}
                      referrerPolicy="no-referrer"
                      onError={() => setAvatarFailed(true)}
                      className="w-7 h-7 rounded-full object-cover"
                    />
                  ) : (
                    <span className="w-7 h-7 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] flex items-center justify-center font-abhaya font-bold text-xs">
                      {initial}
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-1.5 hidden sm:flex">
                  <span className="text-xs font-semibold text-[var(--mz-text)] max-w-[110px] truncate leading-none">
                    {displayName}
                  </span>
                  <ChevronDown
                    className={`w-3 h-3 text-[var(--mz-muted)] transition-transform duration-200 ${
                      showProfileMenu ? "rotate-180" : ""
                    }`}
                  />
                </div>
              </button>

              {/* DROPDOWN MENU EXECUTIVO (APPLE CONTROL CENTER VIBE) */}
              <AnimatePresence>
                {showProfileMenu && (
                  <>
                    <div
                      className="fixed inset-0 z-40"
                      onClick={() => setShowProfileMenu(false)}
                    />
                    <motion.div
                      initial={{ opacity: 0, y: 6, scale: 0.97 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, y: 4, scale: 0.97 }}
                      transition={{ duration: 0.16, ease: [0.16, 1, 0.3, 1] }}
                      className="absolute right-0 mt-2.5 w-64 rounded-2xl p-2 z-50 shadow-2xl border border-[var(--mz-rule)] bg-[var(--mz-surface-solid)]/95 backdrop-blur-2xl"
                    >
                      {/* Cabeçalho do Perfil */}
                      <div className="flex items-center gap-3 p-2.5 rounded-xl bg-[var(--mz-subtle)]/60 border border-[var(--mz-rule-subtle)] mb-2">
                        {avatarSrc && !avatarFailed ? (
                          <img
                            key={avatarSrc}
                            src={avatarSrc}
                            alt={displayName}
                            referrerPolicy="no-referrer"
                            onError={() => setAvatarFailed(true)}
                            className="w-9 h-9 rounded-full object-cover shrink-0 border border-[var(--mz-gold)] shadow-xs"
                          />
                        ) : (
                          <div className="w-9 h-9 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] flex items-center justify-center font-abhaya font-bold text-sm shrink-0">
                            {initial}
                          </div>
                        )}
                        <div className="overflow-hidden flex-1">
                          <div className="flex items-center gap-1">
                            <p className="text-xs font-bold text-[var(--mz-text)] truncate">
                              {displayName}
                            </p>
                            <CheckCircle2 className="w-3 h-3 text-[var(--mz-gold)] shrink-0" />
                          </div>
                          <p className="text-[10px] text-[var(--mz-muted)] truncate mt-0.5">
                            {displayProject}
                          </p>
                        </div>
                      </div>

                      {/* Opções do Menu */}
                      <div className="space-y-0.5 text-xs">
                        {/* Seletor Visual de Tema */}
                        <button
                          type="button"
                          onClick={() => {
                            toggleTheme();
                          }}
                          className="w-full flex items-center justify-between px-3 py-2 rounded-xl text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] transition-colors cursor-pointer"
                        >
                          <span className="flex items-center gap-2.5 font-medium">
                            {theme === "sovereign" ? (
                              <Sun className="w-3.5 h-3.5 text-[#C7A96F]" />
                            ) : (
                              <Moon className="w-3.5 h-3.5 text-[#D4AF37]" />
                            )}
                            <span>Tema</span>
                          </span>
                          <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-[var(--mz-gold-text)] px-1.5 py-0.5 rounded bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                            {theme === "sovereign" ? "Claro" : "Escuro"}
                          </span>
                        </button>

                        <Link
                          href="/dashboard/configuracoes"
                          onClick={() => setShowProfileMenu(false)}
                          className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] transition-colors font-medium"
                        >
                          <Settings className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          <span>Configurações</span>
                        </Link>

                        <Link
                          href="/dashboard/meu-negocio"
                          onClick={() => setShowProfileMenu(false)}
                          className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] transition-colors font-medium"
                        >
                          <Compass className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          <span>Meu Negócio</span>
                        </Link>

                        <Link
                          href="/dashboard/pagina"
                          onClick={() => setShowProfileMenu(false)}
                          className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] transition-colors font-medium"
                        >
                          <Share2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          <span>Página de Links</span>
                        </Link>

                        {/* Encerrar Sessão (limpa JWT Marco Zero + sessão Clerk) */}
                        <button
                          onClick={async () => {
                            if (typeof window !== "undefined") {
                              localStorage.removeItem("orion_token");
                              sessionStorage.removeItem("orion_token");
                              localStorage.removeItem("marco_zero_current_user");
                            }
                            try {
                              await clerk.signOut();
                            } catch {
                              // Conta Admin via TOTP pode não ter sessão Clerk ativa
                            }
                            window.location.href = "/login?logged_out=1";
                          }}
                          className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-[#B83B32] hover:bg-[#B83B32]/10 transition-colors w-full text-left cursor-pointer border-t border-[var(--mz-rule-subtle)] mt-1 pt-2 font-medium"
                        >
                          <LogOut className="w-3.5 h-3.5" />
                          <span>Encerrar Sessão</span>
                        </button>
                      </div>
                    </motion.div>
                  </>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </header>

      {/* =====================================================================
          SPOTLIGHT COMMAND PALETTE MODAL (RAYCAST / LINEAR ULTRA-RESPONSIVE)
          ===================================================================== */}
      <AnimatePresence>
        {isCommandOpen && (
          <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 sm:pt-28 px-4">
            {/* Backdrop com Blur Profundo */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setIsCommandOpen(false)}
              className="fixed inset-0 bg-black/60 backdrop-blur-md"
            />

            {/* Paleta de Comando */}
            <motion.div
              initial={{ opacity: 0, scale: 0.96, y: -10 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.96, y: -10 }}
              transition={{ duration: 0.18, ease: [0.16, 1, 0.3, 1] }}
              className="relative w-full max-w-xl rounded-2xl bg-[var(--mz-surface-solid)] border border-[var(--mz-rule)] shadow-2xl overflow-hidden z-50 flex flex-col max-h-[75vh]"
            >
              {/* Barra de Entrada Superior */}
              <div className="flex items-center gap-3 px-4 py-3.5 border-b border-[var(--mz-rule)]">
                <Search className="w-4 h-4 text-[var(--mz-gold)] shrink-0" />
                <input
                  ref={commandInputRef}
                  type="text"
                  value={commandQuery}
                  onChange={(e) => setCommandQuery(e.target.value)}
                  onKeyDown={handleCommandKeyDown}
                  placeholder="Digitar comando, página ou buscar no acervo..."
                  className="flex-1 bg-transparent border-none text-sm text-[var(--mz-text)] placeholder-[var(--mz-muted)]/70 focus:outline-none"
                />
                {commandQuery ? (
                  <button
                    onClick={() => setCommandQuery("")}
                    className="p-1 rounded-md text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                ) : (
                  <kbd className="px-1.5 py-0.5 text-[10px] font-mono text-[var(--mz-muted)] bg-[var(--mz-subtle)] border border-[var(--mz-rule)] rounded shadow-2xs">
                    ESC
                  </kbd>
                )}
              </div>

              {/* Lista de Resultados Categorizados */}
              <div className="overflow-y-auto p-2 space-y-1">
                {filteredCommands.length > 0 ? (
                  filteredCommands.map((cmd, idx) => {
                    const Icon = cmd.icon;
                    const isSelected = idx === selectedIndex;
                    return (
                      <button
                        key={cmd.id}
                        onClick={() => executeCommand(cmd)}
                        onMouseEnter={() => setSelectedIndex(idx)}
                        className={`w-full flex items-center justify-between p-2.5 rounded-xl text-left transition-all cursor-pointer ${
                          isSelected
                            ? "bg-[var(--mz-subtle-hover)] border border-[var(--mz-gold)]/40 text-[var(--mz-text)] shadow-xs"
                            : "hover:bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-transparent"
                        }`}
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <div
                            className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 transition-colors ${
                              isSelected
                                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                                : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                            }`}
                          >
                            <Icon className="w-4 h-4" />
                          </div>
                          <div className="truncate">
                            <p className="text-xs font-bold truncate leading-tight">
                              {cmd.title}
                            </p>
                            <p className="text-[11px] text-[var(--mz-muted)] truncate mt-0.5">
                              {cmd.subtitle}
                            </p>
                          </div>
                        </div>

                        {cmd.badge && (
                          <span className="text-[9px] font-mono uppercase font-semibold text-[var(--mz-gold-text)] px-1.5 py-0.5 rounded bg-[var(--mz-subtle)] border border-[var(--mz-rule)] ml-2 shrink-0">
                            {cmd.badge}
                          </span>
                        )}
                      </button>
                    );
                  })
                ) : (
                  <div className="p-8 text-center text-xs text-[var(--mz-muted)]">
                    Nenhum comando ou página encontrado para &quot;{commandQuery}&quot;
                  </div>
                )}
              </div>

              {/* Rodapé Informativo com Teclas de Atalho */}
              <div className="px-4 py-2 border-t border-[var(--mz-rule-subtle)] bg-[var(--mz-subtle)]/40 flex items-center justify-between text-[10px] text-[var(--mz-muted)]">
                <div className="flex items-center gap-3 font-mono">
                  <span>
                    <kbd className="px-1 py-0.5 bg-[var(--mz-surface)] border border-[var(--mz-rule)] rounded text-[9px]">
                      ↑↓
                    </kbd>{" "}
                    Navegar
                  </span>
                  <span>
                    <kbd className="px-1 py-0.5 bg-[var(--mz-surface)] border border-[var(--mz-rule)] rounded text-[9px]">
                      ↵
                    </kbd>{" "}
                    Selecionar
                  </span>
                  <span>
                    <kbd className="px-1 py-0.5 bg-[var(--mz-surface)] border border-[var(--mz-rule)] rounded text-[9px]">
                      ESC
                    </kbd>{" "}
                    Fechar
                  </span>
                </div>

                <div className="flex items-center gap-1 font-semibold text-[var(--mz-gold-text)]">
                  <Command className="w-3 h-3" />
                  <span>Spotlight</span>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
}
