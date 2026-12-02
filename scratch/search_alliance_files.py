import os

workspace = r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite'
desktop = r'c:\Users\igorc\OneDrive\Desktop'
downloads = r'c:\Users\igorc\Downloads'

def search_files(dir_path):
    matches = []
    if not os.path.exists(dir_path):
        return matches
    for root, dirs, files in os.walk(dir_path):
        if 'node_modules' in root or '.git' in root or '.next' in root:
            continue
        for f in files:
            lower = f.lower()
            if any(k in lower for k in ['alliance', 'exclusive invitation', 'simon munton', 'port phillip', '8. your']):
                matches.append(os.path.join(root, f))
    return matches

print("Workspace matches:", search_files(workspace))
print("Desktop matches:", search_files(desktop))
print("Downloads matches:", search_files(downloads))
