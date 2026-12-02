with open("modules/central/journey_catalog.py", "r", encoding="utf-8") as f:
    content = f.read()

target1 = """MONTH_04_META = {
    "theme": "Encontrabilidade e distribuição inteligente","""
repl1 = """MONTH_04_META = {
    "month": 4,
    "theme": "Encontrabilidade e distribuição inteligente","""

target2 = """MONTH_05_META = {
    "theme": "Conversão e redução de atrito","""
repl2 = """MONTH_05_META = {
    "month": 5,
    "theme": "Conversão e redução de atrito","""

assert target1 in content, "target1 not found"
assert target2 in content, "target2 not found"

content = content.replace(target1, repl1, 1)
content = content.replace(target2, repl2, 1)

with open("modules/central/journey_catalog.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully added month key to MONTH_04_META and MONTH_05_META!")
