import os
import zipfile
import xml.etree.ElementTree as ET

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def get_doc_info(filepath):
    try:
        with zipfile.ZipFile(filepath) as z:
            xml_content = z.read('word/document.xml')
        tree = ET.fromstring(xml_content)
        texts = [node.text for node in tree.iter(f'{{{w_namespace}}}t') if node.text]
        full_text = ' '.join(texts)
        
        # Check title and modules
        has_m1 = "MÓDULO 1" in full_text.upper() or "MODULO 1" in full_text.upper()
        has_m2 = "MÓDULO 2" in full_text.upper() or "MODULO 2" in full_text.upper()
        has_m3 = "MÓDULO 3" in full_text.upper() or "MODULO 3" in full_text.upper()
        
        preview = full_text[:300].strip()
        
        return {
            "file": os.path.basename(filepath),
            "size": os.path.getsize(filepath),
            "chars": len(full_text),
            "has_m1": has_m1,
            "has_m2": has_m2,
            "has_m3": has_m3,
            "preview": preview
        }
    except Exception as e:
        return {"file": os.path.basename(filepath), "error": str(e)}

files = [os.path.join(uploaded_dir, f) for f in os.listdir(uploaded_dir) if f.endswith('.docx')]
files.sort(key=lambda x: os.path.getmtime(x))

print(f"Total docx files: {len(files)}\n")
results = []
for f in files:
    info = get_doc_info(f)
    results.append(info)
    m_status = f"M1:{'Y' if info.get('has_m1') else 'N'} M2:{'Y' if info.get('has_m2') else 'N'} M3:{'Y' if info.get('has_m3') else 'N'}"
    print(f"[{info.get('file')}] ({info.get('chars')} chars) [{m_status}]")
    print(f"   Preview: {info.get('preview')[:120]}...\n")

import json
with open('scratch/uploaded_docx_audit.json', 'w', encoding='utf-8') as out:
    json.dump(results, out, indent=2, ensure_ascii=False)
