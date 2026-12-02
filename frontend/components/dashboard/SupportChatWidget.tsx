"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  Headset,
  X,
  Send,
  ShieldCheck,
  Clock,
  CheckCircle2,
  CornerDownLeft,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface DirectMessage {
  id: number;
  sender_id: number;
  sender_name: string;
  sender_type: "client" | "team";
  content: string;
  context_meta?: Record<string, any>;
  created_at?: string;
  is_read: boolean;
}

const QUICK_TOPICS = [
  "Dúvida na tarefa atual",
  "Revisão da Página de Links",
  "Estudos do Negócio",
  "Atendimento Geral",
];

export function SupportChatWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<DirectMessage[]>([]);
  const [inputText, setInputText] = useState("");
  const [selectedTopic, setSelectedTopic] = useState<string>("Atendimento Geral");
  const [sending, setSending] = useState(false);
  const [loading, setLoading] = useState(false);
  const [isTeamMember, setIsTeamMember] = useState(false);
  const [sendAsTeam, setSendAsTeam] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const getApiContext = () => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
    return { token, apiUrl };
  };

  const fetchMessages = async (silent = false) => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    if (!silent) setLoading(true);
    try {
      const res = await fetch(`${apiUrl}/api/central/messages`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const data: DirectMessage[] = await res.json();
        setMessages(data);
        const unreadFromTeam = data.filter(
          (m) => m.sender_type === "team" && !m.is_read
        ).length;
        setUnreadCount(isOpen ? 0 : unreadFromTeam);
      }
    } catch {
      // Silencioso para evitar overlays de rede
    } finally {
      if (!silent) setLoading(false);
    }
  };

  useEffect(() => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;

    fetch(`${apiUrl}/api/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((me) => {
        if (me) {
          const role = (me.role || "").toLowerCase();
          if (["admin", "gestor", "colaborador", "superadmin"].includes(role)) {
            setIsTeamMember(true);
          }
        }
      })
      .catch(() => {});

    fetchMessages(true);
  }, []);

  useEffect(() => {
    if (!isOpen) return;
    setUnreadCount(0);
    fetchMessages();
    const interval = setInterval(() => {
      fetchMessages(true);
    }, 12000);
    return () => clearInterval(interval);
  }, [isOpen]);

  useEffect(() => {
    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, isOpen]);

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const text = inputText.trim();
    if (!text || sending) return;

    const { token, apiUrl } = getApiContext();
    if (!token) return;

    setInputText("");
    setSending(true);
    try {
      const res = await fetch(`${apiUrl}/api/central/messages`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          content: text,
          context_meta: { topic: selectedTopic },
          sender_type: isTeamMember && sendAsTeam ? "team" : "client",
        }),
      });
      if (res.ok) {
        await fetchMessages(true);
      }
    } catch {
      // Silencioso
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="fixed bottom-5 right-5 z-50 flex flex-col items-end">
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 16, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 16, scale: 0.96 }}
            transition={{ duration: 0.2, ease: "easeOut" }}
            className="mb-3 w-[340px] sm:w-[375px] h-[480px] rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] shadow-[0_24px_60px_-15px_rgba(0,0,0,0.55)] flex flex-col overflow-hidden"
          >
            {/* Cabeçalho do Atendimento */}
            <div className="px-4 py-3.5 bg-[#1C120B] text-[#FAF8F4] border-b border-[#C7A96F]/25 flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-full bg-[#C7A96F]/15 border border-[#C7A96F]/40 flex items-center justify-center text-[#C7A96F]">
                  <Headset className="w-4 h-4" />
                </div>
                <div>
                  <div className="flex items-center gap-1.5">
                    <h3 className="text-xs font-bold tracking-wide text-[#FAF8F4]">
                      Atendimento Marco Zero
                    </h3>
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                  </div>
                  <p className="text-[10px] text-[#FAF8F4]/65">
                    Canal direto com a nossa equipe
                  </p>
                </div>
              </div>

              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="p-1.5 rounded-full text-[#FAF8F4]/60 hover:text-[#FAF8F4] hover:bg-white/10 transition-colors"
                title="Recolher atendimento"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Seletor de Assunto Rápido + Modo Equipe (se Admin/Colaborador) */}
            <div className="px-3.5 py-2 bg-[var(--mz-subtle)] border-b border-[var(--mz-rule)] flex items-center justify-between gap-2 overflow-x-auto no-scrollbar">
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                {QUICK_TOPICS.map((topic) => (
                  <button
                    key={topic}
                    type="button"
                    onClick={() => setSelectedTopic(topic)}
                    className={`px-2.5 py-1 rounded-full text-[10px] font-semibold whitespace-nowrap transition-colors ${
                      selectedTopic === topic
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                        : "bg-[var(--mz-surface)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                    }`}
                  >
                    {topic}
                  </button>
                ))}
              </div>

              {isTeamMember && (
                <button
                  type="button"
                  onClick={() => setSendAsTeam((v) => !v)}
                  className={`px-2 py-0.5 rounded-md text-[9px] font-bold uppercase tracking-wider shrink-0 border transition-colors ${
                    sendAsTeam
                      ? "bg-[#C7A96F]/20 text-[var(--mz-gold-text)] border-[#C7A96F]/50"
                      : "bg-transparent text-[var(--mz-muted)] border-[var(--mz-rule)]"
                  }`}
                  title="Alternar envio como Equipe Vrtice ou Cliente"
                >
                  {sendAsTeam ? "Equipe" : "Cliente"}
                </button>
              )}
            </div>

            {/* Corpo de Mensagens */}
            <div className="flex-1 overflow-y-auto px-4 py-3.5 space-y-3 bg-[var(--mz-bg)]/50">
              {/* Mensagem de boas-vindas institucional */}
              <div className="flex flex-col items-start">
                <div className="max-w-[88%] rounded-2xl rounded-tl-xs px-3.5 py-2.5 bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] leading-relaxed">
                  <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    <ShieldCheck className="w-3 h-3" /> Equipe Marco Zero
                  </div>
                  Olá! Precisa de ajuda com a sua tarefa atual ou quer tirar alguma dúvida com nossa equipe? Envie sua mensagem abaixo.
                </div>
              </div>

              {loading && messages.length === 0 ? (
                <div className="py-8 text-center text-[11px] text-[var(--mz-muted)]">
                  Sincronizando histórico...
                </div>
              ) : (
                messages.map((msg) => {
                  const isClient = msg.sender_type === "client";
                  return (
                    <div
                      key={msg.id}
                      className={`flex flex-col ${
                        isClient ? "items-end" : "items-start"
                      }`}
                    >
                      <div
                        className={`max-w-[86%] rounded-2xl px-3.5 py-2.5 text-xs leading-relaxed ${
                          isClient
                            ? "rounded-tr-xs bg-[#1C120B] text-[#FAF8F4] border border-[#C7A96F]/30"
                            : "rounded-tl-xs bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-3 mb-1">
                          <span
                            className={`text-[10px] font-bold uppercase tracking-wider ${
                              isClient
                                ? "text-[#C7A96F]"
                                : "text-[var(--mz-gold-text)]"
                            }`}
                          >
                            {isClient ? "Você" : "Equipe Marco Zero"}
                          </span>
                          {msg.context_meta?.topic && (
                            <span className="text-[9px] opacity-65">
                              {msg.context_meta.topic}
                            </span>
                          )}
                        </div>
                        <p className="whitespace-pre-wrap break-words">
                          {msg.content}
                        </p>
                      </div>
                      <span className="mt-1 px-1 text-[9px] text-[var(--mz-muted)] flex items-center gap-1">
                        {msg.created_at
                          ? new Date(msg.created_at).toLocaleTimeString("pt-BR", {
                              hour: "2-digit",
                              minute: "2-digit",
                            })
                          : "Agora"}
                        {isClient && (
                          <CheckCircle2 className="w-2.5 h-2.5 text-[var(--mz-gold-text)]" />
                        )}
                      </span>
                    </div>
                  );
                })
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Campo de Envio */}
            <form
              onSubmit={handleSend}
              className="p-3 bg-[var(--mz-surface)] border-t border-[var(--mz-rule)] flex items-end gap-2"
            >
              <textarea
                rows={1}
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    handleSend();
                  }
                }}
                placeholder="Escreva sua mensagem para a equipe..."
                className="flex-1 max-h-24 min-h-[38px] px-3.5 py-2 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] resize-none"
              />
              <button
                type="submit"
                disabled={!inputText.trim() || sending}
                className="w-9 h-9 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/40 flex items-center justify-center hover:bg-[#2A1B10] disabled:opacity-40 transition-all shrink-0"
                title="Enviar mensagem"
              >
                <Send className="w-3.5 h-3.5" />
              </button>
            </form>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Botão Pequeno de Contato no Canto Inferior Direito */}
      <button
        type="button"
        onClick={() => setIsOpen((prev) => !prev)}
        aria-label="Falar com a equipe Vrtice"
        title="Atendimento Direto · Equipe Vrtice"
        className="relative w-10 h-10 rounded-full bg-[#1C120B]/95 border border-[#C7A96F]/45 text-[#C7A96F] shadow-[0_12px_28px_rgba(0,0,0,0.45)] hover:scale-105 hover:border-[#C7A96F] active:scale-95 transition-all flex items-center justify-center"
      >
        {isOpen ? (
          <X className="w-4 h-4" />
        ) : (
          <Headset className="w-4 h-4" />
        )}
        {!isOpen && unreadCount > 0 && (
          <span className="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-emerald-400 ring-2 ring-[#1C120B]" />
        )}
      </button>
    </div>
  );
}
