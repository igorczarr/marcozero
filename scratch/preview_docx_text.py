with open(r'scratch\renda_automatica_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print("File size:", len(text))
print("Start preview:")
print(text[:800])
print("\n" + "="*50 + "\nEnd preview:")
print(text[-800:])
