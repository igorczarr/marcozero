with open('frontend/components/dashboard/marco-zero/StudyFormModal.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Lines 70 to 95:")
for i in range(69, min(95, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")

print("\nLines 210 to 245:")
for i in range(209, min(245, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
