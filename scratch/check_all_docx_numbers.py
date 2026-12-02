import os
import re

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
files = os.listdir(uploaded_dir)

print(f"Total files in .user_uploaded: {len(files)}")
for f in files:
    if f.endswith('.docx'):
        # read first 500 chars to find Carta number
        import zipfile
        import xml.etree.ElementTree as ET
        try:
            with zipfile.ZipFile(os.path.join(uploaded_dir, f)) as z:
                xml = z.read('word/document.xml')
            tree = ET.fromstring(xml)
            texts = [n.text for n in tree.iter() if n.tag.endswith('}t') and n.text]
            t = ' '.join(texts[:50])
            m = re.search(r'CARTA\s+(\d+)', t, re.IGNORECASE)
            c_num = m.group(1) if m else "N/A"
            print(f"{f}: Carta {c_num} | {t[:80]}")
        except Exception as e:
            print(f"{f}: Error {e}")
