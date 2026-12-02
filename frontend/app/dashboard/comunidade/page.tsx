"use client";

import React, { useState, useEffect } from "react";
import {
  Users,
  ShieldCheck,
  Heart,
  MessageSquare,
  Bookmark,
  Briefcase,
  Pin,
  Send,
  Plus,
  Trash2,
  ExternalLink,
  Search,
  CheckCircle2,
  X,
  Lock,
  Layers,
  ArrowUpRight,
  Inbox,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface CommunityCommentItem {
  id: number;
  user_id: number;
  author_name: string;
  author_brand?: string;
  author_role: string;
  content: string;
  created_at?: string;
  can_delete: boolean;
}

interface CommunityPostItem {
  id: number;
  author_id: number;
  author_name: string;
  author_role_badge: string;
  category: string;
  title: string;
  body: string;
  media_url?: string | null;
  is_pinned: boolean;
  created_at?: string;
  likes_count: number;
  saves_count: number;
  comments_count: number;
  liked_by_me: boolean;
  saved_by_me: boolean;
  comments: CommunityCommentItem[];
}

interface MarketListingItem {
  id: number;
  user_id: number;
  author_name: string;
  brand_name: string;
  author_niche?: string;
  instagram_handle?: string;
  listing_type: "offering" | "hiring" | "partnership";
  category: string;
  title: string;
  description: string;
  deliverables?: string | null;
  price_label: string;
  whatsapp_contact?: string | null;
  portfolio_url?: string | null;
  inquiries_count: number;
  is_mine: boolean;
  created_at?: string;
}

interface MarketInquiryItem {
  id: number;
  listing_id: number;
  listing_title: string;
  sender_name?: string;
  sender_brand?: string;
  sender_contact?: string;
  target_brand?: string;
  message: string;
  status: string;
  created_at?: string;
}

interface MemberIdentity {
  tenant_id?: number | null;
  author_name: string;
  brand_name: string;
  niche: string;
  instagram_handle: string;
  whatsapp: string;
  role_badge: string;
}

const FEED_CATEGORIES = [
  "Todos",
  "Tese & Estratégia",
  "Análise de Funil",
  "Bastidores & Execução",
  "Aulas & Playbooks",
  "Comunicado Oficial",
];

const MARKET_CATEGORIES = [
  "Todas",
  "Consultoria & Gestão",
  "Tráfego & Aquisição",
  "Copywriting & Vendas",
  "Design & Identidade",
  "Audiovisual & Edição",
  "Tecnologia & Automação",
  "Saúde, Estética & Bem-Estar",
  "Jurídico & Financeiro",
];

export default function ComunidadePage() {
  const [activeTab, setActiveTab] = useState<"feed" | "market">("feed");

  // Estado do Feed Exclusivo
  const [canPublishExclusive, setCanPublishExclusive] = useState(false);
  const [member, setMember] = useState<MemberIdentity | null>(null);
  const [posts, setPosts] = useState<CommunityPostItem[]>([]);
  const [selectedCategory, setSelectedCategory] = useState("Todos");
  const [savedOnly, setSavedOnly] = useState(false);
  const [loadingFeed, setLoadingFeed] = useState(true);

  // Composer de Post Exclusivo (Admin / Colaborador)
  const [showPostComposer, setShowPostComposer] = useState(false);
  const [postTitle, setPostTitle] = useState("");
  const [postCategory, setPostCategory] = useState("Tese & Estratégia");
  const [postRoleBadge, setPostRoleBadge] = useState("Direção Marco Zero");
  const [postBody, setPostBody] = useState("");
  const [postMediaUrl, setPostMediaUrl] = useState("");
  const [postPinned, setPostPinned] = useState(false);
  const [publishingPost, setPublishingPost] = useState(false);

  // Comentários abertos por post
  const [openCommentsPostId, setOpenCommentsPostId] = useState<number | null>(null);
  const [commentInputs, setCommentInputs] = useState<Record<number, string>>({});
  const [submittingCommentId, setSubmittingCommentId] = useState<number | null>(null);

  // Estado do Market & Networking
  const [listings, setListings] = useState<MarketListingItem[]>([]);
  const [inquiriesReceived, setInquiriesReceived] = useState<MarketInquiryItem[]>([]);
  const [inquiriesSent, setInquiriesSent] = useState<MarketInquiryItem[]>([]);
  const [marketTypeFilter, setMarketTypeFilter] = useState<string>("all");
  const [marketCategoryFilter, setMarketCategoryFilter] = useState<string>("Todas");
  const [marketSearch, setMarketSearch] = useState<string>("");
  const [loadingMarket, setLoadingMarket] = useState(false);

  // Modal de Novo Anúncio no Market
  const [showListingModal, setShowListingModal] = useState(false);
  const [listingType, setListingType] = useState<"offering" | "hiring" | "partnership">("offering");
  const [listingCategory, setListingCategory] = useState("Consultoria & Gestão");
  const [listingTitle, setListingTitle] = useState("");
  const [listingDesc, setListingDesc] = useState("");
  const [listingDeliverables, setListingDeliverables] = useState("");
  const [listingPrice, setListingPrice] = useState("Sob consulta");
  const [listingWhatsapp, setListingWhatsapp] = useState("");
  const [listingPortfolio, setListingPortfolio] = useState("");
  const [savingListing, setSavingListing] = useState(false);

  // Modal de Conexão / Contratação
  const [activeInquiryListing, setActiveInquiryListing] = useState<MarketListingItem | null>(null);
  const [inquiryMessage, setInquiryMessage] = useState("");
  const [inquiryContact, setInquiryContact] = useState("");
  const [sendingInquiry, setSendingInquiry] = useState(false);
  const [inquirySuccess, setInquirySuccess] = useState(false);

  const getApiContext = () => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
    return { token, apiUrl };
  };

  const fetchFeed = async () => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    setLoadingFeed(true);
    try {
      const params = new URLSearchParams();
      if (selectedCategory !== "Todos") params.set("category", selectedCategory);
      if (savedOnly) params.set("saved_only", "true");

      const res = await fetch(`${apiUrl}/api/community/feed?${params.toString()}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const data = await res.json();
        setCanPublishExclusive(Boolean(data.can_publish_exclusive));
        setMember(data.member || null);
        setPosts(data.posts || []);
        if (data.member?.whatsapp && !listingWhatsapp) {
          setListingWhatsapp(data.member.whatsapp);
        }
      }
    } catch {
      // Silencioso
    } finally {
      setLoadingFeed(false);
    }
  };

  const fetchMarket = async () => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    setLoadingMarket(true);
    try {
      const params = new URLSearchParams();
      if (marketTypeFilter !== "all") params.set("listing_type", marketTypeFilter);
      if (marketCategoryFilter !== "Todas") params.set("category", marketCategoryFilter);
      if (marketSearch.trim()) params.set("search", marketSearch.trim());

      const res = await fetch(`${apiUrl}/api/community/market?${params.toString()}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const data = await res.json();
        if (data.member) setMember(data.member);
        setListings(data.listings || []);
        setInquiriesReceived(data.inquiries_received || []);
        setInquiriesSent(data.inquiries_sent || []);
      }
    } catch {
      // Silencioso
    } finally {
      setLoadingMarket(false);
    }
  };

  useEffect(() => {
    fetchFeed();
  }, [selectedCategory, savedOnly]);

  useEffect(() => {
    if (activeTab === "market") {
      fetchMarket();
    }
  }, [activeTab, marketTypeFilter, marketCategoryFilter]);

  const handlePublishExclusivePost = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!postTitle.trim() || !postBody.trim() || publishingPost) return;
    const { token, apiUrl } = getApiContext();
    if (!token) return;

    setPublishingPost(true);
    try {
      const res = await fetch(`${apiUrl}/api/community/posts`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          title: postTitle.trim(),
          body: postBody.trim(),
          category: postCategory,
          author_role_badge: postRoleBadge,
          media_url: postMediaUrl.trim() || null,
          is_pinned: postPinned,
        }),
      });
      if (res.ok) {
        setPostTitle("");
        setPostBody("");
        setPostMediaUrl("");
        setPostPinned(false);
        setShowPostComposer(false);
        await fetchFeed();
      }
    } finally {
      setPublishingPost(false);
    }
  };

  const handleToggleReaction = async (postId: number, reactionType: "like" | "save") => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;

    // Atualização otimista
    setPosts((prev) =>
      prev.map((p) => {
        if (p.id !== postId) return p;
        if (reactionType === "like") {
          const nextLiked = !p.liked_by_me;
          return {
            ...p,
            liked_by_me: nextLiked,
            likes_count: Math.max(0, p.likes_count + (nextLiked ? 1 : -1)),
          };
        } else {
          const nextSaved = !p.saved_by_me;
          return {
            ...p,
            saved_by_me: nextSaved,
            saves_count: Math.max(0, p.saves_count + (nextSaved ? 1 : -1)),
          };
        }
      })
    );

    try {
      await fetch(`${apiUrl}/api/community/posts/${postId}/react`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ reaction_type: reactionType }),
      });
    } catch {
      await fetchFeed();
    }
  };

  const handleAddComment = async (postId: number) => {
    const text = (commentInputs[postId] || "").trim();
    if (!text || submittingCommentId === postId) return;
    const { token, apiUrl } = getApiContext();
    if (!token) return;

    setSubmittingCommentId(postId);
    try {
      const res = await fetch(`${apiUrl}/api/community/posts/${postId}/comments`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ content: text }),
      });
      if (res.ok) {
        const created: CommunityCommentItem = await res.json();
        setCommentInputs((prev) => ({ ...prev, [postId]: "" }));
        setPosts((prev) =>
          prev.map((p) =>
            p.id === postId
              ? {
                  ...p,
                  comments_count: p.comments_count + 1,
                  comments: [...p.comments, created],
                }
              : p
          )
        );
      }
    } finally {
      setSubmittingCommentId(null);
    }
  };

  const handleDeleteComment = async (postId: number, commentId: number) => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    const res = await fetch(`${apiUrl}/api/community/comments/${commentId}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok) {
      setPosts((prev) =>
        prev.map((p) =>
          p.id === postId
            ? {
                ...p,
                comments_count: Math.max(0, p.comments_count - 1),
                comments: p.comments.filter((c) => c.id !== commentId),
              }
            : p
        )
      );
    }
  };

  const handleDeletePost = async (postId: number) => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    const res = await fetch(`${apiUrl}/api/community/posts/${postId}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok) {
      setPosts((prev) => prev.filter((p) => p.id !== postId));
    }
  };

  const handleCreateMarketListing = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!listingTitle.trim() || !listingDesc.trim() || savingListing) return;
    const { token, apiUrl } = getApiContext();
    if (!token) return;

    setSavingListing(true);
    try {
      const res = await fetch(`${apiUrl}/api/community/market`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          listing_type: listingType,
          category: listingCategory,
          title: listingTitle.trim(),
          description: listingDesc.trim(),
          deliverables: listingDeliverables.trim(),
          price_label: listingPrice.trim() || "Sob consulta",
          whatsapp_contact: listingWhatsapp.trim(),
          portfolio_url: listingPortfolio.trim(),
        }),
      });
      if (res.ok) {
        setListingTitle("");
        setListingDesc("");
        setListingDeliverables("");
        setShowListingModal(false);
        await fetchMarket();
      }
    } finally {
      setSavingListing(false);
    }
  };

  const handleSendInquiry = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeInquiryListing || !inquiryMessage.trim() || sendingInquiry) return;
    const { token, apiUrl } = getApiContext();
    if (!token) return;

    setSendingInquiry(true);
    try {
      const res = await fetch(
        `${apiUrl}/api/community/market/${activeInquiryListing.id}/inquire`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            message: inquiryMessage.trim(),
            sender_contact: inquiryContact.trim(),
          }),
        }
      );
      if (res.ok) {
        setInquirySuccess(true);
        setInquiryMessage("");
        await fetchMarket();
      }
    } finally {
      setSendingInquiry(false);
    }
  };

  const handleUpdateInquiryStatus = async (inquiryId: number, status: string) => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    const res = await fetch(`${apiUrl}/api/community/market/inquiries/${inquiryId}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ status }),
    });
    if (res.ok) {
      await fetchMarket();
    }
  };

  const handleDeleteListing = async (listingId: number) => {
    const { token, apiUrl } = getApiContext();
    if (!token) return;
    const res = await fetch(`${apiUrl}/api/community/market/${listingId}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok) {
      await fetchMarket();
    }
  };

  return (
    <div className="space-y-8 pb-16">
      {/* Cabeçalho da Comunidade */}
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 pb-6 border-b border-[var(--mz-rule)]">
        <div className="space-y-2 max-w-2xl">
          <div className="inline-flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.22em] text-[var(--mz-gold-text)]">
            <ShieldCheck className="w-3.5 h-3.5" /> Comunidade Oficial Marco Zero
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            Comunidade e Parcerias
          </h1>
          <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
            Conteúdos práticos publicados pela equipe Marco Zero e mural de negócios para contratação e parcerias entre membros.
          </p>
        </div>

        {/* Navegação entre as 2 Abas da Comunidade */}
        <div className="inline-flex items-center p-1.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] self-start lg:self-auto">
          <button
            type="button"
            onClick={() => setActiveTab("feed")}
            className={`px-5 py-2.5 rounded-full text-xs font-bold tracking-wide flex items-center gap-2 transition-all ${
              activeTab === "feed"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            <span>Publicações e Aulas</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("market")}
            className={`px-5 py-2.5 rounded-full text-xs font-bold tracking-wide flex items-center gap-2 transition-all ${
              activeTab === "market"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            <Briefcase className="w-3.5 h-3.5" />
            <span>Mural de Negócios</span>
            {inquiriesReceived.filter((i) => i.status === "pending").length > 0 && (
              <span className="px-1.5 py-0.5 rounded-full bg-[#C7A96F] text-[#090909] text-[10px] font-extrabold">
                {inquiriesReceived.filter((i) => i.status === "pending").length}
              </span>
            )}
          </button>
        </div>
      </header>

      {/* =================================================================== */}
      {/* ABA 1: FEED DE CONTEÚDO EXCLUSIVO (APENAS ADMIN/COLABORADOR POSTA) */}
      {/* =================================================================== */}
      {activeTab === "feed" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Coluna Principal do Feed (8 colunas em lg, 9 em 2xl) */}
          <div className="lg:col-span-8 2xl:col-span-9 space-y-6">
            {/* Barra de Filtros + Salvos + Botão de Publicação (Restrito) */}
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-1.5 flex-wrap">
                {FEED_CATEGORIES.map((cat) => (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => {
                      setSavedOnly(false);
                      setSelectedCategory(cat);
                    }}
                    className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all ${
                      !savedOnly && selectedCategory === cat
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                        : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                    }`}
                  >
                    {cat}
                  </button>
                ))}

                <button
                  type="button"
                  onClick={() => setSavedOnly((v) => !v)}
                  className={`px-3.5 py-1.5 rounded-full text-xs font-semibold flex items-center gap-1.5 transition-all ${
                    savedOnly
                      ? "bg-[#C7A96F] text-[#090909]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                  }`}
                >
                  <Bookmark className="w-3.5 h-3.5" />
                  <span>Salvos</span>
                </button>
              </div>

              {canPublishExclusive && (
                <button
                  type="button"
                  onClick={() => setShowPostComposer((v) => !v)}
                  className="px-4 py-2 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/40 text-xs font-bold flex items-center gap-2 hover:border-[#C7A96F] transition-all"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>{showPostComposer ? "Fechar Editor" : "Publicar Conteúdo Exclusivo"}</span>
                </button>
              )}
            </div>

            {/* Editor de Publicação Exclusiva (Visível APENAS para Admin / Colaborador Credenciado) */}
            <AnimatePresence>
              {canPublishExclusive && showPostComposer && (
                <motion.form
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  onSubmit={handlePublishExclusivePost}
                  className="p-6 rounded-3xl bg-[var(--mz-surface)] border-2 border-[#C7A96F]/45 shadow-lg space-y-4"
                >
                  <div className="flex items-center justify-between border-b border-[var(--mz-rule)] pb-3">
                    <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      <ShieldCheck className="w-4 h-4" /> Publicação Credenciada · Marco Zero
                    </div>
                    <label className="flex items-center gap-2 text-xs text-[var(--mz-muted)] cursor-pointer">
                      <input
                        type="checkbox"
                        checked={postPinned}
                        onChange={(e) => setPostPinned(e.target.checked)}
                        className="rounded border-[var(--mz-rule)]"
                      />
                      Fixar no topo da comunidade
                    </label>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                        Categoria Editorial
                      </label>
                      <select
                        value={postCategory}
                        onChange={(e) => setPostCategory(e.target.value)}
                        className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                      >
                        {FEED_CATEGORIES.filter((c) => c !== "Todos").map((c) => (
                          <option key={c} value={c}>
                            {c}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                        Chancela do Autor
                      </label>
                      <input
                        type="text"
                        value={postRoleBadge}
                        onChange={(e) => setPostRoleBadge(e.target.value)}
                        placeholder="Ex: Direção Marco Zero"
                        className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Título da Publicação
                    </label>
                    <input
                      type="text"
                      required
                      value={postTitle}
                      onChange={(e) => setPostTitle(e.target.value)}
                      placeholder="Ex: Dissecação de Oferta: Como elevar a percepção de valor sem alterar o entregável"
                      className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-sm font-semibold text-[var(--mz-text)]"
                    />
                  </div>

                  <div>
                    <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Conteúdo Estratégico
                    </label>
                    <textarea
                      rows={6}
                      required
                      value={postBody}
                      onChange={(e) => setPostBody(e.target.value)}
                      placeholder="Escreva a análise, diretriz ou playbook para os membros da comunidade..."
                      className="w-full px-4 py-3 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs leading-relaxed text-[var(--mz-text)]"
                    />
                  </div>

                  <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 pt-2">
                    <input
                      type="url"
                      value={postMediaUrl}
                      onChange={(e) => setPostMediaUrl(e.target.value)}
                      placeholder="Link complementar / aula / material de apoio (opcional)"
                      className="flex-1 px-3.5 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                    />
                    <button
                      type="submit"
                      disabled={publishingPost}
                      className="px-6 py-2.5 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/50 text-xs font-bold hover:bg-[#2A1B10] transition-all"
                    >
                      {publishingPost ? "Publicando..." : "Publicar para a Comunidade"}
                    </button>
                  </div>
                </motion.form>
              )}
            </AnimatePresence>

            {/* Lista de Publicações Exclusivas */}
            {loadingFeed ? (
              <div className="p-12 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center text-xs text-[var(--mz-muted)]">
                Carregando publicações oficiais da Comunidade Marco Zero...
              </div>
            ) : posts.length === 0 ? (
              <div className="p-12 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center space-y-2">
                <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  Nenhuma publicação encontrada neste filtro
                </p>
                <p className="text-xs text-[var(--mz-muted)]">
                  {savedOnly
                    ? "Você ainda não salvou publicações. Clique no ícone de marcador em qualquer conteúdo para guardá-lo aqui."
                    : "Altere a categoria selecionada para visualizar todos os conteúdos estratégicos."}
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 2xl:grid-cols-2 min-[2200px]:grid-cols-3 gap-6 items-start">
              {posts.map((post) => {
                const commentsOpen = openCommentsPostId === post.id;
                return (
                  <article
                    key={post.id}
                    className={`p-6 sm:p-8 rounded-3xl bg-[var(--mz-surface)] border transition-all space-y-5 ${
                      post.is_pinned
                        ? "border-[#C7A96F]/55 shadow-[0_16px_40px_-15px_rgba(199,169,111,0.18)]"
                        : "border-[var(--mz-rule)]"
                    }`}
                  >
                    {/* Topo do Card: Autor Credenciado + Categoria */}
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex items-center gap-3">
                        <div className="w-11 h-11 rounded-2xl bg-[#1C120B] border border-[#C7A96F]/45 flex items-center justify-center text-[#C7A96F] font-abhaya text-xl font-bold shrink-0">
                          V
                        </div>
                        <div>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className="text-sm font-bold text-[var(--mz-text)]">
                              {post.author_name}
                            </span>
                            <span className="px-2.5 py-0.5 rounded-full bg-[#C7A96F]/15 text-[var(--mz-gold-text)] text-[10px] font-bold uppercase tracking-wider flex items-center gap-1">
                              <ShieldCheck className="w-3 h-3" />
                              {post.author_role_badge}
                            </span>
                          </div>
                          <div className="flex items-center gap-2 text-[11px] text-[var(--mz-muted)] mt-0.5">
                            <span>{post.category}</span>
                            <span>•</span>
                            <span>
                              {post.created_at
                                ? new Date(post.created_at).toLocaleDateString("pt-BR", {
                                    day: "2-digit",
                                    month: "short",
                                    year: "numeric",
                                  })
                                : "Recente"}
                            </span>
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        {post.is_pinned && (
                          <span className="px-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[#C7A96F]/40 text-[var(--mz-gold-text)] text-[10px] font-bold uppercase tracking-wider flex items-center gap-1">
                            <Pin className="w-3 h-3" /> Fixado
                          </span>
                        )}
                        {canPublishExclusive && (
                          <button
                            type="button"
                            onClick={() => handleDeletePost(post.id)}
                            className="p-1.5 rounded-lg text-[var(--mz-muted)] hover:text-red-500 transition-colors"
                            title="Remover publicação"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Título e Corpo */}
                    <div className="space-y-3">
                      <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
                        {post.title}
                      </h2>
                      <div className="text-sm text-[var(--mz-text)]/90 leading-relaxed whitespace-pre-line">
                        {post.body}
                      </div>

                      {post.media_url && (
                        <a
                          href={post.media_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-gold-text)] hover:border-[#C7A96F] transition-all"
                        >
                          <ExternalLink className="w-3.5 h-3.5" />
                          <span>Acessar Material / Aula Complementar</span>
                        </a>
                      )}
                    </div>

                    {/* Barra de Interação da Audiência: Curtir, Comentar, Salvar */}
                    <div className="pt-4 border-t border-[var(--mz-rule)] flex items-center justify-between gap-4">
                      <div className="flex items-center gap-2 sm:gap-3">
                        <button
                          type="button"
                          onClick={() => handleToggleReaction(post.id, "like")}
                          className={`px-3.5 py-2 rounded-full text-xs font-bold flex items-center gap-1.5 transition-all ${
                            post.liked_by_me
                              ? "bg-rose-500/15 text-rose-500 border border-rose-500/30"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                          }`}
                        >
                          <Heart
                            className={`w-3.5 h-3.5 ${
                              post.liked_by_me ? "fill-current" : ""
                            }`}
                          />
                          <span>Curtir</span>
                          <span className="tabular-nums">({post.likes_count})</span>
                        </button>

                        <button
                          type="button"
                          onClick={() =>
                            setOpenCommentsPostId(commentsOpen ? null : post.id)
                          }
                          className={`px-3.5 py-2 rounded-full text-xs font-bold flex items-center gap-1.5 transition-all ${
                            commentsOpen
                              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                          }`}
                        >
                          <MessageSquare className="w-3.5 h-3.5" />
                          <span>Comentar</span>
                          <span className="tabular-nums">({post.comments_count})</span>
                        </button>
                      </div>

                      <button
                        type="button"
                        onClick={() => handleToggleReaction(post.id, "save")}
                        className={`px-3.5 py-2 rounded-full text-xs font-bold flex items-center gap-1.5 transition-all ${
                          post.saved_by_me
                            ? "bg-[#C7A96F]/20 text-[var(--mz-gold-text)] border border-[#C7A96F]/50"
                            : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                        }`}
                      >
                        <Bookmark
                          className={`w-3.5 h-3.5 ${
                            post.saved_by_me ? "fill-current" : ""
                          }`}
                        />
                        <span>{post.saved_by_me ? "Salvo" : "Salvar"}</span>
                        <span className="tabular-nums">({post.saves_count})</span>
                      </button>
                    </div>

                    {/* Gaveta de Comentários da Audiência */}
                    {(commentsOpen || post.comments.length > 0) && (
                      <div className="pt-4 border-t border-[var(--mz-rule)] space-y-3">
                        {post.comments.map((c) => (
                          <div
                            key={c.id}
                            className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start justify-between gap-3"
                          >
                            <div className="space-y-1">
                              <div className="flex items-center gap-2 flex-wrap">
                                <span className="text-xs font-bold text-[var(--mz-text)]">
                                  {c.author_name}
                                </span>
                                {c.author_brand && (
                                  <span className="text-[10px] font-semibold text-[var(--mz-gold-text)]">
                                    · {c.author_brand}
                                  </span>
                                )}
                                <span className="text-[10px] text-[var(--mz-muted)]">
                                  ({c.author_role})
                                </span>
                              </div>
                              <p className="text-xs text-[var(--mz-text)]/90 leading-relaxed">
                                {c.content}
                              </p>
                            </div>
                            {c.can_delete && (
                              <button
                                type="button"
                                onClick={() => handleDeleteComment(post.id, c.id)}
                                className="text-[var(--mz-muted)] hover:text-red-500 transition-colors p-1"
                                title="Excluir comentário"
                              >
                                <Trash2 className="w-3.5 h-3.5" />
                              </button>
                            )}
                          </div>
                        ))}

                        {/* Input para novo comentário */}
                        <div className="flex items-center gap-2 pt-1">
                          <input
                            type="text"
                            value={commentInputs[post.id] || ""}
                            onChange={(e) =>
                              setCommentInputs((prev) => ({
                                ...prev,
                                [post.id]: e.target.value,
                              }))
                            }
                            onKeyDown={(e) => {
                              if (e.key === "Enter") {
                                e.preventDefault();
                                handleAddComment(post.id);
                              }
                            }}
                            placeholder="Participe da discussão com sua visão ou dúvida..."
                            className="flex-1 px-4 py-2.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)]"
                          />
                          <button
                            type="button"
                            onClick={() => handleAddComment(post.id)}
                            disabled={
                              !(commentInputs[post.id] || "").trim() ||
                              submittingCommentId === post.id
                            }
                            className="px-4 py-2.5 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/40 text-xs font-bold hover:bg-[#2A1B10] disabled:opacity-40 transition-all flex items-center gap-1.5"
                          >
                            <Send className="w-3.5 h-3.5" />
                            <span>Enviar</span>
                          </button>
                        </div>
                      </div>
                    )}
                  </article>
                );
              })}
              </div>
            )}
          </div>

          {/* Coluna Lateral Direita: Diretrizes de Curadoria + Atalho Market */}
          <aside className="lg:col-span-4 2xl:col-span-3 space-y-5">
            <div className="p-6 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
              <div className="flex items-center gap-2.5">
                <div className="w-9 h-9 rounded-2xl bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/40 flex items-center justify-center">
                  <Lock className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)] leading-none">
                    Destaques da Comunidade
                  </h3>
                  <p className="text-[11px] text-[var(--mz-muted)] mt-0.5">
                    Conteúdo selecionado e direto ao ponto
                  </p>
                </div>
              </div>

              <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                Para manter a qualidade das discussões, esta área recebe publicações selecionadas pela{" "}
                <strong className="text-[var(--mz-text)]">Equipe Marco Zero</strong> e por{" "}
                <strong className="text-[var(--mz-text)]">Especialistas Convidados</strong>.
              </p>

              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2 text-xs">
                <div className="font-bold text-[var(--mz-text)]">
                  Sua Identidade na Comunidade:
                </div>
                <div className="text-[var(--mz-muted)] flex flex-col gap-0.5">
                  <span>
                    <strong className="text-[var(--mz-text)]">Membro:</strong>{" "}
                    {member?.author_name || "Carregando..."}
                  </span>
                  <span>
                    <strong className="text-[var(--mz-text)]">Marca:</strong>{" "}
                    {member?.brand_name || "—"}
                  </span>
                  <span>
                    <strong className="text-[var(--mz-text)]">Nicho:</strong>{" "}
                    {member?.niche || "—"}
                  </span>
                </div>
              </div>

              <button
                type="button"
                onClick={() => setActiveTab("market")}
                className="w-full py-3 px-4 rounded-2xl bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/40 text-xs font-bold flex items-center justify-between hover:border-[#C7A96F] transition-all"
              >
                <span>Ir para o Market & Networking</span>
                <ArrowUpRight className="w-4 h-4" />
              </button>
            </div>
          </aside>
        </div>
      )}

      {/* =================================================================== */}
      {/* ABA 2: MARKET & NETWORKING (SERVIÇOS, CONTRATAÇÕES & CONEXÕES)     */}
      {/* =================================================================== */}
      {activeTab === "market" && (
        <div className="space-y-8">
          {/* Barra Superior do Market: Filtros, Busca e Botão de Publicar */}
          <div className="p-5 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col lg:flex-row items-stretch lg:items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-2">
              {[
                { id: "all", label: "Todos" },
                { id: "offering", label: "Serviços Oferecidos" },
                { id: "hiring", label: "Contratando" },
                { id: "partnership", label: "Parcerias & Networking" },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setMarketTypeFilter(t.id)}
                  className={`px-3.5 py-2 rounded-full text-xs font-bold transition-all ${
                    marketTypeFilter === t.id
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border border-[var(--mz-rule)]"
                  }`}
                >
                  {t.label}
                </button>
              ))}

              <select
                value={marketCategoryFilter}
                onChange={(e) => setMarketCategoryFilter(e.target.value)}
                className="px-3.5 py-2 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
              >
                {MARKET_CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
              <div className="relative flex-1 sm:w-64">
                <Search className="w-3.5 h-3.5 text-[var(--mz-muted)] absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={marketSearch}
                  onChange={(e) => setMarketSearch(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") fetchMarket();
                  }}
                  placeholder="Buscar serviço, marca ou nicho..."
                  className="w-full pl-9 pr-4 py-2 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)]"
                />
              </div>

              <button
                type="button"
                onClick={() => setShowListingModal(true)}
                className="px-5 py-2.5 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/45 text-xs font-bold flex items-center justify-center gap-2 hover:border-[#C7A96F] transition-all shrink-0"
              >
                <Plus className="w-4 h-4" />
                <span>Publicar Serviço ou Demanda</span>
              </button>
            </div>
          </div>

          {/* Painel de Propostas Recebidas (se houver) */}
          {inquiriesReceived.length > 0 && (
            <div className="p-6 rounded-3xl bg-[var(--mz-surface)] border border-[#C7A96F]/40 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] flex items-center gap-2">
                  <Inbox className="w-5 h-5 text-[var(--mz-gold-text)]" />
                  Propostas & Conexões Recebidas ({inquiriesReceived.length})
                </h3>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {inquiriesReceived.map((inq) => (
                  <div
                    key={inq.id}
                    className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div>
                        <span className="text-xs font-bold text-[var(--mz-text)]">
                          {inq.sender_name}
                        </span>
                        {inq.sender_brand && (
                          <span className="text-xs text-[var(--mz-gold-text)] font-semibold">
                            {" "}
                            · {inq.sender_brand}
                          </span>
                        )}
                      </div>
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                          inq.status === "accepted"
                            ? "bg-emerald-500/15 text-emerald-500"
                            : "bg-[#C7A96F]/20 text-[var(--mz-gold-text)]"
                        }`}
                      >
                        {inq.status === "accepted" ? "Conectado" : "Nova Proposta"}
                      </span>
                    </div>
                    <p className="text-[11px] text-[var(--mz-muted)]">
                      Referente a: <strong className="text-[var(--mz-text)]">{inq.listing_title}</strong>
                    </p>
                    <p className="text-xs text-[var(--mz-text)] leading-relaxed bg-[var(--mz-surface)] p-3 rounded-xl border border-[var(--mz-rule)]">
                      {inq.message}
                    </p>
                    <div className="flex items-center justify-between pt-1 text-[11px]">
                      <span className="text-[var(--mz-muted)]">
                        Contato: <strong className="text-[var(--mz-text)]">{inq.sender_contact || "Não informado"}</strong>
                      </span>
                      {inq.status !== "accepted" && (
                        <button
                          type="button"
                          onClick={() => handleUpdateInquiryStatus(inq.id, "accepted")}
                          className="px-3 py-1 rounded-full bg-[#1C120B] text-[#C7A96F] text-[10px] font-bold"
                        >
                          Aceitar Conexão
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Grid de Oportunidades do Market */}
          {loadingMarket ? (
            <div className="p-12 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center text-xs text-[var(--mz-muted)]">
              Carregando oportunidades do Market Marco Zero...
            </div>
          ) : listings.length === 0 ? (
            <div className="p-12 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center space-y-3">
              <Briefcase className="w-8 h-8 text-[var(--mz-gold-text)] mx-auto" />
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                Inicie o Market da Comunidade
              </h3>
              <p className="text-xs text-[var(--mz-muted)] max-w-md mx-auto leading-relaxed">
                Publique os serviços da sua empresa para que outros membros contratem você, ou publique uma demanda para contratar especialistas validados do Marco Zero.
              </p>
              <button
                type="button"
                onClick={() => setShowListingModal(true)}
                className="px-5 py-2.5 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/45 text-xs font-bold inline-flex items-center gap-2"
              >
                <Plus className="w-4 h-4" />
                <span>Publicar Primeiro Anúncio</span>
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-6">
              {listings.map((item) => {
                const badgeConfig =
                  item.listing_type === "hiring"
                    ? {
                        label: "Contratando Especialista",
                        cls: "bg-amber-500/15 text-amber-500 border-amber-500/30",
                      }
                    : item.listing_type === "partnership"
                    ? {
                        label: "Parceria / Networking",
                        cls: "bg-sky-500/15 text-sky-400 border-sky-500/30",
                      }
                    : {
                        label: "Oferecendo Serviço",
                        cls: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
                      };

                return (
                  <div
                    key={item.id}
                    className="p-6 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] hover:border-[#C7A96F]/50 transition-all flex flex-col justify-between space-y-5"
                  >
                    <div className="space-y-4">
                      {/* Topo: Tipo + Categoria */}
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <span
                          className={`px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider border ${badgeConfig.cls}`}
                        >
                          {badgeConfig.label}
                        </span>
                        <span className="text-[11px] font-semibold text-[var(--mz-muted)]">
                          {item.category}
                        </span>
                      </div>

                      {/* Autor & Marca */}
                      <div className="flex items-center justify-between gap-3 pt-1">
                        <div>
                          <div className="text-sm font-bold text-[var(--mz-text)]">
                            {item.brand_name}
                          </div>
                          <div className="text-xs text-[var(--mz-muted)]">
                            por {item.author_name}{" "}
                            {item.author_niche ? `· ${item.author_niche}` : ""}
                          </div>
                        </div>
                        {item.is_mine && (
                          <button
                            type="button"
                            onClick={() => handleDeleteListing(item.id)}
                            className="p-1.5 text-[var(--mz-muted)] hover:text-red-500 transition-colors"
                            title="Remover anúncio"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>

                      {/* Título & Descrição */}
                      <div className="space-y-2">
                        <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                          {item.title}
                        </h3>
                        <p className="text-xs text-[var(--mz-muted)] leading-relaxed whitespace-pre-line">
                          {item.description}
                        </p>
                      </div>

                      {item.deliverables && (
                        <div className="p-3 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[11px] text-[var(--mz-text)]">
                          <span className="font-bold text-[var(--mz-gold-text)] block mb-0.5">
                            Escopo / Requisitos:
                          </span>
                          {item.deliverables}
                        </div>
                      )}
                    </div>

                    {/* Rodapé do Card: Valor & Ação de Contratação */}
                    <div className="pt-4 border-t border-[var(--mz-rule)] flex items-center justify-between gap-3">
                      <div>
                        <span className="text-[10px] uppercase tracking-wider text-[var(--mz-muted)] block">
                          Condição / Investimento
                        </span>
                        <span className="text-xs font-bold text-[var(--mz-gold-text)]">
                          {item.price_label}
                        </span>
                      </div>

                      <div className="flex items-center gap-2">
                        {item.portfolio_url && (
                          <a
                            href={item.portfolio_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="p-2.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                            title="Ver Portfólio / Site"
                          >
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        )}
                        <button
                          type="button"
                          onClick={() => {
                            setActiveInquiryListing(item);
                            setInquirySuccess(false);
                            setInquiryContact(member?.whatsapp || "");
                          }}
                          className="px-4 py-2 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/45 text-xs font-bold hover:border-[#C7A96F] transition-all"
                        >
                          {item.listing_type === "hiring"
                            ? "Candidatar-se"
                            : "Contratar / Conectar"}
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* =================================================================== */}
      {/* MODAL: PUBLICAR SERVIÇO OU DEMANDA NO MARKET                        */}
      {/* =================================================================== */}
      <AnimatePresence>
        {showListingModal && (
          <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-xs flex items-center justify-center p-4">
            <motion.form
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              onSubmit={handleCreateMarketListing}
              className="w-full max-w-xl rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] p-6 sm:p-8 space-y-4 max-h-[90vh] overflow-y-auto shadow-2xl"
            >
              <div className="flex items-center justify-between border-b border-[var(--mz-rule)] pb-3">
                <div>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Publicar no Market Marco Zero
                  </h3>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Conectando como <strong className="text-[var(--mz-text)]">{member?.author_name}</strong> ({member?.brand_name})
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => setShowListingModal(false)}
                  className="p-1.5 rounded-full text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="grid grid-cols-3 gap-2">
                {[
                  { id: "offering", label: "Oferecer Serviço" },
                  { id: "hiring", label: "Contratar" },
                  { id: "partnership", label: "Parceria / Collab" },
                ].map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setListingType(opt.id as any)}
                    className={`py-2.5 px-3 rounded-xl text-xs font-bold border transition-all ${
                      listingType === opt.id
                        ? "bg-[#1C120B] text-[#C7A96F] border-[#C7A96F]"
                        : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border-[var(--mz-rule)]"
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                    Especialidade / Categoria
                  </label>
                  <select
                    value={listingCategory}
                    onChange={(e) => setListingCategory(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                  >
                    {MARKET_CATEGORIES.filter((c) => c !== "Todas").map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                    Valor / Condição Comercial
                  </label>
                  <input
                    type="text"
                    value={listingPrice}
                    onChange={(e) => setListingPrice(e.target.value)}
                    placeholder="Ex: A partir de R$ 1.500 ou Sob consulta"
                    className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                  />
                </div>
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                  Título da Oferta ou Demanda
                </label>
                <input
                  type="text"
                  required
                  value={listingTitle}
                  onChange={(e) => setListingTitle(e.target.value)}
                  placeholder="Ex: Gestão de Tráfego Pago para Negócios Locais e Especialistas"
                  className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
                />
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                  Descrição Objetiva
                </label>
                <textarea
                  rows={4}
                  required
                  value={listingDesc}
                  onChange={(e) => setListingDesc(e.target.value)}
                  placeholder="Descreva como funciona seu serviço, para quem é indicado ou qual profissional você está buscando contratar..."
                  className="w-full px-4 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                />
              </div>

              <div>
                <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                  Entregáveis / Requisitos (Opcional)
                </label>
                <input
                  type="text"
                  value={listingDeliverables}
                  onChange={(e) => setListingDeliverables(e.target.value)}
                  placeholder="Ex: Setup de campanhas + Relatório semanal + Criativos"
                  className="w-full px-3.5 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                    WhatsApp para Contato Direto
                  </label>
                  <input
                    type="text"
                    value={listingWhatsapp}
                    onChange={(e) => setListingWhatsapp(e.target.value)}
                    placeholder="Ex: (11) 99999-9999"
                    className="w-full px-3.5 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                  />
                </div>
                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                    Link de Portfólio / Site (Opcional)
                  </label>
                  <input
                    type="url"
                    value={listingPortfolio}
                    onChange={(e) => setListingPortfolio(e.target.value)}
                    placeholder="https://..."
                    className="w-full px-3.5 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                  />
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-[var(--mz-rule)]">
                <button
                  type="button"
                  onClick={() => setShowListingModal(false)}
                  className="px-4 py-2 rounded-full text-xs text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={savingListing}
                  className="px-6 py-2.5 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/45 text-xs font-bold hover:border-[#C7A96F]"
                >
                  {savingListing ? "Publicando..." : "Publicar no Market"}
                </button>
              </div>
            </motion.form>
          </div>
        )}
      </AnimatePresence>

      {/* =================================================================== */}
      {/* MODAL: CONECTAR / CONTRATAR MEMBRO                                  */}
      {/* =================================================================== */}
      <AnimatePresence>
        {activeInquiryListing && (
          <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-xs flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              className="w-full max-w-md rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] p-6 space-y-4 shadow-2xl"
            >
              <div className="flex items-center justify-between border-b border-[var(--mz-rule)] pb-3">
                <div>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Conectar com {activeInquiryListing.brand_name}
                  </h3>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Responsável: {activeInquiryListing.author_name}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => setActiveInquiryListing(null)}
                  className="p-1.5 rounded-full text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              {inquirySuccess ? (
                <div className="py-6 text-center space-y-3">
                  <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto" />
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Proposta enviada com sucesso!
                  </h4>
                  <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                    Sua mensagem foi registrada para{" "}
                    <strong className="text-[var(--mz-text)]">
                      {activeInquiryListing.author_name}
                    </strong>
                    .
                  </p>
                  {activeInquiryListing.whatsapp_contact && (
                    <a
                      href={`https://wa.me/55${activeInquiryListing.whatsapp_contact.replace(/\D/g, "")}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-emerald-600 text-white text-xs font-bold"
                    >
                      <span>Chamar também no WhatsApp</span>
                      <ArrowUpRight className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>
              ) : (
                <form onSubmit={handleSendInquiry} className="space-y-4">
                  <div className="p-3 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs">
                    <span className="font-bold text-[var(--mz-text)] block">
                      {activeInquiryListing.title}
                    </span>
                    <span className="text-[var(--mz-gold-text)] text-[11px]">
                      {activeInquiryListing.price_label}
                    </span>
                  </div>

                  <div>
                    <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Sua Mensagem / Demanda
                    </label>
                    <textarea
                      rows={4}
                      required
                      value={inquiryMessage}
                      onChange={(e) => setInquiryMessage(e.target.value)}
                      placeholder="Apresente brevemente sua necessidade, escopo ou proposta de parceria..."
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                    />
                  </div>

                  <div>
                    <label className="block text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Seu WhatsApp ou Contato de Retorno
                    </label>
                    <input
                      type="text"
                      value={inquiryContact}
                      onChange={(e) => setInquiryContact(e.target.value)}
                      placeholder="(11) 99999-9999 ou @seuinstagram"
                      className="w-full px-3.5 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
                    />
                  </div>

                  <div className="flex items-center justify-end gap-2 pt-2">
                    <button
                      type="button"
                      onClick={() => setActiveInquiryListing(null)}
                      className="px-4 py-2 rounded-full text-xs text-[var(--mz-muted)]"
                    >
                      Fechar
                    </button>
                    <button
                      type="submit"
                      disabled={sendingInquiry}
                      className="px-5 py-2.5 rounded-full bg-[#1C120B] text-[#C7A96F] border border-[#C7A96F]/45 text-xs font-bold"
                    >
                      {sendingInquiry ? "Enviando..." : "Enviar Proposta"}
                    </button>
                  </div>
                </form>
              )}
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
