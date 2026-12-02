with open('routers/central.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('/map')
print(text[pos:pos+1500])
