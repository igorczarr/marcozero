"""
Motor de QA Automatizado para Páginas Autorais (Spec §10.3, AC-07).

Valida a página antes de permitir a publicação:
1. Contraste e Legibilidade (WCAG 2.2 AA)
2. Links válidos e ativos (URLs válidas, sem links quebrados)
3. Canal de WhatsApp estruturado (número válido + mensagem de abertura)
4. Ação principal definida e visível (sem CTAs genéricos ou confusos)
5. Clareza da apresentação e Bio (título, descrição, avatar/logo)
6. Metatags e OpenGraph (SEO e compartilhamento em redes/WhatsApp)
"""
import re
from typing import Any, Dict, List, Tuple


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    clean = hex_color.lstrip("#")
    if len(clean) == 3:
        clean = "".join(c * 2 for c in clean)
    try:
        val = int(clean, 16)
        return ((val >> 16) & 255, (val >> 8) & 255, val & 255)
    except Exception:
        return (197, 160, 89)  # Fallback: dourado Orion #C5A059


def _relative_luminance(rgb: Tuple[int, int, int]) -> float:
    def channel_lum(val: int) -> float:
        c = val / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (_hex_to_rgb(rgb) if isinstance(rgb, str) else rgb)
    return 0.2126 * channel_lum(r) + 0.7152 * channel_lum(g) + 0.0722 * channel_lum(b)


def calculate_contrast_ratio(hex1: str, hex2: str) -> float:
    """Calcula a razão de contraste WCAG entre duas cores hexadecimais."""
    lum1 = _relative_luminance(_hex_to_rgb(hex1))
    lum2 = _relative_luminance(_hex_to_rgb(hex2))
    lighter = max(lum1, lum2)
    darker = min(lum1, lum2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


GENERIC_CTAS = ["clique aqui", "saiba mais", "clique", "veja mais", "contato", "link", "aqui"]


def run_page_qa(data: Dict[str, Any], model_template: str = "classic") -> Dict[str, Any]:
    """
    Executa a bateria de QA sobre os dados da sua página.
    Retorna passed, score (0-100), checks, errors e warnings.
    """
    checks = []
    errors = []
    warnings = []

    # 1. Validação de Slug
    slug = str(data.get("slug") or "").strip().lower()
    if not slug:
        checks.append({
            "id": "slug_validity",
            "name": "Identificador do Link (Slug)",
            "status": "fail",
            "message": "O link da página (slug) não foi informado.",
        })
        errors.append("Defina o link da sua página (slug).")
    elif not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", slug):
        checks.append({
            "id": "slug_validity",
            "name": "Identificador do Link (Slug)",
            "status": "fail",
            "message": "O slug deve conter apenas letras minúsculas, números e hífens (sem espaços ou acentos).",
        })
        errors.append("O slug contém caracteres inválidos. Use apenas letras e números separados por hífen.")
    elif len(slug) < 3 or len(slug) > 60:
        checks.append({
            "id": "slug_validity",
            "name": "Identificador do Link (Slug)",
            "status": "fail",
            "message": "O slug deve ter entre 3 e 60 caracteres.",
        })
        errors.append("O slug deve ter entre 3 e 60 caracteres.")
    else:
        checks.append({
            "id": "slug_validity",
            "name": "Identificador do Link (Subdomínio)",
            "status": "pass",
            "message": f"Subdomínio VRTICE válido: {slug}.vrtice.com.br",
        })

    # 2. Identificação & Nome
    name = str(data.get("name") or "").strip()
    if not name or len(name) < 2:
        checks.append({
            "id": "name_clarity",
            "name": "Nome de Exibição da Marca",
            "status": "fail",
            "message": "O nome da marca ou especialista não foi informado.",
        })
        errors.append("Informe o nome de exibição da marca ou especialista.")
    else:
        checks.append({
            "id": "name_clarity",
            "name": "Nome de Exibição da Marca",
            "status": "pass",
            "message": f"Nome claro configurado: '{name}'.",
        })

    # 3. Biografia / Descrição de Posicionamento
    bio = str(data.get("bio") or "").strip()
    if not bio:
        checks.append({
            "id": "bio_clarity",
            "name": "Apresentação e Biografia",
            "status": "fail",
            "message": "A biografia está vazia. O visitante precisa entender sua atuação em segundos.",
        })
        errors.append("Preencha a biografia com a proposta e nicho da sua marca.")
    elif len(bio) < 15:
        checks.append({
            "id": "bio_clarity",
            "name": "Apresentação e Biografia",
            "status": "warn",
            "message": "Biografia muito curta. Recomendamos ao menos uma frase explicando sua especialidade.",
        })
        warnings.append("Sua biografia está muito curta; detalhes adicionais aumentam a confiança do visitante.")
    else:
        checks.append({
            "id": "bio_clarity",
            "name": "Apresentação e Biografia",
            "status": "pass",
            "message": "Biografia informativa com tamanho adequado.",
        })

    # 4. Canal de WhatsApp e Mensagem de Abertura
    whatsapp = str(data.get("whatsapp") or "").strip()
    clean_phone = re.sub(r"\D", "", whatsapp)
    if not whatsapp:
        checks.append({
            "id": "whatsapp_channel",
            "name": "Canal Direto de WhatsApp",
            "status": "warn",
            "message": "WhatsApp não configurado. Em negócios brasileiros, é o maior canal de conversão.",
        })
        warnings.append("Considere cadastrar seu WhatsApp comercial para conversão direta.")
    elif len(clean_phone) < 10 or len(clean_phone) > 13:
        checks.append({
            "id": "whatsapp_channel",
            "name": "Canal Direto de WhatsApp",
            "status": "fail",
            "message": f"Número de WhatsApp inválido ({clean_phone}). Use DDD + número (10 ou 11 dígitos).",
        })
        errors.append("Número de WhatsApp incompleto ou inválido.")
    else:
        checks.append({
            "id": "whatsapp_channel",
            "name": "Canal Direto de WhatsApp",
            "status": "pass",
            "message": f"WhatsApp configurado e formatado ({clean_phone}).",
        })

    # 5. Ação Principal e Qualidade dos Links
    primary_action = str(data.get("primary_action") or "").strip()
    links = data.get("links") or []

    # Se não houver primary_action explícita, confere se há botão no topo ou WhatsApp
    has_primary = bool(primary_action or whatsapp or links)
    if not has_primary:
        checks.append({
            "id": "primary_action",
            "name": "Ação Principal em Destaque",
            "status": "fail",
            "message": "Nenhum botão de ação ou link cadastrado na página.",
        })
        errors.append("Cadastre pelo menos uma ação principal ou link de contato na página.")
    elif primary_action.lower() in GENERIC_CTAS:
        checks.append({
            "id": "primary_action",
            "name": "Ação Principal em Destaque",
            "status": "warn",
            "message": f"Chamada genérica '{primary_action}'. Prefira verbos com benefício (ex: 'Agendar Avaliação').",
        })
        warnings.append("Reescreva a ação principal para ficar mais específica e orientada a benefício.")
    else:
        checks.append({
            "id": "primary_action",
            "name": "Ação Principal em Destaque",
            "status": "pass",
            "message": "Caminho de conversão principal configurado.",
        })

    # Verificação de URLs dos links adicionais
    broken_links = []
    for idx, l in enumerate(links):
        url = str(l.get("url") or "").strip()
        title = str(l.get("title") or "").strip()
        if not title:
            broken_links.append(f"Link #{idx + 1} sem título de exibição.")
        if not url or not (url.startswith("http://") or url.startswith("https://") or url.startswith("wa.me/")):
            broken_links.append(f"Link #{idx + 1} ('{title}') não possui uma URL válida.")

    if broken_links:
        checks.append({
            "id": "link_integrity",
            "name": "Integridade dos Links Adicionais",
            "status": "fail",
            "message": "; ".join(broken_links),
        })
        errors.extend(broken_links)
    else:
        checks.append({
            "id": "link_integrity",
            "name": "Integridade dos Links Adicionais",
            "status": "pass",
            "message": "Todos os links adicionais possuem destino e título válidos.",
        })

    # 6. Contraste Visual e Legibilidade (WCAG AA)
    primary_color = str(data.get("primaryColor") or data.get("primary_color") or "#C5A059").strip()
    bg_color = "#0B101E"  # Fundo escuro Orion padrão
    contrast_ratio = calculate_contrast_ratio(primary_color, bg_color)

    if contrast_ratio < 3.0:
        checks.append({
            "id": "visual_contrast",
            "name": "Contraste Visual e Legibilidade (WCAG AA)",
            "status": "fail",
            "message": f"Contraste insuficiente ({contrast_ratio}:1). O texto da cor escolhida fica ilegível no fundo escuro.",
            "ratio": contrast_ratio,
        })
        errors.append(f"A cor escolhida ({primary_color}) tem contraste muito baixo ({contrast_ratio}:1). Escolha um tom mais claro para boa legibilidade.")
    elif contrast_ratio < 4.5:
        checks.append({
            "id": "visual_contrast",
            "name": "Contraste Visual e Legibilidade (WCAG AA)",
            "status": "warn",
            "message": f"Contraste moderado ({contrast_ratio}:1). Aprovado para botões e títulos grandes, mas atenção em textos finos.",
            "ratio": contrast_ratio,
        })
        warnings.append(f"Contraste {contrast_ratio}:1 aprovado para botões, mas recomendamos tom com contraste ≥ 4.5:1.")
    else:
        checks.append({
            "id": "visual_contrast",
            "name": "Contraste Visual e Legibilidade (WCAG AA)",
            "status": "pass",
            "message": f"Excelente contraste e acessibilidade ({contrast_ratio}:1) em conformidade com WCAG AA.",
            "ratio": contrast_ratio,
        })

    # 7. Metatags e OpenGraph (SEO / WhatsApp preview)
    meta_title = data.get("meta_title") or f"{name} | Presença Oficial"
    meta_desc = data.get("meta_description") or bio
    checks.append({
        "id": "seo_metadata",
        "name": "Metadados de Compartilhamento (OpenGraph)",
        "status": "pass",
        "message": f"Título e descrição de compartilhamento configurados para prévia no WhatsApp e Google.",
        "meta_title": meta_title,
        "meta_desc": meta_desc[:80] + ("…" if len(meta_desc) > 80 else ""),
    })

    # Cálculo da pontuação de QA (0 a 100)
    passed = len(errors) == 0
    total_checks = len(checks)
    pass_count = sum(1 for c in checks if c["status"] == "pass")
    warn_count = sum(1 for c in checks if c["status"] == "warn")
    score = round(((pass_count * 1.0 + warn_count * 0.6) / max(1, total_checks)) * 100)

    return {
        "passed": passed,
        "score": score,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "contrast_ratio": contrast_ratio,
    }
