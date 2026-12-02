with open('frontend/components/dashboard/marco-zero/AnnualRetrospectivePanel.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

print("AnnualRetrospectivePanel length:", len(text))
for line in text.splitlines()[:60]:
    print(line)
