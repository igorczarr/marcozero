import zipfile
import xml.etree.ElementTree as ET
import os

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

check_files = [
    ("Carta 17", "media_1794778834346_ebf8e78d.docx"),
    ("Carta 18", "media_1794780845964_e5fe9894.docx"),
    ("Carta 25", "media_1795044553488_39dd1445.docx"),
    ("Carta 31", "media_1795069926725_534a6661.docx"),
    ("Carta 32", "media_1795071087473_88643e51.docx"),
    ("Carta 35", "media_1795126918643_97868f93.docx"),
    ("Carta 36", "media_1795128593118_302becc6.docx"),
]

for label, fname in check_files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    paras = []
    for elem in tree.iter(f'{{{w_namespace}}}p'):
        t = ''.join([node.text for node in elem.iter(f'{{{w_namespace}}}t') if node.text]).strip()
        if t:
            paras.append(t)
            
    print(f"\n==================== {label} ({fname}) ====================")
    for i, p in enumerate(paras):
        if any(k in p.upper() for k in ["MÓDULO", "MODULO", "TRANSCRIÇÃO", "TRADUÇÃO", "DEBRIEFING", "APLICAÇÃO", "APLICACAO", "TEMPLATES", "DESDOBRAMENTOS"]):
            print(f"  [{i}]: {p[:100]}")
