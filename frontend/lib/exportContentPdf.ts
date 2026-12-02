/**
 * MARCO ZERO — Exportador de Peça Editorial em PDF com Identidade Oficial
 *
 * Gera um documento executivo (padrão Wall Street / Editorial Marco Zero) contendo:
 * 1. Cabeçalho institucional com símbolo vetorial Marco Zero, código de rastreio e metadados.
 * 2. Matriz Estratégica dos 4 Pilares (Persona, Mercado, Branding/Inimigo Comum, Estratégia).
 * 3. Estrutura 50/50 Montada (Blocos do Roteiro / Lâminas do Carrossel com distinção visual).
 * 4. Legenda Oficial baseada no Swipe File (com 1ª linha de gancho destacada para o Radar à Espreita).
 * 5. Checklist de Produção & Rastreamento Pós-Publicação.
 */

export interface PdfScriptBlock {
  id: string;
  tag: string;
  role: "swipe_50" | "identity_50" | string;
  template_pattern?: string;
  content: string;
}

export interface ExportStudioPiecePdfInput {
  brandName: string;
  niche: string;
  pieceTitle: string;
  dayLabel?: string;
  format: string;
  pillar: string;
  funnelStage?: string;
  ratioTag?: string;
  swipeLetterLabel: string;
  templatePrinciple?: string;
  captionTemplateName: string;
  trackingCode?: string | null;
  studyDna?: {
    persona_pain?: string;
    persona_desire?: string;
    common_enemy?: string;
    unique_mechanism?: string;
    positioning_thesis?: string;
    voice_tone?: string;
  };
  blocks: PdfScriptBlock[];
  captionHook: string;
  assembledCaption: string;
}

function escapeHtml(raw: string): string {
  return String(raw || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

export async function exportStudioPieceToPdf(
  input: ExportStudioPiecePdfInput
): Promise<void> {
  if (typeof window === "undefined") return;

  const dateStr = new Date().toLocaleDateString("pt-BR", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
  const codeLabel = input.trackingCode || "MZ-READY";

  const blocksHtml = input.blocks
    .map((b, idx) => {
      const isIdentity = b.role === "identity_50";
      const badgeBg = isIdentity ? "#261810" : "#EFE9DC";
      const badgeColor = isIdentity ? "#FAF8F4" : "#8A6832";
      const badgeLabel = isIdentity
        ? "MOLDAGEM COM SUA IDENTIDADE & CASO REAL"
        : "ESTRUTURA DO SWIPE FILE";
      const borderLeft = isIdentity ? "#8A6832" : "#C7A96F";

      return `
        <div style="margin-bottom: 14px; padding: 14px 16px; border-radius: 12px; background: #FFFFFF; border: 1px solid #E5DEC9; border-left: 4px solid ${borderLeft}; page-break-inside: avoid;">
          <div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px;">
            <span style="font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.12em; color: #261810; text-transform: uppercase;">
              ${idx + 1}. ${escapeHtml(b.tag)}
            </span>
            <span style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; letter-spacing: 0.1em; padding: 3px 8px; border-radius: 999px; background: ${badgeBg}; color: ${badgeColor}; text-transform: uppercase;">
              ${badgeLabel}
            </span>
          </div>
          <div style="font-size: 13px; line-height: 1.65; color: #261810; white-space: pre-wrap; font-weight: 500;">${escapeHtml(
            b.content
          )}</div>
        </div>
      `;
    })
    .join("");

  const htmlString = `
    <div style="font-family: 'Montserrat', 'Helvetica Neue', Arial, sans-serif; color: #261810; background: #FAF8F4; padding: 32px 36px; width: 760px; box-sizing: border-box;">
      <!-- CABEÇALHO OFICIAL MARCO ZERO -->
      <div style="display: flex; align-items: flex-start; justify-content: space-between; border-bottom: 2px solid #261810; padding-bottom: 18px; margin-bottom: 22px;">
        <div style="display: flex; align-items: center; gap: 14px;">
          <div style="width: 42px; height: 42px; border-radius: 10px; background: #261810; display: flex; align-items: center; justify-content: center;">
            <svg viewBox="340 360 380 380" width="26" height="26">
              <g fill="none" stroke="#C7A96F" stroke-width="20" stroke-linecap="round" stroke-linejoin="round">
                <path d="M595.5,666.5L583.7,646h15.5l-52.8-92c-1.8-3.1-4.9-4.9-8.4-4.9c-3.6,0-6.7,1.9-8.5,5l-51.8,92h14.9l-11.5,20.5h-72.8c-8.7,0-16.8-3.3-22.4-9.1l-0.3-0.3l-0.2-0.2c-9.1-9.7-10.6-24.5-3.8-36.7l19.2-34.2l125.4-223.7c0.5-0.8,1.3-1.3,2.3-1.3l16.3,0.5c0.9,0,1.7,0.5,2.2,1.3l151.8,262.8c5.6,9.8,5,22-1.5,30.4l-0.3,0.3l-0.2,0.2c-5,6.2-13,10-21.5,10H595.5z" />
                <polygon points="483.8,719 536.4,625.2 539.3,625.3 593.4,719" />
              </g>
            </svg>
          </div>
          <div>
            <div style="font-family: Georgia, serif; font-size: 22px; font-weight: 700; letter-spacing: -0.02em; color: #261810; line-height: 1;">
              marco zero.
            </div>
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; letter-spacing: 0.22em; color: #8A6832; text-transform: uppercase; margin-top: 4px;">
              ESTÚDIO DE CONTEÚDO AUTORAL · SWIPE FILE &amp; MOLDAGEM
            </div>
          </div>
        </div>
        <div style="text-align: right;">
          <div style="display: inline-block; padding: 4px 10px; border-radius: 6px; background: #261810; color: #C7A96F; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.14em;">
            RASTREIO: ${escapeHtml(codeLabel)}
          </div>
          <div style="font-size: 10px; color: #6E5D4F; margin-top: 5px;">
            ${escapeHtml(input.brandName)} · ${escapeHtml(dateStr)}
          </div>
        </div>
      </div>

      <!-- FICHA TÉCNICA DA PEÇA -->
      <div style="background: #F3EFE6; border: 1px solid #DFD5C0; border-radius: 14px; padding: 16px 18px; margin-bottom: 20px;">
        <div style="display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px;">
          <span style="font-family: 'JetBrains Mono', monospace; font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; padding: 3px 9px; border-radius: 999px; background: #261810; color: #FAF8F4;">
            ${escapeHtml(input.format)}
          </span>
          <span style="font-family: 'JetBrains Mono', monospace; font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; padding: 3px 9px; border-radius: 999px; background: #C7A96F33; color: #8A6832; border: 1px solid #C7A96F88;">
            ${escapeHtml(input.pillar)}
          </span>
          ${
            input.dayLabel
              ? `<span style="font-family: 'JetBrains Mono', monospace; font-size: 9.5px; font-weight: 600; padding: 3px 9px; border-radius: 999px; background: #FFFFFF; color: #6E5D4F; border: 1px solid #DFD5C0;">${escapeHtml(
                  input.dayLabel
                )}</span>`
              : ""
          }
          ${
            input.ratioTag
              ? `<span style="font-family: 'JetBrains Mono', monospace; font-size: 9.5px; font-weight: 600; padding: 3px 9px; border-radius: 999px; background: #FFFFFF; color: #6E5D4F; border: 1px solid #DFD5C0;">${escapeHtml(
                  input.ratioTag
                )}</span>`
              : ""
          }
        </div>
        <h1 style="font-family: Georgia, serif; font-size: 21px; font-weight: 700; color: #090909; margin: 4px 0 8px 0; line-height: 1.25;">
          ${escapeHtml(input.pieceTitle)}
        </h1>
        <div style="font-size: 11px; color: #6E5D4F; line-height: 1.5;">
          <strong style="color: #261810;">Template do Swipe File:</strong> ${escapeHtml(
            input.swipeLetterLabel
          )}
          ${
            input.templatePrinciple
              ? ` — <em>${escapeHtml(input.templatePrinciple)}</em>`
              : ""
          }
        </div>
      </div>

      <!-- INTEGRAÇÃO COM O ESTUDO DOS 4 PILARES -->
      ${
        input.studyDna
          ? `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 22px;">
          <div style="padding: 10px 12px; border-radius: 10px; background: #FFFFFF; border: 1px solid #E5DEC9;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; color: #8A6832; text-transform: uppercase; letter-spacing: 0.14em;">01 · Dor da Persona (VoC)</div>
            <div style="font-size: 11px; color: #261810; margin-top: 3px; line-height: 1.45;">${escapeHtml(
              input.studyDna.persona_pain || ""
            )}</div>
          </div>
          <div style="padding: 10px 12px; border-radius: 10px; background: #FFFFFF; border: 1px solid #E5DEC9;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; color: #8A6832; text-transform: uppercase; letter-spacing: 0.14em;">02 · Inimigo em Comum</div>
            <div style="font-size: 11px; color: #261810; margin-top: 3px; line-height: 1.45;">${escapeHtml(
              input.studyDna.common_enemy || ""
            )}</div>
          </div>
          <div style="padding: 10px 12px; border-radius: 10px; background: #FFFFFF; border: 1px solid #E5DEC9;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; color: #8A6832; text-transform: uppercase; letter-spacing: 0.14em;">03 · Mecanismo Único da Marca</div>
            <div style="font-size: 11px; color: #261810; margin-top: 3px; line-height: 1.45;">${escapeHtml(
              input.studyDna.unique_mechanism || ""
            )}</div>
          </div>
          <div style="padding: 10px 12px; border-radius: 10px; background: #FFFFFF; border: 1px solid #E5DEC9;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; color: #8A6832; text-transform: uppercase; letter-spacing: 0.14em;">04 · Transformação / Desejo</div>
            <div style="font-size: 11px; color: #261810; margin-top: 3px; line-height: 1.45;">${escapeHtml(
              input.studyDna.persona_desire || ""
            )}</div>
          </div>
        </div>
      `
          : ""
      }

      <!-- ESTRUTURA MOLDADA -->
      <div style="margin-bottom: 22px;">
        <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.18em; color: #8A6832; margin-bottom: 10px;">
          ROTEIRO MOLDADO (${escapeHtml(input.format.toUpperCase())})
        </div>
        ${blocksHtml}
      </div>

      <!-- LEGENDA OFICIAL BASEADA NO SWIPE FILE -->
      <div style="padding: 16px 18px; border-radius: 14px; background: #FFFFFF; border: 1.5px solid #C7A96F; margin-bottom: 20px; page-break-inside: avoid;">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
          <span style="font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.16em; color: #8A6832;">
            LEGENDA OFICIAL · ${escapeHtml(input.captionTemplateName)}
          </span>
          <span style="font-family: 'JetBrains Mono', monospace; font-size: 9px; font-weight: 700; color: #261810; background: #F3EFE6; padding: 3px 8px; border-radius: 6px;">
            1ª LINHA RASTREADA PELO RADAR
          </span>
        </div>
        <div style="padding: 8px 11px; border-radius: 8px; background: #FAF8F4; border-left: 3px solid #261810; font-size: 11.5px; font-weight: 700; color: #261810; margin-bottom: 10px;">
          Gancho de Rastreio: “${escapeHtml(input.captionHook)}”
        </div>
        <div style="font-size: 12.5px; line-height: 1.65; color: #261810; white-space: pre-wrap;">${escapeHtml(
          input.assembledCaption
        )}</div>
      </div>

      <!-- RODAPÉ -->
      <div style="border-top: 1px solid #DFD5C0; padding-top: 12px; display: flex; align-items: center; justify-content: space-between; font-size: 10px; color: #6E5D4F;">
        <span><strong>Marco Zero</strong> · Ordem gera progresso · Documento autoral de produção</span>
        <span>Mantenha a 1ª linha da legenda ao postar para rastreio automático (${escapeHtml(
          codeLabel
        )})</span>
      </div>
    </div>
  `;

  const safeSlug =
    input.pieceTitle
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/(^-|-$)/g, "")
      .slice(0, 48) || "peca-marco-zero";

  const filename = `marco-zero-${codeLabel.toLowerCase()}-${safeSlug}.pdf`;

  try {
    const html2pdfModule = await import("html2pdf.js");
    const html2pdf = (html2pdfModule as any).default || html2pdfModule;

    const wrapper = document.createElement("div");
    wrapper.style.position = "fixed";
    wrapper.style.left = "-9999px";
    wrapper.style.top = "0";
    wrapper.innerHTML = htmlString;
    document.body.appendChild(wrapper);

    await html2pdf()
      .set({
        margin: [8, 8, 8, 8],
        filename,
        image: { type: "jpeg", quality: 0.98 },
        html2canvas: { scale: 2, useCORS: true, backgroundColor: "#FAF8F4" },
        jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
      })
      .from(wrapper.firstElementChild)
      .save();

      document.body.removeChild(wrapper);
    } catch {
      // Fallback de impressão nativa caso o navegador bloqueie canvas
      const printWin = window.open("", "_blank", "width=860,height=920");
      if (printWin) {
        printWin.document.write(
          `<!DOCTYPE html><html><head><title>${escapeHtml(
            filename
          )}</title></head><body style="margin:0;background:#FAF8F4;">${htmlString}<script>window.onload=function(){window.print();}</script></body></html>`
        );
        printWin.document.close();
      }
    }
  }

/**
 * Converte um documento HTML executivo completo (Plano Completo, Caderno de Avaliação
 * ou Relatório Mensal Automático) em PDF A4 via `html2pdf.js` ou abre visualização
 * vetorial nativa de impressão (`mode = "print"`).
 */
export async function exportHtmlDocumentToPdf(
  htmlDocument: string,
  filename: string,
  mode: "pdf" | "print" = "pdf"
): Promise<void> {
  if (typeof window === "undefined" || !htmlDocument) return;

  const safeFilename = filename.endsWith(".pdf") ? filename : `${filename}.pdf`;

  const openNativePrintWindow = () => {
    const printWin = window.open("", "_blank", "width=980,height=920");
    if (!printWin) return;
    const withAutoPrint = htmlDocument.includes("</body>")
      ? htmlDocument.replace(
          "</body>",
          `<script>window.onload=function(){setTimeout(function(){window.print();},250);};</script></body>`
        )
      : `${htmlDocument}<script>window.onload=function(){setTimeout(function(){window.print();},250);};</script>`;
    printWin.document.open();
    printWin.document.write(withAutoPrint);
    printWin.document.close();
  };

  if (mode === "print") {
    openNativePrintWindow();
    return;
  }

  try {
    const html2pdfModule = await import("html2pdf.js");
    const html2pdf = (html2pdfModule as unknown as { default?: unknown }).default || html2pdfModule;

    const parser = new DOMParser();
    const parsed = parser.parseFromString(htmlDocument, "text/html");
    const styleTags = Array.from(parsed.querySelectorAll("style"))
      .map((s) => s.outerHTML)
      .join("\n");
    const bodyInner = parsed.body ? parsed.body.innerHTML : htmlDocument;

    const wrapper = document.createElement("div");
    wrapper.style.position = "fixed";
    wrapper.style.left = "-9999px";
    wrapper.style.top = "0";
    wrapper.innerHTML = `
      <div style="width: 780px; background: #FAF8F4; color: #261810; padding: 20px 24px; box-sizing: border-box;">
        ${styleTags}
        ${bodyInner}
      </div>
    `;
    document.body.appendChild(wrapper);

    const runner = html2pdf as () => {
      set: (opts: Record<string, unknown>) => {
        from: (el: Element | null) => { save: () => Promise<void> };
      };
    };

    await runner()
      .set({
        margin: [8, 8, 8, 8],
        filename: safeFilename,
        pagebreak: { mode: ["css", "legacy"] },
        image: { type: "jpeg", quality: 0.98 },
        html2canvas: { scale: 2, useCORS: true, backgroundColor: "#FAF8F4" },
        jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
      })
      .from(wrapper.firstElementChild)
      .save();

    document.body.removeChild(wrapper);
  } catch {
    openNativePrintWindow();
  }
}
