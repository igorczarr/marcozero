import os
import glob

pages = glob.glob(r'frontend\app\**\page.tsx', recursive=True)
for p in pages:
    with open(p, 'r', encoding='utf-8') as f:
        content = f.read()
    if 'params' in content:
        print(f"File {p} has params:")
        for line in content.splitlines():
            if 'params' in line and ('export default' in line or 'function' in line or 'interface' in line or 'type' in line):
                print(f"   {line}")
