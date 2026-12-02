"""
Patch page.tsx, StrategyHub.tsx, and StudyFormModal.tsx for billing integration.
"""
from pathlib import Path

# --- Patch page.tsx ---
page_path = Path("frontend/app/page.tsx")
content = page_path.read_text(encoding="utf-8")

if 'import Link from "next/link";' not in content:
    content = content.replace(
        'import { useRouter } from "next/navigation";',
        'import { useRouter } from "next/navigation";\nimport Link from "next/link";'
    )

trial_link = '''              </button>

              <div className="pt-2.5 text-center border-t border-[var(--mz-rule)] mt-3">
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Ainda não tem acesso?{" "}
                  <Link
                    href="/trial"
                    className="font-bold text-[var(--mz-gold-text)] hover:underline"
                  >
                    Experimentar 7 dias grátis &rarr;
                  </Link>
                </p>
              </div>'''

if '</button>\n            </form>\n          )}\n        </motion.div>' in content:
    content = content.replace(
        '</button>\n            </form>\n          )}\n        </motion.div>',
        trial_link + '\n            </form>\n          )}\n        </motion.div>'
    )
page_path.write_text(content, encoding="utf-8")
print("page.tsx patched!")


# --- Patch StrategyHub.tsx ---
hub_path = Path("frontend/components/dashboard/marco-zero/StrategyHub.tsx")
hub_content = hub_path.read_text(encoding="utf-8")

if "useBilling" not in hub_content:
    hub_content = hub_content.replace(
        'import { LinkPageBriefingModal } from "./LinkPageBriefingModal";',
        'import { LinkPageBriefingModal } from "./LinkPageBriefingModal";\nimport { useBilling } from "@/components/dashboard/BillingGate";'
    )

if "const { canAccessLinkpage } = useBilling();" not in hub_content:
    hub_content = hub_content.replace(
        'export function StrategyHub() {\n  const searchParams = useSearchParams();',
        'export function StrategyHub() {\n  const searchParams = useSearchParams();\n  const { canAccessLinkpage } = useBilling();'
    )

# Estação 02 condition
estacao_02_old = '''          {/* Estação 02 */}
          <div className="lg:pl-8 flex flex-col justify-between gap-5">
            <div>
              <div className="flex items-center justify-between gap-2 mb-3">
                <span
                  className={`w-8 h-8 rounded-full flex items-center justify-center font-abhaya font-bold text-base ${
                    hasSubmittedLinkPage
                      ? "bg-[var(--mz-gold)] text-[#090909]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                  }`}
                >
                  {hasSubmittedLinkPage ? (
                    <Check className="w-4 h-4 stroke-[2.5]" />
                  ) : (
                    "2"
                  )}
                </span>
                <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                  {hasSubmittedLinkPage
                    ? "Briefing Enviado"
                    : "Passo 02 · Obrigatório"}
                </span>
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                Briefing & Materiais da Link Page
              </h3>
              <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                Envie sua bio, promessa, links prioritários e anexe fotos e
                logotipos para publicarmos sua Link Page oficial.
              </p>
            </div>

            <button
              type="button"
              onClick={() => setLinkPageModalOpen(true)}
              className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors w-fit cursor-pointer"
            >
              <span>
                {hasSubmittedLinkPage
                  ? "Gerenciar briefing e anexos"
                  : "Enviar briefing e anexar arquivos"}
              </span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>'''

estacao_02_new = '''          {/* Estação 02 */}
          <div className="lg:pl-8 flex flex-col justify-between gap-5">
            {canAccessLinkpage ? (
              <>
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span
                      className={`w-8 h-8 rounded-full flex items-center justify-center font-abhaya font-bold text-base ${
                        hasSubmittedLinkPage
                          ? "bg-[var(--mz-gold)] text-[#090909]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                      }`}
                    >
                      {hasSubmittedLinkPage ? (
                        <Check className="w-4 h-4 stroke-[2.5]" />
                      ) : (
                        "2"
                      )}
                    </span>
                    <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      {hasSubmittedLinkPage
                        ? "Briefing Enviado"
                        : "Passo 02 · Obrigatório"}
                    </span>
                  </div>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                    Briefing & Materiais da Link Page
                  </h3>
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                    Envie sua bio, promessa, links prioritários e anexe fotos e
                    logotipos para publicarmos sua Link Page oficial.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setLinkPageModalOpen(true)}
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors w-fit cursor-pointer"
                >
                  <span>
                    {hasSubmittedLinkPage
                      ? "Gerenciar briefing e anexos"
                      : "Enviar briefing e anexar arquivos"}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </>
            ) : (
              <>
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span className="w-8 h-8 rounded-full flex items-center justify-center bg-amber-500/10 text-amber-400 border border-amber-500/30">
                      <Lock className="w-4 h-4" />
                    </span>
                    <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-amber-400 font-semibold">
                      Exclusivo Plano Anual
                    </span>
                  </div>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                    Página Autoral & Subdomínio
                  </h3>
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                    A entrega e manufatura da Linkpage com subdomínio próprio e publicação em 5 dias úteis é exclusiva dos clientes do Plano Anual. Clientes de recorrência ou teste não possuem este benefício.
                  </p>
                </div>

                <a
                  href="https://wa.me/5511999999999?text=Ol%C3%A1%2C%20gostaria%20de%20fazer%20o%20upgrade%20para%20o%20Plano%20Anual%20do%20Marco%20Zero%20para%20liberar%20minha%20Linkpage"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:underline transition-colors w-fit cursor-pointer"
                >
                  <span>Fazer upgrade para o Plano Anual</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </>
            )}
          </div>'''

if estacao_02_old in hub_content:
    hub_content = hub_content.replace(estacao_02_old, estacao_02_new)

# Telemetria tab condition
telemetry_linkpage_old = '{evalFilter === "linkpage" && (\n              <motion.div\n                key="channel-linkpage"'
telemetry_linkpage_new = '''{evalFilter === "linkpage" && (
              !canAccessLinkpage ? (
                <div className="p-8 sm:p-12 rounded-3xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center space-y-4">
                  <div className="w-14 h-14 rounded-2xl bg-amber-500/10 border border-amber-500/30 text-amber-400 mx-auto flex items-center justify-center">
                    <Lock className="w-7 h-7" />
                  </div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-amber-400 block">
                    Benefício Exclusivo · Plano Anual
                  </span>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
                    Página Autoral & Subdomínio
                  </h3>
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-lg mx-auto leading-relaxed">
                    A manufatura da Link Page com subdomínio próprio, copy personalizada e telemetria de conversão em tempo real é um benefício exclusivo de clientes que contratam o Plano Anual do Marco Zero.
                  </p>
                  <div className="pt-2">
                    <a
                      href="https://wa.me/5511999999999?text=Ol%C3%A1%2C%20gostaria%20de%20fazer%20o%20upgrade%20para%20o%20Plano%20Anual%20do%20Marco%20Zero"
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-[var(--mz-gold)] text-black font-bold text-xs hover:brightness-110 transition-all shadow-md"
                    >
                      <Sparkles className="w-4 h-4" />
                      <span>Fazer Upgrade para o Plano Anual</span>
                      <ArrowRight className="w-4 h-4" />
                    </a>
                  </div>
                </div>
              ) : (
              <motion.div
                key="channel-linkpage"'''

if telemetry_linkpage_old in hub_content:
    hub_content = hub_content.replace(telemetry_linkpage_old, telemetry_linkpage_new)
    # add closing parenthesis for the ternary before </AnimatePresence>
    hub_content = hub_content.replace(
        '</motion.div>\n            )}\n\n            {evalFilter === "funil" && (',
        '</motion.div>\n              )\n            )}\n\n            {evalFilter === "funil" && ('
    )

hub_path.write_text(hub_content, encoding="utf-8")
print("StrategyHub.tsx patched!")


# --- Patch StudyFormModal.tsx ---
study_path = Path("frontend/components/dashboard/marco-zero/StudyFormModal.tsx")
study_content = study_path.read_text(encoding="utf-8")

if "useBilling" not in study_content:
    study_content = study_content.replace(
        'import { apiFetch } from "./api";',
        'import { apiFetch } from "./api";\nimport { useBilling } from "@/components/dashboard/BillingGate";'
    )

if "const { canAccessPersonaStudy, isTrial } = useBilling();" not in study_content:
    study_content = study_content.replace(
        'export function StudyFormModal({',
        'export function StudyFormModal({\n'
    )
    study_content = study_content.replace(
        '  const [saving, setSaving] = useState(false);',
        '  const [saving, setSaving] = useState(false);\n  const { canAccessPersonaStudy, isTrial } = useBilling();'
    )

# Guard in handleLaunchPrisma
launch_guard_old = '  const handleLaunchPrisma = async () => {\n    setLaunching(true);'
launch_guard_new = '''  const handleLaunchPrisma = async () => {
    if (!canAccessPersonaStudy) {
      setErrorMsg(
        "O Estudo de Persona e Dossiê PRISMA é exclusivo para assinantes. Durante o teste gratuito de 7 dias, você pode preencher o briefing e salvar o rascunho; para disparar a inteligência de mercado, ative sua assinatura."
      );
      return;
    }
    setLaunching(true);'''

if launch_guard_old in study_content:
    study_content = study_content.replace(launch_guard_old, launch_guard_new)

study_path.write_text(study_content, encoding="utf-8")
print("StudyFormModal.tsx patched!")
