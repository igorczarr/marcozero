with open('modules/central/plan_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m = text.find('MILESTONES = [')
pos_m_end = text.find(']\n\n', pos_m)
print(text[pos_m:pos_m_end+3])
