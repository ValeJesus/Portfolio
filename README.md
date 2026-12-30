# Portfólio | João Vitor Vale

Front em HTML/CSS/JS e back em Python (Flask).

## Rodar

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
python app.py
```

Abra http://127.0.0.1:5000

## Ativar o envio de e-mail

1. Em `config.py`, preencha `EMAIL_DESTINO` com o seu e-mail profissional.
2. Copie `.env.example` para `.env` e preencha `SMTP_USUARIO` e `SMTP_SENHA`.
   - Gmail: ative a verificação em duas etapas e crie uma senha de app em
     https://myaccount.google.com/apppasswords
   - Outro provedor: ajuste `SMTP_HOST` e `SMTP_PORTA` em `config.py`.
3. Reinicie o servidor e envie uma mensagem de teste.

## Editar o conteúdo

- Página: `html/index.html`, visual: `html/styles.css`, comportamento: `html/script.js`
- Certificados: pela área privada `/admin/`
- E-mail que recebe as mensagens: `config.py`

## Área privada (só você)

```bash
python gerar_senha.py
python app.py
```

Acesse http://127.0.0.1:5000/admin/ . Sem senha criada, essa página não existe (404).

## Limite de mensagens

3 envios por IP a cada 24 horas (`LIMITE_MENSAGENS` e `JANELA_HORAS` em `config.py`).

## Publicar

O GitHub Pages não roda Python. Use uma hospedagem com suporte a Flask,
cadastre `SMTP_USUARIO` e `SMTP_SENHA` nas variáveis de ambiente dela e
inicie com um servidor WSGI (ex.: `gunicorn app:app`), não com `python app.py`.
Verifique se o plano escolhido libera conexões SMTP.

A pasta `data/` (banco e certificados enviados) precisa de disco persistente e não vai para o Git.
Em hospedagem com disco temporário, os uploads somem a cada deploy.
Atrás de proxy, ajuste `PROXIES` em `config.py`; com HTTPS, use `COOKIE_SEGURO=1`.
