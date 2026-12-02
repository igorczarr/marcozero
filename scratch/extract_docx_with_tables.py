import zipfile
import xml.etree.ElementTree as ET

docx_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded\media_1794778834346_ebf8e78d.docx'

with zipfile.ZipFile(docx_path) as docx:
    xml_content = docx.read('word/document.xml')

root = ET.fromstring(xml_content)
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

body = root.find(f'{{{W_NS}}}body')

def get_text(node):
    return ''.join(node.itertext()).strip()

blocks = []
for child in body:
    tag = child.tag
    if tag == f'{{{W_NS}}}p':
        text = get_text(child)
        blocks.append(text)
    elif tag == f'{{{W_NS}}}tbl':
        # Table
        rows = []
        for tr in child.findall(f'{{{W_NS}}}tr'):
            cells = []
            for tc in tr.findall(f'{{{W_NS}}}tc'):
                cell_text = ' '.join(get_text(p) for p in tc.findall(f'{{{W_NS}}}p')).strip()
                cells.append(cell_text)
            rows.append(cells)
        if rows:
            # Build markdown table
            col_count = max(len(r) for r in rows)
            table_lines = []
            for i, r in enumerate(rows):
                # pad row
                r += [''] * (col_count - len(r))
                row_str = "| " + " | ".join(r) + " |"
                table_lines.append(row_str)
                if i == 0:
                    table_lines.append("| " + " | ".join(['---'] * col_count) + " |")
            blocks.append('\n'.join(table_lines))

full_doc = '\n\n'.join(b for b in blocks if b)
print(f"Extracted full_doc: {len(full_doc)} chars, {len(blocks)} blocks")

with open(r'scratch\renda_automatica_raw.txt', 'w', encoding='utf-8') as f:
    f.write(full_doc)

print("Saved to scratch\\renda_automatica_raw.txt")
