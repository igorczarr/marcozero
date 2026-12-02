import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

def split_3_modules(filepath, m1_marker, m2_marker, m3_marker):
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    i1 = text.find(m1_marker)
    i2 = text.find(m2_marker)
    i3 = text.find(m3_marker)
    assert i1 != -1 and i2 != -1 and i3 != -1, f"Markers not found in {filepath}: {i1}, {i2}, {i3}"
    header = text[:i1].strip()
    m1 = text[i1:i2].strip()
    m2 = text[i2:i3].strip()
    m3 = text[i3:].strip()
    body = header + "\n\n" + m1
    return body, m2, m3

configs = [
    {
        "study_id": 11,
        "item_id": 3432,
        "file": "scratch/childcraft_13_new.txt",
        "markers": ("MÓDULO 1  |  TRANSCRIÇÃO E TRADUÇÃO", "MÓDULO 2  |  DEBRIEFING ESTRATÉGICO", "MÓDULO 3  |  EXTRAÇÃO E APLICAÇÃO PRÁTICA"),
        "title": "Childcraft (Letter #13): Uma Viagem pelo Espaço (Curiosidade e Aprendizado)",
        "study_title": "Estudo 11 — Childcraft (Letter #13): A Curiosidade como Aventura Compartilhada entre Pais e Filhos (4 Ps, Notas Manuscritas e Quiz Interativo)",
        "takeaways": [
            "Valor em Três Níveis (Funcional, Emocional e Relacional): Não vende apenas um livro sobre astronomia, mas a cena de convivência entre adulto e criança no tapete da sala.",
            "Pattern Interrupt Sensorial ('Bam!'): Abertura sonora que cria imagem imediata de um meteorito na Lua antes de qualquer explicação comercial.",
            "Identificação por Cena ('I'm Like You'): A história pessoal com a filha Alyssa concreta a intimidade em vez de apenas declarar 'sou pai como você'.",
            "Empilhamento de Benefícios em Categorias: Leitura, vocabulário, curiosidade científica e imaginação apoiados por especificidade (Galileu, Copérnico, supernovas).",
            "Engajamento no P.S. com Quiz Interativo: Transforma o fechamento em atividade prática para pais e filhos experimentarem o tema antes mesmo de o livro chegar."
        ],
        "actionable_steps": [
            "Passo 1: Abrir com um detalhe sensorial ou pergunta que pertença ao universo do produto e crie uma cena imediata.",
            "Passo 2: Contar uma situação específica de uso real que o cliente reconheça como familiar, sem recorrer à culpa.",
            "Passo 3: Agrupar os benefícios em 4 pilares claros com exemplos concretos e verificáveis.",
            "Passo 4: Estruturar um período de avaliação transparente (prazo, preço, frete e procedimento de devolução explícitos).",
            "Passo 5: Incluir um elemento interativo no P.S. (quiz, checklist ou atividade rápida) para demonstrar a experiência."
        ],
        "framework": {
            "nome": "Modelo 4 Ps (Picture, Promise, Proof, Push) + Experiência Compartilhada",
            "pilar_1": "Picture (abertura 'Bam!' + cena de leitura no tapete)",
            "pilar_2": "Promise (leitura, vocabulário, curiosidade científica e vínculo)",
            "pilar_3": "Proof (pesquisa com clientes, especialistas e relato pessoal)",
            "pilar_4": "Push (avaliação gratuita de 15 dias + quiz interativo no P.S.)"
        },
        "niches": [
            "Editoras e Materiais Didáticos Infantis",
            "Escolas, Cursos e Oficinas Educativas",
            "Kits Criativos e Brinquedos Educativos",
            "Marcas de Experiências Familiares",
            "Plataformas de Leitura e Aprendizagem Interativa"
        ]
    },
    {
        "study_id": 10,
        "item_id": 3439,
        "file": "scratch/wsu_11_new.txt",
        "markers": ("MÓDULO 1 — RECONSTRUÇÃO TRADUZIDA DA PEÇA PROMOCIONAL", "MÓDULO 2 — DEBRIEFING ESTRATÉGICO", "MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA"),
        "title": "Wall Street Underground (Letter #11): Os Segredos Proibidos de Wall Street",
        "study_title": "Estudo 10 — Wall Street Underground (Letter #11): Inimigo Comum, Narrador-Cruzado e Arquitetura de Campanha em 33 Páginas",
        "takeaways": [
            "Sistema de Campanha Integrado (33 Páginas): Combina carta pessoal, peça gráfica de impacto, relatório editorial, gráficos, depoimentos, bônus e formulário resumo.",
            "Motor Narrativo do Inimigo Comum: Posiciona o leitor e o autor contra uma prática dominante, transformando uma assinatura em identidade de grupo ('Underground').",
            "High Hurdle + Segredos Numerados: Fragmentação da tese em revelações sequenciais e cliffhangers que sustentam a leitura longa.",
            "Regra dos Três Dedos e Subtítulos Persuasivos: Manchete audaciosa seguida imediatamente pelo benefício e subtítulos que funcionam como sumário argumentativo.",
            "Alerta de Integridade em Garantias: Garantias baseadas em lucro financeiro extraordinário não devem ser replicadas; a versão ética garante entrega, escopo e transparência."
        ],
        "actionable_steps": [
            "Passo 1: Identificar uma lacuna real ou prática inadequada no mercado (antagonista comportamental/processual, sem ataques infundados).",
            "Passo 2: Estruturar a entrada de forma concisa (menos é mais) e aprofundar com evidências verificáveis e fontes identificadas.",
            "Passo 3: Organizar subtítulos como uma trilha lógica de leitura para quem escaneia a página.",
            "Passo 4: Criar uma escada de planos com bônus realmente úteis que complementem a entrega principal.",
            "Passo 5: Desenhar uma garantia focada no que o fornecedor controla (prazo, escopo, qualidade e política clara de cancelamento)."
        ],
        "framework": {
            "nome": "Inimigo Comum, Segredos Sequenciais & Escada de Oferta",
            "pilar_1": "Contraste com a Narrativa Dominante (o que fica fora da conversa)",
            "pilar_2": "Especificidade Verificável (dados, gráficos, casos e contexto)",
            "pilar_3": "Escada de Compromisso (planos escalonados com bônus temáticos)",
            "pilar_4": "CTA Recorrente e Formulário Resumo"
        },
        "niches": [
            "Consultorias Estratégicas e Auditoria B2B",
            "Educação Financeira e Research Regulado",
            "Serviços Profissionais de Alto Valor",
            "Tecnologia, Diagnóstico e Gestão Operacional",
            "Branding e Posicionamento Estratégico"
        ]
    },
    {
        "study_id": 9,
        "item_id": 3434,
        "file": "scratch/pm_12_new.txt",
        "markers": ("MÓDULO 1 — TRANSCRIÇÃO E TRADUÇÃO INTEGRAL DA CARTA", "MÓDULO 2 — DEBRIEFING ESTRATÉGICO", "MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA"),
        "title": "Popular Mechanics (Letter #12): A Enciclopédia Faça-Você-Mesmo",
        "study_title": "Estudo 9 — Popular Mechanics (Letter #12): O Convite ao Homem Comum, Johnson Box e Amostra Gratuita em Camadas",
        "takeaways": [
            "Exclusividade pelo 'Homem Comum': Transforma valores cotidianos (trabalho duro, autonomia, praticidade) em um clube seletivo por atitude, não por status social.",
            "Johnson Box Clássico: Quadro de abertura antes da saudação que resume identidade, oferta do Volume I gratuito e ausência de obrigação.",
            "Especificidade Tangível e Fascinations: 168 páginas ampliadas, 600 diagramas, capa resistente à sujeira e páginas exatas de projetos (pág. 50, 156, 178).",
            "Verbalização da Objeção ('Tem que haver alguma pegadinha'): Traz a suspeita à tona e responde com amostra real para o cliente julgar por conta própria.",
            "Novas Promessas Dentro da Garantia: Injeta fascinations do Volume II no momento em que o leitor avalia o risco, reabrindo o desejo antes do fechamento."
        ],
        "actionable_steps": [
            "Passo 1: Definir o público por valores compartilhados e atitude prática (com linguagem inclusiva e contemporânea).",
            "Passo 2: Abrir com um Johnson Box claro conectando identidade, benefício e condição de entrada.",
            "Passo 3: Substituir adjetivos vagos por especificações concretas e 3 a 5 cenas de uso imagináveis.",
            "Passo 4: Antecipar a objeção principal ('onde está a pegadinha?') e oferecer uma amostra real de valor próprio.",
            "Passo 5: Explicitar integralmente preço, prazo de avaliação, continuidade sob aprovação e cancelamento simples."
        ],
        "framework": {
            "nome": "Identidade Prática, Johnson Box & Amostra em Camadas",
            "pilar_1": "Johnson Box + Identificação ('Eu sou como você')",
            "pilar_2": "Demonstração Tangível e Fascinations de Uso",
            "pilar_3": "Quebra da Objeção da 'Pegadinha' + Amostra Gratuita",
            "pilar_4": "Continuidade sob Aprovação + P.S. de Amplitude"
        },
        "niches": [
            "Lojas de Ferramentas, Materiais e Bricolagem",
            "Cursos e Escolas Profissionalizantes",
            "Oficinas Automotivas e Manutenção Residencial",
            "Editoras de Manuais Práticos e Guias Técnicos",
            "Marcas de Produtos DIY e Autonomia Cotidiana"
        ]
    }
]

conn = psycopg2.connect(db_url)
cur = conn.cursor()

for cfg in configs:
    body, m2, m3 = split_3_modules(cfg["file"], *cfg["markers"])
    cur.execute("""
        UPDATE library_items
        SET title = %s,
            body_text = %s,
            updated_at = NOW()
        WHERE id = %s;
    """, (cfg["title"], body, cfg["item_id"]))
    
    cur.execute("""
        UPDATE library_item_studies
        SET title = %s,
            study_text = %s,
            practical_implementation = %s,
            key_takeaways = %s,
            actionable_steps = %s,
            framework_breakdown = %s,
            target_niches = %s,
            updated_at = NOW()
        WHERE id = %s;
    """, (
        cfg["study_title"],
        m2,
        m3,
        json.dumps(cfg["takeaways"]),
        json.dumps(cfg["actionable_steps"]),
        json.dumps(cfg["framework"]),
        json.dumps(cfg["niches"]),
        cfg["study_id"]
    ))
    print(f"Updated Study {cfg['study_id']} (Item {cfg['item_id']}): {cfg['title']}")
    print(f"  Body={len(body):,} | M2={len(m2):,} | M3={len(m3):,}")

conn.commit()
cur.close()
conn.close()
print("\nAll 3 studies updated successfully in Neon DB!")
