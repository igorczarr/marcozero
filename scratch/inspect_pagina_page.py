with open('frontend/app/dashboard/pagina/page.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

print("Length of pagina/page.tsx:", len(text))
for line in text.splitlines()[:60]:
    print(line)
