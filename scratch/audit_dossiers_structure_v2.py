import os
import zipfile
import xml.etree.ElementTree as ET
import re

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [f for f in os.listdir(uploaded_dir) if f.endswith('.docx')]
files.sort(key=lambda x: os.path.getmtime(os.path.join(uploaded_dir, x)))

detailed_audit = []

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
            
    full_text = '\n'.join(paras)
    
    # Identify title and Carta number
    c_match = re.search(r'CARTA\s+(\d+)', full_text[:400], re.IGNORECASE)
    l_match = re.search(r'LETTER\s+#?(\d+)', full_text[:400], re.IGNORECASE)
    designation = f"Carta {c_match.group(1)}" if c_match else (f"Letter #{l_match.group(1)}" if l_match else "Sem número")
    
    # Find all occurrences of Módulo 1, 2, 3
    m1_matches = [m.start() for m in re.finditer(r'MÓDULO\s+1|MODULO\s+1', full_text, re.IGNORECASE)]
    m2_matches = [m.start() for m in re.finditer(r'MÓDULO\s+2|MODULO\s+2', full_text, re.IGNORECASE)]
    m3_matches = [m.start() for m in re.finditer(r'MÓDULO\s+3|MODULO\s+3', full_text, re.IGNORECASE)]
    
    # Real section headers are usually the last or main occurrence
    # Let's find where the actual section starts
    m1_actual = -1
    for pos in m1_matches:
        # check if line starts with MÓDULO 1
        snippet = full_text[pos:pos+60].upper()
        if any(k in snippet for k in ['TRANSCRIÇÃO', 'TRADUÇÃO', 'TEXTO INTEGRAL', 'PÁGINA', 'PAGE']):
            m1_actual = pos
            break
    if m1_actual == -1 and m1_matches:
        m1_actual = m1_matches[-1]
        
    m2_actual = -1
    for pos in m2_matches:
        snippet = full_text[pos:pos+60].upper()
        if any(k in snippet for k in ['DEBRIEFING', 'ANÁLISE', 'ESTRATÉGICO', 'ESTRATEGICO', 'ENGENHARIA']):
            m2_actual = pos
            break
    if m2_actual == -1 and m2_matches:
        m2_actual = m2_matches[-1]
        
    m3_actual = -1
    for pos in m3_matches:
        snippet = full_text[pos:pos+60].upper()
        if any(k in snippet for k in ['TEMPLATES', 'APLICAÇÃO', 'APLICACAO', 'DESDOBRAMENTOS', 'GANCHOS', 'PRÁTICA', 'PRATICA']):
            m3_actual = pos
            break
    if m3_actual == -1 and m3_matches:
        m3_actual = m3_matches[-1]
        
    m1_chars = (m2_actual - m1_actual) if (m1_actual != -1 and m2_actual != -1 and m2_actual > m1_actual) else 0
    m2_chars = (m3_actual - m2_actual) if (m2_actual != -1 and m3_actual != -1 and m3_actual > m2_actual) else 0
    m3_chars = (len(full_text) - m3_actual) if m3_actual != -1 else 0
    
    # Check key deliverable markers in M3
    m3_text = full_text[m3_actual:] if m3_actual != -1 else ""
    has_ganchos = "GANCHO" in m3_text.upper()
    has_carrossel = "CARROSSEL" in m3_text.upper() or "SLIDE" in m3_text.upper()
    has_anuncio = "ANÚNCIO" in m3_text.upper() or "ANUNCIO" in m3_text.upper() or "SCRIPT" in m3_text.upper()
    has_pilares = "PILARES" in m3_text.upper() or "8 PILARES" in m3_text.upper() or "OITO PILARES" in m3_text.upper()
    has_pautas = "24 PAUTAS" in m3_text.upper() or "PAUTAS" in m3_text.upper()
    has_oferta = "OFERTA" in m3_text.upper()
    has_garantia = "GARANTIA" in m3_text.upper()
    
    detailed_audit.append({
        "file": fname,
        "designation": designation,
        "title": paras[0] if paras else "",
        "subtitle": paras[1] if len(paras) > 1 else "",
        "total_chars": len(full_text),
        "m1_chars": m1_chars,
        "m2_chars": m2_chars,
        "m3_chars": m3_chars,
        "has_m1": m1_actual != -1,
        "has_m2": m2_actual != -1,
        "has_m3": m3_actual != -1,
        "has_ganchos": has_ganchos,
        "has_carrossel": has_carrossel,
        "has_anuncio": has_anuncio,
        "has_pilares": has_pilares,
        "has_pautas": has_pautas,
        "has_oferta": has_oferta,
        "has_garantia": has_garantia
    })

print(f"{'Designação':<18} | {'Total':<6} | {'M1 (Trans)':<10} | {'M2 (Debr)':<10} | {'M3 (Prat)':<10} | {'Status'}")
print("-" * 75)
for d in detailed_audit:
    status = "PADRÃO OK"
    issues = []
    if not d['has_m1'] or d['m1_chars'] < 3000:
        issues.append("M1 curto/ausente")
    if not d['has_m2'] or d['m2_chars'] < 3000:
        issues.append("M2 curto/ausente")
    if not d['has_m3'] or d['m3_chars'] < 3000:
        issues.append("M3 curto/ausente")
    if not d['has_carrossel']:
        issues.append("Sem Carrossel")
    if not d['has_pautas']:
        issues.append("Sem Pautas")
    if not d['has_anuncio']:
        issues.append("Sem Anúncio")
        
    status_str = ", ".join(issues) if issues else "PADRÃO 3 MÓDULOS OK"
    print(f"{d['designation']:<18} | {d['total_chars']:<6} | {d['m1_chars']:<10} | {d['m2_chars']:<10} | {d['m3_chars']:<10} | {status_str}")
