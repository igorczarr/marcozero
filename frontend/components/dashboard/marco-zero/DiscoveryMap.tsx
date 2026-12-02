"use client";

import React, { useState } from "react";
import {
  Search,
  Compass,
  Users,
  Globe,
  ShoppingBag,
  ArrowRight,
  CheckCircle2,
  PauseCircle,
  Clock,
  ExternalLink,
  ChevronRight,
  Info,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";

export interface DiscoveryRoute {
  id: string;
  territory: string;
  iconName: "search" | "compass" | "users" | "globe" | "shopping";
  description: string;
  channels: string[];
  status: "active_primary" | "active_support" | "planned" | "paused_intentional";
  discoveryAsset: string;
  operatingCost: string;
  evidence: string;
  nextCommercialStep: string;
  lastUpdated?: string;
}

const DEFAULT_ROUTES: DiscoveryRoute[] = [
  {
    id: "route-1",
    territory: "Busca Intencional",
    iconName: "search",
    description: "Quando alguém reconhece uma necessidade imediata e procura uma solução específica.",
    channels: ["Google Search", "Perfil da Empresa / Maps", "YouTube"],
    status: "active_primary",
    discoveryAsset: "Perfil verificado com serviços cadastrados & Porta de entrada para buscas relevantes",
    operatingCost: "1h–2h / semana",
    evidence: "Perfil Google atualizado com horário real e termos naturais da categoria",
    nextCommercialStep: "Clique no WhatsApp ou agendamento direto com pergunta de triagem de origem",
    lastUpdated: "Semana 14 (Mês 4)",
  },
  {
    id: "route-2",
    territory: "Descoberta Social",
    iconName: "compass",
    description: "Quando o comprador encontra a marca ou especialista enquanto consome conteúdo na rede.",
    channels: ["Instagram", "LinkedIn", "TikTok"],
    status: "active_support",
    discoveryAsset: "Peça editorial adaptada com abertura nativa & Destaque de apresentação fixado",
    operatingCost: "2h / semana",
    evidence: "Primeiro ciclo de distribuição executado com pauta do Mês 3 adaptada",
    nextCommercialStep: "Visita à Link Page ou mensagem direta com gancho do conteúdo",
    lastUpdated: "Semana 15 (Mês 4)",
  },
  {
    id: "route-3",
    territory: "Recomendação e Confiança",
    iconName: "users",
    description: "Quando a descoberta acontece por indicação de clientes satisfeitos ou parceiros complementares.",
    channels: ["Parceiros de categoria complementar", "Indicação direta de clientes"],
    status: "planned",
    discoveryAsset: "Roteiro de abordagem relacional de valor mútuo & Acordo de indicação recíproca",
    operatingCost: "Pontual / Baixo",
    evidence: "3 parceiros complementares mapeados e 1 abordagem agendada",
    nextCommercialStep: "Encaminhamento direto para conversa comercial com confiança emprestada",
    lastUpdated: "Semana 15 (Mês 4)",
  },
  {
    id: "route-4",
    territory: "Comunidades e Ecossistemas",
    iconName: "globe",
    description: "Quando o público procura orientação em grupos especializados, fóruns ou eventos do setor.",
    channels: ["Grupos setoriais", "Associações comerciais", "Eventos locais"],
    status: "paused_intentional",
    discoveryAsset: "Presença participativa com compartilhamento de guias e soluções úteis",
    operatingCost: "1h–3h / semana",
    evidence: "Canal pausado de propósito para proteger a capacidade operacional da equipe",
    nextCommercialStep: "Interação contextual que desperta interesse para a página da marca",
    lastUpdated: "Decisão do Mês 4",
  },
  {
    id: "route-5",
    territory: "Plataformas de Compra e Comparação",
    iconName: "shopping",
    description: "Quando o comprador pesquisa e compara opções dentro de diretórios, catálogos ou marketplaces.",
    channels: ["Marketplaces verticais", "Diretórios de serviços", "Guias locais"],
    status: "paused_intentional",
    discoveryAsset: "Listagem otimizada com catálogo de serviços e atributos compreensíveis",
    operatingCost: "Baixo",
    evidence: "Canal pausado de propósito neste ciclo para concentrar energia no canal primário",
    nextCommercialStep: "Direcionamento para avaliação e proposta de valor no Mês 5",
    lastUpdated: "Decisão do Mês 4",
  },
];

const STATUS_CONFIG: Record<
  DiscoveryRoute["status"],
  { label: string; tone: "gold" | "steel" | "muted" | "rose"; desc: string }
> = {
  active_primary: {
    label: "Canal Primário (Foco)",
    tone: "gold",
    desc: "Maior densidade de público e concentração de esforço de distribuição",
  },
  active_support: {
    label: "Canal de Apoio",
    tone: "steel",
    desc: "Canal secundário com função específica e esforço delimitado",
  },
  planned: {
    label: "Em Estruturação",
    tone: "steel",
    desc: "Em preparação ativa durante as missões da jornada",
  },
  paused_intentional: {
    label: "Pausada de Propósito",
    tone: "muted",
    desc: "Descartada formalmente para proteger a rotina do negócio",
  },
};

export function DiscoveryMap({
  clientName,
  brandName,
  buyerSituation,
  offerName,
  routes = DEFAULT_ROUTES,
}: {
  clientName?: string;
  brandName?: string;
  buyerSituation?: string;
  offerName?: string;
  routes?: DiscoveryRoute[];
}) {
  const [filter, setFilter] = useState<"all" | "active" | "paused">("all");
  const [selectedRouteId, setSelectedRouteId] = useState<string>(routes[0]?.id || "route-1");

  const filteredRoutes = routes.filter((r) => {
    if (filter === "active") return r.status === "active_primary" || r.status === "active_support";
    if (filter === "paused") return r.status === "paused_intentional";
    return true;
  });

  const activeRoute = routes.find((r) => r.id === selectedRouteId) || routes[0];

  const primaryCount = routes.filter((r) => r.status === "active_primary").length;
  const supportCount = routes.filter((r) => r.status === "active_support").length;
  const pausedCount = routes.filter((r) => r.status === "paused_intentional").length;

  const renderIcon = (name: DiscoveryRoute["iconName"]) => {
    const cls = "w-4 h-4 shrink-0";
    switch (name) {
      case "search":
        return <Search className={cls} />;
      case "compass":
        return <Compass className={cls} />;
      case "users":
        return <Users className={cls} />;
      case "globe":
        return <Globe className={cls} />;
      case "shopping":
        return <ShoppingBag className={cls} />;
      default:
        return <Compass className={cls} />;
    }
  };

  return (
    <Panel className="space-y-6">
      {/* Cabeçalho */}
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-5 border-b border-[var(--mz-card-border)]">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <Eyebrow tone="gold">Inovação Estratégica · Mês 4</Eyebrow>
            <span className="text-[10px] text-[var(--mz-muted)]">·</span>
            <span className="text-[10px] uppercase font-semibold tracking-wider text-[var(--mz-muted)]">
              Visualização Permanente
            </span>
          </div>
          <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] tracking-tight">
            Mapa de Descoberta do Negócio
          </h3>
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 max-w-2xl leading-relaxed">
            As rotas reais pelas quais as pessoas encontram {brandName || "sua empresa"} — da percepção da necessidade até a porta comercial. Não representa resultados presumidos, mas os caminhos ativos e os intencionalmente pausados para manter o foco.
          </p>
        </div>

        {/* Resumo de Rotas */}
        <div className="flex items-center gap-2 shrink-0">
          <div className="px-3 py-1.5 rounded-lg bg-[var(--mz-gold-subtle)] border border-[var(--mz-gold-border)] text-center">
            <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
              Foco Ativo
            </span>
            <span className="text-xs font-semibold text-[var(--mz-gold-text)]">
              {primaryCount} Primário + {supportCount} Apoio
            </span>
          </div>
          <div className="px-3 py-1.5 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] text-center">
            <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
              Pausadas
            </span>
            <span className="text-xs font-semibold text-[var(--mz-muted)]">
              {pausedCount} rotas protegidas
            </span>
          </div>
        </div>
      </div>

      {/* Régua de Jornada de Descoberta (Fluxo Visual) */}
      <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-card-border)] space-y-3">
        <div className="flex items-center justify-between text-[11px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
          <span>Jornada da Descoberta à Ação Comercial</span>
          <span className="text-[var(--mz-gold-text)]">Fronteira com Mês 5 (Conversão)</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 text-xs">
          {/* Estágio 1: Situação de Compra */}
          <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                1. Situação de Compra
              </span>
              <span className="text-[9px] text-[var(--mz-muted)]">Mês 2</span>
            </div>
            <p className="text-[11px] font-medium text-[var(--mz-text)] line-clamp-2">
              {buyerSituation || "Pessoa percebe necessidade ou busca solução para sua dor aguda."}
            </p>
            <span className="text-[10px] text-[var(--mz-muted)] block">Origem da intenção</span>
          </div>

          {/* Estágio 2: Território & Canal */}
          <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-gold-border)] space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                2. Território Prioritário
              </span>
              <span className="text-[9px] text-[var(--mz-gold-text)]">Mês 4</span>
            </div>
            <p className="text-[11px] font-medium text-[var(--mz-text)] truncate">
              {activeRoute.territory}
            </p>
            <span className="text-[10px] text-[var(--mz-muted)] block">
              {activeRoute.channels[0]} ({activeRoute.channels.length} canais)
            </span>
          </div>

          {/* Estágio 3: Ativo de Descoberta */}
          <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                3. Ativo de Entrada
              </span>
              <span className="text-[9px] text-[var(--mz-muted)]">Semana 14/15</span>
            </div>
            <p className="text-[11px] font-medium text-[var(--mz-text)] line-clamp-2">
              {activeRoute.discoveryAsset}
            </p>
            <span className="text-[10px] text-[var(--mz-muted)] block">Porta de entrada pública</span>
          </div>

          {/* Estágio 4: Próximo Passo Comercial */}
          <div className="p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                4. Próximo Passo
              </span>
              <span className="text-[9px] text-[var(--mz-muted)]">Rumo ao Mês 5</span>
            </div>
            <p className="text-[11px] font-medium text-[var(--mz-text)] line-clamp-2">
              {activeRoute.nextCommercialStep}
            </p>
            <span className="text-[10px] text-[var(--mz-muted)] block">Conversão sem atrito</span>
          </div>
        </div>
      </div>

      {/* Filtros de Rotas */}
      <div className="flex items-center justify-between gap-2 pt-2">
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setFilter("all")}
            className={`px-3 py-1 text-xs rounded-full font-medium transition-colors ${
              filter === "all"
                ? "bg-[var(--mz-gold)] text-black"
                : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            Todas ({routes.length})
          </button>
          <button
            type="button"
            onClick={() => setFilter("active")}
            className={`px-3 py-1 text-xs rounded-full font-medium transition-colors ${
              filter === "active"
                ? "bg-[var(--mz-gold)] text-black"
                : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            Foco Ativo ({primaryCount + supportCount})
          </button>
          <button
            type="button"
            onClick={() => setFilter("paused")}
            className={`px-3 py-1 text-xs rounded-full font-medium transition-colors ${
              filter === "paused"
                ? "bg-[var(--mz-gold)] text-black"
                : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            Pausadas de Propósito ({pausedCount})
          </button>
        </div>

        <span className="text-[11px] text-[var(--mz-muted)] hidden sm:inline">
          Clique em uma rota para inspecionar os detalhes operacionais
        </span>
      </div>

      {/* Grid de Rotas de Descoberta */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {filteredRoutes.map((route) => {
          const cfg = STATUS_CONFIG[route.status];
          const isSelected = route.id === selectedRouteId;

          return (
            <div
              key={route.id}
              onClick={() => setSelectedRouteId(route.id)}
              className={`p-4 rounded-xl transition-all cursor-pointer border text-left flex flex-col justify-between ${
                isSelected
                  ? "bg-[var(--mz-card-bg)] border-[var(--mz-gold)] shadow-sm"
                  : "bg-[var(--mz-card-bg)]/60 border-[var(--mz-card-border)] hover:border-[var(--mz-card-border)]/80"
              }`}
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="flex items-center gap-2">
                    <div
                      className={`p-1.5 rounded-md ${
                        isSelected
                          ? "bg-[var(--mz-gold-subtle)] text-[var(--mz-gold-text)]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                      }`}
                    >
                      {renderIcon(route.iconName)}
                    </div>
                    <span className="text-xs font-bold text-[var(--mz-text)]">
                      {route.territory}
                    </span>
                  </div>
                  <Badge tone={cfg.tone}>{cfg.label}</Badge>
                </div>

                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed mb-3">
                  {route.description}
                </p>

                <div className="space-y-1.5 text-[11px] mb-3">
                  <div>
                    <span className="text-[var(--mz-muted)]">Canais: </span>
                    <span className="font-medium text-[var(--mz-text)]">
                      {route.channels.join(", ")}
                    </span>
                  </div>
                  <div>
                    <span className="text-[var(--mz-muted)]">Ativo: </span>
                    <span className="font-medium text-[var(--mz-text)] line-clamp-1">
                      {route.discoveryAsset}
                    </span>
                  </div>
                  <div>
                    <span className="text-[var(--mz-muted)]">Custo de manutenção: </span>
                    <span className="font-medium text-[var(--mz-gold-text)]">
                      {route.operatingCost}
                    </span>
                  </div>
                </div>
              </div>

              <div className="pt-2 border-t border-[var(--mz-card-border)]/50 flex items-center justify-between text-[10px] text-[var(--mz-muted)]">
                <span>{route.lastUpdated || "Mês 4"}</span>
                <span className="flex items-center gap-1 font-medium text-[var(--mz-gold-text)]">
                  {isSelected ? "Selecionada" : "Inspecionar"}
                  <ChevronRight className="w-3 h-3" />
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Painel de Detalhes da Rota Selecionada */}
      {activeRoute && (
        <div className="p-4 sm:p-5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold-border)] space-y-3">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="p-1.5 rounded-lg bg-[var(--mz-gold-subtle)] text-[var(--mz-gold-text)]">
                {renderIcon(activeRoute.iconName)}
              </div>
              <h4 className="text-sm font-bold text-[var(--mz-text)]">
                Detalhes da Rota: {activeRoute.territory}
              </h4>
            </div>
            <Badge tone={STATUS_CONFIG[activeRoute.status].tone}>
              {STATUS_CONFIG[activeRoute.status].label}
            </Badge>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs pt-1">
            <div className="space-y-2">
              <div>
                <strong className="text-[var(--mz-gold-text)] block mb-0.5">
                  Evidência / Implementação Registrada:
                </strong>
                <p className="text-[var(--mz-text)] bg-[var(--mz-card-bg)] p-2.5 rounded-lg border border-[var(--mz-card-border)]">
                  {activeRoute.evidence}
                </p>
              </div>
              <div>
                <strong className="text-[var(--mz-gold-text)] block mb-0.5">
                  Ativo de Descoberta Vinculado:
                </strong>
                <p className="text-[var(--mz-text)] bg-[var(--mz-card-bg)] p-2.5 rounded-lg border border-[var(--mz-card-border)]">
                  {activeRoute.discoveryAsset}
                </p>
              </div>
            </div>

            <div className="space-y-2">
              <div>
                <strong className="text-[var(--mz-gold-text)] block mb-0.5">
                  Próximo Passo Comercial (Fronteira com Mês 5):
                </strong>
                <p className="text-[var(--mz-text)] bg-[var(--mz-card-bg)] p-2.5 rounded-lg border border-[var(--mz-card-border)]">
                  {activeRoute.nextCommercialStep}
                </p>
              </div>
              <div>
                <strong className="text-[var(--mz-gold-text)] block mb-0.5">
                  Canais Mapeados & Esforço Operacional:
                </strong>
                <p className="text-[var(--mz-text)] bg-[var(--mz-card-bg)] p-2.5 rounded-lg border border-[var(--mz-card-border)]">
                  {activeRoute.channels.join(" · ")} | Custo estimado: {activeRoute.operatingCost}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Nota Metodológica de Sobriedade */}
      <div className="flex items-start gap-2.5 p-3 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-card-border)] text-xs text-[var(--mz-muted)]">
        <Info className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <strong className="text-[var(--mz-text)] font-semibold">Diretriz de Sobriedade:</strong> O Google e as plataformas oficiais destacam que não existem atalhos para garantir posições ou conversões mágicas. O Mapa de Descoberta organiza onde a demanda real procura e protege a rotina do negócio através de limites claros de manutenção.
        </p>
      </div>
    </Panel>
  );
}
