import os
import re
import glob

def refactor_file(filepath):
    if "gen_ads_meta.py" in filepath or "gen_vsl.py" in filepath:
        return
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Imports
    content = re.sub(r'import google\.generativeai as genai\n', '', content)
    content = re.sub(r'from google\.generativeai\.types import content_types\n', '', content)
    content = re.sub(r'from config\.settings import settings\n', '', content)
    
    if 'from modules.generation.copy_chief.base_generator import BaseGenerator' not in content:
        content = content.replace('from sqlalchemy.orm import Session', 'from sqlalchemy.orm import Session\nfrom modules.generation.copy_chief.base_generator import BaseGenerator')

    # 2. Class inheritance
    content = re.sub(r'class (\w+Generator):', r'class \1(BaseGenerator):', content)
    
    # 3. __init__ method
    init_match = re.search(r'def __init__\(self, db_session: Session\):(.*?)self\.response_schema = content_types\.to_schema\(({.*?})\)', content, flags=re.DOTALL)
    if init_match:
        # replace init top with super()
        schema_json_str = init_match.group(2)
        
        new_init = f'''def __init__(self, db_session: Session):
        super().__init__(db_session)
        
        self.expected_schema = {schema_json_str}'''
        
        # We need to remove the rest of the old init (model config)
        old_init_block = re.search(r'(def __init__\(self, db_session: Session\):.*?)(?=    def _build)', content, flags=re.DOTALL)
        if old_init_block:
            content = content.replace(old_init_block.group(1), new_init + '\n\n')

    # 4. Generate method
    # Find the variable name used for the JSON parsed response.
    json_var_match = re.search(r'(\w+_json)\s*=\s*json\.loads\(response\.text\)', content)
    json_var_name = json_var_match.group(1) if json_var_match else "result_json"
    
    generate_pattern = r'response = self\.model\.generate_content\(prompt\)\s*if not response\.text:\s*raise ValueError\(".*?"\)\s*\w+_json = json\.loads\(response\.text\)'
    
    new_generate = f'''
                sys_prompt = self.master_persona + "\\nREGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."
                
                {json_var_name} = self._generate_json_with_ai(
                    system_prompt=sys_prompt,
                    user_prompt=prompt,
                    expected_schema=self.expected_schema,
                    temperature=0.6
                )
                
                if not {json_var_name}:
                    raise ValueError("A IA retornou um vácuo ou formato inválido.")
    '''
    
    content = re.sub(generate_pattern, new_generate, content, flags=re.DOTALL)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    gens = glob.glob(r'C:\Users\igorc\OneDrive\Desktop\orion-social-suite\modules\generation\copy_chief\generators\gen_*.py')
    for g in gens:
        print("Refactoring", g)
        try:
            refactor_file(g)
        except Exception as e:
            print("Failed", g, e)
