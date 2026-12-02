with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    ') : {activePhase?.month === 4 && month4ViewMode === "discovery_map" ? (',
    ') : activePhase?.month === 4 && month4ViewMode === "discovery_map" ? ('
)

with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed ternary syntax in JourneyTrail.tsx!")
