import type { Metadata, Viewport } from "next";
import Script from "next/script";
import { ClerkProvider } from "@clerk/nextjs";
import "./globals.css";
import { abhayaLibre, jetbrainsMono, montserrat } from "@/fonts";
import { TenantProvider } from "@/contexts/TenantContext";
import { DynamicTitleWatcher } from "@/src/components/DynamicTitleWatcher";

export const viewport: Viewport = {
  themeColor: "#F0EBE1",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export const metadata: Metadata = {
  title: {
    default: "marco zero.",
    template: "marco zero. • %s",
  },
  description:
    "Estudo de público, monitoramento de mercado e criação de conteúdo autoral para o seu negócio.",
  keywords: [
    "Marco Zero",
    "Estudo de Público",
    "Radar de Mercado",
    "Biblioteca de Referências",
    "Conteúdo Autoral",
  ],
  authors: [{ name: "Marco Zero" }],
  robots: "index, follow",
  openGraph: {
    type: "website",
    locale: "pt_BR",
    url: "https://marcozero.app",
    title: "Marco Zero",
    description: "Estudo de público, monitoramento de mercado e criação de conteúdo autoral para o seu negócio.",
    siteName: "Marco Zero",
  },
  twitter: {
    card: "summary_large_image",
    title: "Marco Zero",
    description: "Estudo de público, monitoramento de mercado e criação de conteúdo autoral para o seu negócio.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <ClerkProvider publishableKey={process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY}>
      <html
        lang="pt-BR"
        data-theme="sovereign"
        data-scroll-behavior="smooth"
        className={`scroll-smooth ${abhayaLibre.variable} ${montserrat.variable} ${jetbrainsMono.variable}`}
        suppressHydrationWarning
      >
        <head>
          <Script
            id="gtm-script"
            strategy="afterInteractive"
            src="https://www.googletagmanager.com/gtag/js?id=G-THWRY46SCN"
          />
          <Script
            id="gtm-config"
            strategy="afterInteractive"
            dangerouslySetInnerHTML={{
              __html: `
                window.dataLayer = window.dataLayer || [];
                function gtag(){dataLayer.push(arguments);}
                gtag('js', new Date());
                gtag('config', 'G-THWRY46SCN', {
                  send_page_view: true
                });
              `,
            }}
          />
        </head>
        <body className="bg-[#F0EBE1] text-[#3E2B1E] font-montserrat antialiased min-h-screen w-full selection:bg-[#C7A96F] selection:text-[#090909] overflow-x-hidden">
          <TenantProvider>
            <DynamicTitleWatcher />
            {children}
          </TenantProvider>
        </body>
      </html>
    </ClerkProvider>
  );
}
