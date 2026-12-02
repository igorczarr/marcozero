import os

matches = []
for root, dirs, files in os.walk('.'):
    if 'node_modules' in root or '.git' in root or '.system_generated' in root or '.next' in root:
        continue
    for f in files:
        if f.endswith(('.py', '.ts', '.tsx', '.json', '.md')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fh:
                    c = fh.read()
                    if 'página autoral' in c.lower() or 'pagina autoral' in c.lower():
                        matches.append(p)
            except Exception:
                pass

print(f"Total files with 'pagina autoral': {len(matches)}")
for m in matches:
    print(" -", m)
