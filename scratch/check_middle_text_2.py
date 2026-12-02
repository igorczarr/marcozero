with open('scratch/exclusive_invitation_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

snippet = text[98800:101000]
print(snippet)
