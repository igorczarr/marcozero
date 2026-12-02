import { Abhaya_Libre, JetBrains_Mono, Montserrat } from "next/font/google";

/**
 * Tipografia Oficial do Marco Zero (v2.1 — Editorial de Precisão):
 * - Abhaya Libre: Serifada escultural para títulos editoriais e teses.
 * - Montserrat: Geométrica limpa para interface, leitura e ação.
 * - JetBrains Mono: Monoespaçada com números tabulares para telemetria, scores, DOIs e Raio-X.
 */
export const abhayaLibre = Abhaya_Libre({
  weight: ["400", "500", "600", "700", "800"],
  subsets: ["latin"],
  variable: "--font-abhaya-face",
  display: "swap",
});

export const montserrat = Montserrat({
  weight: ["300", "400", "500", "600", "700", "800"],
  subsets: ["latin"],
  variable: "--font-montserrat-face",
  display: "swap",
});

export const jetbrainsMono = JetBrains_Mono({
  weight: ["400", "500", "600"],
  subsets: ["latin"],
  variable: "--font-mono-face",
  display: "swap",
});
