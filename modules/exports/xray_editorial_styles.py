"""
MARCO ZERO · VRTICE — Folha de Estilo Editorial v2 (`xray_editorial_styles.py`).

Estética autoral de publicação executiva (sem cara de "caixinhas de IA"):
- Papel Marfim #FAF8F4 e Ilhas de Leitura #F3EFE6 com amplo espaço em branco.
- Capa, Capas de Seção (01..05) e Contracapa em Obsidiana #000000 com identidade VRTICE oficial.
- Experiência interativa e animações sutis em tela (@media screen), preservando PDF A4 limpo (@media print).
"""
from __future__ import annotations

SOVEREIGN_PRINT_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Abhaya+Libre:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500;600&family=Montserrat:wght@300;400;500;600;700&display=swap');

:root {
  --mz-bg: #EFEBE0;
  --mz-ivory: #EFEBE0;
  --mz-surface: #FFFFFF;
  --mz-black: #000000;
  --mz-obsidian: #090909;
  --mz-navy: #131E34;
  --mz-espresso: #3E2B1D;
  --mz-ink: #090909;
  --mz-muted: #6E5D4F;
  --mz-gold: #C7A86F;
  --mz-gold-deep: #8C6C38;
  --mz-hairline: rgba(62, 43, 29, 0.12);
  --mz-font-display: 'Abhaya Libre', Georgia, 'Times New Roman', serif;
  --mz-font-sans: 'Montserrat', 'Segoe UI', Arial, sans-serif;
  --mz-font-mono: 'JetBrains Mono', Consolas, monospace;
}

@page { size: A4; margin: 0; }

* {
  box-sizing: border-box;
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
}

html { scroll-behavior: smooth; }

body {
  margin: 0;
  padding: 0;
  background: #090909;
  color: var(--mz-ink);
  font-family: var(--mz-font-sans);
  font-size: 8.8pt;
  line-height: 1.54;
}

.page {
  position: relative;
  width: 210mm;
  height: 297mm;
  overflow: hidden;
  padding: 14.5mm 16mm 14mm 16mm;
  background: var(--mz-surface);
  page-break-after: always;
  break-after: page;
  display: flex;
  flex-direction: column;
}

.page:last-child {
  page-break-after: auto;
  break-after: auto;
}

/* --- EXPERIÊNCIA INTERATIVA & ANIMAÇÕES (APENAS EM TELA) --- */
.screen-nav { display: none; }

@media screen {
  body { padding: 28px 0 76px 0; }
  .page {
    margin: 0 auto 24px auto;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    border-radius: 3px;
  }
  .screen-nav {
    position: fixed;
    bottom: 14px;
    top: auto;
    left: 50%;
    transform: translateX(-50%);
    z-index: 999;
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 6px 10px;
    background: rgba(12, 12, 13, 0.9);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(199, 169, 111, 0.38);
    border-radius: 999px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.48);
    white-space: nowrap;
  }
  .screen-nav a, .screen-nav button {
    font-family: var(--mz-font-mono);
    font-size: 7.4pt;
    letter-spacing: 0.06em;
    color: #FAF8F4;
    text-decoration: none;
    padding: 5px 9px;
    border-radius: 999px;
    border: none;
    background: transparent;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.2s ease, color 0.2s ease;
  }
  .screen-nav a:hover { background: rgba(199, 169, 111, 0.2); color: var(--mz-gold); }
  .screen-nav .nav-cta {
    background: var(--mz-gold);
    color: #111113;
    font-weight: 600;
  }
  .island, .toc-item { transition: transform 0.22s ease, border-color 0.22s ease; }
  .island:hover, .toc-item:hover { transform: translateY(-2px); border-color: var(--mz-gold); }
  @keyframes mzFadeUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .page > * { animation: mzFadeUp 0.45s ease both; }
}

@media print {
  body { background: var(--mz-surface); padding: 0; }
  .page { margin: 0; box-shadow: none; border-radius: 0; }
  .screen-nav { display: none !important; }
}

/* --- CAPA AUTORAL VRTICE (#090909 PURO) --- */
.page-cover {
  padding: 18mm 18mm 17mm 18mm;
  background: #090909;
  color: var(--mz-ivory);
  justify-content: space-between;
}

.cover-scrim {
  position: absolute;
  inset: 0;
  background: #090909;
  pointer-events: none;
}

.cover-top, .cover-hero, .cover-bottom { position: relative; z-index: 2; }

.cover-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(199, 169, 111, 0.28);
  padding-bottom: 12px;
}

.vrtice-lockup {
  display: flex;
  align-items: center;
  gap: 12px;
}

.vrtice-logo-sm {
  height: 76px;
  width: auto;
  margin: -18px -10px;
  mix-blend-mode: lighten;
  display: block;
}

.wordmark {
  font-family: var(--mz-font-display);
  font-size: 19pt;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--mz-ivory);
}

.wordmark-dot { color: var(--mz-gold); }

.cover-seal {
  font-family: var(--mz-font-mono);
  font-size: 7.2pt;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--mz-gold);
  border: 1px solid rgba(199, 169, 111, 0.42);
  padding: 5px 12px;
  border-radius: 999px;
}

.cover-eyebrow {
  font-family: var(--mz-font-mono);
  font-size: 8pt;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: var(--mz-gold);
  margin-bottom: 10px;
}

.cover-title {
  font-family: var(--mz-font-display);
  font-size: 42pt;
  font-weight: 700;
  line-height: 0.98;
  letter-spacing: -0.02em;
  color: #FFFFFF;
  margin: 0 0 14px 0;
}

.cover-subtitle {
  font-size: 11pt;
  font-weight: 300;
  line-height: 1.58;
  color: rgba(250, 248, 244, 0.8);
  max-width: 142mm;
  margin: 0;
}

.cover-client-pill {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  margin-top: 24px;
  padding: 9px 18px 9px 9px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(199, 169, 111, 0.34);
  border-radius: 999px;
}

.cover-avatar {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  object-fit: cover;
  border: 1.5px solid var(--mz-gold);
}

.cover-handle {
  font-family: var(--mz-font-mono);
  font-size: 9pt;
  color: var(--mz-gold);
  font-weight: 600;
  display: block;
}

.cover-scope { font-size: 8pt; color: rgba(250, 248, 244, 0.72); }

.cover-bottom {
  border-top: 1px solid rgba(199, 169, 111, 0.26);
  padding-top: 16px;
}

.cover-kpis {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-bottom: 16px;
}

.cover-kpi { border-left: 2px solid var(--mz-gold); padding: 6px 12px; }
.cover-kpi-num { font-family: var(--mz-font-display); font-size: 21pt; font-weight: 700; color: #FFFFFF; line-height: 1.08; }
.cover-kpi-lbl { font-family: var(--mz-font-mono); font-size: 7pt; letter-spacing: 0.1em; text-transform: uppercase; color: rgba(250, 248, 244, 0.65); margin-top: 3px; }

.cover-sign {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: var(--mz-font-mono);
  font-size: 7.4pt;
  letter-spacing: 0.08em;
  color: rgba(250, 248, 244, 0.58);
}

/* --- CAPAS DE SEÇÃO (DIVISÓRIAS 01..05) --- */
.page-divider {
  padding: 20mm 18mm;
  background: #090909;
  color: var(--mz-ivory);
  justify-content: space-between;
}

.divider-symbol { height: 58px; width: auto; margin: -12px -6px; mix-blend-mode: lighten; opacity: 0.94; }

.divider-center { position: relative; z-index: 2; max-width: 152mm; }
.divider-num {
  font-family: var(--mz-font-display);
  font-size: 76pt;
  font-weight: 700;
  line-height: 0.85;
  color: rgba(199, 169, 111, 0.26);
  margin-bottom: 8px;
}
.divider-title {
  font-family: var(--mz-font-display);
  font-size: 34pt;
  font-weight: 700;
  line-height: 1.04;
  color: #FFFFFF;
  margin: 0 0 12px 0;
}
.divider-lead {
  font-size: 10.5pt;
  font-weight: 300;
  color: rgba(250, 248, 244, 0.78);
  margin: 0 0 22px 0;
  line-height: 1.58;
}
.divider-bullets {
  list-style: none;
  padding: 0;
  margin: 0;
  border-top: 1px solid rgba(199, 169, 111, 0.25);
  padding-top: 14px;
}
.divider-bullets li {
  font-size: 9.2pt;
  color: rgba(250, 248, 244, 0.88);
  padding: 5px 0 5px 18px;
  position: relative;
}
.divider-bullets li::before {
  content: "—";
  position: absolute;
  left: 0;
  color: var(--mz-gold);
}

/* --- SUMÁRIO & CONTRACAPA --- */
.toc-list { display: flex; flex-direction: column; gap: 10px; margin: 12px 0 18px 0; }
.toc-item {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 14px;
  padding: 13px 16px;
  background: var(--mz-bg);
  border-left: 3px solid var(--mz-gold);
  border-radius: 4px;
  text-decoration: none;
  color: var(--mz-espresso);
}
.toc-num { font-family: var(--mz-font-display); font-size: 20pt; font-weight: 700; color: var(--mz-gold-deep); width: 34px; flex-shrink: 0; }
.toc-title { font-family: var(--mz-font-display); font-size: 14.5pt; font-weight: 700; color: var(--mz-espresso); margin-bottom: 2px; }
.toc-desc { font-size: 8.3pt; color: var(--mz-muted); }
.toc-pg { font-family: var(--mz-font-mono); font-size: 8pt; color: var(--mz-gold-deep); flex-shrink: 0; }

.page-backcover {
  padding: 24mm 20mm;
  background: #090909;
  color: var(--mz-ivory);
  justify-content: space-between;
  text-align: center;
  align-items: center;
}
.backcover-logo { height: 158px; width: auto; margin: -24px auto -20px auto; mix-blend-mode: lighten; display: block; }

/* --- PÁGINAS INTERNAS EDITORIAIS (ILHAS, BULLETS & RESPIRO) --- */
.page-topbar {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-bottom: 1px solid var(--mz-hairline);
  padding-bottom: 7px;
  margin-bottom: 14px;
}
.topbar-brand { font-family: var(--mz-font-display); font-size: 13pt; font-weight: 700; color: var(--mz-espresso); }
.topbar-meta { font-family: var(--mz-font-mono); font-size: 7pt; letter-spacing: 0.14em; text-transform: uppercase; color: var(--mz-muted); }

.page-footer {
  margin-top: auto;
  padding-top: 8px;
  border-top: 1px solid var(--mz-hairline);
  display: flex;
  justify-content: space-between;
  font-family: var(--mz-font-mono);
  font-size: 6.9pt;
  color: var(--mz-muted);
}

.section-eyebrow {
  font-family: var(--mz-font-mono);
  font-size: 7.4pt;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--mz-gold-deep);
  font-weight: 600;
  margin-bottom: 3px;
}
.section-title {
  font-family: var(--mz-font-display);
  font-size: 21.5pt;
  font-weight: 700;
  line-height: 1.08;
  color: var(--mz-espresso);
  margin: 0 0 6px 0;
}
.section-lead { font-size: 8.8pt; color: var(--mz-muted); margin: 0 0 13px 0; }

/* Ilhas editoriais (substituem caixas SaaS pesadas) */
.island {
  background: var(--mz-bg);
  border-left: 2.5px solid var(--mz-gold);
  border-radius: 4px;
  padding: 11px 15px;
  margin-bottom: 12px;
}
.island-clean {
  padding: 8px 0 11px 0;
  border-bottom: 1px solid var(--mz-hairline);
  margin-bottom: 11px;
}
.island-dark {
  background: var(--mz-navy);
  color: var(--mz-ivory);
  border-left: 3px solid var(--mz-gold);
  border-radius: 4px;
  padding: 13px 16px;
  margin-bottom: 11px;
}
.card-kicker {
  font-family: var(--mz-font-mono);
  font-size: 7pt;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--mz-gold-deep);
  font-weight: 600;
  margin-bottom: 4px;
}
.island-dark .card-kicker { color: var(--mz-gold); }
.card-title { font-family: var(--mz-font-display); font-size: 14pt; font-weight: 700; color: var(--mz-espresso); margin: 0 0 5px 0; line-height: 1.15; }
.island-dark .card-title { color: #FFFFFF; }

.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; }

.editorial-list { margin: 5px 0 0 0; padding: 0; list-style: none; }
.editorial-list li {
  position: relative;
  padding-left: 14px;
  margin-bottom: 5px;
  font-size: 8.6pt;
  line-height: 1.48;
}
.editorial-list li::before {
  content: "•";
  position: absolute;
  left: 0;
  color: var(--mz-gold-deep);
  font-weight: 700;
}

.pull-quote {
  font-family: var(--mz-font-display);
  font-style: italic;
  font-size: 10.6pt;
  line-height: 1.38;
  color: var(--mz-espresso);
  border-left: 2.5px solid var(--mz-gold);
  padding: 3px 0 3px 12px;
  margin: 7px 0;
}

.pill-row { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
.pill { font-family: var(--mz-font-mono); font-size: 7.2pt; padding: 2px 8px; border-radius: 999px; background: var(--mz-surface); border: 1px solid var(--mz-hairline); color: var(--mz-espresso); }
.pill-gold { background: rgba(199, 169, 111, 0.2); border-color: rgba(138, 104, 50, 0.4); color: var(--mz-gold-deep); font-weight: 600; }

/* Instagram */
.ig-header { display: flex; gap: 14px; align-items: center; margin-bottom: 10px; }
.ig-avatar { width: 54px; height: 54px; border-radius: 50%; object-fit: cover; border: 2px solid var(--mz-gold); flex-shrink: 0; }
.ig-kpi { background: var(--mz-surface); border-bottom: 2px solid var(--mz-gold); padding: 7px 10px; border-radius: 3px; }
.ig-kpi-val { font-family: var(--mz-font-display); font-size: 14.5pt; font-weight: 700; color: var(--mz-espresso); line-height: 1.1; }
.ig-kpi-lbl { font-family: var(--mz-font-mono); font-size: 6.5pt; letter-spacing: 0.08em; text-transform: uppercase; color: var(--mz-muted); }
.ig-gallery { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 9px; }
.ig-post-thumb { border-radius: 4px; overflow: hidden; background: var(--mz-surface); }
.ig-post-thumb img { width: 100%; height: 64px; object-fit: cover; display: block; }
.ig-post-meta { padding: 4px 6px; font-family: var(--mz-font-mono); font-size: 6.5pt; color: var(--mz-muted); display: flex; justify-content: space-between; }

/* Roteiro 50/50 */
.studio-scene { padding: 9px 14px; margin-bottom: 8px; border-radius: 4px; background: var(--mz-ivory); border-left: 3px solid var(--mz-espresso); }
.studio-identity { background: var(--mz-bg); border: 1.5px dashed var(--mz-gold-deep); border-left: 3.5px solid var(--mz-gold); }
.studio-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
.studio-stage { font-family: var(--mz-font-mono); font-size: 7.3pt; font-weight: 600; color: var(--mz-espresso); }

/* Timeline 72h */
.timeline-step { display: flex; gap: 12px; align-items: flex-start; padding: 9px 0; border-bottom: 1px solid var(--mz-hairline); }
.timeline-step:last-child { border-bottom: none; }
.step-badge { font-family: var(--mz-font-mono); font-size: 7.5pt; font-weight: 600; background: var(--mz-espresso); color: var(--mz-gold); padding: 3px 9px; border-radius: 3px; flex-shrink: 0; }
"""
