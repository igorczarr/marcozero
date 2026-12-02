with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
pos_import = text.find('import { DiscoveryMap }')
print("Import pos:\n", text[pos_import:pos_import+300])

pos_state = text.find('const [month4ViewMode')
print("\nState pos:\n", text[pos_state-50:pos_state+300])

pos_render = text.find('{activePhase?.month === 4 && month4ViewMode')
print("\nRender pos:\n", text[pos_render-150:pos_render+200])
