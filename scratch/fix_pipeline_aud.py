path = 'modules/prisma_engine/pipeline.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = '{"lever": "Aquisição & Atração", "status": "gargalo" if "1000" in b.get("current_audience_size", "") else "estável"'
replacement = '{"lever": "Aquisição & Atração", "status": "gargalo" if "1000" in str(b.get("current_audience_size", "")) else "estável"'

normalized_content = content.replace('\r\n', '\n')
if target in normalized_content:
    new_content = normalized_content.replace(target, replacement)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Fixed audience size check in pipeline.py")
else:
    print("Target not found in pipeline.py")
