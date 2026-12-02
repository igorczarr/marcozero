with open('frontend/components/dashboard/BillingGate.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

print("BillingGate.tsx length:", len(text))
for line in text.splitlines()[:60]:
    print(line)
