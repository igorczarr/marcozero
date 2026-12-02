import zipfile
import xml.etree.ElementTree as ET
import os

files = [
    'media_1795751323087_fabf8d8c.docx',
    'media_1795751323090_e157c71e.docx',
    'media_1795751323087_f3f10703.docx',
    'media_1795751323087_b62fe416.docx',
    'media_1795751323090_bb31affe.docx',
    'media_1795751323087_13bc55cf.docx'
]
uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"

w_ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

for f in files:
    fpath = os.path.join(uploaded_dir, f)
    with zipfile.ZipFile(fpath) as z:
        xml = z.read('word/document.xml')
    tree = ET.fromstring(xml)
    tbls = tree.findall(f'.//{{{w_ns}}}tbl')
    print(f"File {f}: {len(tbls)} tables found")
