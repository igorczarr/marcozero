with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1585, min(1615, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
