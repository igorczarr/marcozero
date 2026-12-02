import os
import zipfile
import xml.etree.ElementTree as ET
import re
import json

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [f for f in os.listdir(uploaded_dir) if f.endswith('.docx')]
files.sort(key=lambda x: os.path.getmtime(os.path.join(uploaded_dir, x)))

results = []

for fname in files:
    fpath = os.path.join(uploaded_dir, fname)
    with zipfile.ZipFile(fpath) as z:
        xml_content = z.read('word/document.xml')
    tree = ET.fromstring(xml_content)
    paras = []
    for elem in tree.iter(f'{{{w_namespace}}}p'):
        t = ''.join([node.text for node in elem.iter(f'{{{w_namespace}}}t') if node.text]).strip()
        if t:
            paras.append(t)
            
    full = '\n'.join(paras)
    
    c_match = re.search(r'CARTA\s+(\d+)', full[:300], re.IGNORECASE)
    l_match = re.search(r'LETTER\s+#?(\d+)', full[:300], re.IGNORECASE)
    
    num_str = f"Carta {c_match.group(1)}" if c_match else (f"Letter #{l_match.group(1)}" if l_match else "Sem número")
    
    # Check title line
    title_line = ""
    for p in paras[:10]:
        if any(k in p.upper() for k in ['CARTA', 'LETTER', 'ESTUDO', 'ARQUIVO', 'BIBLIOTECA', 'DOSSIÊ']):
            title_line += p + " | "
            
    # Find actual start of M1, M2, M3
    # Look for paragraph that is exactly or starts with MÓDULO 1, MÓDULO 2, MÓDULO 3
    p_m1 = -1
    p_m2 = -1
    p_m3 = -1
    
    for i, p in enumerate(paras):
        pu = p.upper()
        if (pu.startswith("MÓDULO 1") or pu.startswith("MODULO 1")) and any(k in pu for k in ['TRANSCRIÇÃO', 'TRADUÇÃO', 'TEXTO INTEGRAL']):
            p_m1 = i
        elif (pu.startswith("MÓDULO 2") or pu.startswith("MODULO 2")) and any(k in pu for k in ['DEBRIEFING', 'ESTUDO', 'ANÁLISE', 'ESTRATÉGICO']):
            p_m2 = i
        elif (pu.startswith("MÓDULO 3") or pu.startswith("MODULO 3")) and any(k in pu for k in ['DESDOBRAMENTOS', 'APLICAÇÃO', 'APLICACAO', 'TEMPLATES', 'GANCHOS', 'EXTRAÇÃO']):
            p_m3 = i

    m1_text = '\n'.join(paras[p_m1:p_m2]) if (p_m1 != -1 and p_m2 != -1 and p_m2 > p_m1) else ""
    m2_text = '\n'.join(paras[p_m2:p_m3]) if (p_m2 != -1 and p_m3 != -1 and p_m3 > p_m2) else ""
    m3_text = '\n'.join(paras[p_m3:]) if p_m3 != -1 else ""
    
    # Check deliverable sub-items in M3:
    # Standard Módulo 3 has:
    # 1. 5 Ganchos estratégicos
    # 2. Template de Anúncio (geralmente em blocos ou estrutura preenchível)
    # 3. Template de Carrossel (geralmente 12 slides)
    # 4. Linha Editorial (8 pilares)
    # 5. Calendário/Matriz de 24 pautas
    # 6. Arquitetura de Oferta
    # 7. Modelo de Garantia
    
    m3u = m3_text.upper()
    has_5_ganchos = ("GANCHO 1" in m3u or "GANCHO 01" in m3u or "1." in m3u) and "GANCHO" in m3u
    has_carrossel_12 = "12 SLIDES" in m3u or "SLIDE 12" in m3u or "SLIDE 01" in m3u or "CARROSSEL" in m3u
    has_anuncio = "ANÚNCIO" in m3u or "ANUNCIO" in m3u
    has_8_pilares = "8 PILARES" in m3u or "OITO PILARES" in m3u or "PILAR 8" in m3u or "PILAR 1" in m3u
    has_24_pautas = "24 PAUTAS" in m3u or "24 CONTEÚDOS" in m3u or "PAUTA 24" in m3u or "SEMANA 8" in m3u or "24" in m3u
    has_oferta = "OFERTA" in m3u
    has_garantia = "GARANTIA" in m3u
    
    results.append({
        "file": fname,
        "designation": num_str,
        "title": paras[0] if paras else "",
        "p_m1": p_m1,
        "p_m2": p_m2,
        "p_m3": p_m3,
        "m1_chars": len(m1_text),
        "m2_chars": len(m2_text),
        "m3_chars": len(m3_text),
        "has_m1": p_m1 != -1 and len(m1_text) > 3000,
        "has_m2": p_m2 != -1 and len(m2_text) > 3000,
        "has_m3": p_m3 != -1 and len(m3_text) > 3000,
        "has_5_ganchos": has_5_ganchos,
        "has_carrossel_12": has_carrossel_12,
        "has_anuncio": has_anuncio,
        "has_8_pilares": has_8_pilares,
        "has_24_pautas": has_24_pautas,
        "has_oferta": has_oferta,
        "has_garantia": has_garantia
    })

print(f"{'Designação':<12} | {'M1':<7} | {'M2':<7} | {'M3':<7} | {'Ganch':<5} | {'Carr':<5} | {'Anún':<5} | {'Pilar':<5} | {'Pauta':<5} | {'Ofert':<5} | {'Garan':<5} | {'Status'}")
print("-" * 105)
for r in results:
    missing = []
    if not r['has_m1']: missing.append("M1 ausente/curto")
    if not r['has_m2']: missing.append("M2 ausente/curto")
    if not r['has_m3']: missing.append("M3 ausente/curto")
    if not r['has_5_ganchos']: missing.append("Sem 5 Ganchos")
    if not r['has_carrossel_12']: missing.append("Sem Carrossel 12 slides")
    if not r['has_anuncio']: missing.append("Sem Anúncio")
    if not r['has_8_pilares']: missing.append("Sem 8 Pilares")
    if not r['has_24_pautas']: missing.append("Sem 24 Pautas")
    if not r['has_oferta']: missing.append("Sem Oferta")
    if not r['has_garantia']: missing.append("Sem Garantia")
    
    st = "PADRÃO OK" if not missing else "; ".join(missing)
    g = "Y" if r['has_5_ganchos'] else "N"
    c = "Y" if r['has_carrossel_12'] else "N"
    a = "Y" if r['has_anuncio'] else "N"
    pi = "Y" if r['has_8_pilares'] else "N"
    pa = "Y" if r['has_24_pautas'] else "N"
    o = "Y" if r['has_oferta'] else "N"
    ga = "Y" if r['has_garantia'] else "N"
    print(f"{r['designation']:<12} | {r['m1_chars']:<7} | {r['m2_chars']:<7} | {r['m3_chars']:<7} | {g:<5} | {c:<5} | {a:<5} | {pi:<5} | {pa:<5} | {o:<5} | {ga:<5} | {st}")

with open('scratch/detailed_dossier_matrix.json', 'w', encoding='utf-8') as out:
    json.dump(results, out, indent=2, ensure_ascii=False)
