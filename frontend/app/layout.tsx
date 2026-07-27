import type { Metadata, Viewport } from "next";
import { Abhaya_Libre, Montserrat } from "next/font/google";
import "./globals.css";
import { TenantProvider } from "@/contexts/TenantContext";
import { DynamicTitleWatcher } from "@/src/components/DynamicTitleWatcher"; // 🛡️ O OBSERVADOR INJETADO

// =========================================================================
// 1. CARREGAMENTO DE FONTES COM OTIMIZAÇÃO DE RENDERIZAÇÃO (Zero CLS)
// =========================================================================
const abhaya = Abhaya_Libre({
  weight: ['400', '500', '600', '700', '800'],
  subsets: ["latin"],
  variable: '--font-abhaya',
  display: 'swap',
});

const montserrat = Montserrat({
  weight: ['300', '400', '500', '600', '700', '800'],
  subsets: ["latin"],
  variable: '--font-montserrat',
  display: 'swap',
});

// =========================================================================
// 2. CONFIGURAÇÃO DE VIEWPORT (Sensação Nativa / App-Like)
// =========================================================================
export const viewport: Viewport = {
  themeColor: "#020202",
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
  userScalable: false,
};

// =========================================================================
// 3. ENGENHARIA DE SEO E OPEN GRAPH (Metadados Globais)
// Fallback padrão de servidor. O título real será sobrescrito pelo Watcher.
// =========================================================================
export const metadata: Metadata = {
  title: {
    default: "Orion",
    template: "%s | ORION OS", 
  },
  description: "A infraestrutura de inteligência e automação para monopólio de mercado B2B. Operações de Growth, Scout e Engenharia de Oferta baseadas em dados.",
  keywords: ["Growth OS", "Inteligência de Mercado", "Automação", "B2B SaaS", "VRTICE", "Data Analytics", "Copywriting AI"],
  authors: [{ name: "VRTICE Engineering Team" }],
  robots: "noindex, nofollow", 
  openGraph: {
    type: "website",
    locale: "pt_BR",
    url: "https://orion.vrtice.com.br",
    title: "VRTICE ORION | Sistema Operacional de Growth",
    description: "Córtex de inteligência, automação e arquitetura de funil de elite.",
    siteName: "VRTICE ORION",
  },
  twitter: {
    card: "summary_large_image",
    title: "VRTICE ORION | Córtex Operacional",
    description: "Engenharia de Monopólio B2B e Growth Intelligence.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html 
      lang="pt-BR" 
      className={`${abhaya.variable} ${montserrat.variable}`}
      suppressHydrationWarning 
    >
      <body 
        className="bg-[#020202] text-[#F8F9FA] font-montserrat antialiased h-screen w-screen overflow-hidden selection:bg-[#d4af37] selection:text-black overscroll-none"
      >
        {/* A NAVE MÃE: TenantProvider */}
        <TenantProvider>
          {/* O Robô que reescreve a aba do navegador em tempo real */}
          <DynamicTitleWatcher />
          {children}
        </TenantProvider>
      </body>
    </html>
  );
}