import os
import zipfile
import xml.etree.ElementTree as ET

up_dir = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded'

def get_docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml_content = z.read('word/document.xml')
        tree = ET.fromstring(xml_content)
        # Namespace for w:t
        ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        texts = []
        for p in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
            p_text = ''.join(node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text)
            if p_text.strip():
                texts.append(p_text.strip())
        return texts

for f in sorted(os.listdir(up_dir)):
    if f.endswith('.docx'):
        p = os.path.join(up_dir, f)
        try:
            texts = get_docx_text(p)
            preview = ' // '.join(texts[:3])[:140]
            print(f"{f} ({os.path.getsize(p)} bytes, {len(texts)} paras): {preview}")
        except Exception as e:
            print(f"{f}: error {e}")
