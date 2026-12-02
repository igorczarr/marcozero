with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'month.*1|month_meta|month === 1|selectedPhase\?\.month === 1', text)]
for m in matches[:10]:
    print(text[m-20:m+150])
    print('---')
