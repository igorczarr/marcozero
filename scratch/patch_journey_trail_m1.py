with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Add import
old_import = 'import { DiscoveryMap } from "./DiscoveryMap";'
new_import = 'import { DossieVantagemPanel } from "./DossieVantagemPanel";\nimport { DiscoveryMap } from "./DiscoveryMap";'
assert old_import in text
text = text.replace(old_import, new_import, 1)

# 2. Add state
old_state = 'const [month4ViewMode, setMonth4ViewMode] = useState<"missions" | "discovery_map">("missions");'
new_state = 'const [month1ViewMode, setMonth1ViewMode] = useState<"missions" | "dossie">("missions");\n  const [month4ViewMode, setMonth4ViewMode] = useState<"missions" | "discovery_map">("missions");'
assert old_state in text
text = text.replace(old_state, new_state, 1)

# 3. Add toggle buttons right before the month 4 toggle button
old_toggle_start = '{activePhase?.month === 4 && ('
month1_toggle = '''{activePhase?.month === 1 && (
        <div className="flex items-center gap-1.5 p-1 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-border)] w-fit mb-4">
          <button
            onClick={() => setMonth1ViewMode("missions")}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all cursor-pointer ${
              month1ViewMode === "missions"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            Trilha de Missões (12)
          </button>
          <button
            onClick={() => setMonth1ViewMode("dossie")}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all cursor-pointer flex items-center gap-1.5 ${
              month1ViewMode === "dossie"
                ? "bg-emerald-500 text-black shadow-sm font-bold"
                : "text-emerald-400 hover:text-[var(--mz-text)]"
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            Dossiê de Vantagem
          </button>
        </div>
      )}

      '''
assert old_toggle_start in text
text = text.replace(old_toggle_start, month1_toggle + old_toggle_start, 1)

# 4. Add render of DossieVantagemPanel
old_render = '{activePhase?.month === 4 && month4ViewMode === "discovery_map" ? ('
new_render = '''{activePhase?.month === 1 && month1ViewMode === "dossie" ? (
        <DossieVantagemPanel
          brandName={data.continuity_panel?.briefing_hypotheses?.brand || data.continuity_panel?.briefing_hypotheses?.offer || "sua empresa"}
          niche={data.continuity_panel?.briefing_hypotheses?.niche || "Serviços Especializados"}
          offer={data.continuity_panel?.briefing_hypotheses?.offer || "Oferta Prioritária"}
          ticket={data.continuity_panel?.briefing_hypotheses?.ticket || "Sob Consulta"}
          onSelectMission={(code) => {
            const m = activePhase.missions.find((x) => x.code === code);
            if (m) setSelectedMission(m);
            setMonth1ViewMode("missions");
          }}
        />
      ) : ''' + old_render

assert old_render in text
text = text.replace(old_render, new_render, 1)

with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated JourneyTrail.tsx with DossieVantagemPanel successfully!")
