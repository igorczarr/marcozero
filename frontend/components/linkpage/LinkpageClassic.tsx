"use client";

import { useEffect, useState } from "react";
import { getSafeAvatarUrl } from "@/lib/avatar";
import {
  Instagram,
  Globe,
  MessageCircle,
  Linkedin,
  Youtube,
  CheckCircle2,
  ShieldCheck,
  ChevronDown,
  ChevronUp,
  ArrowRight,
} from "lucide-react";

export interface CustomLink {
  title: string;
  url: string;
  badge?: string;
}

export interface ServiceItem {
  title: string;
  desc: string;
  cta_text?: string;
  cta_url?: string;
}

export interface PillarItem {
  title: string;
  desc: string;
}

export interface FAQItem {
  question: string;
  answer: string;
}

export interface LinkpageData {
  // Identificação e Subdomínio
  name: string;
  slug?: string;
  title_tagline?: string;
  bio: string;
  avatar_url?: string;
  
  // Proposta / Promessa Principal
  promise_text?: string;
  
  // Seção Sobre / Método
  show_about?: boolean;
  about_title?: string;
  about_text?: string;
  about_bullets?: string[];
  
  // Pilares
  show_pillars?: boolean;
  pillars_title?: string;
  pillars?: PillarItem[];
  
  // Serviços
  show_services?: boolean;
  services_title?: string;
  services?: ServiceItem[];

  // FAQ
  show_faq?: boolean;
  faq_title?: string;
  faq_items?: FAQItem[];
  
  // Chamada Final
  show_final_cta?: boolean;
  final_cta_title?: string;
  final_cta_subtitle?: string;
  final_cta_button_text?: string;

  // Canais e Links
  whatsapp?: string;
  whatsapp_message?: string;
  cta_title?: string;
  instagram?: string;
  linkedin?: string;
  youtube?: string;
  website?: string;
  links?: CustomLink[];

  // Identidade Visual
  primaryColor?: string;
  primary_color?: string;
  theme?: "onyx" | "black" | "slate";
  font_style?: "editorial" | "modern" | "sober";
}

export function LinkpageClassic({ data }: { data: LinkpageData }) {
  const color = data.primary_color || data.primaryColor || "#C5A059";
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(null);

  const track = async (eventType: string) => {
    if (!data.slug) return;
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      await fetch(`${API_URL}/api/client-portal/public/linkpage/${data.slug}/track`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ event_type: eventType })
      });
    } catch (e) {
      console.error("Erro ao registrar evento", e);
    }
  };

  useEffect(() => {
    track("pageview");
  }, [data.slug]);

  const whatsappUrl = data.whatsapp
    ? `https://wa.me/55${data.whatsapp.replace(/\D/g, "")}${
        data.whatsapp_message ? `?text=${encodeURIComponent(data.whatsapp_message)}` : ""
      }`
    : "";

  const themeBg = data.theme === "black" 
    ? "bg-[#020202]" 
    : data.theme === "slate" 
    ? "bg-[#0B1120]" 
    : "bg-[#05070D]";

  const subdomainDisplay = data.slug ? `${data.slug}.vrtice.com.br` : "vrtice.com.br";
  const safeAvatar = getSafeAvatarUrl(data.avatar_url);

  return (
    <div className={`max-w-md mx-auto min-h-screen ${themeBg} flex flex-col items-center py-12 px-5 sm:px-6 relative overflow-hidden font-inter text-[#F5F5F0]`}>
      {/* Decoração luminosa de fundo (Glow superior) */}
      <div 
        className="absolute top-0 left-1/2 -translate-x-1/2 w-96 h-64 opacity-25 pointer-events-none rounded-full blur-3xl"
        style={{ background: `radial-gradient(circle, ${color} 0%, transparent 70%)` }}
      />
      
      {/* ============================================================== */}
      {/* 1. HERO: AVATAR / MONOGRAMA + NOME + POSICIONAMENTO */}
      {/* ============================================================== */}
      <div className="z-10 flex flex-col items-center w-full text-center mb-6">
        {safeAvatar ? (
          <img 
            src={safeAvatar} 
            alt={data.name} 
            referrerPolicy="no-referrer"
            className="w-24 h-24 rounded-full object-cover border-2 shadow-xl mb-4"
            style={{ borderColor: color }}
          />
        ) : (
          <div 
            className="w-24 h-24 rounded-full bg-[#162032] border-2 shadow-xl mb-4 flex items-center justify-center text-3xl font-playfair font-bold text-white uppercase tracking-wider relative overflow-hidden"
            style={{ borderColor: color }}
          >
            <div 
              className="absolute inset-0 opacity-15"
              style={{ backgroundColor: color }}
            />
            <span className="relative z-10">{data.name ? data.name.substring(0, 2).trim() : "V"}</span>
          </div>
        )}
        
        {/* Selo Autoral VRTICE */}
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/5 border border-white/10 text-[11px] font-mono text-[#CBD5E1] mb-3">
          <ShieldCheck className="w-3.5 h-3.5" style={{ color }} />
          <span>{subdomainDisplay}</span>
        </div>

        <h1 className="text-2xl sm:text-3xl font-playfair font-bold text-white mb-1 tracking-tight">
          {data.name || "Sua Marca"}
        </h1>

        {data.title_tagline && (
          <p className="text-xs uppercase tracking-widest font-semibold mb-3" style={{ color }}>
            {data.title_tagline}
          </p>
        )}
        
        <p className="text-[#9CA3AF] text-sm leading-relaxed max-w-[320px] mb-4">
          {data.bio}
        </p>

        {/* Promessa Principal / Proposta de Valor (se definida) */}
        {data.promise_text && (
          <div 
            className="w-full p-4 rounded-xl border bg-white/[0.03] backdrop-blur-sm text-left relative overflow-hidden mb-4 shadow-sm"
            style={{ borderColor: `${color}40` }}
          >
            <div 
              className="absolute top-0 left-0 bottom-0 w-1"
              style={{ backgroundColor: color }}
            />
            <div className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider mb-1" style={{ color }}>
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>Proposta de Valor</span>
            </div>
            <p className="text-xs text-[#E2E8F0] leading-relaxed">
              {data.promise_text}
            </p>
          </div>
        )}
      </div>

      {/* ============================================================== */}
      {/* 2. BOTÃO DE CONVERSÃO PRINCIPAL (WHATSAPP COM ABERTURA GUIADA) */}
      {/* ============================================================== */}
      {data.whatsapp && (
        <div className="w-full mb-6 z-10">
          <a 
            href={whatsappUrl} 
            target="_blank" 
            rel="noopener noreferrer"
            onClick={() => track("click_whatsapp")}
            className="flex items-center justify-between w-full p-4 rounded-2xl border transition-all duration-300 group shadow-lg relative overflow-hidden"
            style={{ 
              backgroundColor: `${color}15`,
              borderColor: `${color}60`
            }}
          >
            <div 
              className="absolute inset-0 opacity-0 group-hover:opacity-20 transition-opacity"
              style={{ backgroundColor: color }}
            />
            <div className="flex items-center gap-3.5 z-10">
              <div 
                className="w-11 h-11 rounded-xl flex items-center justify-center text-[#05070D] font-bold shadow-md shrink-0"
                style={{ backgroundColor: color }}
              >
                <MessageCircle className="w-6 h-6" />
              </div>
              <div className="text-left">
                <div className="font-bold text-white text-sm group-hover:text-white transition-colors">
                  {data.cta_title || "Falar no WhatsApp"}
                </div>
                <div className="text-[11px] text-[#9CA3AF]">
                  Atendimento direto e imediato
                </div>
              </div>
            </div>
            <ArrowRight className="w-5 h-5 text-white/70 group-hover:translate-x-1 transition-transform z-10" />
          </a>
        </div>
      )}

      {/* ============================================================== */}
      {/* 3. SEÇÃO SOBRE / O MÉTODO AUTORAL (OPCIONAL) */}
      {/* ============================================================== */}
      {data.show_about && data.about_text && (
        <div className="w-full mb-6 z-10 p-5 rounded-2xl bg-[#0B101E]/90 border border-white/10 text-left space-y-3">
          <h2 className="text-sm font-bold text-white flex items-center gap-2 tracking-wide">
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: color }} />
            {data.about_title || "Nossa Abordagem Autoral"}
          </h2>
          <p className="text-xs text-[#CBD5E1] leading-relaxed">
            {data.about_text}
          </p>
          {data.about_bullets && data.about_bullets.length > 0 && (
            <ul className="space-y-1.5 pt-1">
              {data.about_bullets.map((bullet, bIdx) => (
                <li key={bIdx} className="text-[11px] text-[#9CA3AF] flex items-start gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{bullet}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {/* ============================================================== */}
      {/* 4. PILARES DE EXCELÊNCIA (OPCIONAL) */}
      {/* ============================================================== */}
      {data.show_pillars && data.pillars && data.pillars.length > 0 && (
        <div className="w-full mb-6 z-10 space-y-2.5">
          <h2 className="text-xs uppercase tracking-wider font-semibold text-[#9CA3AF] px-1 text-left">
            {data.pillars_title || "Pilares de Atuação"}
          </h2>
          <div className="grid grid-cols-1 gap-2.5">
            {data.pillars.map((pillar, pIdx) => (
              <div 
                key={pIdx}
                className="p-3.5 rounded-xl bg-[#0B101E]/80 border border-white/5 flex items-start gap-3 text-left"
              >
                <div 
                  className="w-7 h-7 rounded-lg flex items-center justify-center shrink-0 mt-0.5 text-xs font-bold"
                  style={{ backgroundColor: `${color}20`, color }}
                >
                  {pIdx + 1}
                </div>
                <div>
                  <div className="text-xs font-bold text-white mb-0.5">{pillar.title}</div>
                  <div className="text-[11px] text-[#9CA3AF] leading-relaxed">{pillar.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* 5. SERVIÇOS / ESPECIALIDADES (OPCIONAL) */}
      {/* ============================================================== */}
      {data.show_services && data.services && data.services.length > 0 && (
        <div className="w-full mb-6 z-10 space-y-2.5">
          <h2 className="text-xs uppercase tracking-wider font-semibold text-[#9CA3AF] px-1 text-left">
            {data.services_title || "Serviços e Soluções"}
          </h2>
          <div className="space-y-2">
            {data.services.map((srv, sIdx) => (
              <div 
                key={sIdx}
                className="p-4 rounded-xl bg-[#0B101E]/80 border border-white/5 text-left flex flex-col justify-between gap-2"
              >
                <div>
                  <h3 className="text-xs font-bold text-white mb-1">{srv.title}</h3>
                  <p className="text-[11px] text-[#9CA3AF] leading-relaxed">{srv.desc}</p>
                </div>
                {data.whatsapp && (
                  <a
                    href={`${whatsappUrl}%20-%20Interesse%20no%20serviço:%20${encodeURIComponent(srv.title)}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 text-[11px] font-semibold mt-1 hover:underline"
                    style={{ color }}
                  >
                    <span>{srv.cta_text || "Consultar este serviço"}</span>
                    <ArrowRight className="w-3 h-3" />
                  </a>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* 6. LINKS ADICIONAIS & WEBSITE */}
      {/* ============================================================== */}
      <div className="w-full space-y-2.5 mb-6 z-10">
        {data.website && (
          <a 
            href={data.website.startsWith('http') ? data.website : `https://${data.website}`} 
            target="_blank" 
            rel="noopener noreferrer"
            onClick={() => track("click_website")}
            className="flex items-center justify-between w-full p-3.5 rounded-xl bg-[#0B101E]/80 border border-white/10 hover:border-white/20 transition-all group"
          >
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-white/5 flex items-center justify-center text-white">
                <Globe className="w-4 h-4" />
              </div>
              <span className="font-medium text-white text-xs">Visitar Website Institucional</span>
            </div>
            <ArrowRight className="w-4 h-4 text-[#9CA3AF] group-hover:translate-x-1 transition-transform" />
          </a>
        )}

        {data.links && data.links.map((link, idx) => (
          <a
            key={idx}
            href={link.url.startsWith("http") ? link.url : `https://${link.url}`}
            target="_blank"
            rel="noopener noreferrer"
            onClick={() => track(`click_custom_${idx}`)}
            className="flex items-center justify-between w-full p-3.5 rounded-xl bg-[#0B101E]/80 border border-white/10 hover:border-white/20 transition-all group"
          >
            <div className="flex items-center gap-3">
              <div 
                className="w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold"
                style={{ backgroundColor: `${color}15`, color }}
              >
                <ShieldCheck className="w-4 h-4" />
              </div>
              <div className="text-left">
                <span className="font-medium text-white text-xs block">{link.title}</span>
                {link.badge && (
                  <span className="text-[10px] text-[#9CA3AF]">{link.badge}</span>
                )}
              </div>
            </div>
            <span className="text-xs text-[#C5A059] group-hover:translate-x-1 transition-transform">→</span>
          </a>
        ))}
      </div>

      {/* ============================================================== */}
      {/* 7. DÚVIDAS FREQUENTES (FAQ ACCORDION) */}
      {/* ============================================================== */}
      {data.show_faq && data.faq_items && data.faq_items.length > 0 && (
        <div className="w-full mb-6 z-10 space-y-2 text-left">
          <h2 className="text-xs uppercase tracking-wider font-semibold text-[#9CA3AF] px-1">
            {data.faq_title || "Perguntas Frequentes"}
          </h2>
          <div className="space-y-1.5">
            {data.faq_items.map((item, fIdx) => {
              const isOpen = openFaqIndex === fIdx;
              return (
                <div 
                  key={fIdx}
                  className="rounded-xl bg-[#0B101E]/90 border border-white/5 overflow-hidden transition-all"
                >
                  <button
                    type="button"
                    onClick={() => setOpenFaqIndex(isOpen ? null : fIdx)}
                    className="w-full p-3.5 text-left flex items-center justify-between gap-3 text-xs font-semibold text-white hover:text-[#C5A059]"
                  >
                    <span>{item.question}</span>
                    {isOpen ? (
                      <ChevronUp className="w-4 h-4 text-[#C5A059] shrink-0" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-[#9CA3AF] shrink-0" />
                    )}
                  </button>
                  {isOpen && (
                    <div className="px-3.5 pb-3.5 text-[11px] text-[#CBD5E1] leading-relaxed border-t border-white/5 pt-2">
                      {item.answer}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* 8. CHAMADA FINAL PARA AÇÃO (CTA DE FECHAMENTO) */}
      {/* ============================================================== */}
      {data.show_final_cta && (
        <div 
          className="w-full mb-6 z-10 p-5 rounded-2xl text-center space-y-3 border relative overflow-hidden"
          style={{ 
            backgroundColor: `${color}10`,
            borderColor: `${color}40`
          }}
        >
          <h3 className="text-sm font-bold text-white">
            {data.final_cta_title || "Pronto para Dar o Próximo Passo?"}
          </h3>
          <p className="text-xs text-[#CBD5E1] max-w-[280px] mx-auto leading-relaxed">
            {data.final_cta_subtitle || "Inicie seu atendimento exclusivo com nossa equipe agora mesmo."}
          </p>
          {data.whatsapp && (
            <a
              href={whatsappUrl}
              target="_blank"
              rel="noopener noreferrer"
              onClick={() => track("click_whatsapp_final")}
              className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl font-bold text-xs text-[#05070D] transition-all hover:brightness-110 shadow-md"
              style={{ backgroundColor: color }}
            >
              <span>{data.final_cta_button_text || "Iniciar Conversa no WhatsApp"}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </a>
          )}
        </div>
      )}

      {/* ============================================================== */}
      {/* 9. REDES SOCIAIS */}
      {/* ============================================================== */}
      <div className="mt-4 mb-8 flex items-center justify-center gap-3 z-10">
        {data.instagram && (
          <a 
            href={data.instagram.startsWith('http') ? data.instagram : `https://instagram.com/${data.instagram.replace('@', '')}`}
            target="_blank" 
            rel="noopener noreferrer"
            onClick={() => track("click_instagram")}
            className="w-10 h-10 rounded-full bg-[#162032] border border-white/10 flex items-center justify-center text-[#9CA3AF] hover:text-white hover:border-[#C5A059] transition-all"
            title="Instagram"
          >
            <Instagram className="w-4 h-4" />
          </a>
        )}

        {data.linkedin && (
          <a 
            href={data.linkedin.startsWith('http') ? data.linkedin : `https://linkedin.com/in/${data.linkedin}`}
            target="_blank" 
            rel="noopener noreferrer"
            className="w-10 h-10 rounded-full bg-[#162032] border border-white/10 flex items-center justify-center text-[#9CA3AF] hover:text-white hover:border-[#C5A059] transition-all"
            title="LinkedIn"
          >
            <Linkedin className="w-4 h-4" />
          </a>
        )}

        {data.youtube && (
          <a 
            href={data.youtube.startsWith('http') ? data.youtube : `https://youtube.com/@${data.youtube.replace('@', '')}`}
            target="_blank" 
            rel="noopener noreferrer"
            className="w-10 h-10 rounded-full bg-[#162032] border border-white/10 flex items-center justify-center text-[#9CA3AF] hover:text-white hover:border-[#C5A059] transition-all"
            title="YouTube"
          >
            <Youtube className="w-4 h-4" />
          </a>
        )}
      </div>
      
      {/* ============================================================== */}
      {/* 10. RODAPÉ AUTORAL & SELO DE CERTIFICAÇÃO VRTICE */}
      {/* ============================================================== */}
      <div className="mt-auto pt-6 z-10 flex flex-col items-center gap-1.5 opacity-60 text-center">
        <div className="flex items-center gap-1.5 text-[11px] text-neutral-400">
          <ShieldCheck className="w-3.5 h-3.5 text-[#C5A059]" />
          <span>Presença Autoral Certificada VRTICE</span>
        </div>
        <span className="font-mono text-[10px] text-neutral-500 tracking-wider">
          {subdomainDisplay}
        </span>
      </div>
    </div>
  );
}
