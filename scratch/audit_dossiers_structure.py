import os
import zipfile
import xml.etree.ElementTree as ET
import json

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [f for f in os.listdir(uploaded_dir) if f.endswith('.docx')]
files.sort(key=lambda x: os.path.getmtime(os.path.join(uploaded_dir, x)))

report = []

for fname in files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml_content = z.read('word/document.xml')
    tree = ET.fromstring(xml_content)
    texts = [node.text for node in tree.iter(f'{{{w_namespace}}}t') if node.text]
    full = ' '.join(texts)
    
    # Check for Carta / Letter designation
    import re
    c_match = re.search(r'CARTA\s+(\d+)', full[:300], re.IGNORECASE)
    l_match = re.search(r'LETTER\s+#?(\d+)', full[:300], re.IGNORECASE)
    
    num_str = ""
    if c_match:
        num_str = f"Carta {c_match.group(1)}"
    elif l_match:
        num_str = f"Letter #{l_match.group(1)}"
    else:
        num_str = "Sem número"
        
    # Check Module presence and positions
    m1_pos = full.upper().find("MÓDULO 1")
    if m1_pos == -1: m1_pos = full.upper().find("MODULO 1")
    
    m2_pos = full.upper().find("MÓDULO 2")
    if m2_pos == -1: m2_pos = full.upper().find("MODULO 2")
    
    m3_pos = full.upper().find("MÓDULO 3")
    if m3_pos == -1: m3_pos = full.upper().find("MODULO 3")
    
    # Check sub-elements of Module 3:
    has_ganchos = "GANCHO" in full.upper()
    has_carrossel = "CARROSSEL" in full.upper() or "SLIDE" in full.upper()
    has_anuncio = "ANÚNCIO" in full.upper() or "ANUNCIO" in full.upper()
    has_pilares = "8 PILARES" in full.upper() or "OITO PILARES" in full.upper()
    has_pautas = "24 PAUTAS" in full.upper() or "24 CONTEÚDOS" in full.upper() or "CALENDÁRIO" in full.upper()
    has_oferta = "OFERTA" in full.upper()
    has_garantia = "GARANTIA" in full.upper()
    
    m1_len = (m2_pos - m1_pos) if (m1_pos != -1 and m2_pos != -1) else 0
    m2_len = (m3_pos - m2_pos) if (m2_pos != -1 and m3_pos != -1) else 0
    m3_len = (len(full) - m3_pos) if m3_pos != -1 else 0
    
    report.append({
        "file": fname,
        "designation": num_str,
        "total_chars": len(full),
        "m1_pos": m1_pos,
        "m2_pos": m2_pos,
        "m3_pos": m3_pos,
        "m1_len": m1_len,
        "m2_len": m2_len,
        "m3_len": m3_len,
        "has_ganchos": has_ganchos,
        "has_carrossel": has_carrossel,
        "has_anuncio": has_anuncio,
        "has_pilares": has_pilares,
        "has_pautas": has_pautas,
        "has_oferta": has_oferta,
        "has_garantia": has_garantia
    })

print(f"{'Designação':<18} | {'Total':<6} | {'M1 Len':<7} | {'M2 Len':<7} | {'M3 Len':<7} | {'M3 Completo?':<12}")
print("-" * 75)
for r in report:
    m3_ok = (r['has_ganchos'] and r['has_carrossel'] and r['has_anuncio'] and (r['has_pilares'] or r['has_pautas']))
    m3_status = "COMPLETO" if m3_ok else "INCOMPLETO"
    print(f"{r['designation']:<18} | {r['total_chars']:<6} | {r['m1_len']:<7} | {r['m2_len']:<7} | {r['m3_len']:<7} | {m3_status}")
