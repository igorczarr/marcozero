with open('frontend/components/dashboard/marco-zero/StrategyHub.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'buildStudyVolumes' in l:
        for j in range(i, min(i+120, len(lines))):
            print(f"{j+1}: {lines[j]}", end="")
        break
