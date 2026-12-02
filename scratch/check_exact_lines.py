with open('frontend/components/dashboard/marco-zero/StudyFormModal.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'canAccessPersonaStudy' in l:
        print(f"Line {i+1}: {l.strip()}")
