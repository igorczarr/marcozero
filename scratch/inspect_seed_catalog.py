with open('modules/central/plan_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('def seed_catalog(')
print(text[pos:pos+700])
