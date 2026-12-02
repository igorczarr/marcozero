import zipfile
import xml.etree.ElementTree as ET

docx_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded\media_1794192182943_79950dac.docx"

with zipfile.ZipFile(docx_path) as z:
    xml_content = z.read("word/document.xml")

tree = ET.fromstring(xml_content)

# Namespaces
namespaces = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
}

# Extract all text preserving paragraph breaks and tables
paragraphs = []
for p in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    texts = [node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text]
    p_text = "".join(texts).strip()
    if p_text:
        paragraphs.append(p_text)

full_text = "\n\n".join(paragraphs)
print(f"Extracted paragraphs: {len(paragraphs)}")
print(f"Total extracted chars: {len(full_text)}")
print("\nFirst 400 chars:\n", full_text[:400])
print("\nLast 400 chars:\n", full_text[-400:])

with open("scratch/biohio_raw.txt", "w", encoding="utf-8") as f:
    f.write(full_text)

print("Saved to scratch/biohio_raw.txt")
