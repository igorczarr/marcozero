with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'selectedPhase\?\.month ===', text)]
for m in matches:
    print(text[m:m+160])
    print('---')
