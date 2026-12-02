with open(r'scratch\convite_sociedade_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(text[-1500:])
