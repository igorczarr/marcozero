# Fix DossieVantagemPanel.tsx
with open('frontend/components/dashboard/marco-zero/DossieVantagemPanel.tsx', 'r', encoding='utf-8') as f:
    dossie_text = f.read()

# Replace nicho with niche
dossie_text = dossie_text.replace('{nicho}', '{niche}')

# Replace Badge usage with clean Tailwind span badges or valid tone
# Replace all <Badge ...> with <span className="...">
import re
dossie_text = re.sub(r'<Badge[^>]*variant="[^"]*"[^>]*className="([^"]*)"[^>]*>(.*?)</Badge>', r'<span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium \1">\2</span>', dossie_text, flags=re.DOTALL)
# Also any remaining <Badge className="...">
dossie_text = re.sub(r'<Badge[^>]*className="([^"]*)"[^>]*>(.*?)</Badge>', r'<span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium \1">\2</span>', dossie_text, flags=re.DOTALL)

with open('frontend/components/dashboard/marco-zero/DossieVantagemPanel.tsx', 'w', encoding='utf-8') as f:
    f.write(dossie_text)

# Fix JourneyTrail.tsx
with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    trail_text = f.read()

# Add Sparkles to imports if missing
if 'Sparkles,' not in trail_text and ', Sparkles' not in trail_text:
    trail_text = trail_text.replace('Sliders,', 'Sliders,\n  Sparkles,', 1)

# Fix setSelectedMissionId
trail_text = trail_text.replace(
    'if (m) setSelectedMission(m);',
    'if (m) setSelectedMissionId(m.id);'
)

with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'w', encoding='utf-8') as f:
    f.write(trail_text)

print("Fixed DossieVantagemPanel.tsx and JourneyTrail.tsx successfully!")
