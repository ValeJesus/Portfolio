"""Configurações do site. Senhas NÃO ficam aqui: vão no arquivo .env."""

# >>> E-mail profissional que vai RECEBER as mensagens do formulário.
EMAIL_DESTINO = "joaodraw5@gmail.com"

# Servidor que ENVIA as mensagens (valores do Gmail).
SMTP_HOST = "smtp.gmail.com"
SMTP_PORTA = 587

# Cada IP pode enviar esta quantidade de mensagens dentro da janela.
LIMITE_MENSAGENS = 3
JANELA_HORAS = 24

GITHUB_URL = "https://github.com/ValeJesus"
LINKEDIN_URL = "https://www.linkedin.com/feed/foryou/"  # vazio = o link não aparece
SITE_URL = ""      # ex.: "https://seudominio.com" (usado no SEO)

# Quantos proxies existem na frente do app. Rodando no seu PC: 0.
# Em hospedagens como Render ou Railway costuma ser 1. Sem isso, todos os
# visitantes parecem ter o mesmo IP e dividem o mesmo limite.
PROXIES = 0
