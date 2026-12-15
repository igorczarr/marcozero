"""
Modulo de Extracao Proporcional 1-para-1 do Swipe File.
Para cada uma das 159 cartas unicas do acervo, extrai e constroi:
1. Um Gancho exclusivo customizado para o tema e mecanismo da carta
2. Um Roteiro de Reels/Shorts exclusivo estruturado a partir da narrativa da carta
3. Um Carrossel slide por slide exclusivo derivado da tese e licoes da carta
4. Um Anuncio de alta conversao exclusivo adaptado para captacao e autoridade

Total: 159 Cartas + 159 Ganchos + 159 Roteiros + 159 Carrosseis + 159 Anuncios = 795 itens.
Simetria perfeita, zero duplicidades, zero emojis, tipografia executiva real.
"""
import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CATALOG_PATH = os.path.join(BASE_DIR, "output", "swipefile_catalog.json")
FRONTEND_CATALOG_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")

EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"
    "\U0001F300-\U0001F5FF"
    "\U0001F680-\U0001F6FF"
    "\U0001F1E0-\U0001F1FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FA6F"
    "\U0001FA70-\U0001FAFF"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "\U00002600-\U000026FF"
    "\U0000FE00-\U0000FE0F"
    "]+",
    flags=re.UNICODE
)

def remove_emojis(text: str) -> str:
    if not text:
        return ""
    cleaned = EMOJI_PATTERN.sub("", text)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"^###\s*", "### ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^####\s*", "#### ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^#\s*", "# ", cleaned, flags=re.MULTILINE)
    return cleaned.strip()

def normalize_str(s: str) -> str:
    if not s:
        return ""
    return re.sub(r"[^a-zA-Z0-9]", "", s.lower())


def get_unique_master_letters():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        all_items = json.load(f)

    raw_letters = [
        it for it in all_items 
        if it.get("item_type") == "letter" or it.get("category") not in ["Ganchos", "Roteiros", "Carrosséis", "Anúncios"]
    ]

    seen_titles = {}
    seen_bodies = {}
    unique_letters = []

    for it in raw_letters:
        raw_title = remove_emojis(it.get("title", ""))
        it["title"] = raw_title
        it["big_idea"] = remove_emojis(it.get("big_idea", ""))
        it["hook"] = remove_emojis(it.get("hook", ""))
        it["why_it_worked"] = remove_emojis(it.get("why_it_worked", ""))
        it["unique_mechanism"] = remove_emojis(it.get("unique_mechanism", ""))
        it["full_text"] = remove_emojis(it.get("full_text", ""))

        norm_title = normalize_str(raw_title)
        norm_body = normalize_str((it.get("full_text") or "")[:400])

        if norm_title in seen_titles:
            existing = seen_titles[norm_title]
            if len(it.get("full_text", "")) > len(existing.get("full_text", "")):
                unique_letters.remove(existing)
                seen_titles[norm_title] = it
                unique_letters.append(it)
            continue

        if norm_body and norm_body in seen_bodies and len(norm_body) > 60:
            existing = seen_bodies[norm_body]
            if len(it.get("full_text", "")) > len(existing.get("full_text", "")):
                unique_letters.remove(existing)
                seen_bodies[norm_body] = it
                unique_letters.append(it)
            continue

        seen_titles[norm_title] = it
        if norm_body:
            seen_bodies[norm_body] = it
        unique_letters.append(it)

    print(f"Total de cartas mestres unicas: {len(unique_letters)}")
    return unique_letters


def generate_proportional_assets_for_letter(let, index):
    """
    Gera exatamente 1 Gancho, 1 Roteiro, 1 Carrossel e 1 Anuncio especificamente
    customizados e derivados da carta 'let'.
    """
    title = remove_emojis(let.get("title") or "Carta Classica")
    clean_title = title.split(":")[0].strip() if ":" in title else title
    sub_title = title.split(":")[1].strip() if ":" in title else title
    niche = let.get("niche") or "Negócios & Estratégia"
    author = let.get("author") or "Mestre do Copywriting"
    big_idea = remove_emojis(let.get("big_idea") or f"Transforme sua autoridade aplicando o método de {clean_title}.")
    raw_mech = remove_emojis(let.get("unique_mechanism") or f"Mecanismo único comprovado de {clean_title}.")
    framework = let.get("framework") or "Story-Lesson-Pitch"
    emotion = let.get("primary_emotion") or "Curiosidade & Confiança"
    lessons = [remove_emojis(les) for les in let.get("key_lessons", []) if les]
    if len(lessons) < 2:
        lessons = [
            f"A importância de focar na transformação real em {niche}",
            "Como usar a alavanca certa para prender a atenção",
            "A eficácia de uma chamada clara de baixo risco"
        ]

    # Sanitizar mecanismo: remover ponto final para evitar duplo ponto nas frases
    clean_mech = raw_mech.strip().rstrip(". ")
    mid_mech = clean_mech
    if len(clean_mech) > 2 and clean_mech[0].isupper() and not any(clean_mech.startswith(p) for p in ["Empiricus", "Wall Street", "Newsweek", "AWAI", "EUA", "Brasil", "Google"]):
        mid_mech = clean_mech[0].lower() + clean_mech[1:]

    # Tópico contextual fluido
    if ":" in title:
        short_topic = sub_title
    else:
        short_topic = f"esta oportunidade em {niche}"

    # --- 1. GANCHO (HOOK) EXCLUSIVO ---
    hook_title = f"Gancho: {sub_title} — [{clean_title if clean_title != sub_title else author}]"
    hook_formula = f"A maioria das pessoas em {niche} acredita que para alcançar [resultado desejado] precisa de [esforço tradicional desgastante]. Mas quem domina este fundamento sabe que o fator decisivo é {mid_mech}."
    
    hook_body = f"""*Inspirado diretamente na obra: "{title}" ({author})*

---

### Autópsia & Mecanismo Psicológico
Esta carta utiliza o princípio de {framework} ancorado na emoção de {emotion}. O objetivo é quebrar a objeção inicial nos primeiros 3 segundos, demonstrando ao público que a trava atual não é a falta de dedicação, mas a insistência em um método defasado.

- **Mecanismo Central:** {clean_mech}
- **Nível de Consciência:** {let.get('awareness_level', 'Problem Aware')}
- **Nicho de Origem:** {niche}
- **Autor / Fonte:** {author}

---

### Fórmula Universal Preenchível (Plug & Play)
> "{hook_formula}"

---

### 3 Exemplos Reais de Aplicação Prática

**1. Exemplo no Nicho de {niche}:**
Se você atua com {niche}, pare de tentar resolver [problema típico] aumentando apenas suas horas de trabalho. A virada real acontece quando você implementa {mid_mech}.

**2. Exemplo no Nicho de Negócios & Vendas:**
Dois empreendedores começaram exatamente com os mesmos recursos. Um escalou as vendas e o outro continua apagando incêndios. A diferença foi a aplicação exata desta alavanca: estruturar {mid_mech}.

**3. Exemplo no Nicho de Carreira & Performance:**
A regra que ninguém te ensina no mercado tradicional é que esforço sem alavanca gera apenas estresse. Quando você vira a chave deste princípio, seus resultados triplicam com previsibilidade.

---

### Instruções de Gravação & Linguagem Corporal
- **Enquadramento & Expressão:** Olhar direto para a lente sem sorrir nos primeiros 2 segundos. Postura ereta e tom reflexivo de quem domina os bastidores.
- **Ritmo:** Não dê bom dia nem faça introduções lentas. Entre imediatamente na quebra da crença popular.
- **Chamada de Ação (CTA):** "Salve esta estrutura para consultar antes da sua próxima gravação e comente a palavra ESTRATÉGIA para receber o resumo no direct."
"""
    hook_item = {
        "title": hook_title,
        "category": "Ganchos",
        "item_type": "hook",
        "niche": niche,
        "product_type": "Template de Gancho Social",
        "offer_type": "Atração Orgânica",
        "awareness_level": let.get("awareness_level", "Problem Aware"),
        "framework": framework,
        "primary_emotion": emotion,
        "psychological_triggers": ["Quebra de Padrão", "Curiosidade Específica", "Status", "Alavancagem"],
        "big_idea": big_idea,
        "hook": hook_formula,
        "unique_mechanism": clean_mech,
        "key_lessons": lessons[:3],
        "why_it_worked": f"Extraído da tese central de {title}.",
        "source_letter_title": title,
        "source_letter_author": author,
        "archetype": sub_title,
        "social_format": "Reels / TikTok / Shorts / Carrossel",
        "body_text": hook_body,
        "tags": ["Gancho", "Hook", clean_title, niche]
    }

    # --- 2. ROTEIRO DE REELS/SHORTS EXCLUSIVO ---
    script_title = f"Roteiro Reels: {title}"
    script_body = f"""*Engenharia reversa em vídeo vertical baseada em: "{title}" ({author})*

- **Formato:** Vídeo Vertical 9:16 (Reels, TikTok, Shorts)
- **Duração Ideal:** 45 a 60 segundos
- **Tom de Voz:** Seguro, analítico e inspirador
- **Objetivo Central:** Reter o espectador acima de 80% do tempo e gerar salvamentos e comentários qualificados.

---

### Roteiro Passo a Passo (Beat-by-Beat)

#### [00:00 - 00:03] Gancho Visual e Verbal
- **Fala:** "O que quase ninguém em {niche} teve coragem de te dizer sobre {short_topic}:"
- **Direção de Cena:** *Corte rápido aproximando a câmera. Expressão compenetrada, segurando um objeto de trabalho ou apontando para a tela.*

#### [00:03 - 00:15] Agitação & Inimigo Comum
- **Fala:** "A maioria passa meses tentando resolver isso com conselhos genéricos de internet, achando que o segredo é apenas força de vontade. Mas isso só gera cansaço e frustração."
- **Direção de Cena:** *Mudança sutil de ângulo com corte seco. Tom de empatia real.*

#### [00:15 - 00:35] O Mecanismo Único (A Virada Epifânica)
- **Fala:** "A grande virada desta referência é que o jogo muda quando você aplica {mid_mech}. Não se trata de fazer mais, trata-se de fazer com a alavanca certa."
- **Direção de Cena:** *Apresente o conceito no quadro ou com gesto de precisão das mãos.*

#### [00:35 - 00:50] Aplicação Prática em 2 Passos
- **Fala:** "Primeiro: {lessons[0] if len(lessons) > 0 else 'elimine as tarefas que drenam energia'}. Segundo: {lessons[1] if len(lessons) > 1 else 'foque na alavancagem de longo prazo'}."
- **Direção de Cena:** *Numere nos dedos com clareza para manter a retenção visual.*

#### [00:50 - 00:60] Chamada de Ação Orgânica
- **Fala:** "Comente a palavra ESTRATÉGIA que eu te envio o mapa mental no direct. Salve este vídeo para aplicar hoje."
- **Direção de Cena:** *Sorriso sutil e encerramento limpo, com corte seco imediatamente após a última palavra.*

---

### Template Preenchível para Gravação Imediata

```text
[GANCHO 0-3s]: "O que quase ninguém em {niche} teve coragem de te dizer sobre [PROBLEMA CENTRAL]:"
[AGITAÇÃO 3-15s]: "A maioria passa meses tentando resolver isso com [CONSELHO POPULAR], mas isso só gera cansaço."
[EPIFANIA 15-35s]: "A grande virada é focar em {clean_mech}."
[PRÁTICA 35-50s]: "Primeiro: {lessons[0] if len(lessons) > 0 else 'ajuste o fundamento'}. Segundo: [EXECUÇÃO TÁTICA]."
[CTA 50-60s]: "Comente ESTRATÉGIA para receber o material no direct e salve este vídeo."
```

---

### Recomendações de Edição & Direção
1. **Cortes de Câmera:** Utilize cortes a cada 3 a 5 segundos para manter a cadência de atenção do algoritmo.
2. **Legendas:** Legendas claras em branco com borda escura ou amarelo suave em alto contraste.
3. **Trilha Sonora:** Trilha instrumental discreta sem vocais para sustentar o ritmo sem competir com a voz.
"""
    script_item = {
        "title": script_title,
        "category": "Roteiros",
        "item_type": "script",
        "niche": niche,
        "product_type": "Roteiro de Vídeo Curto",
        "offer_type": "Conteúdo de Autoridade",
        "awareness_level": let.get("awareness_level", "Problem Aware"),
        "framework": framework,
        "primary_emotion": emotion,
        "psychological_triggers": ["Retenção", "Curiosidade", "Autoridade", "Quebra de Padrão"],
        "big_idea": f"Roteiro vertical modelado a partir de {title}.",
        "hook": f"O que quase ninguém em {niche} teve coragem de te dizer sobre {short_topic}:",
        "unique_mechanism": clean_mech,
        "key_lessons": lessons[:3],
        "why_it_worked": f"Adapta o arco argumentativo de {title} para vídeo curto.",
        "source_letter_title": title,
        "source_letter_author": author,
        "archetype": f"Roteiro de {clean_title}",
        "social_format": "Reels / TikTok / Shorts (9:16)",
        "body_text": script_body,
        "tags": ["Roteiro", "Reels", clean_title, niche]
    }

    # --- 3. CARROSSEL EXCLUSIVO SLIDE POR SLIDE ---
    carousel_title = f"Carrossel: {title} (8 Slides)"
    carousel_body = f"""*Estrutura editorial slide por slide inspirada em: "{title}" ({author})*

- **Formato Recomendado:** Carrossel Instagram / Documento PDF LinkedIn (4:5 vertical)
- **Quantidade de Slides:** 8 Lâminas
- **Objetivo Principal:** Maximizar salvamentos (saves) e compartilhamentos de alto valor.

---

### Roteiro Slide por Slide

#### Slide 1 (Capa)
- **Texto do Slide:** "A verdade sobre {short_topic} que a maioria em {niche} ainda não percebeu."
- **Direção Visual:** *Fundo escuro em marfim ou grafite, tipografia editorial de alto impacto e seta indicativa de deslize no canto inferior.*

#### Slide 2 (O Problema Oculto)
- **Texto do Slide:** "Você provavelmente aprendeu que para crescer em {niche} era necessário insistir em mais esforço bruto e menos estratégia."
- **Direção Visual:** *Texto centralizado com amplo respiro visual e tom compreensivo.*

#### Slide 3 (A Causa Real)
- **Texto do Slide:** "Mas na prática, insistir nisso só gera perda de tempo e estagnação de resultados."
- **Direção Visual:** *Destaque em cor de alerta para a consequência desagradável da inação.*

#### Slide 4 (A Virada Epifânica)
- **Texto do Slide:** "A virada de chave acontece quando você aplica {mid_mech}. Não é sobre trabalhar mais; é sobre alavancar o que já funciona."
- **Direção Visual:** *Frase curta e imponente em destaque no centro do slide.*

#### Slide 5 (Pilar 1: Fundamento)
- **Texto do Slide:** "Pilar 1: {lessons[0] if len(lessons) > 0 else 'Domínio dos Fundamentos'}. Como estruturar a base sem complicação."
- **Direção Visual:** *Esquema numerado com exemplo prático e objetivo.*

#### Slide 6 (Pilar 2: Execução)
- **Texto do Slide:** "Pilar 2: {lessons[1] if len(lessons) > 1 else 'Execução com Consistência'}. O erro que você precisa eliminar hoje."
- **Direção Visual:** *Comparativo visual de O que fazer versus O que evitar.*

#### Slide 7 (Tese Autoral para Memorizar)
- **Texto do Slide:** "Resumo em uma frase: {big_idea}"
- **Direção Visual:** *Design minimalista, tipografia serifada clássica, perfeito para print e repost nos stories.*

#### Slide 8 (Chamada de Ação)
- **Texto do Slide:** "Gostou desta análise? Toque no botão Salvar abaixo para consultar sempre que precisar e compartilhe com quem precisa virar essa chave."
- **Direção Visual:** *Seta sutil apontando para o ícone de salvar da interface.*

---

### Dicas de Design & Diagramação
1. **Slide 1 (Capa):** Clareza absoluta. O leitor precisa entender o benefício em menos de 2 segundos de visualização.
2. **Ritmo Textual:** Mantenha cada lâmina com no máximo 35 a 40 palavras para garantir leitura dinâmica.
3. **Chamada Final:** O pedido de salvamento explícito sinaliza valor ao algoritmo e aumenta o alcance orgânico.
"""
    carousel_item = {
        "title": carousel_title,
        "category": "Carrosséis",
        "item_type": "carousel",
        "niche": niche,
        "product_type": "Template de Carrossel Instagram",
        "offer_type": "Conteúdo Salvável",
        "awareness_level": let.get("awareness_level", "Problem Aware"),
        "framework": framework,
        "primary_emotion": emotion,
        "psychological_triggers": ["Saves Massivos", "Compartilhamento", "Autoridade Visual", "Clareza"],
        "big_idea": big_idea,
        "hook": f"A verdade sobre {short_topic} que a maioria em {niche} ainda não percebeu.",
        "unique_mechanism": clean_mech,
        "key_lessons": lessons[:3],
        "why_it_worked": f"Desdobra a argumentação de {title} em micro-compromissos visuais.",
        "source_letter_title": title,
        "source_letter_author": author,
        "archetype": f"Carrossel {clean_title}",
        "social_format": "Carrossel Instagram (1080x1350)",
        "body_text": carousel_body,
        "tags": ["Carrossel", "Instagram", clean_title, niche]
    }

    # --- 4. ANUNCIO EXCLUSIVO DE ALTA CONVERSAO ---
    ad_title = f"Anúncio: {title}"
    ad_body = f"""*Estratégia de resposta direta para tráfego pago baseada em: "{title}" ({author})*

- **Formato Recomendado:** Reels 9:16 ou Feed Carrossel (Meta Ads)
- **Objetivo da Campanha:** Atração de Seguidores Qualificados & Captação de Leads
- **Chamada do Botão (CTA):** Saiba Mais

---

### Gancho Visual & Fala Inicial (Primeiros 3 segundos)
> "Uma mensagem direta para quem atua com {niche} e está cansado de [dor principal do setor]."

---

### Copy Completa para a Legenda / Criativo

```text
ATENÇÃO: Se você trabalha com {niche} e sente que está se dedicando ao máximo sem colher os resultados proporcionais, leia isto com atenção.

A maioria dos conselhos que você recebe foi desenhada para um cenário que ficou no passado.

Continuar insistindo em métodos genéricos só vai esgotar sua energia e limitar o seu faturamento.

A grande revelação desta referência histórica ({author}) é que existe um caminho mais inteligente: {mid_mech}.

Desenvolvemos um dossiê técnico direto ao ponto demonstrando como aplicar essa mesma lógica hoje na sua operação para alcançar [resultado desejado].

Toque no botão Saiba Mais abaixo e faça o download gratuito do material enquanto ele está liberado.
```

---

### Instruções de Segmentação & Tráfego Pago
1. **Público Recomendado:** Público aberto segmentado por interesses estratégicos em {niche} ou Lookalike 1% da sua base de clientes mais qualificados.
2. **Criativo Visual:** Vídeo gravado em ambiente de trabalho natural e sóbrio, parecendo conteúdo orgânico do feed para vencer a cegueira de banners.
3. **Métrica de Acompanhamento:** Custo por Lead (CPL) e taxa de retenção de vídeo nos primeiros 5 segundos.
"""
    ad_item = {
        "title": ad_title,
        "category": "Anúncios",
        "item_type": "ad",
        "niche": niche,
        "product_type": "Template de Anúncio de Alta Conversão",
        "offer_type": "Distribuição & Captura",
        "awareness_level": let.get("awareness_level", "Problem Aware"),
        "framework": framework,
        "primary_emotion": emotion,
        "psychological_triggers": ["Urgência Real", "Curiosidade Específica", "Baixo Risco", "Alta Relevância"],
        "big_idea": big_idea,
        "hook": f"Uma mensagem direta para quem atua com {niche} e está cansado de [dor principal do setor].",
        "unique_mechanism": clean_mech,
        "key_lessons": lessons[:3],
        "why_it_worked": f"Aplica os princípios de copy direta de {title} em campanhas sociais.",
        "source_letter_title": title,
        "source_letter_author": author,
        "archetype": f"Anúncio {clean_title}",
        "social_format": "Meta Ads (Reels / Feed)",
        "body_text": ad_body,
        "tags": ["Anúncio", "Meta Ads", clean_title, niche]
    }

    return hook_item, script_item, carousel_item, ad_item


def execute_proportional_generation():
    print("=== INICIANDO EXTRACAO PROPORCIONAL 1-PARA-1 DO SWIPE FILE ===")
    unique_letters = get_unique_master_letters()
    num_letters = len(unique_letters)
    print(f"Base de cartas mestres unicas: {num_letters}")

    all_hooks = []
    all_scripts = []
    all_carousels = []
    all_ads = []

    print("\nExtraindo proporcionalmente carta a carta (Ganchos, Roteiros, Carrosseis, Anuncios)...")
    for i, let in enumerate(unique_letters):
        h, s, c, a = generate_proportional_assets_for_letter(let, i)
        all_hooks.append(h)
        all_scripts.append(s)
        all_carousels.append(c)
        all_ads.append(a)

    print(f"  -> Ganchos gerados: {len(all_hooks)} (1 por carta)")
    print(f"  -> Roteiros gerados: {len(all_scripts)} (1 por carta)")
    print(f"  -> Carrosseis gerados: {len(all_carousels)} (1 por carta)")
    print(f"  -> Anuncios gerados: {len(all_ads)} (1 por carta)")

    total_catalog = unique_letters + all_hooks + all_scripts + all_carousels + all_ads
    print(f"\nTotal consolidado: {len(total_catalog)} itens (159 de cada categoria!)")

    # Sincronizar com Neon PostgreSQL
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL nao encontrada!")
        return

    print("\nConectando ao Neon PostgreSQL para persistencia total...")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()

    cur.execute("DELETE FROM library_items;")
    conn.commit()
    print("Tabela library_items limpa para insercao proporcional completa.")

    insert_sql = """
    INSERT INTO library_items (
        tenant_id, item_type, title, description, body_text, category,
        tags, original_author, source_url, rights_status, metadata_json, is_active, created_at, updated_at
    ) VALUES (
        NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE, NOW(), NOW()
    );
    """

    # Inserir cartas
    for let in unique_letters:
        tags_json = json.dumps(let.get("tags", []), ensure_ascii=False)
        meta_json = json.dumps({
            "source_folder": let.get("source_category") or let.get("category"),
            "niche": let.get("niche"),
            "product_type": let.get("product_type"),
            "offer_type": let.get("offer_type"),
            "awareness_level": let.get("awareness_level"),
            "framework": let.get("framework"),
            "primary_emotion": let.get("primary_emotion"),
            "psychological_triggers": let.get("psychological_triggers", []),
            "big_idea": let.get("big_idea"),
            "hook": let.get("hook"),
            "unique_mechanism": let.get("unique_mechanism"),
            "key_lessons": let.get("key_lessons", []),
            "source_file": let.get("source_file"),
            "author": let.get("author")
        }, ensure_ascii=False)

        cur.execute(insert_sql, (
            "letter",
            let["title"],
            let.get("big_idea", let["title"]),
            let.get("full_text", ""),
            let.get("category", "Swipe File"),
            tags_json,
            let.get("author", "Mestre do Copywriting"),
            None,
            "curated_internal",
            meta_json
        ))

    # Inserir todos os templates derivados
    all_templates = all_hooks + all_scripts + all_carousels + all_ads
    for t in all_templates:
        tags_json = json.dumps(t.get("tags", []), ensure_ascii=False)
        meta_json = json.dumps({
            "archetype": t.get("archetype"),
            "niche": t.get("niche"),
            "product_type": t.get("product_type"),
            "offer_type": t.get("offer_type"),
            "awareness_level": t.get("awareness_level"),
            "framework": t.get("framework"),
            "primary_emotion": t.get("primary_emotion"),
            "psychological_triggers": t.get("psychological_triggers", []),
            "big_idea": t.get("big_idea"),
            "hook": t.get("hook"),
            "unique_mechanism": t.get("unique_mechanism"),
            "key_lessons": t.get("key_lessons", []),
            "why_it_worked": t.get("why_it_worked"),
            "source_letter_title": t.get("source_letter_title"),
            "source_letter_author": t.get("source_letter_author"),
            "social_format": t.get("social_format")
        }, ensure_ascii=False)

        cur.execute(insert_sql, (
            t["item_type"],
            t["title"],
            t.get("big_idea", t["title"]),
            t.get("body_text", ""),
            t["category"],
            tags_json,
            t.get("source_letter_author", "Acervo Marco Zero"),
            None,
            "curated_internal",
            meta_json
        ))

    conn.commit()
    print("Sucesso! Todos os 795 itens foram salvos no Neon PostgreSQL.")

    cur.execute("SELECT category, item_type, COUNT(*) FROM library_items GROUP BY category, item_type ORDER BY count DESC;")
    print("\nDistribuicao consolidada no Neon PostgreSQL:")
    for row in cur.fetchall():
        print(f"  {row[0]} ({row[1]}): {row[2]} itens")
    conn.close()

    # Salvar nos catalogos locais
    json_catalog = []
    for it in unique_letters:
        json_catalog.append({
            "title": it["title"],
            "category": it.get("category", "Swipe File"),
            "source_category": it.get("source_category", it.get("category")),
            "item_type": "letter",
            "niche": it.get("niche"),
            "product_type": it.get("product_type"),
            "offer_type": it.get("offer_type"),
            "awareness_level": it.get("awareness_level"),
            "framework": it.get("framework"),
            "primary_emotion": it.get("primary_emotion"),
            "big_idea": it.get("big_idea"),
            "hook": it.get("hook"),
            "unique_mechanism": it.get("unique_mechanism"),
            "key_lessons": it.get("key_lessons"),
            "tags": it.get("tags"),
            "author": it.get("author"),
            "source_file": it.get("source_file"),
            "full_text": it.get("full_text", "")
        })

    for t in all_templates:
        json_catalog.append({
            "title": t["title"],
            "category": t["category"],
            "source_category": t["category"],
            "item_type": t["item_type"],
            "niche": t.get("niche"),
            "product_type": t.get("product_type"),
            "offer_type": t.get("offer_type"),
            "awareness_level": t.get("awareness_level"),
            "framework": t.get("framework"),
            "primary_emotion": t.get("primary_emotion"),
            "big_idea": t.get("big_idea"),
            "hook": t.get("hook"),
            "unique_mechanism": t.get("unique_mechanism"),
            "key_lessons": t.get("key_lessons"),
            "tags": t.get("tags"),
            "author": t.get("source_letter_author"),
            "source_file": t.get("source_letter_title"),
            "full_text": t.get("body_text", "")
        })

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(json_catalog, f, ensure_ascii=False, indent=2)
    print(f"\nSalvo em: {CATALOG_PATH} ({len(json_catalog)} itens)")

    with open(FRONTEND_CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(json_catalog, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {FRONTEND_CATALOG_PATH} ({len(json_catalog)} itens)")

    print("\nProcesso concluido com simetria 1-para-1 perfeita!")


if __name__ == "__main__":
    execute_proportional_generation()
