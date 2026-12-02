with open('frontend/components/dashboard/marco-zero/StudyFormModal.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'canAccessPersonaStudy', text)]
print("Matches for canAccessPersonaStudy:", len(matches))
for m in matches:
    print(text[m-30:m+50].replace('\n', ' '))
