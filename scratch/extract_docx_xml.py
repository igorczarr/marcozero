import zipfile
import xml.etree.ElementTree as ET

docx_path = r"C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1795036628930_01cbd7e9.docx"

with zipfile.ZipFile(docx_path, 'r') as z:
    xml_content = z.read('word/document.xml')

root = ET.fromstring(xml_content)

# Namespaces
ns = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
}

blocks = []

def get_text(element):
    texts = []
    for node in element.iter():
        if node.tag.endswith('t'):
            if node.text:
                texts.append(node.text)
        elif node.tag.endswith('tab'):
            texts.append('\t')
        elif node.tag.endswith('br') or node.tag.endswith('cr'):
            texts.append('\n')
    return "".join(texts)

# Iterate over body elements (p and tbl)
body = root.find('w:body', ns)
if body is not None:
    for child in body:
        tag = child.tag.split('}')[-1]
        if tag == 'p':
            t = get_text(child).strip()
            if t:
                blocks.append(t)
        elif tag == 'tbl':
            rows_data = []
            for row in child.findall('w:tr', ns):
                cells_data = []
                for cell in row.findall('w:tc', ns):
                    cell_text = " ".join([get_text(p).strip() for p in cell.findall('w:p', ns) if get_text(p).strip()])
                    cells_data.append(cell_text)
                if any(cells_data):
                    rows_data.append(" | ".join(cells_data))
            if rows_data:
                blocks.append("\n" + "\n".join(rows_data) + "\n")

full_text = "\n\n".join(blocks)
print(f"Total extracted length: {len(full_text)} characters")

with open('scratch/carta_22_clean.txt', 'w', encoding='utf-8') as f:
    f.write(full_text)

print("Saved scratch/carta_22_clean.txt successfully!")
