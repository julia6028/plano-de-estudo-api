const API = "http://127.0.0.1:8000"

let materiasSelecionadas = []


function mostrarErro(mensagem, tipo = "erro") {

    const campo = document.getElementById("mensagem-erro")

    if (campo) {
        campo.className = tipo === "sucesso"
            ? "sucesso-texto"
            : "erro-texto"

        campo.innerText = mensagem
    }
}


async function cadastro() {

    const email = document.getElementById("email").value
    const senha = document.getElementById("senha").value

    mostrarErro("")

    const resposta = await fetch(`${API}/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            email,
            senha
        })
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    window.location.href = "/"
}


async function login() {

    const email = document.getElementById("email").value
    const senha = document.getElementById("senha").value

    mostrarErro("")

    const resposta = await fetch(`${API}/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            email,
            senha
        })
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    localStorage.setItem("token", dados.token)
    localStorage.setItem("email", email)

    window.location.href = "/dashboard"
}


async function recuperarSenha() {

    const email = document.getElementById("email_recuperacao").value

    mostrarErro("")

    const resposta = await fetch(`${API}/recuperar-senha`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            email
        })
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    window.location.href = "/nova-senha"
}


async function redefinirSenha() {

    const token = document.getElementById("token_recuperacao").value
    const nova_senha = document.getElementById("nova_senha").value

    mostrarErro("")

    const resposta = await fetch(`${API}/redefinir-senha`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            token,
            nova_senha
        })
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    window.location.href = "/"
}


function adicionarMateria() {

    const materia = document.getElementById("materia").value

    const dificuldade = Number(
        document.getElementById("dificuldade").value
    )

    const prioridade = Number(
        document.getElementById("prioridade").value
    )

    if (!materia) {
        mostrarErro("Digite o nome da matéria")
        return
    }

    if (dificuldade < 1 || dificuldade > 10) {
        mostrarErro("Dificuldade deve ser entre 1 e 10")
        return
    }

    if (prioridade < 1 || prioridade > 10) {
        mostrarErro("Prioridade deve ser entre 1 e 10")
        return
    }

    materiasSelecionadas.push({
        nome: materia,
        dificuldade,
        prioridade
    })

    mostrarMateriasAdicionadas()

    document.getElementById("materia").value = ""
    document.getElementById("dificuldade").value = ""
    document.getElementById("prioridade").value = ""

    mostrarErro("")
}


function mostrarMateriasAdicionadas() {

    let html = "<h3>Matérias adicionadas</h3>"

    materiasSelecionadas.forEach((m, index) => {

        html += `
            <div class="materia-item">
                <strong>📚 ${m.nome}</strong>
                <span>Dificuldade: ${m.dificuldade}</span>
                <span>Prioridade: ${m.prioridade}</span>

                <button onclick="removerMateria(${index})">
                    🗑️ Remover
                </button>
            </div>
        `
    })

    document.getElementById("materias-adicionadas").innerHTML = html
}


function removerMateria(index) {

    materiasSelecionadas.splice(index, 1)

    mostrarMateriasAdicionadas()
}


async function gerarCronograma() {

    const token = localStorage.getItem("token")

    const horas = Number(
        document.getElementById("horas").value
    )

    mostrarErro("")

    if (horas > 24 || horas < 1) {
        mostrarErro("Horas por dia deve ser entre 1 e 24")
        return
    }

    if (materiasSelecionadas.length === 0) {
        mostrarErro("Adicione pelo menos uma matéria")
        return
    }

    const resposta = await fetch(`${API}/gerar`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({
            horas_por_dia: horas,
            materias: materiasSelecionadas
        })
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    materiasSelecionadas = []

    document.getElementById("materias-adicionadas").innerHTML = ""

    buscarCronogramas()

    mostrarErro("✅ Cronograma gerado com sucesso!", "sucesso")
}


async function buscarCronogramas() {

    const token = localStorage.getItem("token")

    const resposta = await fetch(`${API}/meus-cronogramas`, {
        method: "GET",
        headers: {
            "Authorization": `Bearer ${token}`
        }
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    let html = "<h2>📚 Meus cronogramas</h2>"

    dados.cronogramas.forEach((c, index) => {

        html += `

        <div class="card">

            <div
                class="cronograma-header"
                onclick="toggleCronograma(${c.id})"
            >

                <h3>
                    📅 Cronograma ${index + 1}
                </h3>

            </div>

            <div
                id="conteudo-${c.id}"
                class="cronograma-conteudo"
                style="display:none;"
            >

                ${c.conteudo.map(item => `
                    <p>
                        📚 ${item.materia}
                        —
                        ⏰ ${item.horas}h por dia
                    </p>
                `).join("")}

                <div class="google-box">

                    <h4>
                        📅 Enviar para Google Agenda
                    </h4>

                    <div class="input-group">

                        <input
                            type="text"
                            id="data-${c.id}"
                            required
                        >

                        <label>
                            Data (dd/mm/aaaa)
                        </label>

                    </div>

                    <div class="input-group">

                        <input
                            type="time"
                            id="inicio-${c.id}"
                            required
                        >

                        <label>
                            Hora início
                        </label>

                    </div>

                    <div class="input-group">

                        <input
                            type="time"
                            id="fim-${c.id}"
                            required
                        >

                        <label>
                            Hora fim
                        </label>

                    </div>

                    <button
                        onclick="enviarGoogleAgenda(${c.id})"
                    >
                        📅 Enviar para Google Agenda
                    </button>

                </div>

                <button
                    onclick="apagarCronograma(${c.id})"
                >
                    🗑️ Apagar cronograma
                </button>

            </div>

        </div>

        `
    })

    document.getElementById(
        "lista-cronogramas"
    ).innerHTML = html
}


async function enviarGoogleAgenda(cronogramaId) {

    mostrarErro("")

    const dataBR =
        document.getElementById(`data-${cronogramaId}`).value

    const hora_inicio =
        document.getElementById(`inicio-${cronogramaId}`).value

    const hora_fim =
        document.getElementById(`fim-${cronogramaId}`).value

    if (!dataBR || !hora_inicio || !hora_fim) {
        mostrarErro("Preencha a data, hora de início e hora de fim")
        return
    }

    const partesData = dataBR.split("/")

    if (partesData.length !== 3) {
        mostrarErro("Data inválida. Use o formato dd/mm/aaaa")
        return
    }

    const diaEvento = partesData[0]
    const mesEvento = partesData[1]
    const anoEvento = partesData[2]

    if (
        diaEvento.length !== 2 ||
        mesEvento.length !== 2 ||
        anoEvento.length !== 4
    ) {
        mostrarErro("Data inválida. Use o formato dd/mm/aaaa")
        return
    }

    const data = `${anoEvento}-${mesEvento}-${diaEvento}`

    const token = localStorage.getItem("token")

    const resposta = await fetch(`${API}/google-agenda`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({
            cronograma_id: cronogramaId,
            data,
            hora_inicio,
            hora_fim
        })
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail || "Erro ao enviar para Google Agenda")
        return
    }

    mostrarErro(
        "✅ Cronograma enviado para o Google Agenda com sucesso!",
        "sucesso"
    )
}


async function apagarCronograma(id) {

    const token = localStorage.getItem("token")

    const resposta = await fetch(`${API}/cronograma/${id}`, {
        method: "DELETE",
        headers: {
            "Authorization": `Bearer ${token}`
        }
    })

    const dados = await resposta.json()

    if (!resposta.ok) {
        mostrarErro(dados.detail)
        return
    }

    buscarCronogramas()

    mostrarErro("✅ Cronograma apagado com sucesso!", "sucesso")
}


function mostrarSenha() {

    const senha = document.getElementById("senha")

    if (senha.type === "password") {
        senha.type = "text"
    } else {
        senha.type = "password"
    }
}


function logout() {

    localStorage.removeItem("token")
    localStorage.removeItem("email")

    window.location.href = "/"
}


function verificarLogin() {

    const token = localStorage.getItem("token")

    if (!token) {
        window.location.href = "/"
    }
}


function mostrarUsuario() {

    const email = localStorage.getItem("email")

    const campo = document.getElementById("usuario-logado")

    if (campo) {
        campo.innerText = email
    }
}


function trocarTema() {

    const tema = document.getElementById("tema").value

    document.body.classList.remove(
        "paleta1",
        "paleta2",
        "paleta3"
    )

    document.body.classList.add(tema)

    localStorage.setItem("tema", tema)
}


window.onload = function () {

    const temaSalvo =
        localStorage.getItem("tema") || "paleta1"

    document.body.classList.add(temaSalvo)

    const seletor =
        document.getElementById("tema")

    if (seletor) {
        seletor.value = temaSalvo
    }
}

function toggleCronograma(id) {

    const conteudo =
        document.getElementById(`conteudo-${id}`)

    if (conteudo.style.display === "none") {

        conteudo.style.display = "block"

    } else {

        conteudo.style.display = "none"
    }
}