with open('modules/central/map_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('def build_map_view(')
print(text[pos:pos+2000])
