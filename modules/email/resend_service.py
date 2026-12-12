"""Módulo de envio de e-mails transacionais via Resend com suporte a Outbox e Auditoria.

Decisões de Engenharia (D2 & Fase 1):
- Provedor: Resend.
- Segurança: Senhas NUNCA são transmitidas em texto puro por e-mail.
- Rastreamento: Todos os disparos são registrados na tabela `outbound_emails`.
- Resiliência: Se RESEND_API_KEY não estiver configurada (ex: ambiente de teste ou dev),
  o serviço opera em modo simulado sem falhar o fluxo comercial.
"""
import os
import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session

from database.models import User, OutboundEmail


def get_app_url() -> str:
    return os.getenv("APP_URL", "http://localhost:3000").rstrip("/")


def render_activation_email_html(name: str, activation_url: str, email: str = "", login_url: str = "") -> str:
    first_name = name.split()[0] if name else "Estrategista"
    target_login_url = login_url or activation_url
    email_hint = (
        f"<strong>Importante:</strong> entre na plataforma usando exatamente o e-mail <strong>{email}</strong> "
        f"(via Google ou e-mail/senha no login) para que seu plano pago seja liberado automaticamente. "
        f"Se entrar com outro e-mail, o sistema inicia com 7 dias de teste e você poderá vincular sua compra dentro do painel."
        if email
        else "Entre com o mesmo e-mail utilizado na compra para liberar seu plano pago automaticamente."
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Ative seu acesso ao Marco Zero</title>
  <style>
    body {{
      margin: 0;
      padding: 0;
      background-color: #050811;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      color: #E2E8F0;
    }}
    .container {{
      max-width: 580px;
      margin: 40px auto;
      background: #0B101E;
      border: 1px solid #1E293B;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
    }}
    .header {{
      padding: 36px 36px 20px;
      border-bottom: 1px solid #1E293B;
      text-align: center;
    }}
    .badge {{
      display: inline-block;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.15em;
      color: #C5A059;
      background: rgba(197, 160, 89, 0.1);
      border: 1px solid rgba(197, 160, 89, 0.3);
      padding: 4px 12px;
      border-radius: 999px;
      margin-bottom: 12px;
    }}
    .title {{
      font-size: 24px;
      font-weight: 700;
      color: #F8FAFC;
      margin: 0;
      letter-spacing: -0.02em;
    }}
    .content {{
      padding: 36px;
      line-height: 1.6;
      font-size: 15px;
      color: #CBD5E1;
    }}
    .greeting {{
      font-size: 18px;
      font-weight: 600;
      color: #F8FAFC;
      margin-bottom: 16px;
    }}
    .cta-container {{
      text-align: center;
      margin: 36px 0;
    }}
    .button {{
      display: inline-block;
      background: linear-gradient(135deg, #C5A059 0%, #E5C378 100%);
      color: #050811 !important;
      text-decoration: none;
      font-weight: 700;
      font-size: 15px;
      padding: 16px 36px;
      border-radius: 10px;
      box-shadow: 0 10px 25px rgba(197, 160, 89, 0.3);
      letter-spacing: -0.01em;
    }}
    .steps-box {{
      background: #111827;
      border: 1px solid #1F2937;
      border-radius: 12px;
      padding: 20px;
      margin: 24px 0;
    }}
    .steps-box h4 {{
      margin: 0 0 12px;
      color: #F3F4F6;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    .step-item {{
      font-size: 13px;
      color: #9CA3AF;
      margin-bottom: 6px;
      display: flex;
      align-items: center;
    }}
    .step-dot {{
      width: 6px;
      height: 6px;
      background: #C5A059;
      border-radius: 50%;
      display: inline-block;
      margin-right: 10px;
    }}
    .notice {{
      font-size: 12px;
      color: #64748B;
      background: rgba(15, 23, 42, 0.6);
      padding: 14px;
      border-radius: 8px;
      border-left: 3px solid #C5A059;
      margin-top: 24px;
    }}
    .footer {{
      padding: 24px 36px;
      background: #080C14;
      border-top: 1px solid #1E293B;
      text-align: center;
      font-size: 12px;
      color: #64748B;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="badge">Pagamento Confirmado · Acesso Liberado</div>
      <h1 class="title">marco zero.</h1>
    </div>
    <div class="content">
      <div class="greeting">Olá, {first_name}!</div>
      <p>
        Seu pagamento foi confirmado com sucesso. O motor do Marco Zero já está pronto para
        cruzar Persona, Branding, Linha Editorial e Mercado para o seu negócio.
      </p>
      
      <div class="steps-box">
        <h4>Como entrar no seu plano agora:</h4>
        <div class="step-item"><span class="step-dot"></span> <strong>Login imediato:</strong> clique abaixo e entre com Google ou e-mail/senha usando o mesmo e-mail da compra.</div>
        <div class="step-item"><span class="step-dot"></span> <strong>Estudo de Persona & Radar Vivo:</strong> evidências reais do seu mercado sem chutes.</div>
        <div class="step-item"><span class="step-dot"></span> <strong>Estúdio Autoral 50/50:</strong> estruturas prontas adaptadas ao seu posicionamento.</div>
      </div>

      <p>
        {email_hint}
      </p>

      <div class="cta-container">
        <a href="{target_login_url}" class="button" target="_blank">Acessar o Marco Zero Agora</a>
      </div>

      <div class="notice">
        <strong>Prefere ativar por link único?</strong> Use o link seguro abaixo (válido por 7 dias):<br>
        <span style="word-break: break-all; color: #94A3B8;">{activation_url}</span>
      </div>
    </div>
    <div class="footer">
      Marco Zero · Inteligência de Mercado e Engenharia de Conteúdo Autoral<br>
      © 2026 Marco Zero. Todos os direitos reservados.
    </div>
  </div>
</body>
</html>"""


def send_activation_email(db: Session, user: User, raw_token: str) -> OutboundEmail:
    """Registra na Outbox e envia o e-mail de ativação via Resend (ou modo simulado)."""
    app_url = get_app_url()
    activation_url = f"{app_url}/ativar?token={raw_token}"
    login_url = f"{app_url}/login"
    recipient_email = user.email.strip()
    recipient_name = user.name or "Estrategista"
    subject = "Seu acesso ao Marco Zero está liberado"
    html_body = render_activation_email_html(
        recipient_name,
        activation_url,
        email=recipient_email,
        login_url=login_url,
    )

    # 1. Registrar na Outbox (status pending)
    outbox_entry = OutboundEmail(
        recipient=recipient_email,
        subject=subject,
        template_name="account_activation",
        provider="resend",
        status="pending",
        created_at=datetime.now(timezone.utc),
    )
    db.add(outbox_entry)
    db.flush()

    resend_api_key = os.getenv("RESEND_API_KEY")
    from_email = os.getenv("RESEND_FROM_EMAIL", "Orion <onboarding@resend.dev>")

    if resend_api_key:
        try:
            import resend
            resend.api_key = resend_api_key

            resp = resend.Emails.send({
                "from": from_email,
                "to": [recipient_email],
                "subject": subject,
                "html": html_body,
            })
            
            message_id = resp.get("id") if isinstance(resp, dict) else getattr(resp, "id", None)
            outbox_entry.status = "sent"
            outbox_entry.provider_message_id = str(message_id) if message_id else "resend_sent"
            outbox_entry.sent_at = datetime.now(timezone.utc)
            print(f"[RESEND] E-mail de ativação despachado com sucesso para {recipient_email} (ID: {outbox_entry.provider_message_id})")
        except Exception as e:
            outbox_entry.status = "failed"
            outbox_entry.error_message = str(e)
            print(f"[RESEND ERROR] Falha ao enviar e-mail de ativação para {recipient_email}: {e}")
    else:
        # Modo de desenvolvimento / CI simulado
        sim_id = f"sim_{uuid.uuid4().hex[:12]}"
        outbox_entry.status = "sent"
        outbox_entry.provider_message_id = sim_id
        outbox_entry.sent_at = datetime.now(timezone.utc)
        print("=" * 60)
        print(f"📧 [RESEND SIMULAÇÃO] E-mail para: {recipient_email}")
        print(f"Assunto: {subject}")
        print(f"Link de Ativação: {activation_url}")
        print("=" * 60)

    db.commit()
    return outbox_entry


def render_xray_dossier_email_html(
    *,
    recipient_name: str,
    business_name: str,
    segment: str,
    share_url: str,
    pdf_url: str,
    trial_url: str,
    positioning_title: str,
    blindspot_summary: str,
    hook_preview: str,
) -> str:
    first_name = (recipient_name or "").strip().split()[0] if recipient_name and recipient_name.strip() else "Estrategista"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <title>Seu Dossiê Raio-X de Mercado · {business_name}</title>
</head>
<body style="margin:0;padding:0;background-color:#F3EFE6;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#261810;">
  <div style="max-width:600px;margin:32px auto;background:#FFFFFF;border:1px solid #DFD5C4;border-radius:20px;overflow:hidden;">
    <div style="background:#111113;padding:28px 32px;border-bottom:2px solid #C7A96F;">
      <div style="font-family:monospace;font-size:10px;letter-spacing:0.18em;text-transform:uppercase;color:#C7A96F;font-weight:700;">
        DOSSIÊ EXECUTIVO EM ANEXO · RAIO-X DE MERCADO
      </div>
      <h1 style="margin:8px 0 0;font-family:Georgia,serif;font-size:26px;color:#FAF8F4;font-weight:700;">
        marco zero.
      </h1>
    </div>

    <div style="padding:32px;line-height:1.65;font-size:14px;color:#261810;">
      <p style="font-size:16px;font-weight:700;margin-top:0;">Olá, {first_name}.</p>
      <p>
        Concluímos o <strong>Raio-X de Mercado</strong> da <strong>{business_name}</strong> no segmento de
        <strong>{segment}</strong>. O PDF diagramado completo já está anexado a este e-mail para você salvar,
        imprimir ou compartilhar com sócios.
      </p>

      <div style="background:#FAF8F4;border:1px solid #E5DEC9;border-left:4px solid #8A6832;border-radius:12px;padding:16px 18px;margin:20px 0;">
        <div style="font-family:monospace;font-size:10px;text-transform:uppercase;color:#8A6832;font-weight:700;">
          1. TESE DE POSICIONAMENTO IDENTIFICADA
        </div>
        <div style="font-weight:700;font-size:15px;margin-top:4px;color:#090909;">{positioning_title}</div>
      </div>

      <div style="background:#FAF8F4;border:1px solid #E5DEC9;border-left:4px solid #111113;border-radius:12px;padding:16px 18px;margin:20px 0;">
        <div style="font-family:monospace;font-size:10px;text-transform:uppercase;color:#6E5D4F;font-weight:700;">
          2. PONTO CEGO DOS SEUS CONCORRENTES
        </div>
        <div style="font-size:13px;margin-top:4px;color:#3E2B1E;">{blindspot_summary}</div>
      </div>

      <div style="background:#111113;color:#FAF8F4;border-radius:12px;padding:16px 18px;margin:20px 0;">
        <div style="font-family:monospace;font-size:10px;text-transform:uppercase;color:#C7A96F;font-weight:700;">
          3. ABERTURA DO ROTEIRO PRONTO (NO PDF COMPLETO)
        </div>
        <div style="font-style:italic;font-size:13.5px;margin-top:6px;color:#FAF8F4;">“{hook_preview}”</div>
      </div>

      <div style="text-align:center;margin:28px 0 18px;">
        <a href="{pdf_url}" style="display:inline-block;background:#111113;color:#C7A96F;text-decoration:none;font-weight:700;font-size:13px;padding:14px 26px;border-radius:999px;border:1px solid #C7A96F;margin:4px;">
          Baixar Dossiê em PDF
        </a>
        <a href="{trial_url}" style="display:inline-block;background:#C7A96F;color:#090909;text-decoration:none;font-weight:700;font-size:13px;padding:14px 26px;border-radius:999px;margin:4px;">
          Testar 7 Dias Grátis no Marco Zero
        </a>
      </div>

      <p style="font-size:12px;color:#6E5D4F;text-align:center;">
        Link público compartilhável do seu diagnóstico: <a href="{share_url}" style="color:#8A6832;">{share_url}</a>
      </p>
    </div>

    <div style="padding:18px 32px;background:#FAF8F4;border-top:1px solid #E5DEC9;text-align:center;font-size:11px;color:#6E5D4F;">
      Marco Zero · Inteligência de Mercado, Posicionamento e Resposta Direta · © 2026
    </div>
  </div>
</body>
</html>"""


def send_xray_dossier_email(
    db: Session,
    *,
    recipient_email: str,
    recipient_name: str,
    business_name: str,
    segment: str,
    share_path: str,
    pdf_path_url: str,
    pdf_bytes: bytes,
    pdf_filename: str,
    diagnostic: dict,
) -> dict:
    """Envia o Dossiê Raio-X em PDF anexado ao lead via Resend (com registro auditável em OutboundEmail)."""
    app_url = get_app_url()
    api_public_url = os.getenv("NEXT_PUBLIC_API_URL", "http://127.0.0.1:8000").rstrip("/")
    clean_email = (recipient_email or "").strip().lower()
    if not clean_email or "@" not in clean_email:
        return {"sent": False, "mode": "skipped_no_email"}

    share_url = f"{app_url}{share_path}"
    pdf_url = f"{api_public_url}{pdf_path_url}"
    trial_url = f"{app_url}/trial?plan=growth&cycle=monthly"

    pos_title = str((diagnostic.get("positioning_opportunity") or {}).get("title") or f"Posicionamento em {segment}")
    blind_sum = str((diagnostic.get("competitor_blindspot") or {}).get("summary") or "")
    hook_prev = str((diagnostic.get("weekly_commercial_angle") or {}).get("hook") or "")

    subject = f"Seu Dossiê Raio-X de Mercado (PDF) · {business_name}"
    html_body = render_xray_dossier_email_html(
        recipient_name=recipient_name,
        business_name=business_name,
        segment=segment,
        share_url=share_url,
        pdf_url=pdf_url,
        trial_url=trial_url,
        positioning_title=pos_title,
        blindspot_summary=blind_sum,
        hook_preview=hook_prev,
    )

    outbox_entry = OutboundEmail(
        recipient=clean_email,
        subject=subject,
        template_name="market_xray_dossier",
        provider="resend",
        status="pending",
        created_at=datetime.now(timezone.utc),
    )
    db.add(outbox_entry)
    db.flush()

    resend_api_key = os.getenv("RESEND_API_KEY")
    from_email = os.getenv("RESEND_FROM_EMAIL", "Marco Zero <onboarding@resend.dev>")

    if resend_api_key:
        try:
            import resend

            resend.api_key = resend_api_key
            resp = resend.Emails.send(
                {
                    "from": from_email,
                    "to": [clean_email],
                    "subject": subject,
                    "html": html_body,
                    "attachments": [
                        {
                            "filename": pdf_filename,
                            "content": list(pdf_bytes),
                        }
                    ],
                }
            )
            message_id = resp.get("id") if isinstance(resp, dict) else getattr(resp, "id", None)
            outbox_entry.status = "sent"
            outbox_entry.provider_message_id = str(message_id) if message_id else "resend_sent"
            outbox_entry.sent_at = datetime.now(timezone.utc)
            db.commit()
            return {"sent": True, "mode": "resend_live", "outbox_id": outbox_entry.id}
        except Exception as exc:
            outbox_entry.status = "failed"
            outbox_entry.error_message = str(exc)[:480]
            db.commit()
            return {"sent": False, "mode": "resend_error", "error": str(exc)[:200]}

    sim_id = f"sim_xray_{uuid.uuid4().hex[:10]}"
    outbox_entry.status = "sent"
    outbox_entry.provider_message_id = sim_id
    outbox_entry.sent_at = datetime.now(timezone.utc)
    db.commit()
    return {"sent": True, "mode": "outbox_queued", "outbox_id": outbox_entry.id}
