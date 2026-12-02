with open('modules/central/catalog.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("catalog.py length:", len(text))
pos_cat = text.find('CATALOG = [')
print("CATALOG = [ at pos:", pos_cat)
