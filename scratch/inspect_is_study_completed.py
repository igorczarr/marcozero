with open('modules/central/map_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('def is_study_form_completed(')
print(text[pos:pos+600])
