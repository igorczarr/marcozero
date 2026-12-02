import zipfile
import xml.etree.ElementTree as ET
import os

w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [
    ('Fly_Fisherman', 'media_1795751323087_fabf8d8c.docx'),
    ('Rogue_Trader', 'media_1795751323090_e157c71e.docx'),
    ('Newsweek', 'media_1795751323087_f3f10703.docx'),
    ('The_Economist', 'media_1795751323087_b62fe416.docx'),
    ('Bottom_Line', 'media_1795751323090_bb31affe.docx'),
    ('WSJ', 'media_1795751323087_13bc55cf.docx')
]
uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"

for shortname, fname in files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    paras = [''.join([n.text for n in p.iter(f'{{{w_namespace}}}t') if n.text]).strip() for p in tree.iter(f'{{{w_namespace}}}p')]
    paras = [p for p in paras if p]
    
    print(f"==================== {shortname} ({len(paras)} paras) ====================")
    for i, p in enumerate(paras):
        if any(keyword in p.upper() for keyword in ['MÓDULO', 'MODULO', 'DEBRIEFING', 'TRANSCRIÇÃO', 'APLICAÇÃO', 'IMPLEMENTAÇÃO', '01 —', '02 —', '03 —', '01  ', '02  ', '03  ']):
            print(f"[{i:3d}] {p[:80]}")
    print()
