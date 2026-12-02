import os

def main():
    path = os.path.join(os.getcwd(), 'frontend', 'app', 'dashboard', 'biblioteca', 'page.tsx')
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update SwipeCard interface
    old_card = """  fullText?: string;
  isLocked?: boolean;
}"""
    new_card = """  fullText?: string;
  commentedStudy?: string;
  practicalImplementation?: string;
  isLocked?: boolean;
}"""
    if old_card in content:
        content = content.replace(old_card, new_card, 1)

    # 2. Update getCategoryModalDetails
    old_cat_fn = """function getCategoryModalDetails(category: MainCategory) {
  switch (category) {
    case "Roteiros":
      return {
        tab1: "Tese & Arquitetura",
        tab2: "Roteiro Gravável (Direção & Falas)",
        header: "Roteiro Pronto para Reels, Shorts & TikTok",
        copyBtn: "Copiar Roteiro",
        copiedText: "Roteiro Copiado!",
      };
    case "Carrosséis":
      return {
        tab1: "Tese & Ensaio",
        tab2: "Lâminas Editoriais (1 a 8)",
        header: "Carrossel Completo para Instagram & LinkedIn",
        copyBtn: "Copiar Lâminas",
        copiedText: "Lâminas Copiadas!",
      };
    case "Ganchos":
      return {
        tab1: "Tese & Mecanismo",
        tab2: "Matriz & Variações Reais",
        header: "Matriz Narrativa de Gancho de Alta Retenção",
        copyBtn: "Copiar Gancho",
        copiedText: "Gancho Copiado!",
      };
    case "Anúncios":
      return {
        tab1: "Estratégia & Ângulo",
        tab2: "Copy Completa de Resposta Direta",
        header: "Anúncio de Resposta Direta para Tráfego Pago",
        copyBtn: "Copiar Anúncio",
        copiedText: "Anúncio Copiado!",
      };
    default:
      return {
        tab1: "Resumo Estratégico",
        tab2: "Ler Carta Completa",
        header: "Transcrição Integral da Carta Histórica",
        copyBtn: "Copiar Carta",
        copiedText: "Carta Copiada!",
      };
  }
}"""

    new_cat_fn = """function getCategoryModalDetails(category: MainCategory) {
  switch (category) {
    case "Roteiros":
      return {
        tab1: "Tese & Arquitetura",
        tab2: "Roteiro Gravável (Direção & Falas)",
        tab3: "Estudo Comentado & Prática",
        header: "Roteiro Pronto para Reels, Shorts & TikTok",
        copyBtn: "Copiar Roteiro",
        copiedText: "Roteiro Copiado!",
        studyHeader: "Desconstrução Técnica & Aplicação Prática",
        studyCopyBtn: "Copiar Estudo",
        studyCopiedText: "Estudo Copiado!",
      };
    case "Carrosséis":
      return {
        tab1: "Tese & Ensaio",
        tab2: "Lâminas Editoriais (1 a 8)",
        tab3: "Estudo Comentado & Prática",
        header: "Carrossel Completo para Instagram & LinkedIn",
        copyBtn: "Copiar Lâminas",
        copiedText: "Lâminas Copiadas!",
        studyHeader: "Desconstrução Técnica & Aplicação Prática",
        studyCopyBtn: "Copiar Estudo",
        studyCopiedText: "Estudo Copiado!",
      };
    case "Ganchos":
      return {
        tab1: "Tese & Mecanismo",
        tab2: "Matriz & Variações Reais",
        tab3: "Estudo Comentado & Prática",
        header: "Matriz Narrativa de Gancho de Alta Retenção",
        copyBtn: "Copiar Gancho",
        copiedText: "Gancho Copiado!",
        studyHeader: "Desconstrução Técnica & Aplicação Prática",
        studyCopyBtn: "Copiar Estudo",
        studyCopiedText: "Estudo Copiado!",
      };
    case "Anúncios":
      return {
        tab1: "Estratégia & Ângulo",
        tab2: "Copy Completa de Resposta Direta",
        tab3: "Estudo Comentado & Prática",
        header: "Anúncio de Resposta Direta para Tráfego Pago",
        copyBtn: "Copiar Anúncio",
        copiedText: "Anúncio Copiado!",
        studyHeader: "Desconstrução Técnica & Aplicação Prática",
        studyCopyBtn: "Copiar Estudo",
        studyCopiedText: "Estudo Copiado!",
      };
    default:
      return {
        tab1: "Resumo Estratégico",
        tab2: "Ler Carta Completa",
        tab3: "Estudo Comentado & Prática",
        header: "Transcrição Integral da Carta Histórica",
        copyBtn: "Copiar Carta",
        copiedText: "Carta Copiada!",
        studyHeader: "Estudo Comentado & Roteiro de Implementação no Seu Negócio",
        studyCopyBtn: "Copiar Estudo",
        studyCopiedText: "Estudo Copiado!",
      };
  }
}"""
    if old_cat_fn in content:
        content = content.replace(old_cat_fn, new_cat_fn, 1)

    # 3. Update state copiedLetter / modalTab
    old_state = """  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [copiedLetter, setCopiedLetter] = useState(false);
  const [selectedCard, setSelectedCard] = useState<SwipeCard | null>(null);
  const [modalTab, setModalTab] = useState<"resumo" | "carta">("resumo");"""

    new_state = """  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [copiedLetter, setCopiedLetter] = useState(false);
  const [copiedStudy, setCopiedStudy] = useState(false);
  const [selectedCard, setSelectedCard] = useState<SwipeCard | null>(null);
  const [modalTab, setModalTab] = useState<"resumo" | "carta" | "estudo">("resumo");"""
    if old_state in content:
        content = content.replace(old_state, new_state, 1)

    # 4. In API mapping:
    old_map1 = """              fullText: item.full_text || item.preview_text || "",
              isLocked: Boolean(item.is_locked),"""
    new_map1 = """              fullText: item.full_text || item.preview_text || "",
              commentedStudy: item.commented_study || meta.commented_study || "",
              practicalImplementation: item.practical_implementation || meta.practical_implementation || "",
              isLocked: Boolean(item.is_locked),"""
    if old_map1 in content:
        content = content.replace(old_map1, new_map1, 1)

    # 5. In JSON fallback mapping:
    old_map2 = """                fullText: item.full_text || item.big_idea || "",
              };"""
    new_map2 = """                fullText: item.full_text || item.big_idea || "",
                commentedStudy: item.commented_study || item.study || "",
                practicalImplementation: item.practical_implementation || "",
              };"""
    if old_map2 in content:
        content = content.replace(old_map2, new_map2, 1)

    # 6. Tab bar selector in modal:
    old_selector = """              {/* SELETOR DE ABAS DINÂMICO CONFORME A CATEGORIA */}
              {(() => {
                const modalDetails = getCategoryModalDetails(selectedCard.category);
                return (
                  <div className="flex items-center gap-2 p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule-subtle)] w-fit">
                    <button
                      type="button"
                      onClick={() => setModalTab("resumo")}
                      className={`px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                        modalTab === "resumo"
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                          : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      {modalDetails.tab1}
                    </button>
                    <button
                      type="button"
                      onClick={() => setModalTab("carta")}
                      className={`px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer flex items-center gap-1.5 ${
                        modalTab === "carta"
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                          : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      <BookOpen className="w-3.5 h-3.5" />
                      <span>{modalDetails.tab2}</span>
                      {selectedCard.fullText && (
                        <span className="text-[10px] px-1.5 py-0.2 rounded-full bg-black/10 dark:bg-white/15">
                          {Math.round(selectedCard.fullText.length / 5)} palavras
                        </span>
                      )}
                    </button>
                  </div>
                );
              })()}"""

    new_selector = """              {/* SELETOR DE ABAS DINÂMICO CONFORME A CATEGORIA */}
              {(() => {
                const modalDetails = getCategoryModalDetails(selectedCard.category);
                return (
                  <div className="flex items-center gap-1.5 sm:gap-2 p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule-subtle)] w-fit flex-wrap">
                    <button
                      type="button"
                      onClick={() => setModalTab("resumo")}
                      className={`px-3.5 sm:px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                        modalTab === "resumo"
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                          : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      {modalDetails.tab1}
                    </button>
                    <button
                      type="button"
                      onClick={() => setModalTab("carta")}
                      className={`px-3.5 sm:px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer flex items-center gap-1.5 ${
                        modalTab === "carta"
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                          : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      <BookOpen className="w-3.5 h-3.5" />
                      <span>{modalDetails.tab2}</span>
                      {selectedCard.fullText && (
                        <span className="text-[10px] px-1.5 py-0.2 rounded-full bg-black/10 dark:bg-white/15">
                          {Math.round(selectedCard.fullText.length / 5)} palavras
                        </span>
                      )}
                    </button>
                    <button
                      type="button"
                      onClick={() => setModalTab("estudo")}
                      className={`px-3.5 sm:px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer flex items-center gap-1.5 ${
                        modalTab === "estudo"
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                          : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      <Sparkles className="w-3.5 h-3.5 text-[var(--mz-gold)]" />
                      <span>{modalDetails.tab3}</span>
                      {selectedCard.commentedStudy ? (
                        <span className="w-2 h-2 rounded-full bg-[var(--mz-gold)]" title="Estudo disponível" />
                      ) : null}
                    </button>
                  </div>
                );
              })()}"""
    if old_selector in content:
        content = content.replace(old_selector, new_selector, 1)

    # 7. Render tab contents:
    old_body_start = """              {modalTab === "carta" ? ("""
    new_body_start = """              {modalTab === "estudo" ? (
                selectedCard.isLocked ? (
                  <div className="p-8 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center space-y-4 my-4">
                    <div className="w-12 h-12 rounded-2xl bg-amber-500/10 border border-amber-500/30 text-amber-400 mx-auto flex items-center justify-center">
                      <Lock className="w-6 h-6" />
                    </div>
                    <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                      Estudo da Peça Restrito no Modo de Teste
                    </h4>
                    <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-md mx-auto leading-relaxed">
                      Durante os 7 dias de avaliação gratuita, você pode consultar o catálogo e teses. Os estudos comentados e roteiros práticos de implementação de cada carta são exclusivos para assinantes ativos do Marco Zero.
                    </p>
                    <div className="pt-2">
                      <a
                        href="https://wa.me/5511999999999?text=Ol%C3%A1%2C%20quero%20assinar%20o%20Marco%20Zero%20para%20desbloquear%20os%20estudos%20comentados"
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[var(--mz-gold)] text-black font-bold text-xs hover:brightness-110 transition-all shadow-md"
                      >
                        <Sparkles className="w-3.5 h-3.5" />
                        <span>Assinar Marco Zero e Liberar Estudos</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </a>
                    </div>
                  </div>
                ) : (
                  /* ================= ESTUDO COMENTADO & IMPLEMENTAÇÃO PRÁTICA ================= */
                  <div className="space-y-4">
                    {(() => {
                      const modalDetails = getCategoryModalDetails(selectedCard.category);
                      return (
                        <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] pb-2 border-b border-[var(--mz-rule-subtle)]">
                          <div className="flex items-center gap-2 truncate max-w-[280px] sm:max-w-md">
                            <Sparkles className="w-3.5 h-3.5 text-[var(--mz-gold)] shrink-0" />
                            <span className="truncate font-medium text-[var(--mz-text)]">
                              {modalDetails.studyHeader}
                            </span>
                          </div>
                          {selectedCard.commentedStudy && (
                            <button
                              type="button"
                              onClick={() => {
                                if (selectedCard.commentedStudy) {
                                  navigator.clipboard.writeText(selectedCard.commentedStudy);
                                  setCopiedStudy(true);
                                  setTimeout(() => setCopiedStudy(false), 2000);
                                }
                              }}
                              className="mz-btn-secondary inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold cursor-pointer shrink-0"
                            >
                              {copiedStudy ? (
                                <>
                                  <Check className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />{" "}
                                  {modalDetails.studyCopiedText}
                                </>
                              ) : (
                                <>
                                  <Copy className="w-3.5 h-3.5" /> {modalDetails.studyCopyBtn}
                                </>
                              )}
                            </button>
                          )}
                        </div>
                      );
                    })()}

                    {selectedCard.commentedStudy ? (
                      <div className="p-6 sm:p-8 rounded-2xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] max-h-[58vh] overflow-y-auto custom-scrollbar select-text selection:bg-[var(--mz-gold)] selection:text-black">
                        <div className="mb-4 pb-3 border-b border-[var(--mz-rule-subtle)]/60 flex items-center justify-between flex-wrap gap-2">
                          <span className="px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-[var(--mz-gold)]/15 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/30">
                            Engenharia Reversa & Roteiro Prático
                          </span>
                          <span className="text-[11px] text-[var(--mz-muted)] font-mono">
                            {selectedCard.framework} · {selectedCard.awarenessLevel}
                          </span>
                        </div>
                        <MarkdownRenderer content={selectedCard.commentedStudy} />
                      </div>
                    ) : (
                      <div className="p-8 sm:p-12 rounded-2xl bg-[var(--mz-subtle)]/30 border border-dashed border-[var(--mz-rule)] text-center space-y-4 my-2">
                        <div className="w-12 h-12 rounded-2xl bg-[var(--mz-gold)]/10 border border-[var(--mz-gold)]/30 text-[var(--mz-gold)] mx-auto flex items-center justify-center">
                          <Lightbulb className="w-6 h-6" />
                        </div>
                        <div>
                          <h4 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                            Estudo Comentado em Transcrição
                          </h4>
                          <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-md mx-auto mt-1 leading-relaxed">
                            O estudo comentado e o roteiro de implementação prática desta peça estão sendo refinados e estarão disponíveis aqui.
                          </p>
                        </div>
                        <button
                          type="button"
                          onClick={() => setModalTab("carta")}
                          className="mz-btn-secondary inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold cursor-pointer"
                        >
                          <BookOpen className="w-3.5 h-3.5" />
                          <span>Ler a Peça Original Enquanto Isso</span>
                        </button>
                      </div>
                    )}
                  </div>
                )
              ) : modalTab === "carta" ? ("""
    if old_body_start in content:
        content = content.replace(old_body_start, new_body_start, 1)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Updated frontend/app/dashboard/biblioteca/page.tsx successfully!")

if __name__ == '__main__':
    main()
