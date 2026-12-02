import zipfile
import xml.etree.ElementTree as ET
import os

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

target_files = [
    ("Carta 39", "media_1795133081852_7f0a5951.docx"),
    ("Carta 41", "media_1795134804713_46560991.docx"),
    ("Carta 42", "media_1795137772070_0b0a6b15.docx"),
    ("Carta 17", "media_1794778834346_ebf8e78d.docx"),
    ("Carta 18", "media_1794780845964_e5fe9894.docx"),
    ("Carta 34", "media_1795126148019_e32c4297.docx"),
]

for label, fname in target_files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    paras = []
    for elem in tree.iter(f'{{{w_namespace}}}p'):
        t = ''.join([node.text for node in elem.iter(f'{{{w_namespace}}}t') if node.text]).strip()
        if t:
            paras.append(t)
            
    print(f"\n=== {label} ({fname}) ===")
    for i, p in enumerate(paras):
        if "MÓDULO" in p.upper() or "MODULO" in p.upper():
            print(f"  [Para {i}]: {p}")
