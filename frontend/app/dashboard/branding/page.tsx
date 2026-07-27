"use client";

import { useState, useEffect } from "react";
import { motion, Variants, AnimatePresence } from "framer-motion";
import { 
  Crown, ShieldBan, Zap, Target, BookOpen, Flame, Crosshair, 
  AlertOctagon, FileJson, CheckCircle2, Activity, Edit3, Save, X, RefreshCw, Fingerprint, Lock
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";
import { OrionAPI } from "@/lib/api";

// =========================================================================
// TIPAGEM DE DADOS (Córtex Semiótico)
// =========================================================================
interface BrandDNA {
  categoryPOV: {
    categoryName: string;
    oldWay: string;
    newWay: string;
    inevitableShift: string;
  };
  semiotics: {
    blacklist: string[];
    sensoryAnchors: string[];
  };
  beliefSystem: {
    creationMyth: string;
    rituals: string[];
    pagans: string[];
  };
  polarization: {
    targetEnemy: string;
    crisisMatrix: string;
  };
}

export default function BrandEquityPage() {
  const { tenantInfo } = useTenant();
  
  // Estados da Máquina
  const [isLoading, setIsLoading] = useState(false); // Inicia a false para a barreira Tenant funcionar
  const [isExporting, setIsExporting] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  // Dados da Marca
  const [brandData, setBrandData] = useState<BrandDNA | null>(null);
  
  // Estado espelho para edição
  const [editForm, setEditForm] = useState<BrandDNA | null>(null);

  // =========================================================================
  // MOTOR DE BUSCA (Fetch ao FastAPI)
  // =========================================================================
  const fetchBrandDNA = async () => {
    if (!tenantInfo) return;
    setIsLoading(true);
    setError(null);
    setBrandData(null); // Limpa resíduos ao trocar de cliente
    setIsEditing(false);

    try {
      const data = await OrionAPI.getBranding(tenantInfo.id);
      setBrandData(data);
      setEditForm(data);
    } catch (err: any) {
      if (err.message && (err.message.includes("não encontrado") || err.message.includes("not found") || err.message.includes("Brand Equity não configurado"))) {
        setBrandData(null);
      } else {
        setError(err.message || "Falha ao comunicar com o Córtex de Branding.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (tenantInfo) fetchBrandDNA();
  }, [tenantInfo]);

  // =========================================================================
  // AÇÕES TÁTICAS (Sincronização e Salvamento)
  // =========================================================================
  const handleEnforcerSync = () => {
    setIsExporting(true);
    // Simula a injeção do DNA no System Prompt do LLM
    setTimeout(() => setIsExporting(false), 2000);
  };

  const handleSaveDNA = async () => {
    if (!tenantInfo || !editForm) return;
    setIsSaving(true);
    
    try {
      await OrionAPI.updateBranding(tenantInfo.id, editForm);
      setBrandData(editForm);
      setIsEditing(false);
    } catch (err: any) {
      alert(`[ERRO CRÍTICO] ${err.message}`);
    } finally {
      setIsSaving(false);
    }
  };

  // Funções de manipulação do formulário (Array handlers)
  const handleArrayChange = (category: keyof BrandDNA, field: string, value: string) => {
    if (!editForm) return;
    const arrayValues = value.split(',').map(s => s.trim()).filter(Boolean);
    setEditForm({
      ...editForm,
      [category]: { ...editForm[category], [field]: arrayValues }
    });
  };

  // =========================================================================
  // COREOGRAFIA (Framer Motion)
  // =========================================================================
  const containerVariants: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
  };

  const itemVariants: Variants = {
    hidden: { opacity: 0, y: 15 },
    visible: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
  };

  // =========================================================================
  // SKELETONS, LOCKS E EMPTY STATES
  // =========================================================================
  
  // Barreira Multi-Tenant (Lead Selector)
  if (!tenantInfo) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[70vh] text-center">
        <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-2xl flex items-center justify-center mb-6 shadow-inner relative overflow-hidden">
          <div className="absolute inset-0 bg-[#d4af37]/10 animate-pulse"></div>
          <Lock size={32} className="text-gray-500 relative z-10" />
        </div>
        <h2 className="font-abhaya text-4xl text-white mb-3 tracking-widest drop-shadow-md">CÓRTEX TRANCADO</h2>
        <p className="font-mono text-xs uppercase tracking-widest text-gray-500 max-w-lg leading-relaxed">
          Selecione um Lead na barra de comando para acessar e configurar a Engenharia de Monopólio.
        </p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex flex-col gap-6 animate-pulse w-full">
        <div className="flex justify-between items-end border-b border-white/5 pb-6">
          <div className="w-64 h-12 bg-white/5 rounded-lg"></div>
          <div className="w-32 h-10 bg-white/5 rounded-lg"></div>
        </div>
        <div className="h-64 bg-[#d4af37]/5 rounded-2xl border border-[#d4af37]/10 animate-shimmer"></div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="h-80 bg-white/5 rounded-2xl border border-white/5 animate-shimmer"></div>
          <div className="h-80 bg-white/5 rounded-2xl border border-white/5 animate-shimmer"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[60vh] text-center glass-panel rounded-2xl border-dashed border-red-500/30 p-10 m-4">
        <AlertOctagon size={48} className="text-red-500 mb-6 drop-shadow-[0_0_15px_rgba(239,68,68,0.5)]" />
        <h2 className="font-abhaya text-3xl text-white mb-2 tracking-widest">SISTEMA COMPROMETIDO</h2>
        <p className="font-mono text-[10px] uppercase tracking-widest text-gray-500 mb-6">{error}</p>
        <button onClick={fetchBrandDNA} className="px-6 py-3 bg-[#d4af37]/10 text-[#d4af37] border border-[#d4af37]/30 text-[10px] font-bold uppercase tracking-widest rounded-lg hover:bg-[#d4af37] hover:text-black transition-colors flex items-center gap-2">
          <RefreshCw size={14} /> Reiniciar Ligação
        </button>
      </div>
    );
  }

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col gap-6 relative">
      
      {/* =====================================================================
          1. HEADER TÁTICO E STATUS DO ENFORCER
          ===================================================================== */}
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-white/5 pb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-[#d4af37] rounded-full animate-pulse shadow-[0_0_8px_#d4af37]"></div>
            <span className="font-mono text-[9px] text-[#d4af37] uppercase tracking-widest font-bold">
              Pilar 02 • Engenharia de Monopólio (Lead: {tenantInfo.name})
            </span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            Brand <span className="text-[#d4af37] drop-shadow-[0_0_15px_rgba(212,175,55,0.3)]">Equity</span>
          </h1>
        </div>

        <div className="flex items-center gap-4">
          {brandData && !isEditing && (
            <div className="flex flex-col items-end mr-2">
              <span className="text-[8px] text-gray-500 uppercase tracking-widest font-bold">Brand Enforcer (Prompt)</span>
              <span className="text-[10px] font-mono text-[#10B981] flex items-center gap-1"><CheckCircle2 size={10}/> Ativo e Vigiando</span>
            </div>
          )}
          
          <AnimatePresence mode="wait">
            {isEditing ? (
              <motion.div key="edit-actions" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }} className="flex gap-3">
                <button onClick={() => setIsEditing(false)} className="px-5 py-2.5 rounded-lg border border-white/10 text-gray-400 hover:text-white hover:bg-white/5 text-[10px] font-bold uppercase tracking-widest transition-all">
                  Cancelar
                </button>
                <button onClick={handleSaveDNA} disabled={isSaving} className="flex items-center gap-2 bg-[#10B981]/10 border border-[#10B981]/30 text-[#10B981] hover:bg-[#10B981] hover:text-black px-5 py-2.5 rounded-lg text-[10px] font-bold uppercase tracking-widest transition-all shadow-[0_0_15px_rgba(16,185,129,0.15)] disabled:opacity-50">
                  {isSaving ? <><Activity size={14} className="animate-spin" /> Compilando...</> : <><Save size={14} /> Gravar DNA</>}
                </button>
              </motion.div>
            ) : (
              <motion.div key="view-actions" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="flex gap-3">
                <button onClick={() => {
                  setEditForm(brandData || {
                    categoryPOV: { categoryName: "", oldWay: "", newWay: "", inevitableShift: "" },
                    semiotics: { blacklist: [], sensoryAnchors: [] },
                    beliefSystem: { creationMyth: "", rituals: [], pagans: [] },
                    polarization: { targetEnemy: "", crisisMatrix: "" }
                  });
                  setIsEditing(true);
                }} className="flex items-center gap-2 bg-[#121927] border border-white/5 hover:border-white/20 text-gray-300 px-5 py-2.5 rounded-lg text-[10px] font-bold uppercase tracking-widest transition-all">
                  <Edit3 size={14} /> {brandData ? "Modificar" : "Inicializar DNA"}
                </button>
                
                {brandData && (
                  <button onClick={handleEnforcerSync} disabled={isExporting} className="flex items-center gap-2 bg-[#d4af37]/10 border border-[#d4af37]/30 text-[#d4af37] hover:bg-[#d4af37] hover:text-black px-5 py-2.5 rounded-lg text-[10px] font-bold uppercase tracking-widest transition-all shadow-[0_0_15px_rgba(212,175,55,0.15)] disabled:opacity-50 group">
                    {isExporting ? <><Activity size={14} className="animate-spin" /> Atualizando Córtex...</> : <><FileJson size={14} className="group-hover:scale-110 transition-transform" /> Sincronizar IA</>}
                  </button>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </header>

      {/* =====================================================================
          MÁQUINA DE ESTADO: MODO EDIÇÃO VS MODO VISUALIZAÇÃO
          ===================================================================== */}
      {!brandData && !isEditing ? (
        <div className="glass-panel rounded-3xl flex flex-col items-center justify-center py-24 text-center border-dashed border-white/10 relative overflow-hidden">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-[#d4af37]/5 blur-[100px] rounded-full pointer-events-none"></div>
          <Fingerprint size={56} className="text-[#d4af37]/30 mb-6 relative z-10" />
          <h3 className="font-abhaya text-3xl text-white mb-3 relative z-10">DNA da Marca Não Inicializado</h3>
          <p className="text-xs text-gray-500 font-mono mb-8 max-w-md leading-relaxed relative z-10">
            O motor de Inteligência Artificial precisa das diretrizes semióticas e filosóficas do cliente <strong className="text-white">[{tenantInfo.name}]</strong> para gerar conteúdo alinhado.
          </p>
          <button onClick={() => {
            setEditForm({
              categoryPOV: { categoryName: "", oldWay: "", newWay: "", inevitableShift: "" },
              semiotics: { blacklist: [], sensoryAnchors: [] },
              beliefSystem: { creationMyth: "", rituals: [], pagans: [] },
              polarization: { targetEnemy: "", crisisMatrix: "" }
            });
            setIsEditing(true);
          }} className="px-8 py-4 bg-[#d4af37] text-black font-bold uppercase tracking-widest text-[10px] rounded-xl hover:bg-[#ebd074] transition-all shadow-[0_0_30px_rgba(212,175,55,0.3)] relative z-10">
            Configurar Brand Equity
          </button>
        </div>
      ) : isEditing && editForm ? (
        // --- MODO EDIÇÃO (Formulário Corporativo) ---
        <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} className="flex flex-col gap-6">
          <div className="glass-panel p-6 md:p-8 rounded-3xl border-[#d4af37]/30 shadow-[0_0_40px_rgba(212,175,55,0.05)]">
            <h2 className="text-[10px] text-[#d4af37] uppercase tracking-[0.2em] font-bold mb-6 flex items-center gap-2 border-b border-white/5 pb-4"><Crown size={14}/> 1. Category Design</h2>
            <div className="grid grid-cols-1 gap-5">
              <InputBlock label="Nome da Categoria (Oceano Azul)" value={editForm.categoryPOV.categoryName} onChange={(val) => setEditForm({...editForm, categoryPOV: {...editForm.categoryPOV, categoryName: val}})} placeholder="Ex: Growth OS" />
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <TextAreaBlock label="O Velho Modelo (Inimigo/Morte)" value={editForm.categoryPOV.oldWay} onChange={(val) => setEditForm({...editForm, categoryPOV: {...editForm.categoryPOV, oldWay: val}})} />
                <TextAreaBlock label="O Novo Modelo (Nossa Salvação)" value={editForm.categoryPOV.newWay} onChange={(val) => setEditForm({...editForm, categoryPOV: {...editForm.categoryPOV, newWay: val}})} />
              </div>
              <TextAreaBlock label="A Mudança Inevitável (Gatilho de Urgência)" value={editForm.categoryPOV.inevitableShift} onChange={(val) => setEditForm({...editForm, categoryPOV: {...editForm.categoryPOV, inevitableShift: val}})} />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="glass-panel p-6 md:p-8 rounded-3xl border-red-500/20 shadow-lg">
              <h2 className="text-[10px] text-red-500 uppercase tracking-[0.2em] font-bold mb-6 flex items-center gap-2 border-b border-white/5 pb-4"><ShieldBan size={14}/> 2. Arquitetura Semiótica</h2>
              <div className="space-y-5">
                <InputBlock label="Blacklist (Palavras Proibidas - Separadas por vírgula)" value={editForm.semiotics.blacklist.join(', ')} onChange={(val) => handleArrayChange('semiotics', 'blacklist', val)} placeholder="Ex: Desconto, Promoção, Barato" />
                <InputBlock label="Âncoras Sensoriais (Ativos Visuais/Tom)" value={editForm.semiotics.sensoryAnchors.join(', ')} onChange={(val) => handleArrayChange('semiotics', 'sensoryAnchors', val)} placeholder="Ex: Cores Escuras, Tom Direto" />
              </div>
            </div>

            <div className="glass-panel p-6 md:p-8 rounded-3xl border-[#d4af37]/20 shadow-lg">
              <h2 className="text-[10px] text-[#d4af37] uppercase tracking-[0.2em] font-bold mb-6 flex items-center gap-2 border-b border-white/5 pb-4"><BookOpen size={14}/> 3. Sistema de Crenças (The Cult)</h2>
              <div className="space-y-5">
                <TextAreaBlock label="Mito de Criação (Origin Story)" value={editForm.beliefSystem.creationMyth} onChange={(val) => setEditForm({...editForm, beliefSystem: {...editForm.beliefSystem, creationMyth: val}})} />
                <InputBlock label="Os Pagãos (Inimigos/Estereótipos)" value={editForm.beliefSystem.pagans.join(', ')} onChange={(val) => handleArrayChange('beliefSystem', 'pagans', val)} placeholder="Ex: Gurus de Palco, Agências Tradicionais" />
                <InputBlock label="Os Rituais da Tribo" value={editForm.beliefSystem.rituals.join(', ')} onChange={(val) => handleArrayChange('beliefSystem', 'rituals', val)} placeholder="Ex: Auditoria 1-Click, Daily Boot" />
              </div>
            </div>
          </div>
          
          <div className="glass-panel p-6 md:p-8 rounded-3xl border-orange-500/20 shadow-lg">
            <h2 className="text-[10px] text-orange-500 uppercase tracking-[0.2em] font-bold mb-6 flex items-center gap-2 border-b border-white/5 pb-4"><Flame size={14}/> 4. Polarização & Crise</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <InputBlock label="Alvo do Ataque Filosófico" value={editForm.polarization.targetEnemy} onChange={(val) => setEditForm({...editForm, polarization: {...editForm.polarization, targetEnemy: val}})} />
              <TextAreaBlock label="Matriz de Resposta a Crises (Regra de Ouro)" value={editForm.polarization.crisisMatrix} onChange={(val) => setEditForm({...editForm, polarization: {...editForm.polarization, crisisMatrix: val}})} />
            </div>
          </div>
        </motion.div>
      ) : brandData ? (
        // --- MODO VISUALIZAÇÃO (O Dashboard Original) ---
        <>
          {/* CATEGORY DESIGN */}
          <motion.section variants={itemVariants} className="glass-panel rounded-3xl overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
            <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] flex items-center justify-between">
              <h2 className="text-[11px] text-[#d4af37] uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                <Crown size={16} /> Category Design (O Ponto de Vista)
              </h2>
              <span className="text-[9px] font-mono text-gray-400 border border-white/10 px-3 py-1.5 rounded-lg bg-black shadow-inner">
                Categoria: <strong className="text-white">{brandData.categoryPOV.categoryName}</strong>
              </span>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-px bg-white/5">
              <div className="bg-[#0a0a0a] p-6 md:p-10 flex flex-col gap-8">
                <div className="flex flex-col gap-2">
                  <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold flex items-center gap-2"><AlertOctagon size={14} className="text-red-500"/> O Velho Modelo (A Morte)</span>
                  <p className="font-montserrat text-sm text-gray-400 leading-relaxed border-l-2 border-red-500/50 pl-4">"{brandData.categoryPOV.oldWay}"</p>
                </div>
                <div className="w-full h-px bg-gradient-to-r from-transparent via-white/10 to-transparent"></div>
                <div className="flex flex-col gap-2">
                  <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold flex items-center gap-2"><Zap size={14} className="text-[#10B981]"/> O Novo Modelo (A Salvação)</span>
                  <p className="font-montserrat text-sm text-white font-bold leading-relaxed border-l-2 border-[#10B981]/50 pl-4 drop-shadow-sm">"{brandData.categoryPOV.newWay}"</p>
                </div>
              </div>
              
              <div className="bg-[#050505] p-6 md:p-10 flex flex-col justify-center relative overflow-hidden group">
                <div className="absolute -right-20 -bottom-20 w-80 h-80 bg-[#d4af37]/5 rounded-full blur-[80px] pointer-events-none group-hover:bg-[#d4af37]/10 transition-colors duration-700"></div>
                <span className="text-[10px] text-[#d4af37] uppercase tracking-widest font-bold mb-5 flex items-center gap-2 relative z-10"><Target size={14} /> A Mudança Inevitável (O Gatilho)</span>
                <h3 className="font-abhaya text-3xl md:text-4xl text-white leading-tight font-bold relative z-10">"{brandData.categoryPOV.inevitableShift}"</h3>
                <p className="text-[10px] font-mono text-gray-500 mt-8 uppercase tracking-widest relative z-10 bg-black/40 p-3 rounded-lg border border-white/5 shadow-inner">*Toda a Copy de topo de funil deve ancorar-se nesta premissa.</p>
              </div>
            </div>
          </motion.section>

          {/* SEMIÓTICA E CRENÇAS */}
          <section className="grid grid-cols-1 xl:grid-cols-2 gap-6 items-stretch">
            <motion.div variants={itemVariants} className="glass-panel rounded-3xl flex flex-col relative overflow-hidden group shadow-[0_20px_50px_rgba(0,0,0,0.4)]">
              <div className="absolute top-0 left-0 w-1.5 h-full bg-red-500 opacity-50 shadow-[0_0_20px_#ef4444] group-hover:opacity-100 transition-opacity"></div>
              <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a]/50">
                <h2 className="text-[11px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                  <ShieldBan size={16} className="text-red-500" /> Restrições Semióticas (Blacklist)
                </h2>
              </div>
              <div className="p-6 md:p-8 flex flex-col gap-6 flex-1 bg-black/20">
                <div className="flex flex-col gap-3">
                  <span className="text-[10px] text-red-400 uppercase tracking-widest font-bold">Léxico Proibido (A IA recusará usar)</span>
                  <div className="flex flex-wrap gap-2.5">
                    {brandData.semiotics.blacklist.map((word, i) => (
                      <span key={i} className="text-[11px] font-mono font-bold text-red-300 bg-red-950/30 border border-red-500/20 px-3 py-1.5 rounded-lg shadow-inner">{word}</span>
                    ))}
                  </div>
                </div>
                <div className="w-full h-px bg-white/5 my-3"></div>
                <div className="flex flex-col gap-3">
                  <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Âncoras Sensoriais (Brand Assets)</span>
                  <div className="flex flex-col gap-2.5">
                    {brandData.semiotics.sensoryAnchors.map((anchor, i) => (
                      <div key={i} className="flex items-center gap-3 text-sm text-gray-300 bg-[#121927] px-4 py-3 rounded-xl border border-white/5 shadow-sm">
                        <div className="w-1.5 h-1.5 bg-[#d4af37] rounded-full shadow-[0_0_8px_#d4af37]"></div>{anchor}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </motion.div>

            <motion.div variants={itemVariants} className="glass-panel rounded-3xl flex flex-col relative overflow-hidden group shadow-[0_20px_50px_rgba(0,0,0,0.4)]">
              <div className="absolute top-0 left-0 w-1.5 h-full bg-[#d4af37] opacity-50 shadow-[0_0_20px_#d4af37] group-hover:opacity-100 transition-opacity"></div>
              <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a]/50">
                <h2 className="text-[11px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                  <BookOpen size={16} className="text-[#d4af37]" /> Sistema de Crenças (The Cult)
                </h2>
              </div>
              <div className="p-6 md:p-8 flex flex-col gap-8 flex-1 bg-black/20">
                <div className="flex flex-col gap-2">
                  <span className="text-[10px] text-[#d4af37] uppercase tracking-widest font-bold">Mito de Criação</span>
                  <p className="font-abhaya text-xl text-white leading-relaxed italic border-l-2 border-[#d4af37]/30 pl-4 mt-1">"{brandData.beliefSystem.creationMyth}"</p>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-auto">
                  <div className="flex flex-col gap-3">
                    <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Os Rituais da Tribo</span>
                    <div className="flex flex-col gap-2">
                      {brandData.beliefSystem.rituals.map((ritual, i) => (
                        <span key={i} className="text-[11px] font-mono text-[#10B981] bg-[#10B981]/5 border border-[#10B981]/20 px-3 py-2 rounded-lg shadow-inner">{ritual}</span>
                      ))}
                    </div>
                  </div>
                  <div className="flex flex-col gap-3">
                    <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Os Pagãos (Inimigos)</span>
                    <div className="flex flex-col gap-2">
                      {brandData.beliefSystem.pagans.map((pagan, i) => (
                        <span key={i} className="text-[11px] font-mono text-gray-400 bg-black border border-gray-800 px-3 py-2 rounded-lg flex items-center gap-2 shadow-inner">
                          <Crosshair size={12} className="text-red-500"/> {pagan}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          </section>

          {/* POLARIZAÇÃO */}
          <motion.section variants={itemVariants} className="glass-panel border border-orange-500/20 rounded-3xl flex flex-col md:flex-row items-center overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
            <div className="p-8 md:p-12 bg-[#121927]/60 border-r border-white/5 flex flex-col justify-center w-full md:w-1/3 h-full relative">
              <div className="absolute top-0 right-0 w-1.5 h-full bg-orange-500 shadow-[0_0_20px_#f97316] opacity-50"></div>
              <Flame size={32} className="text-orange-500 mb-4" />
              <h3 className="text-base font-bold uppercase tracking-widest text-white mb-2">Polarização Calculada</h3>
              <p className="text-[11px] text-gray-500 font-mono leading-relaxed">Fricção intencional para separar defensores fanáticos de detratores.</p>
            </div>
            <div className="p-8 md:p-12 flex flex-col gap-6 w-full md:w-2/3 bg-black/20">
              <div className="flex flex-col gap-2">
                <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Alvo do Ataque Filosófico</span>
                <span className="text-lg text-white font-bold tracking-wide">"{brandData.polarization.targetEnemy}"</span>
              </div>
              <div className="w-full h-px bg-white/5 my-1"></div>
              <div className="flex flex-col gap-2">
                <span className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Matriz de Resposta a Crises (Regra de Ouro)</span>
                <span className="text-sm text-orange-400 font-mono font-bold leading-relaxed bg-orange-500/10 p-5 rounded-xl border border-orange-500/20 shadow-inner">
                  {brandData.polarization.crisisMatrix}
                </span>
              </div>
            </div>
          </motion.section>
        </>
      ) : null}

    </motion.div>
  );
}

// =========================================================================
// WIDGETS AUXILIARES PARA FORMULÁRIO (Clean Code)
// =========================================================================
function InputBlock({ label, value, onChange, placeholder }: { label: string, value: string, onChange: (val: string) => void, placeholder?: string }) {
  return (
    <div className="flex flex-col gap-1.5">
      <label className="text-[9px] text-gray-400 uppercase tracking-widest font-bold pl-1">{label}</label>
      <input type="text" value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} className="w-full bg-[#050505] border border-white/10 rounded-xl py-3.5 px-4 text-xs font-mono text-white focus:border-[#d4af37] focus:ring-1 focus:ring-[#d4af37]/30 outline-none transition-all shadow-inner" />
    </div>
  );
}

function TextAreaBlock({ label, value, onChange }: { label: string, value: string, onChange: (val: string) => void }) {
  return (
    <div className="flex flex-col gap-1.5">
      <label className="text-[9px] text-gray-400 uppercase tracking-widest font-bold pl-1">{label}</label>
      <textarea value={value} onChange={(e) => onChange(e.target.value)} rows={4} className="w-full bg-[#050505] border border-white/10 rounded-xl py-3.5 px-4 text-xs font-mono text-white focus:border-[#d4af37] focus:ring-1 focus:ring-[#d4af37]/30 outline-none transition-all shadow-inner resize-none custom-scrollbar" />
    </div>
  );
}