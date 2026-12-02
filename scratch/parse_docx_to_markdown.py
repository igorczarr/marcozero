import zipfile
import xml.etree.ElementTree as ET

doc_path = r'C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1795133081852_7f0a5951.docx'

with zipfile.ZipFile(doc_path) as z:
    xml_content = z.read('word/document.xml')

tree = ET.fromstring(xml_content)
w_namespace = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def get_text(element):
    texts = [node.text for node in element.iter(f'{{{w_namespace}}}t') if node.text]
    return ''.join(texts).strip()

body = tree.find(f'{{{w_namespace}}}body')
elements_out = []

for child in body:
    tag = child.tag
    if tag == f'{{{w_namespace}}}p':
        p_text = get_text(child)
        if p_text:
            elements_out.append(p_text)
    elif tag == f'{{{w_namespace}}}tbl':
        rows = []
        for tr in child.findall(f'{{{w_namespace}}}tr'):
            cells = []
            for tc in tr.findall(f'{{{w_namespace}}}tc'):
                # cell may have multiple paragraphs
                cell_paras = [get_text(p) for p in tc.findall(f'{{{w_namespace}}}p')]
                cell_text = ' '.join([cp for cp in cell_paras if cp]).strip()
                # sanitize pipes
                cell_text = cell_text.replace('|', '\\|')
                cells.append(cell_text)
            if any(cells):
                rows.append(cells)
        if rows:
            # Format as markdown table
            max_cols = max(len(r) for r in rows)
            # Normalize row lengths
            for r in rows:
                while len(r) < max_cols:
                    r.append('')
            
            table_md = []
            # Header
            table_md.append('| ' + ' | '.join(rows[0]) + ' |')
            table_md.append('| ' + ' | '.join(['---'] * max_cols) + ' |')
            for r in rows[1:]:
                table_md.append('| ' + ' | '.join(r) + ' |')
            elements_out.append('\n'.join(table_md))

full_markdown = '\n\n'.join(elements_out)
print(f"Total elements: {len(elements_out)}")
print(f"Total markdown length: {len(full_markdown)} chars")

with open('scratch/carta_39_clean.txt', 'w', encoding='utf-8') as f:
    f.write(full_markdown)

print("Saved cleanly to scratch/carta_39_clean.txt")
