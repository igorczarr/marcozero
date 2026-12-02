with open('scratch/carta_39_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print("MÓDULO 1 idx:", text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL'))
print("MÓDULO 2 idx:", text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO'))
print("MÓDULO 3 idx:", text.find('MÓDULO 3 — DESDOBRAMENTOS PRÁTICOS'))
print("APÊNDICE idx:", text.find('APÊNDICE — NOTAS DE FIDELIDADE E REFERÊNCIA'))

# Check table formatting in docx xml
import zipfile
import xml.etree.ElementTree as ET

doc_path = r'C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1795133081852_7f0a5951.docx'
with zipfile.ZipFile(doc_path) as z:
    xml_content = z.read('word/document.xml')

tree = ET.fromstring(xml_content)
tables = [elem for elem in tree.iter() if elem.tag.endswith('}tbl')]
print(f"Total tables found in docx: {len(tables)}")
