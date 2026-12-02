"""
Kit de Lançamento da Sua Página (Spec §10.4, AC-08).

Gera ativos práticos de divulgação pós-publicação:
1. Link público oficial com subdomínio e caminho curto
2. QR Code vetorial (SVG) pronto para balcão, cartões de visita e eventos
3. Três roteiros de copy otimizados:
   - Roteiro de Stories (3 telas)
   - Mensagem de WhatsApp para contatos e clientes anteriores
   - Bio oficial pronta para colar no perfil do Instagram
4. Instruções passo a passo de configuração nos canais
"""
import base64
import qrcode
import qrcode.image.svg
from typing import Any, Dict


def generate_qr_code_svg(url: str) -> str:
    """Gera o código SVG do QR Code para o link oficial."""
    img = qrcode.make(
        url,
        image_factory=qrcode.image.svg.SvgImage,
        box_size=10,
        border=2,
    )
    svg_bytes = img.to_string()
    return svg_bytes.decode("utf-8")


def generate_launch_kit(tenant_name: str, niche: str, slug: str, base_url: str = "https://vrtice.com.br") -> Dict[str, Any]:
    """
    Gera o Kit de Lançamento completo pós-publicação da sua página em subdomínio VRTICE.
    """
    public_url = f"https://{slug}.vrtice.com.br"
    svg_content = generate_qr_code_svg(public_url)
    svg_base64 = base64.b64encode(svg_content.encode("utf-8")).decode("utf-8")
    data_uri = f"data:image/svg+xml;base64,{svg_base64}"

    # 1. Roteiro de Stories (3 telas)
    story_screens = [
        {
            "screen": 1,
            "title": "Tela 1: O Aviso de Mudança",
            "text": f"Pessoal, organizamos toda a nossa estrutura de atendimento da {tenant_name} para facilitar a vida de quem quer saber mais sobre nossos serviços.",
            "sticker": "Nenhum (foto ou vídeo de bastidor)",
        },
        {
            "screen": 2,
            "title": "Tela 2: A Proposta Direta",
            "text": f"Agora você consegue ver nossa metodologia em {niche}, tirar dúvidas e falar direto no WhatsApp em apenas 1 toque na nossa nova sua página.",
            "sticker": "Enquete: 'Você já conhecia nosso método?' (Sim / Quero conhecer)",
        },
        {
            "screen": 3,
            "title": "Tela 3: A Chamada com Link",
            "text": "O link já está atualizado no nosso perfil. Toque no botão abaixo para conhecer agora:",
            "sticker": f"Figurinha de Link para: {public_url}",
        },
    ]

    full_story_copy = "\n\n".join(
        f"[{s['title']}]\n{s['text']}\n👉 Elemento: {s['sticker']}" for s in story_screens
    )

    # 2. Mensagem de WhatsApp / Transmissão
    whatsapp_copy = (
        f"Olá! Tudo bem? Passando para compartilhar uma novidade da {tenant_name}: "
        f"colocamos no ar nossa nova página oficial, onde reunimos tudo sobre nossos atendimentos em {niche}, "
        f"dúvidas frequentes e um canal direto de contato.\n\n"
        f"Dê uma olhada no link e me diga o que achou: {public_url}"
    )

    # 3. Bio Pronta para o Instagram
    bio_copy = (
        f"{tenant_name} · Especialista em {niche}\n"
        f"Atendimento direto e personalizado.\n"
        f"👇 Conheça nossa página oficial e agende:"
    )

    return {
        "slug": slug,
        "public_url": public_url,
        "qr_code_svg": svg_content,
        "qr_code_data_uri": data_uri,
        "copy_templates": {
            "stories": {
                "title": "Roteiro de Anúncio para Stories (3 telas)",
                "screens": story_screens,
                "full_copy": full_story_copy,
            },
            "whatsapp": {
                "title": "Mensagem Direta / Lista de WhatsApp",
                "text": whatsapp_copy,
            },
            "instagram_bio": {
                "title": "Texto Otimizado para a Bio do Instagram",
                "text": bio_copy,
            },
        },
        "instructions": [
            "Abra o aplicativo do Instagram no celular e toque em 'Editar perfil'.",
            "No campo 'Links', adicione o link oficial da sua sua página Orion.",
            "Substitua o texto da sua biografia pela versão otimizada com a chamada clara.",
            "Publique os 3 Stories usando a figurinha de link oficial para direcionar seus seguidores.",
            "Imprima ou salve o QR Code para utilizar em materiais impressos, balcão ou cartões de visita.",
        ],
    }
