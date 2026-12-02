import zipfile
import xml.etree.ElementTree as ET
import os

w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [
    ('Estudo_Fly_Fisherman_Letter_4.docx', 'media_1795751323087_fabf8d8c.docx', 6, 3404),
    ('Estudo_Rogue_Trader_Letter_10.docx', 'media_1795751323090_e157c71e.docx', 5, 3438),
    ('Estudo_Newsweek_Letter_2.docx', 'media_1795751323087_f3f10703.docx', 4, 3406),
    ('Estudo_The_Economist_Letter_7.docx', 'media_1795751323087_b62fe416.docx', 3, 3436),
    ('Carta_44_Bottom_Line_Letter_6_Dossie_Completo.docx', 'media_1795751323090_bb31affe.docx', 2, 3431),
    ('Carta_43_Wall_Street_Journal_Letter_1_Dossie_Completo.docx', 'media_1795751323087_13bc55cf.docx', 1, 3408)
]
uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"

for name, fname, study_id, item_id in files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    paras = [''.join([n.text for n in p.iter(f'{{{w_namespace}}}t') if n.text]).strip() for p in tree.iter(f'{{{w_namespace}}}p')]
    paras = [p for p in paras if p]
    
    # find module markers
    m1_idx = [i for i, p in enumerate(paras) if 'módulo 1' in p.lower() or 'modulo 1' in p.lower() or 'transcrição' in p.lower() and 'integral' in p.lower()]
    m2_idx = [i for i, p in enumerate(paras) if 'módulo 2' in p.lower() or 'modulo 2' in p.lower() or 'debriefing' in p.lower()]
    m3_idx = [i for i, p in enumerate(paras) if 'módulo 3' in p.lower() or 'modulo 3' in p.lower() or 'aplicação' in p.lower() or 'implementação' in p.lower()]
    
    print(f"=== {name} ===")
    print(f"Total paras: {len(paras)}, Total chars: {sum(len(p) for p in paras)}")
    print(f"First 3 paras: {paras[:3]}")
    print(f"M1 matches: {[(idx, paras[idx][:60]) for idx in m1_idx[:3]]}")
    print(f"M2 matches: {[(idx, paras[idx][:60]) for idx in m2_idx[:3]]}")
    print(f"M3 matches: {[(idx, paras[idx][:60]) for idx in m3_idx[:3]]}")
    print()
