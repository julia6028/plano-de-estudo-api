import smtplib
import os

from email.message import EmailMessage
from dotenv import load_dotenv

# Carrega o .env da mesma pasta deste arquivo
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)

EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")
EMAIL_SENHA = os.getenv("EMAIL_SENHA")


def enviar_email_recuperacao(destinatario, token):

    if not EMAIL_REMETENTE or not EMAIL_SENHA:
        raise Exception("EMAIL_REMETENTE ou EMAIL_SENHA não encontrados no .env")

    mensagem = EmailMessage()

    mensagem["Subject"] = "Recuperação de senha"
    mensagem["From"] = EMAIL_REMETENTE
    mensagem["To"] = destinatario

    mensagem.set_content(
        f"""
Olá!

Seu código/token para recuperar sua senha é:

{token}

Copie esse token e cole na tela de nova senha.
"""
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(
            EMAIL_REMETENTE,
            EMAIL_SENHA
        )

        smtp.send_message(mensagem)