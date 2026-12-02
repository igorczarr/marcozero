"use client";

import React, { useState, useEffect } from "react";
import {
  Instagram,
  CheckCircle2,
  RefreshCw,
  ArrowUpRight,
  KeyRound,
  Radar,
} from "lucide-react";
import { Badge } from "@/components/dashboard/marco-zero/ui";

interface IntegrationState {
  instagramConnected: boolean;
  instagramHandle: string;
  instagramToken: string;
  apifyConnected: boolean;
  apifyNote: string;
}

export default function IntegracoesPage() {
  const [state, setState] = useState<IntegrationState>({
    instagramConnected: false,
    instagramHandle: "@sua.marca",
    instagramToken: "",
    apifyConnected: true,
    apifyNote: "Monitoramento de sinais de mercado ativo no backend",
  });
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    const checkStatus = async () => {
      try {
        const saved = localStorage.getItem("marco_zero_integrations_v2");
        if (saved) {
          setState(JSON.parse(saved));
        }

        const token =
          localStorage.getItem("orion_token") ||
          sessionStorage.getItem("orion_token");
        const res = await fetch(`${API_URL}/api/client-portal/status`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (res.ok) {
          const data = await res.json();
          if (data?.instagram_handle || data?.instagram_connected) {
            setState((prev) => ({
              ...prev,
              instagramConnected: Boolean(
                data.instagram_connected || prev.instagramConnected
              ),
              instagramHandle: data.instagram_handle || prev.instagramHandle,
            }));
          }
        }
      } catch {
        // Fallback silencioso
      }
    };
    checkStatus();
  }, [API_URL]);

  const handleSaveInstagram = (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setTimeout(() => {
      const updated: IntegrationState = {
        ...state,
        instagramConnected: true,
      };
      setState(updated);
      localStorage.setItem(
        "marco_zero_integrations_v2",
        JSON.stringify(updated)
      );
      setSaving(false);
      setFeedback("Conexão do Instagram atualizada com sucesso.");
      setTimeout(() => setFeedback(null), 3000);
    }, 400);
  };

  return (
    <div className="space-y-7 animate-fade-in-up">
      {/* PALCO SUPERIOR */}
      <div className="mz-stage p-6 sm:p-8">
        <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] block mb-1.5">
          Sincronização em Tempo Real
        </span>
        <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
          Integrações & Conexões Externas
        </h1>
        <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-2.5 max-w-2xl leading-relaxed">
          Gerencie as fontes externas que alimentam o seu painel de Meu Negócio
          e a Central de Oportunidades.
        </p>
      </div>

      {feedback && (
        <div className="mz-stage px-5 py-3.5 text-xs font-bold text-[var(--mz-text)] flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold-text)]" />{" "}
          {feedback}
        </div>
      )}

      {/* PALCO UNIFICADO DE CONEXÕES */}
      <div className="mz-stage p-6 sm:p-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:divide-x lg:divide-[var(--mz-rule)]">
          {/* 01. MEU INSTAGRAM */}
          <div className="lg:col-span-6 space-y-6">
            <div className="flex items-start justify-between gap-4">
              <div>
                <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] flex items-center gap-2.5">
                  <Instagram className="w-5 h-5 text-[var(--mz-gold-text)]" />
                  Meu Instagram (Graph API)
                </h2>
                <p className="text-xs text-[var(--mz-muted)] mt-1">
                  Sincroniza seguidores, alcance, engajamento e histórico de
                  posts.
                </p>
              </div>
              <Badge tone={state.instagramConnected ? "gold" : "muted"}>
                {state.instagramConnected ? "Ativo" : "Aguardando"}
              </Badge>
            </div>

            <form onSubmit={handleSaveInstagram} className="space-y-4">
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                  @ da Conta Profissional
                </label>
                <input
                  type="text"
                  value={state.instagramHandle}
                  onChange={(e) =>
                    setState({ ...state, instagramHandle: e.target.value })
                  }
                  placeholder="@seu.perfil"
                  className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-2.5 text-sm text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                />
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-1.5">
                  Token de Acesso (Opcional se configurado no Servidor)
                </label>
                <div className="relative">
                  <KeyRound className="w-3.5 h-3.5 text-[var(--mz-muted)] absolute left-3.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="password"
                    value={state.instagramToken}
                    onChange={(e) =>
                      setState({ ...state, instagramToken: e.target.value })
                    }
                    placeholder="IGQVJ..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] pl-9 pr-4 py-2.5 text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={saving}
                className="mz-btn-primary inline-flex items-center gap-2 px-6 py-3 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer"
              >
                <RefreshCw
                  className={`w-3.5 h-3.5 text-[var(--mz-action-accent)] ${
                    saving ? "animate-spin" : ""
                  }`}
                />
                {saving ? "Sincronizando..." : "Salvar & Sincronizar"}
              </button>
            </form>
          </div>

          {/* 02. MOTOR DA CENTRAL DE OPORTUNIDADES */}
          <div className="lg:col-span-6 lg:pl-8 flex flex-col justify-between space-y-6">
            <div className="space-y-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] flex items-center gap-2.5">
                    <Radar className="w-5 h-5 text-[var(--mz-gold-text)]" />
                    Motor da Central de Oportunidades
                  </h2>
                  <p className="text-xs text-[var(--mz-muted)] mt-1">
                    Coleta automática de sinais de mercado, ganchos virais e
                    assuntos em ascensão.
                  </p>
                </div>
                <Badge tone="gold">Conectado</Badge>
              </div>

              <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] space-y-2">
                <p className="text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed">
                  O motor de inteligência analisa sinais do seu segmento e
                  alimenta automaticamente o widget lateral{" "}
                  <strong>Central de Oportunidades</strong> na aba{" "}
                  <strong>Hoje</strong>.
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Status atual: {state.apifyNote}
                </p>
              </div>
            </div>

            <a
              href="/dashboard"
              className="mz-btn-secondary w-fit inline-flex items-center gap-2 px-5 py-2.5 text-xs font-semibold"
            >
              Ver Central de Oportunidades em Hoje{" "}
              <ArrowUpRight className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
