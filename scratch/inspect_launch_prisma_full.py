with open('frontend/components/dashboard/marco-zero/StudyFormModal.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(215, min(290, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
