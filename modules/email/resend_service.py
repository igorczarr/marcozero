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
