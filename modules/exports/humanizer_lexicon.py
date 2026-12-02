# modules/exports/humanizer_lexicon.py
"""
Módulo de Humanização de Léxico & Polimento de Copywriting VRTICE.
Alinha o tom e a linguagem ao manifesto oficial da marca VRTICE (Escritório de Gestão):
- Atributos: SOBERANO | TRADICIONAL | ELEGANTE | FORTE
- Slogans: "ORDEM GERA PROGRESSO." e "ESTRATÉGIA PARA QUEM NÃO ACEITA ESTAR NO MEIO TERMO."
- Essência: Estrutura, razão, estratégia, tomada de decisão e vitória conquistada pela inteligência.
"""
import re

# Dicionário de substituição de clichês genéricos de IA por comunicação clara, direta e autoral
AI_CLICHE_REPLACEMENTS = {
    r"em um mercado em constante transformação": "no mercado atual",
    r"no mundo dinâmico de hoje": "na prática do mercado",
    r"em um mercado altamente competitivo": "em mercados competitivos",
    r"em uma era digital": "no ambiente digital",
    r"desafios significativos": "problemas de posicionamento e vendas",
    r"é de suma importância": "é essencial",
    r"é imperativo": "é necessário",
    r"em um ponto crítico de evolução": "em fase de crescimento",
    r"promovendo um crescimento sustentável e diferenciado": "gerando posicionamento claro e resultados reais",
    r"uma conexão mais profunda e eficaz": "comunicação clara e direta com o cliente",
    r"desempenha um papel crucial": "é fundamental",
    r"na era da informação": "no cenário atual de negócios",
    r"vale ressaltar que": "",
    r"é importante destacar que": "",
    r"cabe salientar que": "",
}

# Expressão regular para remover Emojis de 4-bytes inacessíveis para fontes PDF padrão
EMOJI_REGEX = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map symbols
    "\U0001F1E0-\U0001F1FF"  # flags (iOS)
    "\U00027000-\U00027BF0"  # dingbats
    "\U0001F900-\U0001F9FF"  # supplemental symbols
    "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended
    "\u2600-\u26FF"          # misc symbols
    "\u2700-\u27BF"          # dingbats
    "\ufe0f"                 # variation selector
    "]+",
    flags=re.UNICODE
)

def remove_emojis(text: str) -> str:
    """Remove caracteres Emoji para manter a elegância do PDF e evitar falhas de glyphs."""
    if not text:
        return ""
    return EMOJI_REGEX.sub("", text)

def humanize_text(text: str) -> str:
    """
    Substitui frases clichê de IA por termos soberanos e estratégicos do VRTICE.
    """
    if not text:
        return ""
    
    result = text
    for pattern, replacement in AI_CLICHE_REPLACEMENTS.items():
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
    
    # Limpeza de espaços duplos criados por remoções
    result = re.sub(r"\s+", " ", result).strip()
    return result

def sanitize_for_pdf(text: str) -> str:
    """
    Higieniza o texto para renderização segura e elegante nas fontes Georgia e Arial.
    """
    if not text:
        return ""
    
    text = humanize_text(text)
    text = remove_emojis(text)
    
    # Substituir aspas tipográficas por aspas retas para consistência
    text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    text = text.replace("–", "-").replace("—", "-")
    return text.strip()
