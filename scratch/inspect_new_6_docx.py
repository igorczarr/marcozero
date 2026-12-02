import zipfile
import xml.etree.ElementTree as ET
import os

w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [
    'media_1795751323087_fabf8d8c.docx',
    'media_1795751323090_e157c71e.docx',
    'media_1795751323087_f3f10703.docx',
    'media_1795751323087_b62fe416.docx',
    'media_1795751323090_bb31affe.docx',
    'media_1795751323087_13bc55cf.docx'
]
uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"

for idx, f in enumerate(files):
    fpath = os.path.join(uploaded_dir, f)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    paras = [''.join([n.text for n in p.iter(f'{{{w_namespace}}}t') if n.text]).strip() for p in tree.iter(f'{{{w_namespace}}}p')]
    paras = [p for p in paras if p]
    full = '\n'.join(paras)
    
    print(f"\n[{idx+1}] File: {f} ({len(full)} chars)")
    print(f"    Preview: {paras[:4]}")
