"use client";

import React, { useState, useEffect, useCallback, useMemo } from "react";
import { createPortal } from "react-dom";
import Link from "next/link";
import {
  Bookmark,
  Plus,
  Search,
  Copy,
  Check,
  PenTool,
  Trash2,
  X,
  BookOpen,
  ArrowRight,
  LayoutGrid,
  List,
  ChevronDown,
  RotateCcw,
  Compass,
  Lightbulb,
  Lock,
  Layers,
  ShieldCheck,
  FileText,
  Target,
  Award,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { EmptyState } from "@/components/dashboard/marco-zero/ui";
import { SwipeDossierModal } from "@/components/dashboard/marco-zero/SwipeDossierModal";

interface FrameworkStageItem {
  label: string;
  summary: string;
  elements: string[];
}

interface HookVariationItem {
  angle: string;
  hook: string;
  why_it_works: string;
}

interface AdStageItem {
  number: number;
  stage: string;
  guidance: string;
}

interface ReelsSceneItem {
  scene_number: number;
  timing: string;
  title: string;
  script: string;
}

interface CarouselSlideItem {
  slide_number: number;
  title: string;
  guidance: string;
}

interface EditorialPillarItem {
  number: number;
  name: string;
  description: string;
}

interface TopicBankItem {
  number: number;
  title: string;
  category: string;
  objective: string;
  suggested_format: string;
}

interface Module3Deliverables {
  big_idea?: { label: string; reusable_big_idea: string; content: string; extracted: boolean };
  five_hooks?: { label: string; items: HookVariationItem[]; content: string; extracted: boolean };
  ad_template?: { label: string; stages: AdStageItem[]; content: string; extracted: boolean };
  reels_template?: { label: string; scenes: ReelsSceneItem[]; extracted: boolean };
  carousel_template?: { label: string; slides: CarouselSlideItem[]; content: string; extracted: boolean };
  editorial_line?: { label: string; pillars: EditorialPillarItem[]; content: string; extracted: boolean };
  topic_bank_24?: { label: string; items: TopicBankItem[]; content: string; extracted: boolean };
  offer_engineering?: { label: string; content: string; extracted: boolean };
  guarantee_engineering?: { label: string; content: string; extracted: boolean };
  contemporary_applications?: { label: string; content: string; extracted: boolean };
}

type Mod3SubTabId =
  | "five_hooks"
  | "big_idea"
  | "ad_template"
  | "reels_template"
  | "carousel_template"
  | "editorial_line"
  | "topic_bank_24"
  | "offer_engineering"
  | "guarantee_engineering"
  | "contemporary_applications"
  | "full_text";

interface CuratedSwipeLetter {
  id: string;
  dbId?: number;
  studyId?: number | null;
  studyTitle?: string;
  studyNumber?: number | null;
  letterNumber?: number | null;
  title: string;
  category: string;
  author: string;
  originalProduct?: string;
  sourceFile?: string;
  niche: string;
  productType: string;
  offerType: string;
  awarenessLevel: string;
  framework: string;
  primaryEmotion: string;
  bigIdea: string;
  reusableBigIdea: string;
  hook: string;
  hookVariations: HookVariationItem[];
  uniqueMechanism: string;
  uniqueMechanismType: string;
  bigIdeaType?: string;
  module1Letter: string;
  module2Debriefing: string;
  module3Application: string;
  module3Deliverables: Module3Deliverables;
  frameworkStages: FrameworkStageItem[];
  actionableSteps: string[];
  keyTakeaways: string[];
  targetNiches: string[];
  isLocked: boolean;
  favorite?: boolean;
  isUserSaved?: boolean;
  studyFit?: {
    study_id?: number;
    fit_score_pct: number;
    awareness_label?: string;
    sophistication_stage?: number;
    mechanism?: string;
    recommended_claim_id?: string | null;
    recommended_cep_code?: string | null;
    why_selected: string;
  } | null;
}

function buildStudioMoldHref(item: CuratedSwipeLetter): string {
  const params = new URLSearchParams();
  params.set("letter_id", item.id);
  params.set("pauta", item.title);
  if (item.studyFit?.recommended_claim_id) {
    params.set("claim_id", item.studyFit.recommended_claim_id);
  }
  if (item.studyFit?.recommended_cep_code) {
    params.set("cep_code", item.studyFit.recommended_cep_code);
  }
  return `/dashboard/conteudo?${params.toString()}`;
}

type ModalTabId = "ficha" | "modulo1" | "modulo2" | "modulo3";

function mapApiOrCatalogItem(item: any, idx: number): CuratedSwipeLetter {
  const meta = item.metadata || {};
  const dbNumericId = typeof item.id === "number" ? item.id : Number(String(item.id || "").replace(/\D/g, "")) || idx + 1;
  const mod1 = item.module_1_letter || item.full_text || item.body_text || item.preview_text || "";
  const mod2 = item.module_2_debriefing || item.commented_study || meta.commented_study || "";
  const mod3 = item.module_3_application || item.practical_implementation || meta.practical_implementation || "";

  const rawHooks = item.hook_variations || meta.hook_variations || [];
  const rawStages = item.framework_stages || meta.framework_stages || [];
  const rawSteps = item.actionable_steps || meta.actionable_steps || [];
  const rawTakeaways =
    item.key_takeaways ||
    item.key_lessons ||
    meta.key_lessons ||
    meta.key_takeaways ||
    [];
  const rawTargetNiches = item.target_niches || meta.target_niches || [];

  return {
    id: `db-${dbNumericId}`,
    dbId: dbNumericId,
    studyId: item.study_id ?? meta.study_id ?? null,
    studyTitle: item.study_title || meta.study_title || `Dossiê: ${item.title}`,
    studyNumber: item.study_number ?? meta.study_number ?? item.study_id ?? null,
    letterNumber: item.letter_number ?? meta.letter_number ?? null,
    title: item.title || "Peça do Swipe File",
    category: item.category || "Hall da Fama",
    author:
      item.original_author ||
      item.author ||
      meta.author ||
      meta.original_author ||
      "Acervo Hall da Fama",
    originalProduct:
      item.original_product ||
      meta.original_product ||
      meta.product_name ||
      meta.product_type ||
      "Carta de Vendas Clássica",
    sourceFile: item.source_file || meta.source_file || "",
    niche: item.niche || meta.niche || (rawTargetNiches[0] || "Negócios & Copywriting"),
    productType: item.product_type || meta.product_type || "Carta de Resposta Direta",
    offerType: item.offer_type || meta.offer_type || "Front-End / Core Offer",
    awarenessLevel: item.awareness_level || meta.awareness_level || "Problem Aware / Solution Aware",
    framework: item.framework || meta.framework || "Arquitetura Persuasiva 3 Módulos",
    primaryEmotion: item.primary_emotion || meta.primary_emotion || "Ambição & Clareza Estratégica",
    bigIdea: item.big_idea || meta.big_idea || item.description || item.title,
    reusableBigIdea:
      item.reusable_big_idea ||
      meta.reusable_big_idea ||
      item.big_idea ||
      meta.big_idea ||
      item.description ||
      item.title,
    hook: item.hook || meta.hook || item.big_idea || item.title,
    hookVariations: Array.isArray(rawHooks) ? rawHooks : [],
    uniqueMechanism:
      item.unique_mechanism ||
      meta.unique_mechanism ||
      item.framework ||
      "Mecanismo Persuasivo",
    uniqueMechanismType:
      item.unique_mechanism_type ||
      meta.unique_mechanism_type ||
      "Desmistificação Tática",
    bigIdeaType: item.big_idea_type || meta.big_idea_type || "Oportunidade Oculta",
    module1Letter: mod1,
    module2Debriefing: mod2,
    module3Application: mod3,
    module3Deliverables: item.module_3_deliverables || meta.module_3_deliverables || {},
    frameworkStages: Array.isArray(rawStages) ? rawStages : [],
    actionableSteps: Array.isArray(rawSteps) ? rawSteps : [],
    keyTakeaways: Array.isArray(rawTakeaways) ? rawTakeaways : [],
    targetNiches: Array.isArray(rawTargetNiches) ? rawTargetNiches : [],
    isLocked: Boolean(item.is_locked),
    isUserSaved: item.rights_status === "tenant_saved",
    studyFit: item.study_fit || null,
  };
}

export default function BibliotecaPage() {
  const [mounted, setMounted] = useState(false);
  const [letters, setLetters] = useState<CuratedSwipeLetter[]>([]);
  const [loading, setLoading] = useState(true);

  const [viewMode, setViewMode] = useState<"cards" | "list">("cards");
  const [activeCategory, setActiveCategory] = useState<string>("Todas");
  const [activeMechanism, setActiveMechanism] = useState<string>("Todos os Mecanismos");
  const [activeNicheFilter, setActiveNicheFilter] = useState<string>("Todos os Mercados");
  const [searchQuery, setSearchQuery] = useState("");
  const [onlyFavorites, setOnlyFavorites] = useState(false);

  const [expandedMenu, setExpandedMenu] = useState<null | "category" | "mechanism" | "niche">(null);

  // Estados de Interação e Modal 3 Módulos
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [copiedMod, setCopiedMod] = useState<string | null>(null);
  const [selectedLetter, setSelectedLetter] = useState<CuratedSwipeLetter | null>(null);
  const [modalTab, setModalTab] = useState<ModalTabId>("ficha");
  const [mod3SubTab, setMod3SubTab] = useState<Mod3SubTabId>("five_hooks");
  const [showAddModal, setShowAddModal] = useState(false);
  const [savingNew, setSavingNew] = useState(false);

  // Formulário para Salvar Nova Carta no Modelo de 3 Módulos
  const [newTitle, setNewTitle] = useState("");
  const [newAuthor, setNewAuthor] = useState("");
  const [newCategory, setNewCategory] = useState("Hall da Fama");
  const [newNiche, setNewNiche] = useState("");
  const [newFramework, setNewFramework] = useState("");
  const [newMechanismType, setNewMechanismType] = useState("Desmistificação Tática");
  const [newUniqueMechanism, setNewUniqueMechanism] = useState("");
  const [newBigIdea, setNewBigIdea] = useState("");
  const [newHook, setNewHook] = useState("");
  const [newMod1Letter, setNewMod1Letter] = useState("");
  const [newMod2Debriefing, setNewMod2Debriefing] = useState("");
  const [newMod3Application, setNewMod3Application] = useState("");
  const [newStepsText, setNewStepsText] = useState("");
  const [newTakeawaysText, setNewTakeawaysText] = useState("");

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (selectedLetter || showAddModal) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [selectedLetter, showAddModal]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setSelectedLetter(null);
        setShowAddModal(false);
        setExpandedMenu(null);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  // Carrega as Cartas Curadas em 3 Módulos do PostgreSQL (com fallback para o JSON sincronizado)
  const fetchCuratedLetters = useCallback(async () => {
    setLoading(true);
    let loaded: CuratedSwipeLetter[] = [];

    let favIds = new Set<string>();
    if (typeof window !== "undefined") {
      try {
        const rawFav = localStorage.getItem("marco_zero_curated_favs_v1");
        if (rawFav) favIds = new Set(JSON.parse(rawFav));
      } catch {
        // ignore
      }
    }

    try {
      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
          : null;
      const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

      const apiRes = await fetch(`${API_URL}/api/library/items?curated_only=true&limit=500`, {
        headers,
      });
      if (apiRes.ok) {
        const json = await apiRes.json();
        if (Array.isArray(json.items) && json.items.length > 0) {
          loaded = json.items.map((it: any, idx: number) => {
            const mapped = mapApiOrCatalogItem(it, idx);
            return { ...mapped, favorite: favIds.has(mapped.id) };
          });
        }
      }
    } catch {
      // fallback offline
    }

    if (loaded.length === 0) {
      try {
        const res = await fetch("/data/swipefile_catalog.json");
        if (res.ok) {
          const rawJson = await res.json();
          if (Array.isArray(rawJson)) {
            loaded = rawJson.map((it: any, idx: number) => {
              const mapped = mapApiOrCatalogItem(it, idx);
              return { ...mapped, favorite: favIds.has(mapped.id) };
            });
          }
        }
      } catch {
        // ignore
      }
    }

    setLetters(loaded);
    setLoading(false);
  }, [API_URL]);

  useEffect(() => {
    fetchCuratedLetters();
  }, [fetchCuratedLetters]);

  const toggleFavorite = (id: string) => {
    setLetters((prev) => {
      const next = prev.map((it) => (it.id === id ? { ...it, favorite: !it.favorite } : it));
      if (typeof window !== "undefined") {
        const favs = next.filter((x) => x.favorite).map((x) => x.id);
        localStorage.setItem("marco_zero_curated_favs_v1", JSON.stringify(favs));
      }
      return next;
    });
  };

  const handleCopyText = (key: string, text: string) => {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(text);
      setCopiedId(key);
      setTimeout(() => setCopiedId(null), 1800);
    }
  };

  // Salva nova carta seguindo o modelo de 3 Módulos direto no banco via POST /api/library/items
  const handleCreateCuratedLetter = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim() || !newMod1Letter.trim()) return;
    setSavingNew(true);

    const stepsList = newStepsText
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);
    const takeawaysList = newTakeawaysText
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);

    try {
      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
          : null;
      const res = await fetch(`${API_URL}/api/library/items`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          title: newTitle.trim(),
          original_author: newAuthor.trim() || "Curadoria Marco Zero",
          category: newCategory.trim() || "Hall da Fama",
          item_type: "letter",
          niche: newNiche.trim() || "Negócios & Copywriting",
          framework: newFramework.trim() || "Arquitetura Persuasiva 3 Módulos",
          unique_mechanism_type: newMechanismType,
          unique_mechanism: newUniqueMechanism.trim() || newFramework.trim(),
          big_idea: newBigIdea.trim() || newTitle.trim(),
          hook: newHook.trim() || newBigIdea.trim() || newTitle.trim(),
          body_text: newMod1Letter.trim(),
          study_text: newMod2Debriefing.trim() || newBigIdea.trim(),
          practical_implementation: newMod3Application.trim() || newHook.trim(),
          actionable_steps: stepsList,
          key_takeaways: takeawaysList,
          target_niches: newNiche.trim() ? [newNiche.trim()] : [],
          is_global_curated: true,
        }),
      });

      if (res.ok) {
        await fetchCuratedLetters();
        setShowAddModal(false);
        setNewTitle("");
        setNewAuthor("");
        setNewNiche("");
        setNewFramework("");
        setNewUniqueMechanism("");
        setNewBigIdea("");
        setNewHook("");
        setNewMod1Letter("");
        setNewMod2Debriefing("");
        setNewMod3Application("");
        setNewStepsText("");
        setNewTakeawaysText("");
      }
    } finally {
      setSavingNew(false);
    }
  };

  // Categorias, Mecanismos e Mercados dinâmicos extraídos das cartas curadas reais
  const categoryCounts = useMemo(() => {
    const counts: Record<string, number> = { Todas: letters.length };
    letters.forEach((l) => {
      const cat = l.category || "Hall da Fama";
      counts[cat] = (counts[cat] || 0) + 1;
    });
    return counts;
  }, [letters]);

  const mechanismCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    letters.forEach((l) => {
      const m = l.uniqueMechanismType || "Desmistificação Tática";
      counts[m] = (counts[m] || 0) + 1;
    });
    return counts;
  }, [letters]);

  const nicheCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    letters.forEach((l) => {
      const primary = (l.niche || "").split("/")[0].trim() || "Negócios";
      counts[primary] = (counts[primary] || 0) + 1;
    });
    return counts;
  }, [letters]);

  const favoritesCount = useMemo(
    () => letters.filter((l) => l.favorite).length,
    [letters]
  );

  const filtered = useMemo(() => {
    return letters.filter((item) => {
      if (activeCategory !== "Todas" && item.category !== activeCategory) {
        return false;
      }
      if (
        activeMechanism !== "Todos os Mecanismos" &&
        item.uniqueMechanismType !== activeMechanism
      ) {
        return false;
      }
      if (activeNicheFilter !== "Todos os Mercados") {
        const matchPrimary = (item.niche || "").toLowerCase().includes(activeNicheFilter.toLowerCase());
        const matchTargets = item.targetNiches.some((tn) =>
          tn.toLowerCase().includes(activeNicheFilter.toLowerCase())
        );
        if (!matchPrimary && !matchTargets) return false;
      }
      if (onlyFavorites && !item.favorite) return false;

      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const hay = [
          item.title,
          item.author,
          item.category,
          item.niche,
          item.framework,
          item.bigIdea,
          item.reusableBigIdea,
          item.hook,
          item.uniqueMechanism,
          item.uniqueMechanismType,
          ...item.targetNiches,
        ]
          .join(" ")
          .toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [
    letters,
    activeCategory,
    activeMechanism,
    activeNicheFilter,
    onlyFavorites,
    searchQuery,
  ]);

  return (
    <div className="space-y-6 pb-20">
      {/* =====================================================================
          CABEÇALHO DA BIBLIOTECA DE REFERÊNCIAS
          ===================================================================== */}
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-4 pb-4 border-b border-[var(--mz-rule)]">
        <div className="space-y-1.5 max-w-2xl">
          <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            Biblioteca & Swipe File
          </h1>
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed">
            Modelos do Swipe File com texto original, análise prática, ideias de abertura e estruturas prontas para moldagem no Estúdio.
          </p>
        </div>

        <div className="flex items-center gap-2.5 shrink-0">
          <Link
            href="/dashboard/conteudo"
            className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5"
          >
            <PenTool className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            <span>Ir para o Estúdio</span>
          </Link>
        </div>
      </header>

      {/* =====================================================================
          BARRA DE FILTROS DINÂMICOS
          ===================================================================== */}
      <div className="space-y-3 relative z-20">
        <div className="flex flex-wrap lg:flex-nowrap items-center gap-2 sm:gap-2.5 w-full">
          <div className="flex items-center gap-2 shrink-0 flex-wrap">
            {/* BOTÃO 1: COLEÇÃO */}
            <button
              type="button"
              onClick={() =>
                setExpandedMenu((prev) => (prev === "category" ? null : "category"))
              }
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap ${
                expandedMenu === "category" || activeCategory !== "Todas"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <Bookmark className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
              <span>{activeCategory === "Todas" ? "Coleções" : activeCategory}</span>
              <span className="text-[10px] px-1.5 py-0.2 rounded-full font-bold bg-black/15 text-current">
                {categoryCounts[activeCategory] ?? letters.length}
              </span>
              <ChevronDown
                className={`w-3 h-3 transition-transform ${
                  expandedMenu === "category" ? "rotate-180" : ""
                }`}
              />
            </button>

            {/* BOTÃO 2: TIPO DE ABORDAGEM */}
            <button
              type="button"
              onClick={() =>
                setExpandedMenu((prev) => (prev === "mechanism" ? null : "mechanism"))
              }
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap ${
                expandedMenu === "mechanism" || activeMechanism !== "Todos os Mecanismos"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <Compass className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
              <span>
                {activeMechanism === "Todos os Mecanismos"
                  ? "Abordagem"
                  : activeMechanism}
              </span>
              <ChevronDown
                className={`w-3 h-3 transition-transform ${
                  expandedMenu === "mechanism" ? "rotate-180" : ""
                }`}
              />
            </button>

            {/* BOTÃO 3: ÁREA DE ATUAÇÃO */}
            <button
              type="button"
              onClick={() =>
                setExpandedMenu((prev) => (prev === "niche" ? null : "niche"))
              }
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap ${
                expandedMenu === "niche" || activeNicheFilter !== "Todos os Mercados"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <Target className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
              <span>
                {activeNicheFilter === "Todos os Mercados"
                  ? "Áreas e Segmentos"
                  : activeNicheFilter}
              </span>
              <ChevronDown
                className={`w-3 h-3 transition-transform ${
                  expandedMenu === "niche" ? "rotate-180" : ""
                }`}
              />
            </button>

            {/* BOTÃO FAVORITOS */}
            <button
              type="button"
              onClick={() => setOnlyFavorites(!onlyFavorites)}
              className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap ${
                onlyFavorites
                  ? "bg-[var(--mz-gold)] text-[#090909] border-[var(--mz-gold)] font-bold"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <Bookmark
                className={`w-3.5 h-3.5 ${
                  onlyFavorites ? "fill-[#090909] text-[#090909]" : "text-[var(--mz-gold-text)]"
                }`}
              />
              <span>Favoritos</span>
              {favoritesCount > 0 && (
                <span className="text-[10px] px-1.5 py-0.2 rounded-full bg-black/10 font-bold">
                  {favoritesCount}
                </span>
              )}
            </button>
          </div>

          {/* BUSCA TEXTUAL */}
          <div className="relative flex-1 min-w-[200px] w-full">
            <Search className="w-3.5 h-3.5 text-[var(--mz-muted)] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Buscar por título, autor, ideia principal, abordagem ou segmento..."
              className="w-full rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] pl-9 pr-8 py-2 text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)]"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          {/* ADICIONAR MODELO + MODO CARDS/LISTA */}
          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={() => setShowAddModal(true)}
              className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-bold uppercase tracking-wider cursor-pointer shrink-0"
            >
              <Plus className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
              <span>Novo Modelo</span>
            </button>

            <div className="inline-flex items-center p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] shrink-0">
              <button
                type="button"
                onClick={() => setViewMode("cards")}
                className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                  viewMode === "cards"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                <LayoutGrid className="w-3.5 h-3.5" />
                {viewMode === "cards" && <span>Cards</span>}
              </button>
              <button
                type="button"
                onClick={() => setViewMode("list")}
                className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                  viewMode === "list"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                <List className="w-3.5 h-3.5" />
                {viewMode === "list" && <span>Lista</span>}
              </button>
            </div>

            {(activeCategory !== "Todas" ||
              activeMechanism !== "Todos os Mecanismos" ||
              activeNicheFilter !== "Todos os Mercados" ||
              onlyFavorites ||
              searchQuery.trim().length > 0) && (
              <button
                type="button"
                onClick={() => {
                  setActiveCategory("Todas");
                  setActiveMechanism("Todos os Mecanismos");
                  setActiveNicheFilter("Todos os Mercados");
                  setOnlyFavorites(false);
                  setSearchQuery("");
                  setExpandedMenu(null);
                }}
                className="inline-flex items-center gap-1 px-2.5 py-2 rounded-full text-[11px] font-semibold text-[var(--mz-muted)] hover:text-[var(--mz-text)] bg-[var(--mz-subtle)] border border-[var(--mz-rule)] cursor-pointer"
              >
                <RotateCcw className="w-3 h-3" />
                <span>Limpar</span>
              </button>
            )}
          </div>
        </div>

        {/* FAIXAS EXPANSÍVEIS DE FILTRO */}
        <AnimatePresence>
          {expandedMenu && (
            <motion.div
              initial={{ opacity: 0, height: 0, y: -4 }}
              animate={{ opacity: 1, height: "auto", y: 0 }}
              exit={{ opacity: 0, height: 0, y: -4 }}
              className="overflow-hidden border-t border-[var(--mz-rule-subtle)] pt-2.5 pb-1"
            >
              {expandedMenu === "category" && (
                <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar py-1">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] shrink-0 mr-1">
                    Coleções Curadas:
                  </span>
                  {Object.entries(categoryCounts).map(([cat, count]) => (
                    <button
                      key={cat}
                      type="button"
                      onClick={() => setActiveCategory(cat)}
                      className={`px-3 py-1 rounded-full text-xs font-semibold transition-all cursor-pointer whitespace-nowrap shrink-0 ${
                        activeCategory === cat
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      {cat} ({count})
                    </button>
                  ))}
                </div>
              )}

              {expandedMenu === "mechanism" && (
                <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar py-1">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] shrink-0 mr-1">
                    Mecanismos Persuasivos:
                  </span>
                  <button
                    type="button"
                    onClick={() => setActiveMechanism("Todos os Mecanismos")}
                    className={`px-3 py-1 rounded-full text-xs font-semibold cursor-pointer whitespace-nowrap ${
                      activeMechanism === "Todos os Mecanismos"
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                        : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                    }`}
                  >
                    Todos ({letters.length})
                  </button>
                  {Object.entries(mechanismCounts).map(([mech, count]) => (
                    <button
                      key={mech}
                      type="button"
                      onClick={() => setActiveMechanism(mech)}
                      className={`px-3 py-1 rounded-full text-xs font-semibold cursor-pointer whitespace-nowrap ${
                        activeMechanism === mech
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      {mech} ({count})
                    </button>
                  ))}
                </div>
              )}

              {expandedMenu === "niche" && (
                <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar py-1">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] shrink-0 mr-1">
                    Mercados:
                  </span>
                  <button
                    type="button"
                    onClick={() => setActiveNicheFilter("Todos os Mercados")}
                    className={`px-3 py-1 rounded-full text-xs font-semibold cursor-pointer whitespace-nowrap ${
                      activeNicheFilter === "Todos os Mercados"
                        ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                        : "bg-[var(--mz-subtle)] text-[var(--mz-muted)]"
                    }`}
                  >
                    Todos ({letters.length})
                  </button>
                  {Object.entries(nicheCounts).map(([nName, count]) => (
                    <button
                      key={nName}
                      type="button"
                      onClick={() => setActiveNicheFilter(nName)}
                      className={`px-3 py-1 rounded-full text-xs font-semibold cursor-pointer whitespace-nowrap ${
                        activeNicheFilter === nName
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      {nName} ({count})
                    </button>
                  ))}
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* =====================================================================
          GRID DE CARTAS CURADAS EM 3 MÓDULOS
          ===================================================================== */}
      {loading ? (
        <div className="py-20 text-center text-xs text-[var(--mz-muted)] animate-pulse">
          Carregando Dossiês do Swipe File...
        </div>
      ) : filtered.length === 0 ? (
        <div className="p-12 text-center rounded-2xl border border-[var(--mz-rule)]">
          <EmptyState
            icon={Bookmark}
            title="Nenhuma peça encontrada no Swipe File para este filtro"
            description="Limpe os filtros ativos para visualizar todos os dossiês em 3 módulos."
            action={
              <button
                type="button"
                onClick={() => {
                  setActiveCategory("Todas");
                  setActiveMechanism("Todos os Mecanismos");
                  setActiveNicheFilter("Todos os Mercados");
                  setSearchQuery("");
                  setOnlyFavorites(false);
                }}
                className="mz-btn-secondary px-5 py-2.5 text-xs font-semibold cursor-pointer"
              >
                Limpar Filtros
              </button>
            }
          />
        </div>
      ) : viewMode === "cards" ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 min-[1900px]:grid-cols-5 min-[2300px]:grid-cols-6 gap-5">
          {filtered.map((item) => (
            <div
              key={item.id}
              onClick={() => {
                setSelectedLetter(item);
                setModalTab("ficha");
              }}
              className="mz-stage p-5 sm:p-6 flex flex-col justify-between hover:border-[var(--mz-gold)]/60 hover:shadow-xl transition-all duration-300 group cursor-pointer"
            >
              <div>
                {/* Topo: Estudo # + Categoria + Favorito */}
                <div className="flex items-start justify-between gap-2 mb-3">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    {item.studyNumber && (
                      <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[9.5px] font-bold uppercase tracking-wider">
                        Estudo #{item.studyNumber}
                        {item.letterNumber ? ` · #${item.letterNumber}` : ""}
                      </span>
                    )}
                    <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[10px] font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                      {item.category}
                    </span>
                    {item.isLocked && (
                      <span className="px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-500 border border-amber-500/25 text-[9px] font-bold uppercase inline-flex items-center gap-1">
                        <Lock className="w-2.5 h-2.5" /> Consultoria
                      </span>
                    )}
                    {item.studyFit && (
                      <span
                        title={item.studyFit.why_selected}
                        className="px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 text-[9.5px] font-bold inline-flex items-center gap-1"
                      >
                        <ShieldCheck className="w-3 h-3" /> Fit {item.studyFit.fit_score_pct}% com seu estudo
                      </span>
                    )}
                  </div>

                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleFavorite(item.id);
                    }}
                    className="p-1 rounded-full text-[var(--mz-muted)] hover:text-[var(--mz-gold)] transition-colors cursor-pointer shrink-0"
                  >
                    <Bookmark
                      className={`w-4 h-4 ${
                        item.favorite ? "fill-[var(--mz-gold)] text-[var(--mz-gold)]" : ""
                      }`}
                    />
                  </button>
                </div>

                {/* Título & Autor */}
                <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] transition-colors leading-snug line-clamp-2">
                  {item.title}
                </h3>
                <p className="text-[11px] font-semibold text-[var(--mz-muted)] mt-1 truncate">
                  {item.author} · <span className="text-[var(--mz-gold-text)]">{item.niche}</span>
                </p>

                {/* Ideia Principal */}
                <blockquote className="font-abhaya text-base italic text-[var(--mz-text)] leading-snug my-3.5 p-3 rounded-xl bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-gold)] line-clamp-3">
                  &ldquo;{item.reusableBigIdea || item.bigIdea}&rdquo;
                </blockquote>

                {/* Abordagem & Estrutura */}
                <div className="space-y-1.5 mb-3">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="px-2 py-0.5 rounded-md bg-[var(--mz-gold)]/12 text-[9.5px] font-bold text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/30">
                      Abordagem: {item.uniqueMechanismType}
                    </span>
                  </div>
                  <p className="text-xs text-[var(--mz-muted)] line-clamp-2 leading-relaxed">
                    <strong className="text-[var(--mz-text)]">Estrutura:</strong> {item.framework}
                  </p>
                  {item.studyFit?.why_selected && (
                    <p className="text-[11px] text-emerald-400/90 line-clamp-2 leading-snug pt-0.5">
                      {item.studyFit.why_selected}
                    </p>
                  )}
                </div>

                {/* Indicadores dos 3 Módulos Presentes */}
                <div className="flex flex-wrap items-center gap-1.5 pt-1">
                  <span className="px-2 py-0.5 rounded-md bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[9px] font-bold text-[var(--mz-text)]">
                    M1 · Texto
                  </span>
                  <span className="px-2 py-0.5 rounded-md bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[9px] font-bold text-[var(--mz-gold-text)]">
                    M2 · Análise
                  </span>
                  <span className="px-2 py-0.5 rounded-md bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[9px] font-bold text-[var(--mz-gold-text)]">
                    M3 · {item.hookVariations.length || 5} Aberturas e Modelos
                  </span>
                </div>
              </div>

              {/* Rodapé do Card */}
              <div
                className="flex items-center justify-between gap-2 pt-4 mt-4 border-t border-[var(--mz-rule-subtle)]"
                onClick={(e) => e.stopPropagation()}
              >
                <button
                  type="button"
                  onClick={() => {
                    setSelectedLetter(item);
                    setModalTab("modulo3");
                  }}
                  className="mz-btn-secondary inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold cursor-pointer"
                >
                  <Layers className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                  <span>Ver Detalhes</span>
                </button>

                <Link
                  href={buildStudioMoldHref(item)}
                  className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-bold"
                >
                  <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                  <span>Usar no Estúdio</span>
                </Link>
              </div>
            </div>
          ))}
        </div>
      ) : (
        /* MODO LISTA */
        <div className="mz-stage p-6 sm:p-8">
          <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
            {filtered.map((item, idx) => (
              <article
                key={item.id}
                onClick={() => {
                  setSelectedLetter(item);
                  setModalTab("ficha");
                }}
                className="py-5 px-3 grid grid-cols-1 lg:grid-cols-12 gap-5 items-start mz-row-hover group cursor-pointer"
              >
                <div className="lg:col-span-4 flex items-start gap-3.5">
                  <span className="w-7 h-7 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] font-mono font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                    {item.studyNumber || idx + 1}
                  </span>
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                        {item.category}
                      </span>
                      <span className="text-[10px] text-[var(--mz-muted)]">• {item.author}</span>
                    </div>
                    <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-1 leading-snug group-hover:text-[var(--mz-gold-text)]">
                      {item.title}
                    </h3>
                    <div className="flex items-center gap-1.5 mt-2 flex-wrap">
                      <span className="px-2 py-0.5 rounded-md bg-[var(--mz-gold)]/10 text-[9px] font-bold text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/30">
                        {item.uniqueMechanismType}
                      </span>
                      <span className="px-2 py-0.5 rounded-md bg-[var(--mz-subtle)] text-[9px] font-bold text-[var(--mz-text)]">
                        M1 + M2 + M3
                      </span>
                    </div>
                  </div>
                </div>

                <div className="lg:col-span-5 lg:border-l lg:border-[var(--mz-rule)] lg:pl-6 space-y-1.5">
                  <blockquote className="font-abhaya text-lg text-[var(--mz-text)] italic leading-snug">
                    &ldquo;{item.reusableBigIdea || item.bigIdea}&rdquo;
                  </blockquote>
                  <p className="text-xs text-[var(--mz-muted)] line-clamp-2">
                    {item.framework}
                  </p>
                </div>

                <div
                  className="lg:col-span-3 flex items-center justify-end gap-2"
                  onClick={(e) => e.stopPropagation()}
                >
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedLetter(item);
                      setModalTab("modulo3");
                    }}
                    className="mz-btn-secondary px-3 py-2 text-xs font-semibold cursor-pointer"
                  >
                    3 Módulos
                  </button>
                  <Link
                    href={buildStudioMoldHref(item)}
                    className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-bold"
                  >
                    <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                    <span>Estúdio</span>
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </div>
      )}

      {/* MODAL AMPLO EM 2 COLUNAS DO SWIPE FILE */}
      {mounted && selectedLetter && (
        <SwipeDossierModal
          letter={selectedLetter}
          initialTab={modalTab}
          onClose={() => setSelectedLetter(null)}
        />
      )}

      {/* =====================================================================
          MODAL: SALVAR NOVA CARTA CURADA NO MODELO DE 3 MÓDULOS (POSTGRESQL)
          ===================================================================== */}
      {mounted &&
        showAddModal &&
        createPortal(
          <div
            className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/75 backdrop-blur-md"
            onClick={() => setShowAddModal(false)}
          >
            <div
              onClick={(e) => e.stopPropagation()}
              className="w-full max-w-3xl rounded-3xl bg-[var(--mz-surface-solid)] border border-[var(--mz-gold)]/40 p-6 sm:p-8 space-y-5 shadow-2xl max-h-[92vh] overflow-y-auto custom-scrollbar"
            >
              <div className="flex items-center justify-between border-b border-[var(--mz-rule)] pb-4">
                <div>
                  <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                    PADRÃO OFICIAL DE ATUALIZAÇÃO DE CARTAS
                  </span>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
                    Cadastrar no Swipe File (3 Módulos)
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="w-8 h-8 rounded-full bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <form onSubmit={handleCreateCuratedLetter} className="space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Título da Carta / Campanha *
                    </label>
                    <input
                      type="text"
                      required
                      value={newTitle}
                      onChange={(e) => setNewTitle(e.target.value)}
                      placeholder="Ex: Empiricus: Os Cinco Segredos Financeiros..."
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2.5 text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                    />
                  </div>
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Autor / Publicação Original
                    </label>
                    <input
                      type="text"
                      value={newAuthor}
                      onChange={(e) => setNewAuthor(e.target.value)}
                      placeholder="Ex: Eugene Schwartz / Martin Conroy / Felipe Miranda"
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2.5 text-xs text-[var(--mz-text)] focus:outline-none focus:border-[var(--mz-gold)]"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Coleção / Categoria
                    </label>
                    <input
                      type="text"
                      value={newCategory}
                      onChange={(e) => setNewCategory(e.target.value)}
                      placeholder="Hall da Fama"
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Nicho / Mercado
                    </label>
                    <input
                      type="text"
                      value={newNiche}
                      onChange={(e) => setNewNiche(e.target.value)}
                      placeholder="Ex: Finanças / Saúde / B2B"
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Tipo de Mecanismo
                    </label>
                    <input
                      type="text"
                      value={newMechanismType}
                      onChange={(e) => setNewMechanismType(e.target.value)}
                      placeholder="Ex: Bifurcação de Destinos"
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-3.5 py-2 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Big Idea Central &amp; Reutilizável
                    </label>
                    <textarea
                      rows={2}
                      value={newBigIdea}
                      onChange={(e) => setNewBigIdea(e.target.value)}
                      placeholder="A grande ideia central que move a carta..."
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Framework &amp; Mecanismo Único
                    </label>
                    <textarea
                      rows={2}
                      value={newFramework}
                      onChange={(e) => {
                        setNewFramework(e.target.value);
                        setNewUniqueMechanism(e.target.value);
                      }}
                      placeholder="Ex: Analogia Inicial + Baixo Esforço + Prova Matemática + Escalonamento"
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                </div>

                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    MÓDULO 1 — Transcrição Integral da Carta Original *
                  </label>
                  <textarea
                    required
                    rows={4}
                    value={newMod1Letter}
                    onChange={(e) => setNewMod1Letter(e.target.value)}
                    placeholder="Cole aqui o texto integral da carta (Módulo 1)..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                  />
                </div>

                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    MÓDULO 2 — Debriefing Estratégico &amp; Auditoria das Teses
                  </label>
                  <textarea
                    rows={4}
                    value={newMod2Debriefing}
                    onChange={(e) => setNewMod2Debriefing(e.target.value)}
                    placeholder="Cole aqui o Módulo 2 (Identificação, arquitetura persuasiva, tabelas e auditoria)..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                  />
                </div>

                <div>
                  <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mb-1">
                    MÓDULO 3 — Ganchos, Templates Reutilizáveis, Linha Editorial &amp; Aplicação
                  </label>
                  <textarea
                    rows={4}
                    value={newMod3Application}
                    onChange={(e) => setNewMod3Application(e.target.value)}
                    placeholder="Cole aqui o Módulo 3 (Big Idea reutilizável, 5 variações de gancho, templates, oferta e garantia)..."
                    className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                  />
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Passos de Implementação (1 por linha)
                    </label>
                    <textarea
                      rows={3}
                      value={newStepsText}
                      onChange={(e) => setNewStepsText(e.target.value)}
                      placeholder={"Passo 1: ...\nPasso 2: ..."}
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mb-1">
                      Principais Aprendizados (1 por linha)
                    </label>
                    <textarea
                      rows={3}
                      value={newTakeawaysText}
                      onChange={(e) => setNewTakeawaysText(e.target.value)}
                      placeholder={"Lição 1: ...\nLição 2: ..."}
                      className="w-full rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-3 text-xs text-[var(--mz-text)]"
                    />
                  </div>
                </div>

                <div className="flex items-center justify-end gap-3 pt-3 border-t border-[var(--mz-rule)]">
                  <button
                    type="button"
                    onClick={() => setShowAddModal(false)}
                    className="mz-btn-secondary px-4 py-2 text-xs font-semibold cursor-pointer"
                  >
                    Cancelar
                  </button>
                  <button
                    type="submit"
                    disabled={savingNew}
                    className="mz-btn-primary px-5 py-2.5 text-xs font-bold uppercase tracking-wider cursor-pointer disabled:opacity-50"
                  >
                    {savingNew ? "Salvando no Banco..." : "Salvar Dossiê em 3 Módulos"}
                  </button>
                </div>
              </form>
            </div>
          </div>,
          document.body
        )}
    </div>
  );
}
