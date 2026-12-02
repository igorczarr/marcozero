import zipfile
import xml.etree.ElementTree as ET

docx_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded\media_1794778834346_ebf8e78d.docx'

with zipfile.ZipFile(docx_path) as docx:
    xml_content = docx.read('word/document.xml')

root = ET.fromstring(xml_content)
namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

paragraphs = []
for p in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    texts = [node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text]
    if texts:
        paragraphs.append(''.join(texts))
    else:
        # Check for empty paragraph / line break
        paragraphs.append('')

full_text = '\n'.join(paragraphs)
print(f"Extracted {len(full_text)} characters, {len(paragraphs)} paragraphs.")

with open(r'scratch\renda_automatica_raw.txt', 'w', encoding='utf-8') as f:
    f.write(full_text)

print("Saved to scratch\\renda_automatica_raw.txt")
