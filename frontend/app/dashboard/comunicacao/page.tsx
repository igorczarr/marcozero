"use client";

import { useEffect, useState, useRef } from "react";
import {
  MessageSquare,
  LifeBuoy,
  Send,
  Clock,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
} from "lucide-react";

interface DirectMessage {
  id: number;
  sender_id: number;
  sender_name: string;
  sender_type: "client" | "team";
  content: string;
  context_meta: Record<string, any>;
  created_at?: string;
  is_read: boolean;
}

interface SupportTicket {
  id: number;
  category: string;
  status: string;
  message: string;
  context_snapshot: Record<string, any>;
  resolution_note?: string;
  created_at?: string;
  resolved_at?: string;
}

export default function ComunicacaoPage() {
  const [activeTab, setActiveTab] = useState<"chat" | "tickets">("chat");
  const [messages, setMessages] = useState<DirectMessage[]>([]);
  const [tickets, setTickets] = useState<SupportTicket[]>([]);
  const [inputText, setInputText] = useState<string>("");
  const [sending, setSending] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const fetchMessages = async () => {
    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const res = await fetch(`${API_URL}/api/central/messages`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setMessages(data);
      }
    } catch (err) {
      console.error("Erro ao buscar mensagens:", err);
    }
  };

  const fetchTickets = async () => {
    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const res = await fetch(`${API_URL}/api/central/support-requests`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setTickets(data);
      }
    } catch (err) {
      console.error("Erro ao buscar tickets:", err);
    }
  };

  useEffect(() => {
    const init = async () => {
      setLoading(true);
      await Promise.all([fetchMessages(), fetchTickets()]);
      setLoading(false);
    };
    init();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || sending) return;

    const text = inputText.trim();
    setInputText("");
    setSending(true);

    try {
      const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

      const res = await fetch(`${API_URL}/api/central/messages`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ content: text })
      });

      if (res.ok) {
        await fetchMessages();
      }
    } catch (err) {
      console.error("Erro ao enviar mensagem:", err);
    } finally {
      setSending(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "resolved":
        return (
          <span className="px-2.5 py-0.5 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 rounded-md text-[10px] font-bold flex items-center gap-1">
            <CheckCircle2 className="w-3 h-3" /> Resolvido
          </span>
        );
      case "in_progress":
        return (
          <span className="px-2.5 py-0.5 bg-blue-500/10 border border-blue-500/30 text-blue-400 rounded-md text-[10px] font-bold flex items-center gap-1">
            <Clock className="w-3 h-3" /> Em Análise
          </span>
        );
      default:
        return (
          <span className="px-2.5 py-0.5 bg-amber-500/10 border border-amber-500/30 text-amber-400 rounded-md text-[10px] font-bold flex items-center gap-1">
            <AlertCircle className="w-3 h-3" /> Aberto
          </span>
        );
    }
  };

  return (
    <div className="max-w-5xl mx-auto py-8 px-4 sm:px-6">
      {/* Header */}
      <div className="mb-6 border-b border-[#1E293B] pb-6 flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-[#C5A059]/10 border border-[#C5A059]/30 rounded-full text-xs font-semibold uppercase tracking-widest text-[#C5A059] mb-3">
            <span>Canal Direto & Suporte Estratégico</span>
            <span>·</span>
            <span>Equipe Marco Zero</span>
          </div>
          <h1 className="text-3xl font-playfair font-bold text-white mb-2 flex items-center gap-3">
            <MessageSquare className="w-8 h-8 text-[#C5A059]" />
            Comunicação e Acompanhamento
          </h1>
          <p className="text-[#9CA3AF] text-sm max-w-xl">
            Tire dúvidas sobre suas missões, peça ajustes na sua página e receba orientação estratégica da nossa equipe e dos nossos agentes.
          </p>
        </div>

        {/* Tab Switcher */}
        <div className="flex gap-2">
          <button
            onClick={() => setActiveTab("chat")}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 border ${
              activeTab === "chat"
                ? "bg-[#C5A059] text-[#050811] border-[#C5A059] shadow-md shadow-[#C5A059]/20"
                : "bg-[#0B101E] text-[#9CA3AF] border-[#1E293B] hover:text-white"
            }`}
          >
            <MessageSquare className="w-4 h-4" />
            <span>Chat Direto</span>
          </button>

          <button
            onClick={() => setActiveTab("tickets")}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 border ${
              activeTab === "tickets"
                ? "bg-[#C5A059] text-[#050811] border-[#C5A059] shadow-md shadow-[#C5A059]/20"
                : "bg-[#0B101E] text-[#9CA3AF] border-[#1E293B] hover:text-white"
            }`}
          >
            <LifeBuoy className="w-4 h-4" />
            <span>Chamados de Suporte ({tickets.length})</span>
          </button>
        </div>
      </div>

      {/* ABA 1: CHAT DIRETO */}
      {activeTab === "chat" && (
        <div className="bg-[#0B101E] border border-[#1E293B] rounded-2xl overflow-hidden flex flex-col h-[650px] shadow-2xl">
          {/* Sub-header com Status da Equipe */}
          <div className="p-4 bg-[#111827] border-b border-[#1E293B] flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-[#C5A059]/10 border border-[#C5A059]/30 flex items-center justify-center text-[#C5A059]">
                <ShieldCheck className="w-4 h-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <span>Equipe Estratégica Marco Zero · VRTICE</span>
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                </h3>
                <span className="text-[11px] text-[#9CA3AF]">
                  Atendimento em horário comercial · Resposta média em até 4h úteis
                </span>
              </div>
            </div>

            <div className="hidden sm:flex items-center gap-1.5 text-[11px] text-[#64748B]">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>Canal criptografado</span>
            </div>
          </div>

          {/* Área de Mensagens */}
          <div className="flex-1 p-6 overflow-y-auto space-y-4">
            {/* Mensagem Inicial de Boas-Vindas */}
            <div className="flex flex-col items-start max-w-lg">
              <div className="bg-[#162032] border border-[#1E293B] text-white p-4 rounded-2xl rounded-tl-sm text-xs leading-relaxed shadow-md">
                Olá! Seja muito bem-vindo ao Marco Zero. Nossa equipe e nossos agentes acompanham cada etapa da sua jornada. Sempre que tiver dúvidas sobre uma missão, quiser refinar um texto da sua página ou precisar de apoio em uma decisão estratégica, envie sua mensagem aqui.
              </div>
              <span className="text-[10px] text-[#64748B] mt-1 ml-1">Equipe Marco Zero · Suporte Oficial</span>
            </div>

            {/* Histórico do Banco */}
            {messages.map((m) => {
              const isMe = m.sender_type === "client";
              return (
                <div
                  key={m.id}
                  className={`flex flex-col ${isMe ? "items-end" : "items-start"} max-w-lg ${
                    isMe ? "ml-auto" : "mr-auto"
                  }`}
                >
                  <div
                    className={`p-4 rounded-2xl text-xs leading-relaxed shadow-md ${
                      isMe
                        ? "bg-[#C5A059] text-[#050811] rounded-tr-sm font-medium"
                        : "bg-[#162032] border border-[#1E293B] text-white rounded-tl-sm"
                    }`}
                  >
                    {m.content}
                  </div>
                  <span className="text-[10px] text-[#64748B] mt-1 px-1">
                    {isMe ? "Você" : "Equipe Marco Zero"}
                    {m.created_at && ` · ${new Date(m.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`}
                  </span>
                </div>
              );
            })}

            <div ref={messagesEndRef} />
          </div>

          {/* Formulário de Envio */}
          <form onSubmit={handleSendMessage} className="p-4 bg-[#111827] border-t border-[#1E293B]">
            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Escreva sua mensagem ou dúvida estratégica..."
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                className="flex-1 bg-[#0B101E] border border-[#1E293B] text-white placeholder-[#64748B] rounded-xl px-4 py-3 text-xs focus:outline-none focus:border-[#C5A059] transition-colors"
              />
              <button
                type="submit"
                disabled={sending || !inputText.trim()}
                className="px-5 py-3 bg-[#C5A059] hover:bg-[#D6B570] disabled:opacity-40 text-[#050811] font-bold text-xs rounded-xl flex items-center gap-2 transition-all shadow-md shadow-[#C5A059]/20"
              >
                <span>{sending ? "Enviando..." : "Enviar"}</span>
                <Send className="w-3.5 h-3.5" />
              </button>
            </div>
          </form>
        </div>
      )}

      {/* ABA 2: TICKETS DE SUPORTE & BLOQUEIOS */}
      {activeTab === "tickets" && (
        <div className="space-y-4">
          <div className="p-4 bg-[#162032]/40 border border-[#1E293B] rounded-2xl flex items-center justify-between">
            <div>
              <h4 className="text-sm font-bold text-white mb-0.5">
                Central de Chamados Contextuais
              </h4>
              <p className="text-xs text-[#9CA3AF]">
                Chamados gerados automaticamente ao clicar em &quot;Preciso de ajuda&quot; em uma missão ou solicitar revisão assistida da página.
              </p>
            </div>
          </div>

          <div className="space-y-3">
            {tickets.map((t) => (
              <div
                key={t.id}
                className="bg-[#0B101E] border border-[#1E293B] hover:border-[#C5A059]/40 rounded-2xl p-5 transition-all"
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3">
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 bg-[#162032] text-[#C5A059] rounded-md text-[10px] font-bold uppercase tracking-wider border border-[#C5A059]/20">
                      Ticket #{t.id} · {t.category}
                    </span>
                    {t.context_snapshot?.mission_code && (
                      <span className="text-[11px] text-[#64748B]">
                        Missão: {t.context_snapshot.mission_code}
                      </span>
                    )}
                  </div>
                  {getStatusBadge(t.status)}
                </div>

                <h4 className="text-sm font-bold text-white mb-2">
                  {t.message}
                </h4>

                {t.resolution_note && (
                  <div className="mt-3 p-3 bg-[#111827] border border-emerald-500/20 rounded-xl text-xs text-emerald-300">
                    <span className="font-bold text-white block mb-0.5">Resposta da Equipe:</span>
                    {t.resolution_note}
                  </div>
                )}

                <div className="flex items-center justify-between text-[11px] text-[#64748B] pt-3 mt-3 border-t border-[#1E293B]/60">
                  <span>Criado em: {new Date(t.created_at || "").toLocaleDateString()}</span>
                  {t.resolved_at && (
                    <span className="text-emerald-400">
                      Concluído em: {new Date(t.resolved_at).toLocaleDateString()}
                    </span>
                  )}
                </div>
              </div>
            ))}

            {tickets.length === 0 && (
              <div className="text-center py-12 bg-[#0B101E] border border-dashed border-[#1E293B] rounded-2xl">
                <p className="text-sm text-[#9CA3AF]">
                  Você ainda não possui nenhum chamado de suporte aberto. Quando precisar de ajuda em uma missão, o ticket aparecerá aqui com seu contexto anexado.
                </p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
