import os
import re
import smtplib
import ssl
from datetime import timedelta
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

import config
import db
from admin import admin

load_dotenv(Path(__file__).with_name(".env"))

app = Flask(__name__, static_folder="html", static_url_path="")
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY") or os.urandom(32),
    MAX_CONTENT_LENGTH=6 * 1024 * 1024,  # upload de certificado: até ~5 MB
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Strict",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SEGURO") == "1",  # ligue em produção (HTTPS)
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
)
if config.PROXIES:
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=config.PROXIES, x_proto=config.PROXIES)
app.register_blueprint(admin)
db.iniciar()

EMAIL_RE = re.compile(r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")


def enviar_email(nome, email, mensagem):
    usuario = os.environ["SMTP_USUARIO"]
    msg = EmailMessage()
    msg["Subject"] = f"Portfólio: mensagem de {nome}"
    msg["From"] = usuario
    msg["To"] = config.EMAIL_DESTINO
    msg["Reply-To"] = email  # ao clicar em "Responder", vai para o visitante
    msg.set_content(f"Nome: {nome}\nE-mail: {email}\n\n{mensagem}\n")

    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORTA, timeout=15) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(usuario, os.environ["SMTP_SENHA"])
        smtp.send_message(msg)


def erro(texto, codigo):
    return jsonify(ok=False, mensagem=texto), codigo


@app.get("/")
def inicio():
    return app.send_static_file("index.html")


@app.get("/api/certificados")
def listar_certificados():
    with db.conectar() as con:
        linhas = con.execute("SELECT * FROM certificados ORDER BY id").fetchall()
    return jsonify([
        {"nome": c["nome"], "horas": c["horas"], "data": c["data"],
         "url": url_for("certificado", nome=c["arquivo"]) if c["arquivo"] else None}
        for c in linhas
    ])


@app.get("/certificados/<nome>")
def certificado(nome):
    return send_from_directory(db.ARQUIVOS, nome)


@app.get("/robots.txt")
def robots():
    return "User-agent: *\nDisallow: /admin/\n", 200, {"Content-Type": "text/plain"}


@app.after_request
def cabecalhos(resposta):
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if resposta.mimetype == "text/html":
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; "
            "style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
            "img-src 'self' https://cdn.jsdelivr.net")
    return resposta


@app.post("/api/contato")
def contato():
    if (request.content_length or 0) > 16 * 1024:
        return erro("Mensagem grande demais.", 413)
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return erro("Não consegui ler o formulário. Recarregue a página.", 400)

    # Campo escondido: pessoas não preenchem, robôs sim.
    if dados.get("site"):
        return jsonify(ok=True, mensagem="Mensagem enviada.")

    nome = " ".join(str(dados.get("nome", "")).split())  # remove quebras de linha
    email = str(dados.get("email", "")).strip()
    mensagem = str(dados.get("mensagem", "")).strip()

    if not nome or not email or not mensagem:
        return erro("Preencha nome, e-mail e mensagem.", 400)
    if len(nome) > 80 or len(email) > 120 or len(mensagem) > 3000:
        return erro("Texto longo demais. A mensagem vai até 3000 caracteres.", 400)
    if not EMAIL_RE.match(email):
        return erro("Confira o seu e-mail, ele parece incompleto.", 400)

    if not (config.EMAIL_DESTINO and os.getenv("SMTP_USUARIO") and os.getenv("SMTP_SENHA")):
        app.logger.error("E-mail não configurado: veja config.py e .env")
        return erro("O envio por aqui ainda não está ativo. Tente pelo GitHub.", 503)

    tentativa = db.reservar("contato", request.remote_addr,
                            config.LIMITE_MENSAGENS, config.JANELA_HORAS * 3600)
    if tentativa is None:
        return erro(f"Você atingiu o limite de {config.LIMITE_MENSAGENS} mensagens. "
                    "Tente novamente mais tarde.", 429)

    try:
        enviar_email(nome, email, mensagem)
    except (smtplib.SMTPException, OSError):
        db.liberar(tentativa)  # falha nossa não consome o limite
        app.logger.exception("Falha ao enviar e-mail")
        return erro("Não foi possível enviar agora. Tente de novo mais tarde.", 502)

    return jsonify(ok=True, mensagem="Mensagem enviada. Respondo no e-mail que você informou.")


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", 5000)),
        debug=os.getenv("FLASK_DEBUG") == "1",
    )
