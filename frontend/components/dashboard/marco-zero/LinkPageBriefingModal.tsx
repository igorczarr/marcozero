"use client";

import { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  X,
  Globe,
  Clock,
  Send,
  Upload,
  Link2,
  FileText,
  Palette,
  Paperclip,
  ExternalLink,
  Loader2,
  Check,
} from "lucide-react";
import { API_URL, apiFetch } from "./api";
import type { UploadedBrandAsset } from "./types";

interface LinkPageBriefingModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (msg: string) => void;
  initialData?: {
    typography?: string;
    colors?: string;
    logo_url?: string;
    photos_url?: string;
    links?: string[];
    headline?: string;
    bio?: string;
    whatsapp?: string;
    whatsapp_message?: string;
    notes?: string;
  };
  existingAssets?: UploadedBrandAsset[];
}

export function LinkPageBriefingModal({
  isOpen,
  onClose,
  onSuccess,
  initialData,
  existingAssets = [],
}: LinkPageBriefingModalProps) {
  const [submitting, setSubmitting] = useState(false);
  const [uploadingType, setUploadingType] = useState<string | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [assets, setAssets] = useState<UploadedBrandAsset[]>(existingAssets);

  const logoInputRef = useRef<HTMLInputElement | null>(null);
  const fontInputRef = useRef<HTMLInputElement | null>(null);
  const photoInputRef = useRef<HTMLInputElement | null>(null);

  const [formData, setFormData] = useState({
    typography:
      initialData?.typography ||
      "Clássica e Editorial (Abhaya Libre + Montserrat)",
    colors:
      initialData?.colors ||
      "Branco Marfim (#F0EBE1), Dourado (#C7A96F) e Marrom (#3E2B1E)",
    logo_url: initialData?.logo_url || "",
    photos_url: initialData?.photos_url || "",
    whatsapp: initialData?.whatsapp || "",
    whatsapp_message:
      initialData?.whatsapp_message ||
      "Olá! Vim pela sua página oficial e gostaria de agendar um atendimento.",
    links:
      initialData?.links && initialData.links.length > 0
        ? initialData.links.join("\n")
        : "Agendamento de Atendimento\nPortfólio & Resultados\nCatálogo de Serviços",
    headline: initialData?.headline || "",
    bio: initialData?.bio || "",
    notes: initialData?.notes || "",
  });

  useEffect(() => {
    if (isOpen) {
      setAssets(existingAssets);
      setFormData((prev) => ({
        ...prev,
        typography: initialData?.typography || prev.typography,
        colors: initialData?.colors || prev.colors,
        logo_url: initialData?.logo_url || prev.logo_url,
        photos_url: initialData?.photos_url || prev.photos_url,
        whatsapp: initialData?.whatsapp || prev.whatsapp,
        whatsapp_message:
          initialData?.whatsapp_message || prev.whatsapp_message,
        links:
          initialData?.links && initialData.links.length > 0
            ? initialData.links.join("\n")
            : prev.links,
        headline: initialData?.headline || prev.headline,
        bio: initialData?.bio || prev.bio,
        notes: initialData?.notes || prev.notes,
      }));
    }
  }, [isOpen, initialData, existingAssets]);

  if (!isOpen) return null;

  const handleFileUpload = async (
    files: FileList | null,
    assetType: "logo" | "typography" | "photo",
  ) => {
    if (!files || files.length === 0) return;
    setUploadingType(assetType);
    setUploadError(null);

    const token =
      typeof window !== "undefined"
        ? sessionStorage.getItem("orion_token") ||
          localStorage.getItem("orion_token")
        : null;

    try {
      const newlyUploaded: UploadedBrandAsset[] = [];
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const fd = new FormData();
        fd.append("file", file);
        fd.append("asset_type", assetType);
        fd.append("rights_authorized", "true");

        const res = await fetch(
          `${API_URL}/api/client-portal/briefing/upload-asset`,
          {
            method: "POST",
            headers: token ? { Authorization: `Bearer ${token}` } : {},
            body: fd,
          },
        );

        const body = await res.json().catch(() => null);
        if (!res.ok) {
          throw new Error(body?.detail || `Falha no envio de ${file.name}`);
        }

        newlyUploaded.push({
          id: body.asset_id,
          asset_type: body.asset_type,
          filename: body.filename,
          size_bytes: body.size_bytes,
          url: body.url,
          created_at: new Date().toISOString(),
        });
      }
      setAssets((prev) => [...newlyUploaded, ...prev]);
    } catch (err) {
      setUploadError((err as Error).message || "Erro ao anexar arquivo.");
    } finally {
      setUploadingType(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await apiFetch("/api/business-memory/linkpage-briefing", {
        method: "POST",
        body: JSON.stringify({
          typography: formData.typography,
          colors: formData.colors,
          whatsapp: formData.whatsapp,
          whatsapp_message: formData.whatsapp_message,
          headline: formData.headline,
          bio: formData.bio,
          links: formData.links
            .split("\n")
            .map((s) => s.trim())
            .filter(Boolean),
          logo_url: formData.logo_url,
          photos_url: formData.photos_url,
          notes: formData.notes,
        }),
      });

      onSuccess(
        "Briefing e materiais anexados com sucesso! Sua Link Page entrou em produção individual (prazo de entrega: 5 dias úteis).",
      );
      onClose();
    } catch (err) {
      setUploadError(
        (err as Error).message || "Erro ao salvar briefing da Link Page.",
      );
    } finally {
      setSubmitting(false);
    }
  };

  const SLA_STEPS = [
    {
      day: "Dia 01",
      title: "Triagem & Ativos",
      desc: "Recebimento de logo, fotos e tipografia",
    },
    {
      day: "Dia 02",
      title: "Copy & Estrutura",
      desc: "Redação persuasiva e arquitetura de links",
    },
    {
      day: "Dia 03",
      title: "Design e Código",
      desc: "Criação sob medida pela nossa equipe",
    },
    {
      day: "Dia 04",
      title: "Homologação QA",
      desc: "Testes de velocidade, mobile e rastreio",
    },
    {
      day: "Dia 05",
      title: "Publicação Oficial",
      desc: "Subdomínio ativo e pronto para tráfego",
    },
  ];

  const formatBytes = (bytes: number) => {
    if (!bytes) return "0 KB";
    const kb = bytes / 1024;
    return kb > 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${Math.round(kb)} KB`;
  };

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="fixed inset-0 bg-[#3E2B1E]/60 backdrop-blur-md"
        />

        <motion.div
          initial={{ opacity: 0, scale: 0.96, y: 16 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.96, y: 16 }}
          transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
          className="relative z-10 w-full max-w-4xl 2xl:max-w-5xl overflow-hidden rounded-3xl border border-[#C7A96F] bg-[#FFFFFF] shadow-[0_32px_96px_-16px_rgba(62,43,30,0.45)]"
        >
          {/* Header */}
          <div className="flex items-center justify-between border-b border-[#EFE9DC] px-6 py-5 sm:px-8 bg-[#FAF8F4]">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#C7A96F] bg-[#3E2B1E] text-[#C7A96F]">
                <Globe className="h-5 w-5" />
              </div>
              <div>
                <h2 className="font-abhaya text-2xl sm:text-[26px] font-bold tracking-tight text-[#3E2B1E]">
                  Dados e Materiais da Página de Links
                </h2>
              </div>
            </div>
            <button
              onClick={onClose}
              className="flex h-9 w-9 items-center justify-center rounded-full border border-[#DFD5C4] bg-[#FFFFFF] text-[#6E5D4F] transition-colors hover:text-[#3E2B1E] hover:border-[#C7A96F]"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* SLA Banner */}
          <div className="border-b border-[#DFD5C4] bg-[#F5F1E8] px-6 py-3 sm:px-8 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-xs font-medium text-[#3E2B1E]">
              <Clock className="h-4 w-4 text-[#8C6C38] shrink-0" />
              <span>
                Sua página não é feita em construtores genéricos: nossa equipe projeta e coloca no ar em{" "}
                <strong>5 dias úteis</strong>.
              </span>
            </div>
          </div>

          <form
            onSubmit={handleSubmit}
            className="p-6 sm:p-8 space-y-6 max-h-[70vh] overflow-y-auto custom-scrollbar"
          >
            {uploadError && (
              <div className="rounded-xl border border-[#8B2E26]/35 bg-[#8B2E26]/10 px-4 py-3 text-xs font-medium text-[#8B2E26]">
                {uploadError}
              </div>
            )}

            {/* 1. ANEXAR MATERIAIS REAIS (UPLOAD DIRETO) */}
            <div className="space-y-4 rounded-2xl border border-[#C7A96F]/60 bg-[#FAF8F4] p-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                <div className="flex items-center gap-2 text-xs font-bold text-[#3E2B1E] uppercase tracking-wider">
                  <Paperclip className="h-4 w-4 text-[#8C6C38]" />
                  <span>1. Anexar Materiais da Marca (Upload Direto)</span>
                </div>
                <span className="text-[11px] text-[#6E5D4F]">
                  PNG, JPG, WEBP, SVG, PDF, TTF/OTF, ZIP (até 10MB)
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {/* Upload Logo */}
                <div className="rounded-xl border border-dashed border-[#C7A96F] bg-[#FFFFFF] p-4 flex flex-col justify-between">
                  <div>
                    <span className="text-xs font-bold text-[#3E2B1E] block">
                      Logotipo Oficial
                    </span>
                    <span className="text-[11px] text-[#6E5D4F] mt-0.5 block">
                      Vetor SVG, PNG fundo transparente ou PDF
                    </span>
                  </div>
                  <input
                    ref={logoInputRef}
                    type="file"
                    multiple
                    accept=".png,.jpg,.jpeg,.webp,.svg,.pdf"
                    onChange={(e) => handleFileUpload(e.target.files, "logo")}
                    className="hidden"
                  />
                  <button
                    type="button"
                    disabled={uploadingType !== null}
                    onClick={() => logoInputRef.current?.click()}
                    className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-[#3E2B1E] px-3 py-2 text-xs font-bold text-[#FAF8F4] hover:bg-[#2C1E14] disabled:opacity-50"
                  >
                    {uploadingType === "logo" ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-[#C7A96F]" />
                    ) : (
                      <Upload className="h-3.5 w-3.5 text-[#C7A96F]" />
                    )}
                    <span>Anexar Logo</span>
                  </button>
                </div>

                {/* Upload Tipografia / Manual */}
                <div className="rounded-xl border border-dashed border-[#C7A96F] bg-[#FFFFFF] p-4 flex flex-col justify-between">
                  <div>
                    <span className="text-xs font-bold text-[#3E2B1E] block">
                      Tipografia / IDV
                    </span>
                    <span className="text-[11px] text-[#6E5D4F] mt-0.5 block">
                      Arquivos de fonte (TTF/OTF/ZIP) ou Manual PDF
                    </span>
                  </div>
                  <input
                    ref={fontInputRef}
                    type="file"
                    multiple
                    accept=".ttf,.otf,.woff,.woff2,.pdf,.zip,.png,.jpg"
                    onChange={(e) =>
                      handleFileUpload(e.target.files, "typography")
                    }
                    className="hidden"
                  />
                  <button
                    type="button"
                    disabled={uploadingType !== null}
                    onClick={() => fontInputRef.current?.click()}
                    className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-[#3E2B1E] px-3 py-2 text-xs font-bold text-[#FAF8F4] hover:bg-[#2C1E14] disabled:opacity-50"
                  >
                    {uploadingType === "typography" ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-[#C7A96F]" />
                    ) : (
                      <Upload className="h-3.5 w-3.5 text-[#C7A96F]" />
                    )}
                    <span>Anexar Tipografia</span>
                  </button>
                </div>

                {/* Upload Fotos */}
                <div className="rounded-xl border border-dashed border-[#C7A96F] bg-[#FFFFFF] p-4 flex flex-col justify-between">
                  <div>
                    <span className="text-xs font-bold text-[#3E2B1E] block">
                      Fotos Profissionais
                    </span>
                    <span className="text-[11px] text-[#6E5D4F] mt-0.5 block">
                      Retratos em alta resolução e fotos do espaço
                    </span>
                  </div>
                  <input
                    ref={photoInputRef}
                    type="file"
                    multiple
                    accept=".png,.jpg,.jpeg,.webp,.zip,.pdf"
                    onChange={(e) => handleFileUpload(e.target.files, "photo")}
                    className="hidden"
                  />
                  <button
                    type="button"
                    disabled={uploadingType !== null}
                    onClick={() => photoInputRef.current?.click()}
                    className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-[#3E2B1E] px-3 py-2 text-xs font-bold text-[#FAF8F4] hover:bg-[#2C1E14] disabled:opacity-50"
                  >
                    {uploadingType === "photo" ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-[#C7A96F]" />
                    ) : (
                      <Upload className="h-3.5 w-3.5 text-[#C7A96F]" />
                    )}
                    <span>Anexar Fotos</span>
                  </button>
                </div>
              </div>

              {/* Lista de Arquivos Anexados */}
              {assets.length > 0 && (
                <div className="pt-2">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-[#3E2B1E] block mb-2">
                    Materiais já anexados ({assets.length})
                  </span>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-36 overflow-y-auto custom-scrollbar pr-1">
                    {assets.map((a) => (
                      <a
                        key={a.id}
                        href={`${API_URL}${a.url}`}
                        target="_blank"
                        rel="noreferrer"
                        className="flex items-center justify-between rounded-lg border border-[#DFD5C4] bg-[#FFFFFF] px-3 py-2 text-xs hover:border-[#C7A96F]"
                      >
                        <div className="flex items-center gap-2 min-w-0">
                          <Check className="h-3.5 w-3.5 text-[#8C6C38] shrink-0" />
                          <span className="truncate font-medium text-[#3E2B1E]">
                            {a.filename}
                          </span>
                          <span className="rounded bg-[#F5F1E8] px-1.5 py-0.5 text-[10px] font-semibold uppercase text-[#6E5D4F]">
                            {a.asset_type}
                          </span>
                        </div>
                        <div className="flex items-center gap-1.5 shrink-0 text-[10.5px] text-[#6E5D4F]">
                          <span>{formatBytes(a.size_bytes)}</span>
                          <ExternalLink className="h-3 w-3" />
                        </div>
                      </a>
                    ))}
                  </div>
                </div>
              )}

              {/* Links opcionais de nuvem */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
                <div>
                  <label className="block text-[11px] font-semibold text-[#6E5D4F] mb-1">
                    Link de Pasta Externa — Logo / IDV (Opcional)
                  </label>
                  <input
                    type="text"
                    value={formData.logo_url}
                    onChange={(e) =>
                      setFormData({ ...formData, logo_url: e.target.value })
                    }
                    placeholder="https://drive.google.com/..."
                    className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-3.5 py-2 text-xs text-[#3E2B1E] placeholder:text-[#8C7B6B] focus:border-[#C7A96F] focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-semibold text-[#6E5D4F] mb-1">
                    Link de Pasta Externa — Ensaio de Fotos (Opcional)
                  </label>
                  <input
                    type="text"
                    value={formData.photos_url}
                    onChange={(e) =>
                      setFormData({ ...formData, photos_url: e.target.value })
                    }
                    placeholder="https://drive.google.com/..."
                    className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-3.5 py-2 text-xs text-[#3E2B1E] placeholder:text-[#8C7B6B] focus:border-[#C7A96F] focus:outline-none"
                  />
                </div>
              </div>
            </div>

            {/* 2. TIPOGRAFIA E CORES */}
            <div className="space-y-4 rounded-2xl border border-[#DFD5C4] bg-[#FAF8F4] p-5">
              <div className="flex items-center gap-2 text-xs font-bold text-[#3E2B1E] uppercase tracking-wider">
                <Palette className="h-4 w-4 text-[#8C6C38]" />
                <span>2. Diretrizes de Tipografia & Paleta Cromática</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                    Preferência de Tipografia *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.typography}
                    onChange={(e) =>
                      setFormData({ ...formData, typography: e.target.value })
                    }
                    placeholder="Ex: Serifada Clássica + Sans Moderna"
                    className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                    Paleta de Cores da Marca *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.colors}
                    onChange={(e) =>
                      setFormData({ ...formData, colors: e.target.value })
                    }
                    placeholder="Ex: Branco, Dourado e Marrom"
                    className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                  />
                </div>
              </div>
            </div>

            {/* 3. COPY & POSICIONAMENTO DA PÁGINA */}
            <div className="space-y-4 rounded-2xl border border-[#DFD5C4] bg-[#FAF8F4] p-5">
              <div className="flex items-center gap-2 text-xs font-bold text-[#3E2B1E] uppercase tracking-wider">
                <FileText className="h-4 w-4 text-[#8C6C38]" />
                <span>3. Copywriting, Headline & Bio da Página</span>
              </div>

              <div>
                <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                  Headline Principal (Promessa no Topo) *
                </label>
                <input
                  type="text"
                  required
                  value={formData.headline}
                  onChange={(e) =>
                    setFormData({ ...formData, headline: e.target.value })
                  }
                  placeholder="Ex: Arquitetura & Interiores de Alto Padrão com Execução Chave na Mão"
                  className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                  Apresentação / Credenciais de Autoridade *
                </label>
                <textarea
                  rows={2}
                  required
                  value={formData.bio}
                  onChange={(e) =>
                    setFormData({ ...formData, bio: e.target.value })
                  }
                  placeholder="Ex: Mais de 10 anos transformando residências e clínicas com método autoral..."
                  className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                />
              </div>
            </div>

            {/* 4. WHATSAPP E LINKS */}
            <div className="space-y-4 rounded-2xl border border-[#DFD5C4] bg-[#FAF8F4] p-5">
              <div className="flex items-center gap-2 text-xs font-bold text-[#3E2B1E] uppercase tracking-wider">
                <Link2 className="h-4 w-4 text-[#8C6C38]" />
                <span>4. Links, Botões & Canal de Conversão</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                    WhatsApp Comercial (com DDD) *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.whatsapp}
                    onChange={(e) =>
                      setFormData({ ...formData, whatsapp: e.target.value })
                    }
                    placeholder="Ex: 5511999998888"
                    className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                    Mensagem Automática do WhatsApp
                  </label>
                  <input
                    type="text"
                    value={formData.whatsapp_message}
                    onChange={(e) =>
                      setFormData({
                        ...formData,
                        whatsapp_message: e.target.value,
                      })
                    }
                    placeholder="Olá! Vim pela sua página oficial..."
                    className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-[#3E2B1E] mb-1.5 uppercase tracking-wider">
                  Botões e Links da Página (1 por linha: Título - URL ou Destino) *
                </label>
                <textarea
                  rows={3}
                  required
                  value={formData.links}
                  onChange={(e) =>
                    setFormData({ ...formData, links: e.target.value })
                  }
                  placeholder={
                    "Agendar Consulta pelo WhatsApp\nPortfólio de Projetos - https://...\nLocalização & Contato"
                  }
                  className="w-full rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] px-4 py-2.5 text-sm text-[#3E2B1E] focus:border-[#C7A96F] focus:outline-none"
                />
              </div>
            </div>

            {/* Cronograma de 5 dias úteis */}
            <div className="rounded-2xl border border-[#C7A96F]/60 bg-[#FAF8F4] p-5">
              <span className="text-[11px] font-bold text-[#3E2B1E] uppercase tracking-wider block mb-3">
                Etapas de Produção após o Envio (Prazo: 5 Dias Úteis)
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-5 gap-2.5">
                {SLA_STEPS.map((s, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-[#DFD5C4] bg-[#FFFFFF] p-3"
                  >
                    <span className="text-[10px] font-mono text-[#8C6C38] font-bold block">
                      {s.day}
                    </span>
                    <strong className="text-xs text-[#3E2B1E] block mt-0.5">
                      {s.title}
                    </strong>
                    <p className="text-[10.5px] text-[#6E5D4F] mt-1 leading-tight">
                      {s.desc}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="flex items-center justify-between border-t border-[#EFE9DC] pt-5">
              <button
                type="button"
                onClick={onClose}
                className="rounded-xl border border-[#DFD5C4] bg-[#FAF8F4] px-4 py-2.5 text-xs font-semibold text-[#6E5D4F] hover:text-[#3E2B1E]"
              >
                Fechar
              </button>
              <button
                type="submit"
                disabled={submitting || uploadingType !== null}
                className="flex items-center gap-2 rounded-xl bg-[#3E2B1E] px-6 py-3 text-xs font-bold text-[#FAF8F4] shadow-md hover:bg-[#2C1E14] disabled:opacity-50"
              >
                {submitting
                  ? "Enviando para produção..."
                  : "Confirmar e Enviar Dados da Página de Links"}
                <Send className="h-4 w-4 text-[#C7A96F]" />
              </button>
            </div>
          </form>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
