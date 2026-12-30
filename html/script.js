document.documentElement.classList.add("js");

// Menu responsivo

const menuBotao = document.querySelector(".menu-botao");
const menu = document.querySelector("#menu");

function abrirMenu(aberto) {
    menuBotao.setAttribute("aria-expanded", aberto);
    menuBotao.textContent = aberto ? "Fechar" : "Menu";
    menu.classList.toggle("aberto", aberto);
}

menuBotao.addEventListener("click", () => {
    abrirMenu(
        menuBotao.getAttribute("aria-expanded") !== "true"
    );
});

menu.addEventListener("click", (evento) => {
    if (evento.target.closest("a")) {
        abrirMenu(false);
    }
});

document.addEventListener("keydown", (evento) => {
    if (
        evento.key === "Escape" &&
        menu.classList.contains("aberto")
    ) {
        abrirMenu(false);
        menuBotao.focus();
    }
});

// Formulário de contato

const formulario = document.querySelector("#formulario");
const retorno = document.querySelector("#retorno");
const botao = formulario.querySelector("button");

function avisar(texto, tipo) {
    retorno.textContent = texto;
    retorno.className = tipo;
}

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    if (!formulario.checkValidity()) {
        formulario.reportValidity();
        return;
    }

    if (location.protocol === "file:") {
        avisar(
            "Este arquivo não envia mensagens. O envio funciona com o servidor Python (app.py).",
            "errado"
        );
        return;
    }

    botao.disabled = true;
    botao.textContent = "Enviando...";

    avisar("", "");

    try {
        const resposta = await fetch("/api/contato", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(
                Object.fromEntries(new FormData(formulario))
            )
        });

        const dados = await resposta.json();

        avisar(
            dados.mensagem,
            dados.ok ? "certo" : "errado"
        );

        if (dados.ok) {
            formulario.reset();
        }

    } catch {
        avisar(
            "Sem conexão com o servidor. Sua mensagem continua no formulário.",
            "errado"
        );

    } finally {
        botao.disabled = false;
        botao.textContent = "Enviar mensagem";
    }
});

// Certificados publicados em /admin (só com o servidor Python rodando).
// Aberto direto como arquivo, vale a lista escrita no index.html.
async function carregarCertificados() {
    if (location.protocol === "file:") return;
    const resposta = await fetch("/api/certificados");
    if (!resposta.ok) return;

    const certificados = await resposta.json();
    const itens = certificados.map((c) => {
        const item = document.createElement("li");
        const nome = document.createElement("span");
        nome.textContent = c.nome;

        if (c.url) {
            const link = document.createElement("a");
            link.className = "link";
            link.href = c.url;
            link.target = "_blank";
            link.rel = "noopener";
            link.textContent = "Ver certificado";
            nome.append(" ", link);
        }

        item.append(nome);
        [c.horas, c.data].forEach((texto) => {
            const campo = document.createElement("span");
            campo.className = "apagado";
            campo.textContent = texto || "";
            item.append(campo);
        });
        return item;
    });

    document.querySelector(".certificados").replaceChildren(...itens);
    document.querySelector('.ficha a[href="#certificacoes"]').textContent =
        `${certificados.length} certificações`;
}

carregarCertificados();
