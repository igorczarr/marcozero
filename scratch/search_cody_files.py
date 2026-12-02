import os

search_dirs = [
    r'c:\Users\igorc\OneDrive\Desktop',
    r'c:\Users\igorc\Downloads',
    r'c:\Users\igorc\Documents'
]

found_files = []
for d in search_dirs:
    if os.path.exists(d):
        for root, dirs, files in os.walk(d):
            # limit depth to avoid deep scanning node_modules if any
            if 'node_modules' in root or '.git' in root or '.next' in root:
                continue
            for f in files:
                if 'cody' in f.lower() or 'sherwin' in f.lower():
                    found_files.append(os.path.join(root, f))

print(f"Found {len(found_files)} files:")
for f in found_files:
    print(f)
