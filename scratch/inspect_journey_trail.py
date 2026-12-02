with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

print("JourneyTrail.tsx length:", len(text))
for line in text.splitlines()[:60]:
    print(line)
