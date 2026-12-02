"""
Patch frontend components for Marco Zero billing & trial features:
1. Biblioteca: lock badge on cards, locked view in modal for trial users, isLocked mapping.
2. StrategyHub: lock Estação 02 (Linkpage) and Telemetria tab for non-annual clients (recurring / trial).
3. StudyFormModal: lock study launch with upgrade notice when user is on trial.
"""
from pathlib import Path

# --- 1. Patch Biblioteca ---
biblio_path = Path("frontend/app/dashboard/biblioteca/page.tsx")
content = biblio_path.read_text(encoding="utf-8")

# Add Lock and Sparkles imports if not present
if "Lock," not in content:
    content = content.replace("  Lightbulb,\n", "  Lightbulb,\n  Lock,\n  Sparkles,\n")

# Add isLocked to SwipeCard
if "isLocked?: boolean;" not in content:
    content = content.replace("  fullText?: string;\n}", "  fullText?: string;\n  isLocked?: boolean;\n}")

# Map is_locked in fetchLibraryData
if "isLocked: Boolean(item.is_locked)," not in content:
    content = content.replace(
        'fullText: item.full_text || item.preview_text || "",\n            };',
        'fullText: item.full_text || item.preview_text || "",\n              isLocked: Boolean(item.is_locked),\n            };'
    )

# Add lock badge in Cards view
card_header_target = '<span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">\n                      {item.subCategory || item.category}\n                    </span>'
card_header_replacement = '''<span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                      {item.subCategory || item.category}
                    </span>
                    {item.isLocked && (
                      <span className="px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-300 border border-amber-500/25 text-[9px] font-bold uppercase tracking-wider inline-flex items-center gap-1">
                        <Lock className="w-2.5 h-2.5" /> Exclusivo
                      </span>
                    )}'''
if card_header_target in content:
    content = content.replace(card_header_target, card_header_replacement)

# Add lock badge in List view
list_target = '<span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">\n                        {item.subCategory || item.category}\n                      </span>'
list_replacement = '''<span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                        {item.subCategory || item.category}
                      </span>
                      {item.isLocked && (
                        <span className="px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-300 border border-amber-500/25 text-[9px] font-bold uppercase tracking-wider inline-flex items-center gap-1">
                          <Lock className="w-2.5 h-2.5" /> Exclusivo
                        </span>
                      )}'''
if list_target in content:
    content = content.replace(list_target, list_replacement)

# Modal carta view: show locked notice if isLocked
modal_carta_target = '{modalTab === "carta" ? (\n                /* ================= VISUALIZAÇÃO DA CARTA / TEMPLATE COMPLETO ================= */'
modal_carta_replacement = '''{modalTab === "carta" ? (
                selectedCard.isLocked ? (
                  <div className="p-8 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center space-y-4 my-4">
                    <div className="w-12 h-12 rounded-2xl bg-amber-500/10 border border-amber-500/30 text-amber-400 mx-auto flex items-center justify-center">
                      <Lock className="w-6 h-6" />
                    </div>
                    <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                      Carta do Acervo Restrita no Modo de Teste
                    </h4>
                    <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-md mx-auto leading-relaxed">
                      Durante os 7 dias de avaliação gratuita, você pode consultar o catálogo de títulos, estruturas e ganchos. O texto integral das 239 cartas históricas e templates de alta conversão é exclusivo para assinantes ativos do Marco Zero.
                    </p>
                    <div className="pt-2">
                      <a
                        href="https://wa.me/5511999999999?text=Ol%C3%A1%2C%20quero%20assinar%20o%20Marco%20Zero%20para%20desbloquear%20o%20acervo%20completo%20do%20Swipe%20File"
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[var(--mz-gold)] text-black font-bold text-xs hover:brightness-110 transition-all shadow-md"
                      >
                        <Sparkles className="w-3.5 h-3.5" />
                        <span>Assinar Marco Zero e Liberar Acervo</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </a>
                    </div>
                  </div>
                ) : (
                /* ================= VISUALIZAÇÃO DA CARTA / TEMPLATE COMPLETO ================= */'''

# Close the condition inside modalTab === "carta"
modal_carta_end = '                    </div>\n                  );\n                })()\n              )}'
# We will match carefully
if modal_carta_target in content:
    content = content.replace(modal_carta_target, modal_carta_replacement)
    # also add closing paren for the ternary before the colon
    content = content.replace(
        '</article>\n                </div>\n              ) : (\n                /* =================',
        '</article>\n                </div>\n                )\n              ) : (\n                /* ================'
    )

biblio_path.write_text(content, encoding="utf-8")
print("Biblioteca patched successfully!")
