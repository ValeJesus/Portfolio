"""Cria a senha do /admin. Grava apenas o hash no .env. Uso: python gerar_senha.py"""
import secrets
from getpass import getpass
from pathlib import Path

from werkzeug.security import generate_password_hash

senha = getpass("Nova senha do admin (mínimo 10 caracteres): ")
if len(senha) < 10 or senha != getpass("Repita a senha: "):
    raise SystemExit("Senha curta ou diferente. Nada foi alterado.")

env = Path(__file__).with_name(".env")
base = env if env.exists() else env.with_name(".env.example")
linhas = [l for l in base.read_text(encoding="utf-8").splitlines()
          if not l.startswith(("ADMIN_SENHA_HASH=", "SECRET_KEY="))]
linhas += [f"ADMIN_SENHA_HASH='{generate_password_hash(senha)}'", f"SECRET_KEY={secrets.token_hex(32)}"]
env.write_text("\n".join(linhas) + "\n", encoding="utf-8")
print("Pronto. Reinicie o servidor e acesse /admin/")
