"""Banco SQLite: certificados e controle de limite por IP."""
import hashlib
import shutil
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

BASE = Path(__file__).parent
DADOS = BASE / "data"
ARQUIVOS = DADOS / "certificados"
BANCO = DADOS / "site.db"


@contextmanager
def conectar():
    con = sqlite3.connect(BANCO, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        with con:  # confirma ou desfaz a transação
            yield con
    finally:
        con.close()


def iniciar():
    ARQUIVOS.mkdir(parents=True, exist_ok=True)
    with conectar() as con:
        con.execute("BEGIN IMMEDIATE")
        con.execute("""CREATE TABLE IF NOT EXISTS certificados (
            id INTEGER PRIMARY KEY, nome TEXT NOT NULL, horas TEXT, data TEXT, arquivo TEXT)""")
        con.execute("CREATE TABLE IF NOT EXISTS tentativas (tipo TEXT, ip TEXT, quando REAL)")
        if con.execute("PRAGMA user_version").fetchone()[0] == 0:
            amostra = BASE / "seed" / "alura-python.png"
            arquivo = None
            if amostra.is_file():
                shutil.copy(amostra, ARQUIVOS / amostra.name)
                arquivo = amostra.name
            con.executemany(
                "INSERT INTO certificados (nome, horas, data, arquivo) VALUES (?, ?, ?, ?)",
                [("Bradesco: GenAI & Dados", "52h", "Fev/2026", None),
                 ("GitHub Copilot (DIO)", "12h", "Jan/2026", None),
                 ("Alura: Python, crie a sua primeira aplicação", "8h", "Mar/2026", arquivo)])
            con.execute("PRAGMA user_version = 1")


def reservar(tipo, ip, limite, segundos):
    """Registra uma tentativa. Devolve o id, ou None se o IP já atingiu o limite."""
    chave = hashlib.sha256((ip or "").encode()).hexdigest()
    agora = time.time()
    with conectar() as con:
        con.execute("BEGIN IMMEDIATE")  # evita que envios simultâneos furem o limite
        con.execute("DELETE FROM tentativas WHERE tipo = ? AND quando < ?", (tipo, agora - segundos))
        total = con.execute("SELECT COUNT(*) FROM tentativas WHERE tipo = ? AND ip = ?",
                            (tipo, chave)).fetchone()[0]
        if total >= limite:
            return None
        return con.execute("INSERT INTO tentativas VALUES (?, ?, ?)", (tipo, chave, agora)).lastrowid


def liberar(tentativa):
    with conectar() as con:
        con.execute("DELETE FROM tentativas WHERE rowid = ?", (tentativa,))
