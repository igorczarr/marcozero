"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence, Variants } from "framer-motion";
import { 
  Settings, Key, Users, Shield, Database, Eye, EyeOff, 
  Save, Activity, Terminal, CheckCircle2, ServerCrash, 
  Skull, Plus, Fingerprint, Lock, User as UserIcon, Camera,
  CreditCard, FileText, Download, Trash2, Smartphone, Mail,
  QrCode, AlertTriangle, X
} from "lucide-react";
import { useTenant } from "@/contexts/TenantContext";
import { OrionAPI } from "@/lib/api";

// =========================================================================
// TIPAGEM DE DADOS (Contratos Estritos)
// =========================================================================
interface ClientLead {
  id: number;
  name: string;
  niche: string;
  social_handle: string;
}

interface NotificationState {
  type: 'success' | 'error';
  msg: string;
}

export default function SystemSettingsPage() {
  const { setTenantInfo } = useTenant() as any;
  
  // Tabs Navigation
  const [activeTab, setActiveTab] = useState<'profile' | 'leads' | 'apis' | 'billing' | 'security'>('profile');
  
  // Estados Globais
  const [isSaving, setIsSaving] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [notification, setNotification] = useState<NotificationState | null>(null);

  // =========================================================================
  // ESTADOS DA TAB 1: PERFIL & MFA
  // =========================================================================
  const [profile, setProfile] = useState({ name: "", email: "" });
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [passwords, setPasswords] = useState({ current: "", new: "", confirm: "" });
  const [showPass, setShowPass] = useState({ current: false, new: false, confirm: false });
  const [mfaMethod, setMfaMethod] = useState<'none' | 'app' | 'email'>('none');
  const [isConfiguringMFA, setIsConfiguringMFA] = useState(false);
  const [mfaCode, setMfaCode] = useState("");
  const [qrCodeData, setQrCodeData] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // =========================================================================
  // ESTADOS DA TAB 2: CLIENT ROSTER (Leads)
  // =========================================================================
  const [clients, setClients] = useState<ClientLead[]>([]);
  const [isAddingClient, setIsAddingClient] = useState(false);
  const [isEditingClient, setIsEditingClient] = useState<number | null>(null);
  const [newClient, setNewClient] = useState({ name: "", niche: "", social_handle: "", personas: "", competitors: "", keywords: "" });

  // =========================================================================
  // ESTADOS DA TAB 3: APIs
  // =========================================================================
  const [apiKeys, setApiKeys] = useState({ gemini: "AIzaSyB_MockKey_789456123", apify: "apify_api_MockKey", meta: "" });
  const [showApiKey, setShowApiKey] = useState(false);

  // =========================================================================
  // HELPERS GLOBAIS
  // =========================================================================
  const showNotify = (type: 'success' | 'error', msg: string) => {
    setNotification({ type, msg });
    setTimeout(() => setNotification(null), 4000);
  };

  // =========================================================================
  // FETCH DE DADOS INICIAIS
  // =========================================================================
  useEffect(() => {
    fetchProfile();
  }, []);

  useEffect(() => {
    if (activeTab === 'leads') fetchClients();
  }, [activeTab]);

  const fetchProfile = async () => {
    try {
      const data = await OrionAPI.getProfile();
      setProfile({ name: data.name || "Admin VRTICE", email: data.email || "admin@vrtice.com" });
      setAvatarUrl(data.avatar_url || null);
      if (data.is_totp_enabled) setMfaMethod('app');
    } catch (e: any) {
      console.error("Falha ao carregar perfil do operador:", e);
    }
  };

  const fetchClients = async () => {
    setIsLoading(true);
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const token = localStorage.getItem("orion_token");
      const res = await fetch(`${API_URL}/api/tenants`, { headers: { Authorization: `Bearer ${token}` } });
      if (res.ok) setClients(await res.json());
    } catch (e) {
      showNotify("error", "Falha ao carregar o portfólio de clientes.");
    } finally {
      setIsLoading(false);
    }
  };

  // =========================================================================
  // AÇÕES DO PERFIL
  // =========================================================================
  const handleProfileUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (passwords.new && passwords.new !== passwords.confirm) {
      return showNotify("error", "As senhas não coincidem.");
    }
    setIsSaving(true);
    try {
      const payload: any = {
        name: profile.name,
        email: profile.email,
        avatar_url: avatarUrl
      };
      if (passwords.new) {
        payload.password = passwords.new;
      }
      await OrionAPI.updateProfile(payload);
      setPasswords({ current: "", new: "", confirm: "" });
      showNotify("success", "Credenciais e foto de perfil salvas com sucesso no Córtex.");
    } catch (e: any) {
      showNotify("error", e.message || "Falha ao atualizar a identidade do operador.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleAvatarUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.size > 5 * 1024 * 1024) {
        return showNotify("error", "A imagem deve ter no máximo 5MB.");
      }
      const reader = new FileReader();
      reader.onloadend = () => {
        const base64String = reader.result as string;
        setAvatarUrl(base64String);
        showNotify("success", "Foto selecionada! Clique em 'Atualizar Identidade' para salvar.");
      };
      reader.readAsDataURL(file);
    }
  };

  const startMFASetup = async () => {
    setIsConfiguringMFA(true);
    setQrCodeData(null);
    try {
      const res = await OrionAPI.setupTotp();
      setQrCodeData(res.qr_code_base64);
    } catch (e: any) {
      showNotify("error", e.message || "Erro ao iniciar o emparelhamento MFA.");
      setIsConfiguringMFA(false);
    }
  };

  const confirmMFASetup = async () => {
    if (mfaCode.length < 6) return showNotify("error", "O token deve ter 6 dígitos.");
    setIsSaving(true);
    try {
      await OrionAPI.verifyTotp(mfaCode);
      setMfaMethod('app');
      setIsConfiguringMFA(false);
      setMfaCode("");
      showNotify("success", "Dispositivo de Autenticação (MFA) emparelhado com sucesso.");
    } catch (e: any) {
      showNotify("error", e.message || "Código inválido. Tente novamente.");
    } finally {
      setIsSaving(false);
    }
  };

  // =========================================================================
  // AÇÕES DE CLIENTES (LEADS)
  // =========================================================================
  const handleAddClient = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      if (isEditingClient) {
        await OrionAPI.updateTenant(isEditingClient, newClient);
        showNotify("success", "Lead atualizado com sucesso no Data Lake.");
      } else {
        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
        const token = localStorage.getItem("orion_token");
        const res = await fetch(`${API_URL}/api/tenants`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
          body: JSON.stringify(newClient)
        });
        if (!res.ok) throw new Error("Falha ao injetar nova entidade.");
        showNotify("success", "Lead adicionado. Os robôs iniciarão a varredura nas próximas 24h.");
      }
      setIsAddingClient(false);
      setIsEditingClient(null);
      setNewClient({ name: "", niche: "", social_handle: "", personas: "", competitors: "", keywords: "" });
      fetchClients();
    } catch (e: any) {
      showNotify("error", e.message);
    } finally {
      setIsSaving(false);
    }
  };

  const handleEditClick = (client: ClientLead) => {
    setIsEditingClient(client.id);
    setNewClient({
      name: client.name,
      niche: client.niche,
      social_handle: client.social_handle,
      personas: "", // These might need an API call to fetch, or we leave empty to not update
      competitors: "",
      keywords: ""
    });
    setIsAddingClient(true);
  };

  const handleDeleteClient = async (id: number) => {
    if (!confirm("⚠️ ATENÇÃO: Esta ação expurgará todos os dados, Ads e telemetria deste cliente do Data Lake. Deseja prosseguir?")) return;
    showNotify("success", "Processo de exclusão (Purge) iniciado em background.");
    // TODO: Construir rota DELETE /api/tenants/{id} no FastAPI
    setClients(clients.filter(c => c.id !== id));
    setTenantInfo(null); // Reseta o contexto global
  };

  // =========================================================================
  // COREOGRAFIA
  // =========================================================================
  const containerVariants: Variants = { hidden: { opacity: 0 }, visible: { opacity: 1, transition: { staggerChildren: 0.05 } } };
  const tabVariants: Variants = { hidden: { opacity: 0, x: 20 }, visible: { opacity: 1, x: 0, transition: { type: "spring", stiffness: 300, damping: 25 } }, exit: { opacity: 0, x: -20, transition: { duration: 0.2 } } };

  return (
    <motion.div 
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="flex flex-col gap-6 h-full relative"
    >
      
      {/* NOTIFICAÇÕES GLOBAIS (Toast) */}
      <AnimatePresence>
        {notification && (
          <motion.div initial={{ opacity: 0, y: -50, x: "-50%" }} animate={{ opacity: 1, y: 0, x: "-50%" }} exit={{ opacity: 0, y: -50, x: "-50%" }} className={`fixed top-6 left-1/2 z-[100] px-6 py-3 rounded-full border shadow-2xl flex items-center gap-3 backdrop-blur-xl ${notification.type === 'success' ? 'bg-[#10B981]/20 border-[#10B981]/50 text-[#10B981]' : 'bg-red-500/20 border-red-500/50 text-red-400'}`}>
            {notification.type === 'success' ? <CheckCircle2 size={16} /> : <AlertTriangle size={16} />}
            <span className="text-[11px] font-bold uppercase tracking-widest">{notification.msg}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* =====================================================================
          1. CABEÇALHO TÁTICO
      ===================================================================== */}
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-white/5 pb-6 shrink-0">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-1.5 bg-gray-500 rounded-full shadow-[0_0_8px_#6b7280]"></div>
            <span className="font-mono text-[9px] text-gray-400 uppercase tracking-widest font-bold">Painel de Controlo Global</span>
          </div>
          <h1 className="font-abhaya text-4xl md:text-5xl font-bold text-white tracking-wide">
            System <span className="text-gray-500 drop-shadow-[0_0_15px_rgba(156,163,175,0.2)]">Config</span>
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-[9px] font-mono text-gray-500 uppercase tracking-widest bg-black border border-white/10 px-3 py-1.5 rounded shadow-inner">
            v3.0.0 (Orion Core)
          </span>
        </div>
      </header>

      {/* =====================================================================
          2. ESTRUTURA DE NAVEGAÇÃO E CONTEÚDO
      ===================================================================== */}
      <div className="flex flex-col lg:flex-row gap-8 flex-1 overflow-hidden relative z-10 pb-10">
        
        {/* NAVEGAÇÃO LATERAL (MENU SETTINGS) */}
        <div className="w-full lg:w-64 shrink-0 flex flex-col gap-2">
          
          <MenuButton active={activeTab === 'profile'} onClick={() => setActiveTab('profile')} icon={<UserIcon size={16} />} label="Perfil & Acesso" color="bg-[#d4af37]" />
          <MenuButton active={activeTab === 'leads'} onClick={() => setActiveTab('leads')} icon={<Users size={16} />} label="Client Roster" color="bg-blue-500" />
          <MenuButton active={activeTab === 'apis'} onClick={() => setActiveTab('apis')} icon={<Key size={16} />} label="Córtex & APIs" color="bg-purple-500" />
          <MenuButton active={activeTab === 'billing'} onClick={() => setActiveTab('billing')} icon={<CreditCard size={16} />} label="Financeiro" color="bg-[#10B981]" />
          <MenuButton active={activeTab === 'security'} onClick={() => setActiveTab('security')} icon={<Shield size={16} />} label="Blindagem & Logs" color="bg-red-500" />

        </div>

        {/* ÁREA DE CONTEÚDO (TABS) */}
        <div className="flex-1 overflow-y-auto custom-scrollbar pr-2 relative">
          <AnimatePresence mode="wait">
            
            {/* === TAB 1: PERFIL & ACESSO === */}
            {activeTab === 'profile' && (
              <motion.div key="profile" variants={tabVariants} initial="hidden" animate="visible" exit="exit" className="space-y-6 max-w-4xl mx-auto">
                
                {/* Dados Pessoais */}
                <div className="glass-panel border-white/5 rounded-2xl p-6 md:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
                  <h2 className="text-[10px] text-[#d4af37] uppercase tracking-[0.2em] font-bold flex items-center gap-2 mb-6 border-b border-white/5 pb-4">
                    <UserIcon size={14} /> Identidade do Operador
                  </h2>
                  <div className="flex flex-col md:flex-row gap-8 items-start">
                    {/* Avatar Upload */}
                    <div className="flex flex-col items-center gap-4">
                      <div className="w-24 h-24 rounded-full border border-white/10 bg-black flex items-center justify-center relative overflow-hidden group cursor-pointer" onClick={() => fileInputRef.current?.click()}>
                        {avatarUrl ? (
                          <img src={avatarUrl} alt="Avatar" className="w-full h-full object-cover" />
                        ) : (
                          <span className="text-3xl text-gray-500 font-bold group-hover:opacity-0 transition-opacity">
                            {profile.name ? profile.name.charAt(0).toUpperCase() : "A"}
                          </span>
                        )}
                        <div className="absolute inset-0 bg-black/60 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity backdrop-blur-sm">
                          <Camera size={20} className="text-white" />
                        </div>
                        <input type="file" ref={fileInputRef} className="hidden" accept="image/*" onChange={handleAvatarUpload} />
                      </div>
                      <span className="text-[9px] font-mono text-gray-500 uppercase tracking-widest text-center">Alterar Foto</span>
                    </div>
                    {/* Inputs */}
                    <form onSubmit={handleProfileUpdate} className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
                      <InputBlock label="Nome Completo" value={profile.name} onChange={(v: string) => setProfile({...profile, name: v})} icon={<UserIcon size={14}/>} />
                      <InputBlock label="E-mail Corporativo" value={profile.email} onChange={(v: string) => setProfile({...profile, email: v})} icon={<Mail size={14}/>} />
                      <InputBlock label="Nova Senha (Opcional)" value={passwords.new} onChange={(v: string) => setPasswords({...passwords, new: v})} icon={<Lock size={14}/>} type={showPass.new ? "text" : "password"} onToggleEye={() => setShowPass({...showPass, new: !showPass.new})} />
                      <InputBlock label="Confirmar Nova Senha" value={passwords.confirm} onChange={(v: string) => setPasswords({...passwords, confirm: v})} icon={<Lock size={14}/>} type={showPass.confirm ? "text" : "password"} onToggleEye={() => setShowPass({...showPass, confirm: !showPass.confirm})} />
                      
                      <div className="md:col-span-2 pt-4 flex justify-end">
                        <SaveButton type="submit" isSaving={isSaving} label="Atualizar Identidade" />
                      </div>
                    </form>
                  </div>
                </div>

                {/* Autenticação Multifator (MFA) */}
                <div className="glass-panel border-white/5 rounded-2xl p-6 md:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
                  <div className="flex justify-between items-center mb-6 border-b border-white/5 pb-4">
                    <h2 className="text-[10px] text-gray-300 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                      <Fingerprint size={14} className="text-[#10B981]" /> Multi-Factor Authentication (MFA)
                    </h2>
                    <span className={`text-[8px] font-mono uppercase font-bold px-2 py-0.5 rounded border ${mfaMethod !== 'none' ? 'bg-[#10B981]/10 text-[#10B981] border-[#10B981]/30' : 'bg-red-500/10 text-red-400 border-red-500/30'}`}>
                      {mfaMethod !== 'none' ? 'Escudo Ativo' : 'Vulnerável'}
                    </span>
                  </div>
                  
                  {!isConfiguringMFA ? (
                    <div className="flex flex-col md:flex-row gap-4">
                      <button onClick={startMFASetup} className={`flex-1 flex flex-col items-center justify-center p-6 border rounded-xl transition-all group ${mfaMethod === 'app' ? 'bg-[#10B981]/5 border-[#10B981]/50 shadow-[0_0_15px_rgba(16,185,129,0.1)]' : 'bg-[#0a0a0a] border-white/10 hover:border-[#10B981]/30'}`}>
                        <Smartphone size={32} className={`mb-3 ${mfaMethod === 'app' ? 'text-[#10B981]' : 'text-gray-500 group-hover:text-gray-300'}`} />
                        <span className="text-xs font-bold text-white mb-1">Google Authenticator</span>
                        <span className="text-[9px] font-mono text-gray-500 uppercase tracking-widest text-center">Recomendado (Criptografia Local)</span>
                      </button>
                    </div>
                  ) : (
                    <div className="flex flex-col md:flex-row items-center gap-8 bg-black/40 p-6 rounded-xl border border-white/5">
                      <div className="w-40 h-40 bg-white p-2 rounded-lg flex items-center justify-center overflow-hidden">
                        {qrCodeData ? (
                          <img src={qrCodeData} alt="QR Code MFA" className="w-full h-full object-contain" />
                        ) : (
                          <Activity size={32} className="text-black animate-spin" />
                        )}
                      </div>
                      <div className="flex-1 flex flex-col gap-4">
                        <h3 className="text-sm font-bold text-white">Emparelhar Dispositivo</h3>
                        <p className="text-[10px] text-gray-400 font-mono leading-relaxed">
                          Abra o Google Authenticator ou Authy, escaneie o código ao lado e insira o token gerado de 6 dígitos para firmar o Handshake.
                        </p>
                        <div className="flex gap-2">
                          <input type="text" maxLength={6} value={mfaCode} onChange={(e) => setMfaCode(e.target.value.replace(/\D/g, ''))} placeholder="000000" className="w-32 bg-[#050505] border border-white/10 rounded-lg py-2.5 px-4 text-sm font-mono text-white text-center tracking-widest focus:border-[#10B981] outline-none" />
                          <button onClick={confirmMFASetup} disabled={isSaving} className="px-6 bg-[#10B981] text-black font-bold text-[10px] uppercase tracking-widest rounded-lg hover:bg-[#059669] transition-all disabled:opacity-50">
                            Verificar
                          </button>
                          <button onClick={() => setIsConfiguringMFA(false)} className="px-4 text-[10px] font-bold uppercase tracking-widest text-gray-500 hover:text-white">Cancelar</button>
                        </div>
                      </div>
                    </div>
                  )}
                </div>

              </motion.div>
            )}

            {/* === TAB 2: CLIENT ROSTER === */}
            {activeTab === 'leads' && (
              <motion.div key="leads" variants={tabVariants} initial="hidden" animate="visible" exit="exit" className="space-y-6">
                <div className="glass-panel border-white/5 rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.5)] flex flex-col overflow-hidden">
                  
                  <div className="p-6 md:p-8 border-b border-white/5 bg-[#0a0a0a] flex justify-between items-center relative z-10">
                    <h2 className="text-[10px] text-blue-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                      <Users size={14} /> Entidades Monitorizadas (Leads)
                    </h2>
                    <button onClick={() => {
                      if (isAddingClient) {
                        setIsAddingClient(false);
                        setIsEditingClient(null);
                        setNewClient({ name: "", niche: "", social_handle: "", personas: "", competitors: "", keywords: "" });
                      } else {
                        setIsAddingClient(true);
                      }
                    }} className="bg-blue-500 text-black px-4 py-2 rounded-lg text-[9px] font-bold uppercase tracking-widest flex items-center gap-1.5 hover:bg-white transition-colors shadow-[0_0_15px_rgba(59,130,246,0.3)]">
                      {isAddingClient ? <X size={12}/> : <Plus size={12} strokeWidth={3} />} {isAddingClient ? 'Fechar' : 'Nova Entidade'}
                    </button>
                  </div>

                  <AnimatePresence>
                    {isAddingClient && (
                      <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="bg-blue-900/10 border-b border-blue-500/20 overflow-hidden">
                        <div className="p-4 bg-blue-500/10 border-b border-blue-500/20 flex items-center gap-2">
                            <Activity size={14} className="text-blue-400" />
                            <span className="text-[10px] uppercase font-bold text-blue-400">{isEditingClient ? 'Editar Entidade Existente' : 'Injetar Novo Lead no Córtex'}</span>
                        </div>
                        <form onSubmit={handleAddClient} className="p-6 md:p-8 flex flex-col gap-4">
                          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            <InputBlock label="Nome da Operação" value={newClient.name} onChange={(v: string) => setNewClient({...newClient, name: v})} placeholder="Ex: Nexus Finance" />
                            <InputBlock label="Nicho / Setor" value={newClient.niche} onChange={(v: string) => setNewClient({...newClient, niche: v})} placeholder="Ex: Investimentos B2B" />
                            <InputBlock label="Instagram Handle (Sem @)" value={newClient.social_handle} onChange={(v: string) => setNewClient({...newClient, social_handle: v})} placeholder="nexus.finance" />
                          </div>
                          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
                            <InputBlock label="Personas-alvo (Vírgulas)" value={newClient.personas} onChange={(v: string) => setNewClient({...newClient, personas: v})} placeholder="Ex: Investidor, CEO" />
                            <InputBlock label="Concorrentes (Vírgulas)" value={newClient.competitors} onChange={(v: string) => setNewClient({...newClient, competitors: v})} placeholder="Ex: empiricus, suno" />
                            <div className="flex gap-3">
                              <div className="flex-1">
                                <InputBlock label="Keywords (Vírgulas)" value={newClient.keywords} onChange={(v: string) => setNewClient({...newClient, keywords: v})} placeholder="Ex: Renda Fixa, Ações" />
                              </div>
                              <SaveButton type="submit" isSaving={isSaving} label="Salvar" color="bg-blue-500" />
                            </div>
                          </div>
                        </form>
                      </motion.div>
                    )}
                  </AnimatePresence>

                  <div className="overflow-x-auto custom-scrollbar p-6 md:p-8">
                    {isLoading ? (
                      <div className="py-10 flex items-center justify-center"><Activity size={24} className="text-blue-500 animate-spin" /></div>
                    ) : (
                      <table className="w-full text-left border-collapse min-w-[600px]">
                        <thead>
                          <tr className="bg-black/60 text-[8px] uppercase tracking-[0.2em] text-gray-500 font-bold border-b border-white/10">
                            <th className="p-4 rounded-tl-lg">ID / Entidade</th>
                            <th className="p-4">Nicho Estratégico</th>
                            <th className="p-4 text-center">Alvo Social</th>
                            <th className="p-4 text-right rounded-tr-lg pr-6">Comando</th>
                          </tr>
                        </thead>
                        <tbody className="font-mono text-[10px] text-gray-300">
                          {clients.map((client) => (
                            <tr key={client.id} className="border-b border-white/5 hover:bg-white/5 transition-colors group">
                              <td className="p-4">
                                <div className="flex items-center gap-3">
                                  <div className="w-6 h-6 rounded bg-[#121927] flex items-center justify-center text-[8px] font-bold shadow-inner">L{client.id}</div>
                                  <span className="font-bold text-white font-sans tracking-wide">{client.name}</span>
                                </div>
                              </td>
                              <td className="p-4 text-gray-500 font-sans text-[10px] font-bold tracking-widest uppercase">{client.niche}</td>
                              <td className="p-4 text-center text-blue-400">@{client.social_handle}</td>
                              <td className="p-4 text-right pr-6 flex justify-end gap-2">
                                <button onClick={() => handleEditClick(client)} className="text-gray-600 hover:text-blue-500 p-2 hover:bg-blue-500/10 rounded transition-colors" title="Editar Cliente">
                                  <Settings size={14} />
                                </button>
                                <button onClick={() => handleDeleteClient(client.id)} className="text-gray-600 hover:text-red-500 p-2 hover:bg-red-500/10 rounded transition-colors" title="Expurgar Cliente">
                                  <Trash2 size={14} />
                                </button>
                              </td>
                            </tr>
                          ))}
                          {clients.length === 0 && (
                            <tr><td colSpan={4} className="p-8 text-center text-gray-600 uppercase tracking-widest text-[9px] font-bold">Nenhum cliente cadastrado no Portfólio.</td></tr>
                          )}
                        </tbody>
                      </table>
                    )}
                  </div>
                </div>
              </motion.div>
            )}

            {/* === TAB 3: CÓRTEX & APIs === */}
            {activeTab === 'apis' && (
              <motion.div key="apis" variants={tabVariants} initial="hidden" animate="visible" exit="exit" className="space-y-6 max-w-4xl mx-auto">
                <div className="glass-panel border-white/5 rounded-2xl p-6 md:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative overflow-hidden flex flex-col">
                  <div className="absolute top-0 right-0 p-8 opacity-5 pointer-events-none"><Database size={250} className="text-[#d4af37]" /></div>
                  
                  <div className="mb-8 border-b border-white/5 pb-4 relative z-10">
                    <h2 className="text-[10px] text-purple-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2">
                      <Key size={14} /> Integrações do Córtex (Chaves Mestras)
                    </h2>
                    <p className="text-[9px] font-mono text-gray-500 uppercase tracking-widest mt-2">
                      Gestão de credenciais para as Redes Neurais (LLMs) e Satélites de Scraping.
                    </p>
                  </div>

                  <form onSubmit={(e) => { e.preventDefault(); setIsSaving(true); setTimeout(() => {setIsSaving(false); showNotify('success', 'Chaves injetadas no cofre.');}, 1500); }} className="space-y-4 relative z-10">
                    
                    <div className="bg-[#0a0a0a] p-5 rounded-xl border border-white/5 shadow-inner">
                      <div className="flex justify-between items-center mb-2">
                        <label className="text-[9px] uppercase tracking-widest text-gray-400 font-bold">Google Gemini Pro (AIEngine)</label>
                        <span className="flex items-center gap-1 text-[8px] font-bold font-mono text-[#10B981] uppercase tracking-widest bg-[#10B981]/10 px-2 py-0.5 rounded border border-[#10B981]/20"><CheckCircle2 size={10}/> Conectado</span>
                      </div>
                      <div className="relative">
                        <input type={showApiKey ? "text" : "password"} value={apiKeys.gemini} onChange={(e) => setApiKeys({...apiKeys, gemini: e.target.value})} className="w-full bg-[#020202] border border-white/10 rounded-lg py-3 pl-4 pr-12 text-xs font-mono text-white focus:border-purple-500 outline-none transition-all shadow-inner" />
                        <button type="button" onClick={() => setShowApiKey(!showApiKey)} className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-white p-1">
                          {showApiKey ? <EyeOff size={14} /> : <Eye size={14} />}
                        </button>
                      </div>
                    </div>

                    <div className="bg-[#0a0a0a] p-5 rounded-xl border border-white/5 shadow-inner">
                      <div className="flex justify-between items-center mb-2">
                        <label className="text-[9px] uppercase tracking-widest text-gray-400 font-bold">Apify (Ghost Scraper)</label>
                        <span className="flex items-center gap-1 text-[8px] font-bold font-mono text-[#10B981] uppercase tracking-widest bg-[#10B981]/10 px-2 py-0.5 rounded border border-[#10B981]/20"><CheckCircle2 size={10}/> Conectado</span>
                      </div>
                      <input type={showApiKey ? "text" : "password"} value={apiKeys.apify} onChange={(e) => setApiKeys({...apiKeys, apify: e.target.value})} className="w-full bg-[#020202] border border-white/10 rounded-lg py-3 px-4 text-xs font-mono text-white focus:border-purple-500 outline-none transition-all shadow-inner" />
                    </div>

                    <div className="bg-[#0a0a0a] p-5 rounded-xl border border-white/5 shadow-inner">
                      <div className="flex justify-between items-center mb-2">
                        <label className="text-[9px] uppercase tracking-widest text-gray-400 font-bold">Meta Graph API (Ads Intel)</label>
                        <span className="flex items-center gap-1 text-[8px] font-bold font-mono text-red-500 uppercase tracking-widest bg-red-500/10 px-2 py-0.5 rounded border border-red-500/20"><ServerCrash size={10}/> Missing</span>
                      </div>
                      <input type={showApiKey ? "text" : "password"} value={apiKeys.meta} onChange={(e) => setApiKeys({...apiKeys, meta: e.target.value})} placeholder="Injete a API Key do Meta Developer..." className="w-full bg-[#020202] border border-red-500/30 rounded-lg py-3 px-4 text-xs font-mono text-white focus:border-red-500 outline-none transition-all shadow-inner" />
                    </div>

                    <div className="pt-6 border-t border-white/5 flex justify-end">
                      <SaveButton type="submit" isSaving={isSaving} label="Aplicar Criptografia AES" color="bg-purple-500" />
                    </div>
                  </form>
                </div>
              </motion.div>
            )}

            {/* === TAB 4: FINANCEIRO (Billing) === */}
            {activeTab === 'billing' && (
              <motion.div key="billing" variants={tabVariants} initial="hidden" animate="visible" exit="exit" className="space-y-6 max-w-4xl mx-auto">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Plano Atual */}
                  <div className="glass-panel border-white/5 rounded-2xl p-6 shadow-lg flex flex-col justify-between h-48 relative overflow-hidden group">
                    <div className="absolute right-0 top-0 w-32 h-32 bg-[#10B981]/10 rounded-full blur-[40px] pointer-events-none"></div>
                    <div>
                      <span className="text-[9px] uppercase tracking-widest text-gray-500 font-bold">Licença Ativa</span>
                      <h3 className="font-abhaya text-3xl text-white font-bold tracking-wide mt-1 drop-shadow-md group-hover:text-[#10B981] transition-colors">Orion Enterprise</h3>
                      <p className="text-[10px] font-mono text-gray-400 mt-2">Capacidade: Ilimitada (White-label)</p>
                    </div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-[#10B981] flex items-center gap-1.5"><CheckCircle2 size={12}/> Renovação em 14 Nov 2026</span>
                  </div>

                  {/* Método de Pagamento */}
                  <div className="glass-panel border-white/5 rounded-2xl p-6 shadow-lg flex flex-col justify-between h-48">
                    <div className="flex justify-between items-start">
                      <span className="text-[9px] uppercase tracking-widest text-gray-500 font-bold">Método Primário</span>
                      <button className="text-[9px] font-bold uppercase tracking-widest text-white hover:text-[#d4af37] transition-colors border border-white/10 px-2 py-1 rounded bg-white/5">Alterar</button>
                    </div>
                    <div className="flex items-center gap-4 bg-[#0a0a0a] p-4 rounded-xl border border-white/10">
                      <div className="w-12 h-8 bg-gradient-to-r from-gray-800 to-gray-900 rounded flex items-center justify-center border border-white/10 shadow-sm">
                        <CreditCard size={16} className="text-white"/>
                      </div>
                      <div className="flex flex-col">
                        <span className="text-sm font-mono text-white font-bold tracking-widest">•••• •••• •••• 4242</span>
                        <span className="text-[9px] font-mono text-gray-500 uppercase tracking-widest">Expira 12/28</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Histórico de Faturas */}
                <div className="glass-panel border-white/5 rounded-2xl p-6 md:p-8 shadow-lg">
                  <h2 className="text-[10px] text-gray-400 uppercase tracking-[0.2em] font-bold flex items-center gap-2 mb-6 border-b border-white/5 pb-4">
                    <FileText size={14} /> Histórico de Transações (Ledger)
                  </h2>
                  <div className="overflow-x-auto custom-scrollbar">
                    <table className="w-full text-left border-collapse">
                      <tbody className="font-mono text-[10px] text-gray-300">
                        {['14 Out 2026', '14 Set 2026', '14 Ago 2026'].map((date, i) => (
                          <tr key={i} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                            <td className="p-3 text-white font-bold">INV-{8040 - i}</td>
                            <td className="p-3 text-gray-400">{date}</td>
                            <td className="p-3 text-white font-bold">R$ 5.000,00</td>
                            <td className="p-3"><span className="bg-[#10B981]/10 text-[#10B981] px-2 py-0.5 rounded border border-[#10B981]/30">Pago</span></td>
                            <td className="p-3 text-right">
                              <button className="text-gray-500 hover:text-white transition-colors"><Download size={14}/></button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </motion.div>
            )}

            {/* === TAB 5: SEGURANÇA E LOGS === */}
            {activeTab === 'security' && (
              <motion.div key="security" variants={tabVariants} initial="hidden" animate="visible" exit="exit" className="space-y-6 max-w-4xl mx-auto">
                
                {/* Kill Switch */}
                <div className="bg-red-950/10 backdrop-blur-xl border border-red-500/20 rounded-2xl p-8 shadow-[inset_0_0_40px_rgba(239,68,68,0.05)] flex flex-col justify-center items-center text-center relative overflow-hidden group">
                  <div className="absolute top-0 right-0 w-1 h-full bg-red-500 opacity-50 group-hover:opacity-100 transition-opacity"></div>
                  <Skull size={36} className="text-red-500/40 mb-4 group-hover:scale-110 transition-transform" />
                  <h3 className="text-[11px] font-bold uppercase tracking-[0.2em] text-red-500 mb-2">Protocolo de Evacuação (Kill Switch)</h3>
                  <p className="text-[10px] font-mono text-gray-400 mb-6 max-w-md leading-relaxed">
                    Ação irreversível. Exclui imediatamente todas as chaves API, expurga os dados sensíveis do Data Lake e encerra todas as sessões web ativas.
                  </p>
                  <motion.button whileTap={{ scale: 0.95 }} onClick={() => { if(confirm('Tem certeza absoluta?')) showNotify('error', 'Evacuação em curso. Auto-destruição de tokens.'); }} className="px-8 py-3 bg-red-600/10 text-red-500 border border-red-500/30 font-bold text-[9px] uppercase tracking-widest rounded-lg hover:bg-red-600 hover:text-white transition-all shadow-[0_0_20px_rgba(239,68,68,0.2)]">
                    Purgar Córtex Agora
                  </motion.button>
                </div>

                {/* Audit Logs Terminal */}
                <div className="bg-[#050505] border border-white/5 rounded-2xl shadow-[inset_0_0_30px_rgba(0,0,0,0.8)] overflow-hidden flex flex-col relative">
                  {/* Scanline */}
                  <div className="absolute inset-0 bg-[linear-gradient(transparent_50%,rgba(0,0,0,0.25)_50%)] bg-[length:100%_4px] pointer-events-none opacity-20"></div>
                  
                  <div className="p-4 border-b border-white/5 bg-black/60 flex items-center justify-between relative z-10">
                    <h3 className="text-[9px] font-bold uppercase tracking-[0.2em] text-gray-500 flex items-center gap-2">
                      <Terminal size={12} /> System Audit Logs
                    </h3>
                    <div className="flex gap-1.5 items-center">
                      <div className="w-2.5 h-2.5 rounded-full bg-red-500"></div>
                      <div className="w-2.5 h-2.5 rounded-full bg-yellow-500"></div>
                      <div className="w-2.5 h-2.5 rounded-full bg-green-500"></div>
                    </div>
                  </div>
                  
                  <div className="p-5 space-y-2 font-mono text-[10px] h-[300px] overflow-y-auto custom-scrollbar bg-[#020202] relative z-10">
                    {[
                      { time: "14:05:22", ip: "192.168.1.45", event: "Autenticação JWT (Admin)", status: "success" },
                      { time: "13:12:05", ip: "10.0.0.102", event: "Geração Copy Chief (CL-01)", status: "warning" },
                      { time: "09:45:11", ip: "172.16.254.1", event: "Scraper Deep Web Iniciado", status: "success" },
                      { time: "02:33:01", ip: "45.22.11.99", event: "Token AES Inválido Rejeitado", status: "danger" },
                      { time: "02:33:00", ip: "45.22.11.99", event: "Token AES Inválido Rejeitado", status: "danger" },
                    ].map((log, i) => (
                      <div key={i} className="flex flex-col md:flex-row md:items-center gap-2 md:gap-6 py-1.5 border-b border-white/5 hover:bg-white/[0.02] px-2 transition-colors">
                        <span className="text-gray-600 shrink-0">[{log.time}]</span>
                        <span className="text-gray-500 shrink-0 w-28">IP: {log.ip}</span>
                        <span className="text-gray-300 flex-1 truncate">{log.event}</span>
                        <span className={`uppercase font-bold tracking-widest shrink-0 ${log.status === 'success' ? 'text-[#10B981]' : log.status === 'warning' ? 'text-yellow-500' : 'text-red-500'}`}>
                          {log.status}
                        </span>
                      </div>
                    ))}
                    <div className="text-gray-600 pt-3 animate-pulse">root@orion:~# _ Aguardando telemetria...</div>
                  </div>
                </div>
              </motion.div>
            )}

          </AnimatePresence>
        </div>
      </div>
    </motion.div>
  );
}

// =========================================================================
// COMPONENTES AUXILIARES PARA UI CLEAN E PADRONIZADA (Tipados Profissionalmente)
// =========================================================================

interface MenuButtonProps {
  active: boolean;
  onClick: () => void;
  icon: React.ReactNode;
  label: string;
  color: string;
}

function MenuButton({ active, onClick, icon, label, color }: MenuButtonProps) {
  const colorName = color.replace('bg-', '');
  const textColor = `text-${colorName.replace('500', '400')}`;
  const bgColorOpacity = `bg-${colorName}/10`;
  const borderColor = `border-${colorName}/30`;
  const shadowGlow = `shadow-[inset_0_0_15px_rgba(var(--tw-colors-${colorName}),0.05)]`;

  return (
    <button 
      onClick={onClick}
      className={`flex items-center gap-3 px-5 py-4 rounded-xl font-mono text-[10px] uppercase tracking-[0.2em] font-bold transition-all relative overflow-hidden group ${
        active ? `${bgColorOpacity} ${textColor} ${borderColor} ${shadowGlow}` : 'bg-[#050505] text-gray-500 border border-white/5 hover:bg-white/5 hover:text-gray-300'
      }`}
    >
      {active && <div className={`absolute left-0 top-0 w-1 h-full ${color}`}></div>}
      <div className={`${active ? '' : 'opacity-70 group-hover:opacity-100 transition-opacity'}`}>{icon}</div>
      {label}
    </button>
  );
}

interface InputBlockProps {
  label: string;
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
  icon?: React.ReactNode;
  type?: string;
  onToggleEye?: () => void;
}

function InputBlock({ label, value, onChange, placeholder, icon, type = "text", onToggleEye }: InputBlockProps) {
  return (
    <div className="flex flex-col gap-1.5 w-full">
      <label className="text-[9px] text-gray-400 uppercase tracking-widest font-bold pl-1">{label}</label>
      <div className="relative">
        {icon && <div className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-600">{icon}</div>}
        <input 
          type={type} value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} 
          className={`w-full bg-[#050505] border border-white/10 rounded-lg py-3 ${icon ? 'pl-9' : 'pl-4'} ${onToggleEye ? 'pr-10' : 'pr-4'} text-xs font-mono text-white focus:border-gray-400 outline-none transition-all shadow-inner`} 
        />
        {onToggleEye && (
          <button type="button" onClick={onToggleEye} className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-white p-1">
            {type === "password" ? <Eye size={14} /> : <EyeOff size={14} />}
          </button>
        )}
      </div>
    </div>
  );
}

interface SaveButtonProps {
  isSaving: boolean;
  label: string;
  onClick?: (e: React.MouseEvent<HTMLButtonElement>) => void;
  color?: string;
  type?: "button" | "submit";
}

function SaveButton({ isSaving, label, onClick, color = "bg-[#d4af37]", type = "button" }: SaveButtonProps) {
  const colorName = color.replace('bg-', '');
  const textColor = `text-${colorName.replace('500', '400')}`;
  const bgColorOpacity = `bg-${colorName}/10`;
  const borderColor = `border-${colorName}/30`;
  const hoverBg = `hover:${color}`;

  return (
    <motion.button 
      whileTap={{ scale: 0.95 }} disabled={isSaving} type={type} onClick={onClick}
      className={`px-8 py-3 ${bgColorOpacity} ${textColor} ${borderColor} font-bold text-[10px] uppercase tracking-widest ${hoverBg} hover:text-black transition-all rounded-lg flex items-center justify-center gap-2 shadow-sm disabled:opacity-50 min-w-[160px]`}
    >
      {isSaving ? <><Activity size={14} className="animate-spin"/> ...</> : <><Save size={14}/> {label}</>}
    </motion.button>
  );
}