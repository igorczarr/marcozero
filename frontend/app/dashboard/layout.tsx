"use client";

import { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { 
  LayoutDashboard, Radar, BrainCircuit, Swords, Fingerprint, Trophy,
  LogOut, Settings, Bell, Mic, Search, Command, User as UserIcon, 
  ChevronDown, Hexagon, Activity, Users
} from "lucide-react";
import { motion, AnimatePresence, Variants } from "framer-motion";
import { useTenant, TenantProvider } from "@/contexts/TenantContext";

// =========================================================================
// VETOR: LOGOTIPO VRTICE ORION ANIMADO
// =========================================================================
const svgVariants: Variants = {
  hidden: { pathLength: 0, fill: "rgba(212, 175, 55, 0)", strokeOpacity: 0 },
  visible: { 
    pathLength: 1, 
    fill: "rgba(212, 175, 55, 1)", 
    strokeOpacity: 1,
    transition: { 
      pathLength: { duration: 3.5, ease: "easeInOut" },
      fill: { duration: 1.5, delay: 3.5, ease: "easeIn" },
      strokeOpacity: { duration: 0.5, ease: "easeOut" }
    }
  }
};

const VrticeLogoOriginal = ({ className = "" }: { className?: string }) => (
  <svg 
    version="1.1" 
    xmlns="http://www.w3.org/2000/svg" 
    xmlnsXlink="http://www.w3.org/1999/xlink" 
    viewBox="0 0 1080 1080" 
    xmlSpace="preserve"
    className={`w-full h-full overflow-visible ${className}`}
  >
    <g>
      <motion.path 
        variants={svgVariants} 
        initial="hidden" 
        animate="visible"
        stroke="#d4af37" 
        strokeWidth="8" 
        strokeLinecap="round" 
        strokeLinejoin="round" 
        className="drop-shadow-[0_0_15px_rgba(212,175,55,0.5)]"
        d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z M544.3,503.8c1.2,0,2.3,0.7,2.9,1.8l76.9,133.2l4.3,7.2h27.9c5.2,0,9.9-2.7,12.5-7.2c2.6-4.5,2.6-9.9,0-14.5L549.3,415.8c-2.6-4.6-7.3-7.3-12.6-7.3c-5.3,0-10,2.7-12.6,7.3L406.7,624.3c-2.2,3.9-2.5,8.6-0.7,12.8v1.1l1.3,1.4c2.7,4,7.3,6.5,12.1,6.5h29.6l4.2-6.1l0.1-0.4c0.1-0.3,0.2-0.5,0.3-0.7l74.9-133.6c0.6-1.1,1.8-1.8,3-1.8L544.3,503.8z" 
      />
      <motion.polygon 
        variants={svgVariants} 
        initial="hidden" 
        animate="visible"
        stroke="#d4af37" 
        strokeWidth="8" 
        strokeLinecap="round" 
        strokeLinejoin="round" 
        className="drop-shadow-[0_0_15px_rgba(212,175,55,0.5)]"
        points="483.8,719 536.4,625.2 539.3,625.3 593.4,719" 
      />
    </g>
  </svg>
);

// =========================================================================
// 1. CHASSI PRINCIPAL (BLINDAGEM DE CONTEXTO)
// =========================================================================
export default function DashboardRootLayout({ children }: { children: React.ReactNode }) {
  return (
    <TenantProvider>
      <DashboardChassis>{children}</DashboardChassis>
    </TenantProvider>
  );
}

// =========================================================================
// 2. ESTRUTURA DE NAVEGAÇÃO
// =========================================================================
const NAV_ITEMS = [
  { href: "/dashboard", icon: <LayoutDashboard size={16} />, label: "Trackrecord" },
  { href: "/dashboard/scout", icon: <Radar size={16} />, label: "Scout & Persona" },
  { href: "/dashboard/branding", icon: <Fingerprint size={16} />, label: "Brand Equity" },
  { href: "/dashboard/competitors", icon: <Swords size={16} />, label: "Arena" },
  { href: "/dashboard/oracle", icon: <BrainCircuit size={16} />, label: "Oracle Feed" },
  { href: "/dashboard/showrunner", icon: <Trophy size={16} />, label: "Showrunner" },
  { href: "/dashboard/conversion", icon: <BrainCircuit size={16} />, label: "Fechador" },
  { href: "/dashboard/tessera", icon: <LayoutDashboard size={16} />, label: "Tessera (Kanban)" },
];

function DashboardChassis({ children }: { children: React.ReactNode }) {
  const [isNavExpanded, setIsNavExpanded] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  
  // --- Estados do Seletor de Leads (Multi-Tenant) ---
  const [isTenantSelectorOpen, setIsTenantSelectorOpen] = useState(false);
  const [clientsList, setClientsList] = useState<any[]>([]);
  const [isLoadingClients, setIsLoadingClients] = useState(false);
  
  const pathname = usePathname();
  const router = useRouter();
  
  // Contexto Global
  const { tenantInfo, setTenantInfo } = useTenant() as any; 
  
  // Refs para Click-Outside
  const profileRef = useRef<HTMLDivElement>(null);
  const tenantRef = useRef<HTMLDivElement>(null);

  // =========================================================================
  // GESTÃO DE CLIQUES FORA E FETCH DE CLIENTES
  // =========================================================================
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (profileRef.current && !profileRef.current.contains(event.target as Node)) {
        setIsProfileOpen(false);
      }
      if (tenantRef.current && !tenantRef.current.contains(event.target as Node)) {
        setIsTenantSelectorOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Carrega a lista de clientes para a "Chavinha Mestra"
  useEffect(() => {
    const fetchClients = async () => {
      setIsLoadingClients(true);
      try {
        const token = localStorage.getItem("orion_token");
        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
        const res = await fetch(`${API_URL}/api/tenants`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        if (res.ok) {
          const data = await res.json();
          setClientsList(data);
          // Se não houver nenhum cliente selecionado no contexto, auto-seleciona o primeiro
          if (!tenantInfo && data.length > 0 && setTenantInfo) {
            setTenantInfo(data[0]);
          }
        }
      } catch (e) {
        console.error("Falha ao carregar portfólio de clientes.", e);
      } finally {
        setIsLoadingClients(false);
      }
    };
    fetchClients();
  }, [tenantInfo, setTenantInfo]);

  const handleLogout = () => {
    localStorage.removeItem("orion_token");
    router.replace("/");
  };

  const selectClient = (client: any) => {
    if (setTenantInfo) setTenantInfo(client);
    setIsTenantSelectorOpen(false);
  };

  return (
    <div className="flex flex-col h-screen w-screen overflow-hidden bg-orion-grid bg-[#020202] text-gray-300 font-montserrat">
      
      {/* Luzes de Fundo de Alta Frequência (Depth) */}
      <div className="absolute top-[-20%] right-[-10%] w-[800px] h-[800px] bg-[#d4af37]/5 blur-[120px] rounded-full pointer-events-none mix-blend-screen z-0"></div>

      {/* =========================================================
          3. COMMAND CENTER (A NOVA TOPBAR CORPORATIVA)
          ========================================================= */}
      <header className="h-20 border-b border-white/5 glass-panel bg-[#050505]/80 flex items-center justify-between px-6 shrink-0 relative z-40 shadow-sm">
        
        {/* LOGO Dinâmico e Retorno à Home */}
        <div className="flex items-center">
          <Link href="/dashboard" className="flex items-center gap-4 group">
            <motion.div 
              whileHover={{ rotate: 180, scale: 1.1 }}
              transition={{ type: "spring", stiffness: 200, damping: 15 }}
              className="w-10 h-10 flex items-center justify-center rounded-lg shadow-[0_0_15px_rgba(212,175,55,0.15)] group-hover:shadow-[0_0_25px_rgba(212,175,55,0.4)] transition-shadow duration-300 bg-[#d4af37]/5 border border-[#d4af37]/10"
            >
              <VrticeLogoOriginal />
            </motion.div>
            <span className="font-abhaya text-3xl font-bold tracking-widest text-white whitespace-nowrap drop-shadow-md group-hover:text-[#d4af37] transition-colors duration-300">
              ORION
            </span>
          </Link>
        </div>

        {/* =========================================================
            A CHAVINHA MESTRA (GLOBAL LEAD SELECTOR)
            ========================================================= */}
        <div className="flex-1 flex justify-center items-center px-8" ref={tenantRef}>
          <div className="relative min-w-[280px]">
            <button 
              onClick={() => setIsTenantSelectorOpen(!isTenantSelectorOpen)}
              className="w-full flex items-center justify-between bg-[#0a0a0a] border border-white/10 hover:border-[#d4af37]/50 px-4 py-2.5 rounded-xl shadow-inner transition-all group"
            >
              <div className="flex items-center gap-3">
                <div className="w-6 h-6 rounded bg-[#121927] border border-white/10 flex items-center justify-center shadow-inner">
                  <Users size={12} className="text-[#d4af37]" />
                </div>
                <div className="flex flex-col items-start">
                  <span className="text-[8px] font-mono uppercase tracking-widest text-gray-500 font-bold leading-none mb-1">
                    Lead Ativo (Contexto)
                  </span>
                  <span className="text-xs font-bold text-white group-hover:text-[#d4af37] transition-colors truncate max-w-[150px]">
                    {tenantInfo?.name || "Selecionar Cliente..."}
                  </span>
                </div>
              </div>
              <ChevronDown size={14} className={`text-gray-500 transition-transform duration-300 ${isTenantSelectorOpen ? 'rotate-180' : ''}`} />
            </button>

            <AnimatePresence>
              {isTenantSelectorOpen && (
                <motion.div 
                  initial={{ opacity: 0, y: 10, scale: 0.95 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: 10, scale: 0.95 }}
                  transition={{ duration: 0.2 }}
                  className="absolute top-full left-0 right-0 mt-2 glass-panel bg-[#050505]/95 border border-white/10 rounded-xl shadow-[0_30px_60px_rgba(0,0,0,0.8)] overflow-hidden z-50 flex flex-col"
                >
                  <div className="p-3 border-b border-white/5 bg-black/40">
                    <span className="text-[8px] uppercase tracking-widest font-mono text-gray-500 px-1">Portfólio de Leads</span>
                  </div>
                  <div className="max-h-[300px] overflow-y-auto custom-scrollbar p-2 flex flex-col gap-1">
                    {isLoadingClients ? (
                      <div className="flex items-center justify-center p-4">
                        <Activity size={16} className="text-[#d4af37] animate-spin" />
                      </div>
                    ) : clientsList.length > 0 ? (
                      clientsList.map((client) => (
                        <button 
                          key={client.id}
                          onClick={() => selectClient(client)}
                          className={`w-full px-3 py-3 text-left rounded-lg transition-colors flex items-center justify-between group/item ${
                            tenantInfo?.id === client.id 
                              ? 'bg-[#d4af37]/10 border border-[#d4af37]/20 shadow-inner' 
                              : 'border border-transparent hover:bg-white/5 hover:border-white/10'
                          }`}
                        >
                          <div className="flex flex-col gap-0.5">
                            <span className={`text-[11px] font-bold font-sans tracking-wide ${tenantInfo?.id === client.id ? 'text-[#d4af37]' : 'text-gray-300 group-hover/item:text-white'}`}>
                              {client.name}
                            </span>
                            <span className="text-[9px] font-mono text-gray-500 uppercase tracking-widest">
                              {client.niche || "Sem nicho"}
                            </span>
                          </div>
                          {tenantInfo?.id === client.id && <div className="w-1.5 h-1.5 rounded-full bg-[#d4af37] shadow-[0_0_8px_#d4af37]"></div>}
                        </button>
                      ))
                    ) : (
                      <div className="p-4 text-center text-[10px] font-mono text-gray-500 uppercase tracking-widest">
                        Nenhum Lead cadastrado.
                      </div>
                    )}
                  </div>
                  <div className="p-2 border-t border-white/5 bg-black/40">
                    <Link href="/dashboard/settings" onClick={() => setIsTenantSelectorOpen(false)} className="w-full flex justify-center items-center gap-2 py-2 rounded-lg text-[9px] font-mono uppercase tracking-widest text-gray-400 hover:text-white hover:bg-white/5 transition-colors">
                      Gerenciar Leads
                    </Link>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>

        {/* =========================================================
            PERFIL & NOTIFICAÇÕES (Com Dropdown Sênior)
            ========================================================= */}
        <div className="flex items-center gap-5 relative" ref={profileRef}>
          
          <button className="hidden sm:flex relative w-10 h-10 rounded-full bg-[#0a0a0a] border border-white/10 items-center justify-center text-gray-400 hover:text-white hover:border-[#d4af37]/50 transition-colors shadow-inner">
            <Bell size={16} />
            <span className="absolute top-2 right-2 w-2 h-2 bg-red-500 rounded-full border border-[#050505] shadow-[0_0_8px_#EF4444] animate-pulse"></span>
          </button>
          
          <div className="hidden sm:block w-px h-8 bg-white/10"></div>
          
          <div 
            onClick={() => setIsProfileOpen(!isProfileOpen)}
            className="flex items-center gap-3 cursor-pointer group"
          >
            <div className="hidden md:flex flex-col items-end">
              <span className="text-[11px] font-bold text-white group-hover:text-[#d4af37] transition-colors">Operador</span>
              <span className="text-[9px] font-mono text-[#d4af37] uppercase tracking-widest flex items-center gap-1">
                <div className="w-1.5 h-1.5 bg-[#d4af37] rounded-full animate-pulse"></div> Nível Alfa
              </span>
            </div>
            <div className={`w-10 h-10 rounded-full border-2 p-0.5 overflow-hidden transition-all shadow-sm ${isProfileOpen ? 'border-[#d4af37]' : 'border-white/10 group-hover:border-[#d4af37]/50'}`}>
              <div className="w-full h-full bg-gradient-to-br from-gray-800 to-black rounded-full flex items-center justify-center text-[10px] font-bold text-white">
                <UserIcon size={14} />
              </div>
            </div>
          </div>

          {/* DROPDOWN DE PERFIL (Settings & Logout) */}
          <AnimatePresence>
            {isProfileOpen && (
              <motion.div 
                initial={{ opacity: 0, y: 10, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 10, scale: 0.95 }}
                transition={{ duration: 0.2 }}
                className="absolute top-14 right-0 w-56 glass-panel bg-[#050505]/95 rounded-xl border border-white/10 shadow-[0_20px_40px_rgba(0,0,0,0.8)] overflow-hidden flex flex-col z-50"
              >
                <div className="p-4 border-b border-white/5">
                  <p className="text-[10px] font-bold uppercase tracking-widest text-gray-500">Credenciais</p>
                  <p className="text-sm font-bold text-white truncate mt-1">Admin VRTICE</p>
                </div>
                <div className="p-2 flex flex-col gap-1">
                  <Link href="/dashboard/settings" onClick={() => setIsProfileOpen(false)} className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-[10px] font-mono font-bold uppercase tracking-widest text-gray-400 hover:text-white hover:bg-white/5 transition-colors">
                    <Settings size={14} /> System Config
                  </Link>
                  <button onClick={handleLogout} className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-[10px] font-mono font-bold uppercase tracking-widest text-red-500 hover:text-white hover:bg-red-500/20 transition-colors w-full text-left">
                    <LogOut size={14} /> Evacuar Sistema
                  </button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </header>

      {/* =========================================================
          4. CANVAS DE RENDERIZAÇÃO E HARD-REMOUNT POR LEAD
          ========================================================= */}
      <main className="flex-1 overflow-y-auto custom-scrollbar relative z-10 w-full">
        {/* ⚠️ MAGIA NEGRA DO REACT (HARD REMOUNT) ⚠️
          Ao adicionar `key={tenantInfo?.id}` ao wrapper do conteúdo, 
          forçamos o React a DESTRUIR e RECONSTRUIR a página atual inteira 
          sempre que o cliente muda. Isso limpa resíduos de estado, aborta
          fetches antigos e garante dados imaculados.
        */}
        <motion.div 
          key={tenantInfo?.id || 'empty-state'}
          initial={{ opacity: 0, y: 15 }} 
          animate={{ opacity: 1, y: 0 }} 
          transition={{ duration: 0.4, ease: "easeOut" }}
          className="max-w-[1600px] mx-auto p-6 md:p-8 pb-32"
        >
          {children}
        </motion.div>
      </main>

      {/* =========================================================
          5. THE SINGULARITY DOT (BOTTOM NAVIGATION DOCK)
          ========================================================= */}
      <div className="fixed bottom-8 left-1/2 -translate-x-1/2 z-50 flex items-end justify-center pointer-events-none">
        <motion.nav 
          onMouseEnter={() => setIsNavExpanded(true)}
          onMouseLeave={() => setIsNavExpanded(false)}
          initial={false}
          animate={{
            width: isNavExpanded ? "auto" : "48px",
            height: isNavExpanded ? "auto" : "48px",
            padding: isNavExpanded ? "0.5rem 0.5rem" : "0",
            borderRadius: isNavExpanded ? "24px" : "50%",
          }}
          transition={{ type: "spring", stiffness: 350, damping: 25 }}
          className="glass-panel bg-[#050505]/80 border border-white/10 shadow-[0_20px_50px_rgba(0,0,0,0.8)] pointer-events-auto flex items-center justify-center relative overflow-hidden group"
        >
          {/* ESTADO INATIVO: O Orbe de Ouro */}
          <AnimatePresence mode="popLayout">
            {!isNavExpanded && (
              <motion.div 
                initial={{ opacity: 0, scale: 0.5 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.5 }}
                transition={{ duration: 0.2 }}
                className="w-full h-full flex items-center justify-center cursor-pointer"
              >
                <div className="w-3 h-3 bg-[#d4af37] rounded-full shadow-[0_0_15px_rgba(212,175,55,0.8)] animate-pulse-elegant"></div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* ESTADO ATIVO: O Dock de Navegação Expandido */}
          <AnimatePresence mode="popLayout">
            {isNavExpanded && (
              <motion.div 
                initial={{ opacity: 0, filter: "blur(4px)" }}
                animate={{ opacity: 1, filter: "blur(0px)" }}
                exit={{ opacity: 0, filter: "blur(4px)" }}
                transition={{ duration: 0.2, delay: 0.05 }}
                className="flex items-center gap-1.5 px-2 py-1"
              >
                {NAV_ITEMS.map((item, idx) => (
                  <DockItem 
                    key={idx} 
                    href={item.href} 
                    icon={item.icon} 
                    label={item.label} 
                    active={pathname === item.href} 
                  />
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </motion.nav>
      </div>

    </div>
  );
}

// =========================================================================
// WIDGET AUXILIAR: DOCK ITEM (Hover Effect e Tooltip Nativo)
// =========================================================================
function DockItem({ href, icon, label, active }: { href: string, icon: React.ReactNode, label: string, active: boolean }) {
  return (
    <div className="relative group/dockitem">
      <Link 
        href={href} 
        className={`flex items-center justify-center w-10 h-10 rounded-full transition-all duration-300 relative ${
          active 
            ? "bg-[#d4af37]/20 text-[#d4af37] border border-[#d4af37]/40 shadow-[0_0_15px_rgba(212,175,55,0.3)]" 
            : "text-gray-400 hover:text-white hover:bg-white/10 border border-transparent"
        }`}
      >
        <span className={`relative z-10 transition-transform duration-300 ${active ? "scale-110 drop-shadow-[0_0_5px_currentColor]" : "group-hover/dockitem:scale-110"}`}>
          {icon}
        </span>
      </Link>
      
      {/* Tooltip Cinematográfico Flutuante */}
      <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-3 px-3 py-1.5 bg-[#121927] border border-white/10 rounded-lg shadow-xl opacity-0 invisible group-hover/dockitem:opacity-100 group-hover/dockitem:visible transition-all duration-200 pointer-events-none whitespace-nowrap z-50">
        <span className="font-mono text-[9px] uppercase tracking-widest font-bold text-white">
          {label}
        </span>
        <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-px border-4 border-transparent border-t-[#121927]"></div>
      </div>
    </div>
  );
}