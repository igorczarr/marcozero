import os

p = 'modules/central/plan_engine.py'
with open(p, 'r', encoding='utf-8') as f:
    text = f.read()

target = '    if mission.status not in ACTIVE:\n        raise ValueError("Só é possível concluir a missão em foco.")'
replacement = '    allowed_statuses = ("CURRENT", "IN_PROGRESS", "PLANNED", "BLOCKED", "SNOOZED", "READY")\n    if mission.status not in allowed_statuses:\n        raise ValueError("Só é possível concluir missões disponíveis ou em andamento.")'

if target not in text:
    target = target.replace('\n', '\r\n')
    replacement = replacement.replace('\n', '\r\n')

assert target in text, "Target string not found in plan_engine.py"
new_text = text.replace(target, replacement, 1)

with open(p, 'w', encoding='utf-8') as f:
    f.write(new_text)

print("plan_engine.py successfully updated!")
