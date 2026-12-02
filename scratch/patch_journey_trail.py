with open("frontend/components/dashboard/marco-zero/JourneyTrail.tsx", "r", encoding="utf-8") as f:
    content = f.read()

target1 = """    before_after: { dimension: string; before: string; after: string }[];
    transfer_to_month_3?: string[];"""

repl1 = """    before_after: { dimension: string; before: string; after: string }[];
    transfer_to_month_2?: string[];
    transfer_to_month_3?: string[];"""

target2 = """                <Badge tone="gold">
                  {activeMonthNumber >= 12
                    ? "Base do Mês 11 Recebida"
                    : activeMonthNumber >= 11
                    ? "Base do Mês 10 Recebida"
                    : activeMonthNumber >= 10
                    ? "Base do Mês 9 Recebida"
                    : activeMonthNumber >= 9
                    ? "Base do Mês 8 Recebida"
                    : activeMonthNumber >= 8
                    ? "Base do Mês 7 Recebida"
                    : activeMonthNumber >= 7
                    ? "Base do Mês 6 Recebida"
                    : activeMonthNumber >= 6
                    ? "Base do Mês 5 Recebida"
                    : activeMonthNumber >= 5
                    ? "Base do Mês 4 Recebida"
                    : activeMonthNumber >= 4
                    ? "Base do Mês 3 Recebida"
                    : activeMonthNumber === 3
                    ? "Base do Mês 2 Recebida"
                    : data.continuity_panel?.prisma_study
                    ? "PRISMA Conectado"
                    : "Base Mês 1"}
                </Badge>"""

repl2 = """                <Badge tone="gold">
                  {activeMonthNumber >= 12
                    ? "Base do Mês 11 + Ciclo 2"
                    : activeMonthNumber >= 11
                    ? "Base do Mês 10 Recebida"
                    : activeMonthNumber >= 10
                    ? "Base do Mês 9 Recebida"
                    : activeMonthNumber >= 9
                    ? "Base do Mês 8 Recebida"
                    : activeMonthNumber >= 8
                    ? "Base do Mês 7 Recebida"
                    : activeMonthNumber >= 7
                    ? "Base do Mês 6 Recebida"
                    : activeMonthNumber >= 6
                    ? "Base do Mês 5 Recebida"
                    : activeMonthNumber >= 5
                    ? "Base do Mês 4 Recebida"
                    : activeMonthNumber >= 4
                    ? "Base do Mês 3 Recebida"
                    : activeMonthNumber === 3
                    ? "Base do Mês 2 Recebida"
                    : activeMonthNumber === 2
                    ? "Base do Mês 1 Recebida"
                    : data.continuity_panel?.prisma_study
                    ? "PRISMA Conectado"
                    : "Fundação Inicial"}
                </Badge>"""

target3 = """                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 12:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.open_question}
                      </span>
                    </div>
                  </>"""

repl3 = """                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 12:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.open_question}
                      </span>
                    </div>
                    {data.continuity_panel?.month12_transfer_to_cycle_2 && (
                      <div className="pt-2.5 mt-2.5 border-t border-[var(--mz-rule)] space-y-1">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                          Passagem para o Ciclo 2 (Ano 2)
                        </span>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Retrospectiva:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.annual_retrospective_summary}
                          </span>
                        </div>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Memória Estratégica:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.strategic_memory_vault}
                          </span>
                        </div>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Meta Ano 2:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.primary_commercial_goal}
                          </span>
                        </div>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Primeira Missão Ciclo 2:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.first_mission_cycle_2}
                          </span>
                        </div>
                      </div>
                    )}
                  </>"""

assert target1 in content, "target1 not found"
assert target2 in content, "target2 not found"
assert target3 in content, "target3 not found"

content = content.replace(target1, repl1, 1)
content = content.replace(target2, repl2, 1)
content = content.replace(target3, repl3, 1)

with open("frontend/components/dashboard/marco-zero/JourneyTrail.tsx", "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully updated JourneyTrail.tsx!")
