"use client";

import { useState } from "react";
import {
  Check,
  Link as LinkIcon,
  ImageIcon,
  LayoutTemplate,
  ArrowRight,
  ShieldCheck,
  Plus,
  Trash2,
  Palette,
  FileText,
  Layers,
  HelpCircle,
  CheckCircle2,
} from "lucide-react";
import { LinkpageClassic, LinkpageData } from "@/components/linkpage/LinkpageClassic";

const PRESET_PROMISES = [
  {
    tag: "Autoridade & Confiança",
    text: "Transformamos desafios complexos em soluções claras com atendimento individualizado e confidencial."
  },
  {
    tag: "Estratégia & Resultados",
    text: "Diagnóstico cirúrgico e soluções de alto impacto para expandir a presença e o faturamento do seu negócio."
  },
  {
    tag: "Atendimento Boutique",
    text: "Abordagem autoral desenhada sob medida para proporcionar uma experiência refinada e resultados reais."
  },
  {
    tag: "Institucional & Excelência",
    text: "Rigor metodológico, conformidade e atuação estratégica para quem exige o mais alto padrão de entrega."
  }
];

const PRESET_COLORS = [
  { name: "Ouro Vrtice", hex: "#C5A059" },
  { name: "Azul Safira", hex: "#2563EB" },
  { name: "Esmeralda Nobre", hex: "#059669" },
  { name: "Vinho Real", hex: "#9F1239" },
  { name: "Titânio Sóbrio", hex: "#CBD5E1" }
];

export function LinkpageSetup({ onComplete }: { onComplete: () => void }) {
  const [loading, setLoading] = useState(false);
  const [model, setModel] = useState("classic");
  
  const [data, setData] = useState<LinkpageData>({
    name: "",
    slug: "",
    title_tagline: "",
    bio: "",
    promise_text: PRESET_PROMISES[0].text,
    show_about: true,
    about_title: "Nossa Abordagem Autoral",
    about_text: "Uma metodologia desenvolvida para quem valoriza precisão técnica, escuta atenta e entregas de alto valor percebido.",
    about_bullets: [
      "Atendimento direto com o especialista responsável",
      "Processos validados com foco em previsibilidade",
      "Comunicação fluida e retorno ágil"
    ],
    show_pillars: true,
    pillars_title: "Pilares da Nossa Operação",
    pillars: [
      { title: "Rigor Metodológico", desc: "Processo estruturado sem improvisos." },
      { title: "Atendimento Exclusivo", desc: "Atenção individualizada a cada caso." }
    ],
    show_services: false,
    services_title: "Serviços e Soluções",
    services: [
      { title: "Diagnóstico Inicial", desc: "Avaliação minuciosa do seu cenário atual e plano de ação imediato." }
    ],
    show_faq: true,
    faq_title: "Perguntas Frequentes",
    faq_items: [
      { 
        question: "Como funciona o primeiro contato?", 
        answer: "Basta tocar no botão de WhatsApp para iniciar uma conversa direta conosco. Alinharemos seu objetivo e os próximos passos." 
      },
      { 
        question: "Qual o tempo médio de retorno?", 
        answer: "Retornamos todas as mensagens em horário comercial em poucos minutos." 
      }
    ],
    show_final_cta: true,
    final_cta_title: "Pronto para Iniciar?",
    final_cta_subtitle: "Fale diretamente com nossa equipe e agende sua conversa.",
    final_cta_button_text: "Iniciar Conversa no WhatsApp",
    whatsapp: "",
    whatsapp_message: "Olá! Vi sua página oficial e gostaria de agendar uma conversa.",
    cta_title: "Falar no WhatsApp",
    instagram: "",
    website: "",
    primary_color: "#C5A059",
    primaryColor: "#C5A059",
    theme: "onyx",
    links: []
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!data.name || !data.slug || !data.bio) {
      alert("Por favor, preencha os campos obrigatórios (Nome, Slug e Bio).");
      return;
    }

    setLoading(true);

    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      
      const res = await fetch(`${API_URL}/api/client-portal/linkpage`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({ model, data })
      });

      if (res.ok) {
        onComplete();
      } else {
        alert("Erro ao salvar Linkpage.");
      }
    } catch (err) {
      console.error(err);
      alert("Erro de conexão.");
    } finally {
      setLoading(false);
    }
  };

  const addCustomLink = () => {
    setData({
      ...data,
      links: [...(data.links || []), { title: "", url: "" }]
    });
  };

  const removeCustomLink = (idx: number) => {
    const list = [...(data.links || [])];
    list.splice(idx, 1);
    setData({ ...data, links: list });
  };

  const updateCustomLink = (idx: number, field: "title" | "url", val: string) => {
    const list = [...(data.links || [])];
    list[idx][field] = val;
    setData({ ...data, links: list });
  };

  return (
    <div className="bg-[#0B101E] border border-[#162032] rounded-2xl overflow-hidden shadow-2xl w-full">
      <div className="p-6 sm:p-8 border-b border-[#162032] bg-[#05070D] flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full text-xs font-semibold uppercase tracking-widest text-[#C5A059] mb-2">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Sua Página & Manufaturada</span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-playfair font-bold text-[#F5F5F0]">Configuração da sua Presença Digital</h2>
          <p className="text-[#9CA3AF] text-sm mt-1">Configure suas seções, textos pré-estabelecidos, links e identidade visual no subdomínio VRTICE.</p>
        </div>

        <div className="text-right hidden sm:block">
          <span className="text-xs text-[#9CA3AF] block">Identificador Exclusivo</span>
          <span className="font-mono text-xs font-bold text-[#C5A059]">
            {data.slug ? `${data.slug}.vrtice.com.br` : "seunome.vrtice.com.br"}
          </span>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="p-6 sm:p-8">
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-8 items-start">
          
          {/* Coluna Esquerda: Formulário de Campos e Seções (7 Colunas em Desktop) */}
          <div className="xl:col-span-7 space-y-8">
            
            {/* 1. IDENTIFICAÇÃO E SUBDOMÍNIO VRTICE */}
            <div className="bg-[#05070D] p-6 rounded-xl border border-[#162032] space-y-5">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-[#C5A059]" />
                1. Identificação e Subdomínio VRTICE
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                    Nome da Marca ou Especialista *
                  </label>
                  <input 
                    required 
                    value={data.name} 
                    onChange={e => setData({...data, name: e.target.value})} 
                    type="text" 
                    className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none" 
                    placeholder="Ex: Dra. Mariana Vasconcelos" 
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                    Subdomínio Oficial VRTICE *
                  </label>
                  <div className="flex items-center bg-[#0B101E] border border-[#162032] rounded-lg px-3 py-2.5 text-sm">
                    <span className="text-[#C5A059] font-mono text-xs select-none">https://</span>
                    <input 
                      required 
                      value={data.slug} 
                      onChange={e => setData({...data, slug: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '')})} 
                      type="text" 
                      className="flex-1 bg-transparent text-white font-mono text-sm px-1.5 focus:outline-none" 
                      placeholder="dra-mariana" 
                    />
                    <span className="text-[#9CA3AF] font-mono text-xs select-none">.vrtice.com.br</span>
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                  Título Autoral / Posicionamento
                </label>
                <input 
                  value={data.title_tagline || ""} 
                  onChange={e => setData({...data, title_tagline: e.target.value})} 
                  type="text" 
                  className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none" 
                  placeholder="Ex: Medicina Integrativa & Saúde de Alta Performance" 
                />
              </div>

              <div>
                <div className="flex justify-between items-center mb-2">
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF]">
                    Biografia e Apresentação Autoral *
                  </label>
                  <span className="text-[11px] text-[#9CA3AF]">
                    {data.bio.length} / 180 caracteres
                  </span>
                </div>
                <textarea 
                  required 
                  value={data.bio} 
                  onChange={e => setData({...data, bio: e.target.value})} 
                  className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none resize-none h-20" 
                  placeholder="Sua proposta de valor objetiva para quem visita sua presença digital..."
                />
              </div>
            </div>

            {/* 2. PROPOSTA DE VALOR & TEXTOS PRÉ-ESTABELECIDOS */}
            <div className="bg-[#05070D] p-6 rounded-xl border border-[#162032] space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-[#C5A059]" />
                  2. Proposta de Valor (Textos Pré-estabelecidos)
                </h3>
              </div>

              <p className="text-xs text-[#9CA3AF]">
                Selecione um dos modelos autorais abaixo para preencher automaticamente ou personalize como desejar:
              </p>

              {/* Botões de Seleção Pré-estabelecida */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {PRESET_PROMISES.map((preset, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => setData({ ...data, promise_text: preset.text })}
                    className={`p-3 rounded-lg border text-left text-xs transition-all ${
                      data.promise_text === preset.text
                        ? "border-[#C5A059] bg-[#C5A059]/10 text-white"
                        : "border-[#162032] bg-[#0B101E] text-[#9CA3AF] hover:border-neutral-600"
                    }`}
                  >
                    <div className="font-semibold text-white mb-1 flex items-center gap-1.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-[#C5A059]" />
                      {preset.tag}
                    </div>
                    <div className="line-clamp-2 text-[11px] opacity-80">{preset.text}</div>
                  </button>
                ))}
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                  Texto da Proposta Selecionada (Editável)
                </label>
                <textarea 
                  value={data.promise_text || ""} 
                  onChange={e => setData({...data, promise_text: e.target.value})} 
                  className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-xs focus:border-[#C5A059] focus:outline-none resize-none h-20" 
                  placeholder="Texto da proposta de valor exibida em destaque na página..."
                />
              </div>
            </div>

            {/* 3. SEÇÕES AUTORAIS SELECIONÁVEIS */}
            <div className="bg-[#05070D] p-6 rounded-xl border border-[#162032] space-y-5">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Layers className="w-5 h-5 text-[#C5A059]" />
                3. Seções Ativáveis da Página
              </h3>

              {/* Toggle Sobre / Método */}
              <div className="p-4 rounded-xl bg-[#0B101E] border border-[#162032] space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="text-sm font-semibold text-white">Seção Sobre / Nosso Método</span>
                    <p className="text-[11px] text-[#9CA3AF]">Apresentação da metodologia autoral e diferenciais técnicos.</p>
                  </div>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input 
                      type="checkbox" 
                      checked={data.show_about ?? true} 
                      onChange={e => setData({ ...data, show_about: e.target.checked })} 
                      className="sr-only peer"
                    />
                    <div className="w-11 h-6 bg-[#162032] peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[#C5A059]"></div>
                  </label>
                </div>

                {data.show_about && (
                  <div className="space-y-3 pt-2 border-t border-[#162032]">
                    <input 
                      type="text"
                      value={data.about_title || ""}
                      onChange={e => setData({ ...data, about_title: e.target.value })}
                      placeholder="Título (Ex: Nossa Abordagem Autoral)"
                      className="w-full bg-[#05070D] border border-[#162032] rounded-lg p-2.5 text-xs text-white focus:outline-none focus:border-[#C5A059]"
                    />
                    <textarea 
                      value={data.about_text || ""}
                      onChange={e => setData({ ...data, about_text: e.target.value })}
                      placeholder="Descrição do método..."
                      className="w-full bg-[#05070D] border border-[#162032] rounded-lg p-2.5 text-xs text-white focus:outline-none focus:border-[#C5A059] h-16 resize-none"
                    />
                  </div>
                )}
              </div>

              {/* Toggle Pilares */}
              <div className="p-4 rounded-xl bg-[#0B101E] border border-[#162032] space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="text-sm font-semibold text-white">Pilares de Excelência</span>
                    <p className="text-[11px] text-[#9CA3AF]">Pontos fortes estruturados em pequenos cards objetivos.</p>
                  </div>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input 
                      type="checkbox" 
                      checked={data.show_pillars ?? true} 
                      onChange={e => setData({ ...data, show_pillars: e.target.checked })} 
                      className="sr-only peer"
                    />
                    <div className="w-11 h-6 bg-[#162032] peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[#C5A059]"></div>
                  </label>
                </div>
              </div>

              {/* Toggle FAQ */}
              <div className="p-4 rounded-xl bg-[#0B101E] border border-[#162032] space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="text-sm font-semibold text-white">Perguntas Frequentes (FAQ)</span>
                    <p className="text-[11px] text-[#9CA3AF]">Quebra de objeções antes do cliente tocar no WhatsApp.</p>
                  </div>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input 
                      type="checkbox" 
                      checked={data.show_faq ?? true} 
                      onChange={e => setData({ ...data, show_faq: e.target.checked })} 
                      className="sr-only peer"
                    />
                    <div className="w-11 h-6 bg-[#162032] peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[#C5A059]"></div>
                  </label>
                </div>
              </div>
            </div>

            {/* 4. CANAIS E LINKS ESSENCIAIS */}
            <div className="bg-[#05070D] p-6 rounded-xl border border-[#162032] space-y-4">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <LinkIcon className="w-5 h-5 text-[#C5A059]" />
                4. Links e Canais de Contato
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                    WhatsApp (DDD + Número) *
                  </label>
                  <input 
                    value={data.whatsapp} 
                    onChange={e => setData({...data, whatsapp: e.target.value.replace(/\D/g, '')})} 
                    type="tel" 
                    className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none" 
                    placeholder="11999998888" 
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                    Texto do Botão de WhatsApp *
                  </label>
                  <input 
                    value={data.cta_title || ""} 
                    onChange={e => setData({...data, cta_title: e.target.value})} 
                    type="text" 
                    className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none" 
                    placeholder="Falar no WhatsApp" 
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                  Mensagem de Abertura Automática no WhatsApp
                </label>
                <input 
                  value={data.whatsapp_message || ""} 
                  onChange={e => setData({...data, whatsapp_message: e.target.value})} 
                  type="text" 
                  className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-xs focus:border-[#C5A059] focus:outline-none" 
                  placeholder="Olá! Vi sua página oficial e gostaria de agendar uma consulta." 
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                    Instagram (@perfil)
                  </label>
                  <input 
                    value={data.instagram} 
                    onChange={e => setData({...data, instagram: e.target.value.replace('@', '')})} 
                    type="text" 
                    className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none" 
                    placeholder="perfil.oficial" 
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                    Website Institucional
                  </label>
                  <input 
                    value={data.website} 
                    onChange={e => setData({...data, website: e.target.value})} 
                    type="url" 
                    className="w-full bg-[#0B101E] border border-[#162032] rounded-lg p-3 text-white text-sm focus:border-[#C5A059] focus:outline-none" 
                    placeholder="https://meusite.com.br" 
                  />
                </div>
              </div>

              {/* Links adicionais */}
              <div className="border-t border-[#162032] pt-4 space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-xs font-semibold uppercase tracking-wider text-[#9CA3AF]">
                    Links Adicionais de Serviços
                  </span>
                  <button
                    type="button"
                    onClick={addCustomLink}
                    className="inline-flex items-center gap-1 text-xs text-[#C5A059] hover:underline"
                  >
                    <Plus className="w-3.5 h-3.5" /> Adicionar Link
                  </button>
                </div>

                {data.links?.map((link, idx) => (
                  <div key={idx} className="flex gap-2 items-center bg-[#0B101E] p-2.5 rounded-lg border border-[#162032]">
                    <input 
                      type="text"
                      placeholder="Título do Link (Ex: Artigos)"
                      value={link.title}
                      onChange={e => updateCustomLink(idx, "title", e.target.value)}
                      className="flex-1 bg-transparent text-white text-xs px-2 focus:outline-none"
                    />
                    <input 
                      type="text"
                      placeholder="https://..."
                      value={link.url}
                      onChange={e => updateCustomLink(idx, "url", e.target.value)}
                      className="flex-1 bg-transparent text-neutral-400 font-mono text-xs px-2 focus:outline-none border-l border-[#162032]"
                    />
                    <button 
                      type="button"
                      onClick={() => removeCustomLink(idx)}
                      className="text-red-400/60 hover:text-red-400 p-1"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>

            {/* 5. IDENTIDADE VISUAL */}
            <div className="bg-[#05070D] p-6 rounded-xl border border-[#162032] space-y-4">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Palette className="w-5 h-5 text-[#C5A059]" />
                5. Identidade Visual da Marca
              </h3>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-[#9CA3AF] mb-2">
                  Paleta de Cores de Destaque
                </label>
                <div className="flex flex-wrap items-center gap-3">
                  {PRESET_COLORS.map((c, i) => (
                    <button
                      key={i}
                      type="button"
                      onClick={() => setData({ ...data, primary_color: c.hex, primaryColor: c.hex })}
                      className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border text-xs font-medium transition-all ${
                        (data.primary_color || data.primaryColor) === c.hex
                          ? "border-[#C5A059] bg-[#162032] text-white"
                          : "border-[#162032] bg-[#0B101E] text-[#9CA3AF] hover:text-white"
                      }`}
                    >
                      <span className="w-3.5 h-3.5 rounded-full" style={{ backgroundColor: c.hex }} />
                      <span>{c.name}</span>
                    </button>
                  ))}

                  <div className="flex items-center gap-2 ml-auto">
                    <input 
                      type="color" 
                      value={data.primary_color || data.primaryColor || "#C5A059"} 
                      onChange={e => setData({...data, primary_color: e.target.value, primaryColor: e.target.value})} 
                      className="h-9 w-9 rounded bg-transparent cursor-pointer border border-[#162032]" 
                    />
                    <span className="font-mono text-xs text-[#CBD5E1]">
                      {data.primary_color || data.primaryColor}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Botão de Finalização */}
            <div className="pt-4 flex justify-end">
              <button 
                type="submit" 
                disabled={loading}
                className="w-full sm:w-auto flex items-center justify-center gap-2 px-8 py-4 bg-gradient-to-r from-[#C5A059] to-[#E2C37E] text-[#05070D] font-bold rounded-xl hover:brightness-110 transition-all disabled:opacity-50 shadow-lg shadow-[#C5A059]/20"
              >
                {loading ? "Salvando Presença Autoral..." : "Concluir Configuração e Abrir Central"}
                <ArrowRight className="w-5 h-5" />
              </button>
            </div>
          </div>

          {/* Coluna Direita: Live Preview Smartphone no Desktop (5 Colunas em Desktop) */}
          <div className="xl:col-span-5 sticky top-24 space-y-3">
            <div className="text-center">
              <span className="text-xs uppercase tracking-wider font-semibold text-[#9CA3AF]">
                Prévia da Página no Subdomínio VRTICE
              </span>
              <div className="text-[11px] font-mono text-[#C5A059] mt-0.5">
                {data.slug ? `${data.slug}.vrtice.com.br` : "seunome.vrtice.com.br"}
              </div>
            </div>

            {/* Smartphone Frame */}
            <div className="mx-auto w-[340px] h-[660px] bg-[#050811] rounded-[44px] p-3 border-4 border-[#162032] shadow-2xl relative overflow-hidden flex flex-col">
              {/* Dynamic Island */}
              <div className="absolute top-4 left-1/2 -translate-x-1/2 w-24 h-4 bg-black rounded-full z-30" />

              {/* Screen Content Scrollable */}
              <div className="w-full h-full rounded-[34px] overflow-y-auto custom-scrollbar bg-[#05070D]">
                <LinkpageClassic data={data} />
              </div>
            </div>
          </div>

        </div>
      </form>
    </div>
  );
}
