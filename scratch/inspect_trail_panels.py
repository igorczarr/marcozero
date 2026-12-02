with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'<DiscoveryMap|<ConversionMap|<TrustPanel', text)]
for m in matches:
    print(text[m-100:m+150])
    print('='*50)
