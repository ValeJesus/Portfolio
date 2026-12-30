"""Área privada para gerenciar certificados. Só entra quem tem a senha do .env."""
import os
import secrets
import uuid

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

import db

admin = Blueprint("admin", __name__, url_prefix="/admin")

TIPOS = {b"%PDF-": ".pdf", b"\x89PNG\r\n\x1a\n": ".png", b"\xff\xd8\xff": ".jpg"}


def configurado():
    return bool(os.getenv("ADMIN_SENHA_HASH") and os.getenv("SECRET_KEY"))


def token_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@admin.before_request
def proteger():
    if not configurado():
        abort(404)
    if request.method == "POST":
        enviado = request.form.get("csrf", "")
        if not secrets.compare_digest(enviado.encode(), session.get("csrf", "").encode()) or not enviado:
            abort(400, "Sessão expirada. Volte e recarregue a página.")
    if request.endpoint != "admin.entrar" and not session.get("admin"):
        return redirect(url_for("admin.entrar"))


@admin.after_request
def sem_cache(resposta):
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


def salvar_arquivo(envio):
    """Valida pelo conteúdo (não pelo nome) e grava com um nome aleatório."""
    if not envio or not envio.filename:
        return None
    inicio = envio.stream.read(8)
    envio.stream.seek(0)
    extensao = next((ext for assinatura, ext in TIPOS.items() if inicio.startswith(assinatura)), None)
    if not extensao:
        raise ValueError("Envie um arquivo PDF, PNG ou JPG.")
    nome = uuid.uuid4().hex + extensao
    envio.save(db.ARQUIVOS / nome)
    return nome


def apagar_arquivo(nome):
    if nome:
        (db.ARQUIVOS / nome).unlink(missing_ok=True)


@admin.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "POST":
        tentativa = db.reservar("login", request.remote_addr, 5, 15 * 60)
        if tentativa is None:
            flash("Muitas tentativas. Aguarde 15 minutos.")
        elif check_password_hash(os.environ["ADMIN_SENHA_HASH"], request.form.get("senha", "")):
            db.liberar(tentativa)
            session.clear()
            session["admin"] = True
            session.permanent = True
            return redirect(url_for("admin.painel"))
        else:
            flash("Senha incorreta.")
    return render_template("login.html", csrf=token_csrf())


@admin.get("/")
def painel():
    with db.conectar() as con:
        certificados = con.execute("SELECT * FROM certificados ORDER BY id DESC").fetchall()
    return render_template("admin.html", certificados=certificados, csrf=token_csrf())


@admin.post("/certificados")
def adicionar():
    nome = request.form.get("nome", "").strip()[:120]
    if not nome:
        flash("Informe o nome do certificado.")
        return redirect(url_for("admin.painel"))
    try:
        arquivo = salvar_arquivo(request.files.get("arquivo"))
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("admin.painel"))
    with db.conectar() as con:
        con.execute("INSERT INTO certificados (nome, horas, data, arquivo) VALUES (?, ?, ?, ?)",
                    (nome, request.form.get("horas", "").strip()[:12],
                     request.form.get("data", "").strip()[:20], arquivo))
    flash("Certificado publicado.")
    return redirect(url_for("admin.painel"))


@admin.post("/certificados/<int:cid>/arquivo")
def anexar(cid):
    with db.conectar() as con:
        atual = con.execute("SELECT arquivo FROM certificados WHERE id = ?", (cid,)).fetchone() or abort(404)
    try:
        novo = salvar_arquivo(request.files.get("arquivo"))
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("admin.painel"))
    if novo:
        with db.conectar() as con:
            con.execute("UPDATE certificados SET arquivo = ? WHERE id = ?", (novo, cid))
        apagar_arquivo(atual["arquivo"])
        flash("Arquivo anexado.")
    else:
        flash("Escolha um arquivo.")
    return redirect(url_for("admin.painel"))


@admin.post("/certificados/<int:cid>/excluir")
def excluir(cid):
    with db.conectar() as con:
        atual = con.execute("SELECT arquivo FROM certificados WHERE id = ?", (cid,)).fetchone() or abort(404)
        con.execute("DELETE FROM certificados WHERE id = ?", (cid,))
    apagar_arquivo(atual["arquivo"])
    flash("Certificado excluído.")
    return redirect(url_for("admin.painel"))


@admin.post("/sair")
def sair():
    session.clear()
    return redirect(url_for("inicio"))
