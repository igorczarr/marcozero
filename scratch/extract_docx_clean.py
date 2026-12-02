import zipfile
import xml.etree.ElementTree as ET

doc_path = r'C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1795133081852_7f0a5951.docx'

with zipfile.ZipFile(doc_path) as z:
    xml_content = z.read('word/document.xml')

tree = ET.fromstring(xml_content)
namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

paragraphs = []
for elem in tree.iter():
    if elem.tag.endswith('}p'):
        texts = [node.text for node in elem.iter() if node.tag.endswith('}t') and node.text]
        p_text = ''.join(texts).strip()
        if p_text:
            paragraphs.append(p_text)

full_text = '\n\n'.join(paragraphs)
print(f"Total extracted paragraphs: {len(paragraphs)}")
print(f"Total text length: {len(full_text)} chars")
print(f"First 500 chars:\n{full_text[:500]}")
print(f"\nLast 500 chars:\n{full_text[-500:]}")

with open('scratch/carta_39_clean.txt', 'w', encoding='utf-8') as f:
    f.write(full_text)

print("Saved cleanly to scratch/carta_39_clean.txt")
