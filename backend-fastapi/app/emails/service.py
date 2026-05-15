# app/emails/service.py
import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")


def send_email(
    to: str,
    subject: str,
    body: str,
    attachments: list[str] | None = None,
) -> bool:
    """
    Envia e-mail via SMTP.
    Retorna True se enviou, False se falhou (nunca lança exceção —
    falha de e-mail não deve derrubar o fluxo principal).

    ⚠️  GMAIL: use Senha de App, não a senha normal.
    Acesse: https://myaccount.google.com/apppasswords
    Selecione "Outro (nome personalizado)" → copie a senha de 16 chars
    e coloque em SMTP_PASS no .env
    """
    if not SMTP_USER or not SMTP_PASS:
        logger.warning(
            "E-mail NÃO enviado: SMTP_USER ou SMTP_PASS não configurados no .env"
        )
        return False

    try:
        msg = MIMEMultipart()
        msg["From"]    = SMTP_USER
        msg["To"]      = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        # Anexos opcionais
        for path in (attachments or []):
            try:
                with open(path, "rb") as f:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f'attachment; filename="{os.path.basename(path)}"',
                )
                msg.attach(part)
            except Exception as attach_err:
                logger.warning(f"Não foi possível anexar {path}: {attach_err}")

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, to, msg.as_string())

        logger.info(f"E-mail enviado para {to} — assunto: {subject}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error(
            "❌ Falha de autenticação Gmail. "
            "Use uma SENHA DE APP (16 chars), não a senha normal. "
            "Gere em: https://myaccount.google.com/apppasswords"
        )
        return False

    except Exception as e:
        logger.error(f"Erro ao enviar e-mail: {e}")
        return False