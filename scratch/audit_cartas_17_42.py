import os
import zipfile
import xml.etree.ElementTree as ET
import re
import json

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [f for f in os.listdir(uploaded_dir) if f.endswith('.docx')]
files.sort(key=lambda x: os.path.getmtime(os.path.join(uploaded_dir, x)))

carta_files = []
for fname in files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    paras = [''.join([n.text for n in p.iter(f'{{{w_namespace}}}t') if n.text]).strip() for p in tree.iter(f'{{{w_namespace}}}p')]
    paras = [p for p in paras if p]
    full = '\n'.join(paras)
    
    c_match = re.search(r'CARTA\s+(\d+)', full[:300], re.IGNORECASE)
    l_match = re.search(r'LETTER\s+#?(\d+)', full[:300], re.IGNORECASE)
    
    num_val = None
    if c_match:
        num_val = int(c_match.group(1))
        name = f"Carta {num_val}"
    elif l_match:
        num_val = int(l_match.group(1))
        name = f"Letter #{num_val}"
    else:
        name = "Outro"
        
    carta_files.append({
        "file": fname,
        "name": name,
        "num": num_val,
        "full": full,
        "paras": paras
    })

print(f"Total files: {len(carta_files)}")

# Check Carta 17 to 42
analysis = {}
for cf in carta_files:
    if cf['num'] and cf['name'].startswith('Carta'):
        c_num = cf['num']
        full = cf['full']
        u = full.upper()
        
        # Check M1, M2, M3
        has_m1_hdr = ("MÓDULO 1 —" in u or "MODULO 1 —" in u or "MÓDULO 1\n" in u or "MÓDULO 1 /" in u)
        has_m2_hdr = ("MÓDULO 2 —" in u or "MODULO 2 —" in u or "MÓDULO 2\n" in u or "MÓDULO 2 /" in u)
        has_m3_hdr = ("MÓDULO 3 —" in u or "MODULO 3 —" in u or "MÓDULO 3\n" in u or "MÓDULO 3 /" in u)
        
        # Sub-components
        has_ganchos_5 = "GANCHO" in u and ("GANCHO 01" in u or "GANCHO 1" in u or "CINCO GANCHOS" in u or "5 GANCHOS" in u or "CINCO VARIAÇÕES" in u)
        has_anuncio = "ANÚNCIO" in u or "ANUNCIO" in u
        has_carrossel_12 = ("CARROSSEL" in u or "SLIDE" in u) and ("12 SLIDES" in u or "SLIDE 12" in u or "SLIDE 01" in u or "12" in u)
        has_8_pilares = "8 PILARES" in u or "OITO PILARES" in u or "PILARES EDITORIAIS" in u or "PILAR 8" in u
        has_24_pautas = "24 PAUTAS" in u or "24 CONTEÚDOS" in u or "CALENDÁRIO EDITORIAL" in u or "CALENDARIO EDITORIAL" in u or "24" in u
        has_oferta = "ARQUITETURA DE OFERTA" in u or "MODELO DE OFERTA" in u or "OFERTA" in u
        has_garantia = "MODELO DE GARANTIA" in u or "GARANTIA RESPONSÁVEL" in u or "GARANTIA" in u
        has_checklist = "CHECKLIST DE INTEGRIDADE" in u or "CHECKLIST" in u
        
        analysis[c_num] = {
            "name": cf['name'],
            "file": cf['file'],
            "total_chars": len(full),
            "has_m1_hdr": has_m1_hdr,
            "has_m2_hdr": has_m2_hdr,
            "has_m3_hdr": has_m3_hdr,
            "has_ganchos_5": has_ganchos_5,
            "has_anuncio": has_anuncio,
            "has_carrossel_12": has_carrossel_12,
            "has_8_pilares": has_8_pilares,
            "has_24_pautas": has_24_pautas,
            "has_oferta": has_oferta,
            "has_garantia": has_garantia,
            "has_checklist": has_checklist
        }

for c_num in sorted(analysis.keys()):
    a = analysis[c_num]
    deviations = []
    if not a['has_m1_hdr']: deviations.append("Módulo 1 sem cabeçalho padrão")
    if not a['has_m2_hdr']: deviations.append("Módulo 2 sem cabeçalho padrão")
    if not a['has_m3_hdr']: deviations.append("Módulo 3 sem cabeçalho padrão")
    if not a['has_ganchos_5']: deviations.append("Sem 5 ganchos")
    if not a['has_anuncio']: deviations.append("Sem template de anúncio")
    if not a['has_carrossel_12']: deviations.append("Sem carrossel 12 slides")
    if not a['has_8_pilares']: deviations.append("Sem 8 pilares editoriais")
    if not a['has_24_pautas']: deviations.append("Sem 24 pautas / calendário")
    if not a['has_oferta']: deviations.append("Sem arquitetura de oferta")
    if not a['has_garantia']: deviations.append("Sem modelo de garantia")
    if not a['has_checklist']: deviations.append("Sem checklist de integridade")
    
    st = "100% COMPLETO" if not deviations else "DESVIOS: " + "; ".join(deviations)
    print(f"Carta {c_num:2d} ({a['total_chars']:5d} chars): {st}")
