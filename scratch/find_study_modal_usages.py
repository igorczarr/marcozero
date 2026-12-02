import os

matches = []
for root, dirs, files in os.walk('frontend'):
    if 'node_modules' in root or '.next' in root:
        continue
    for f in files:
        if f.endswith(('.tsx', '.ts')):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as fh:
                c = fh.read()
                if 'StudyFormModal' in c:
                    matches.append(p)

print("Files using StudyFormModal:")
for m in matches:
    print(" -", m)
