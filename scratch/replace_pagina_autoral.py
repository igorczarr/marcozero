import os

TARGET_DIRS = ['frontend', 'modules', 'routers', 'database']

replacements = [
    ("Página Autoral", "Sua Página"),
    ("Página autoral", "Sua página"),
    ("página autoral", "sua página"),
    ("Pagina Autoral", "Sua Pagina"),
    ("Pagina autoral", "Sua pagina"),
    ("pagina autoral", "sua pagina"),
]

changed_files = []

for root_dir in TARGET_DIRS:
    for root, dirs, files in os.walk(root_dir):
        if 'node_modules' in root or '.git' in root or '.next' in root:
            continue
        for file in files:
            if not file.endswith(('.ts', '.tsx', '.py', '.json', '.md')):
                continue
            fpath = os.path.join(root, file)
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = content
                for old, new in replacements:
                    new_content = new_content.replace(old, new)
                
                if new_content != content:
                    with open(fpath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    changed_files.append(fpath)
            except Exception as e:
                print(f"Error processing {fpath}: {e}")

print(f"Modified {len(changed_files)} files:")
for f in changed_files:
    print(" -", f)
