import streamlit as st
import json

st.set_page_config(page_title="Portal do Aluno", page_icon="📚", layout="wide")

st.markdown("""
    <style>
        .main{ background-color: #363C57; }
        [data-testid="stSidebar"] { background-color: #9CB2B1; }
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #9CB2B1; }
        label[data-testid="stRadioButton"]{
            background-color: #9CB2B1;
            padding: 6px 12px;
            border-radius: 8px;
            margin-bottom: 4px;
            display: block;
        }
        div[data-testid="stRadio"] > div > label[data-selected="true"] {
            background-color: white !important;
            color: dark-blue !important;
            font-weight: bold;
        }
        
    </style>
""", unsafe_allow_html=True)

DATA_FILE = "dados.json"

# ----------------- Persistência -----------------
def carregar_dados():
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            st.session_state.turmas = data.get("turmas", [])
            st.session_state.alunos = data.get("alunos", {})
    except (FileNotFoundError, json.JSONDecodeError):
        st.session_state.turmas = []
        st.session_state.alunos = {}

def salvar_dados():
    data = {
        "turmas": st.session_state.turmas,
        "alunos": st.session_state.alunos,
    }
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Inicialização
if "turmas" not in st.session_state or "alunos" not in st.session_state:
    carregar_dados()

# Controla notas temporárias durante cadastro/edição
if "novas_notas" not in st.session_state:
    st.session_state.novas_notas = []

aba = st.sidebar.radio("📂 Navegação", ["🔍 Pesquisa", "📋 Cadastro", "✏️ Edição"])

# ----------------- Pesquisa -----------------
if aba == "🔍 Pesquisa":
    st.title("🔍 Filtro de Alunos")
    alunos_lista = list(st.session_state.alunos.values())

    if not alunos_lista:
        st.info("Nenhum aluno cadastrado ainda.")
    else:
        turmas = ["Todas"] + sorted({a["turma"] for a in alunos_lista})
        materias = ["Todas"] + sorted({a["materia"] for a in alunos_lista})
        idades = ["Todas"] + sorted({str(a["idade"]) for a in alunos_lista})
        turnos = ["Todos"] + sorted({a["turno"] for a in alunos_lista if "turno" in a})

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            turma_sel = st.selectbox("Turma", turmas)
        with col2:
            materia_sel = st.selectbox("Matéria", materias)
        with col3:
            idade_sel = st.selectbox("Idade", idades)
        with col4:
            turno_sel = st.selectbox("Turno", turnos)

        filtrados = [
            a for a in alunos_lista
            if (turma_sel == "Todas" or a["turma"] == turma_sel)
            and (materia_sel == "Todas" or a["materia"] == materia_sel)
            and (idade_sel == "Todas" or str(a["idade"]) == idade_sel)
            and (turno_sel == "Todos" or a.get("turno") == turno_sel)
        ]

        st.write(f"### Alunos filtrados ({len(filtrados)})")
        if not filtrados:
            st.info("Nenhum aluno encontrado com os filtros selecionados.")
        else:
            st.table([
                {
                    "Nome": a["nome"],
                    "Idade": a["idade"],
                    "Email": a["email"],
                    "Telefone": a["telefone"],
                    "Turno": a["turno"],
                    "Turma": a["turma"],
                    "Matéria": a["materia"],
                    "Notas": ", ".join([f"{n:.1f}" for n in a.get("notas", [])]) if a.get("notas") else "-"
                }
                for a in filtrados
            ])

# ----------------- Cadastro -----------------
elif aba == "📋 Cadastro":
    st.title("📋 Cadastro de Turmas e Alunos")

    # 1) Cadastrar Turma
    st.header("1. Cadastrar Turma")
    nova_turma = st.text_input("Nome da turma", key="input_turma")
    if st.button("Adicionar turma"):
        if not nova_turma.strip():
            st.warning("Preencha o nome da turma.")
        elif nova_turma in st.session_state.turmas:
            st.warning(f"A turma '{nova_turma}' já existe.")
        else:
            st.session_state.turmas.append(nova_turma)
            salvar_dados()
            st.success(f"Turma '{nova_turma}' adicionada com sucesso!")
            st.stop()

    # 2) Cadastrar Aluno
    st.header("2. Cadastrar Aluno")
    if not st.session_state.turmas:
        st.warning("Cadastre uma turma antes de adicionar alunos.")
    else:
        with st.form("form_aluno", clear_on_submit=False):
            nome = st.text_input("Nome do aluno")
            idade = st.number_input("Idade", min_value=1, max_value=100, value=18)
            email = st.text_input("Email")
            telefone = st.text_input("Telefone")
            turno = st.selectbox("Turno", ["Manhã", "Tarde", "Noite"])
            turma = st.selectbox("Turma", st.session_state.turmas)
            materia = st.text_input("Matéria")

            coln1, coln2 = st.columns([1, 1])
            with coln1:
                nota_input = st.number_input("Adicionar nota", min_value=0.0, max_value=100.0, step=0.1, format="%.1f")
            with coln2:
                add_nota = st.form_submit_button("➕ Adicionar nota à lista")
            if add_nota:
                st.session_state.novas_notas.append(float(nota_input))
                st.success(f"Nota adicionada: {nota_input:.1f}")

            notas_preview = ", ".join([f"{n:.1f}" for n in st.session_state.novas_notas]) if st.session_state.novas_notas else "Nenhuma nota adicionada"
            st.write(f"Notas do aluno: {notas_preview}")

            enviar = st.form_submit_button("Cadastrar aluno")

            if enviar:
                # Valida campos obrigatórios
                if not (nome and email and telefone and materia):
                    st.error("Preencha todos os campos obrigatórios (Nome, Email, Telefone, Matéria).")
                elif nome in st.session_state.alunos:
                    st.error(f"Já existe um aluno cadastrado com o nome '{nome}'. Use um nome único.")
                else:
                    st.session_state.alunos[nome] = {
                        "nome": nome,
                        "idade": int(idade),
                        "email": email,
                        "telefone": telefone,
                        "turno": turno,
                        "turma": turma,
                        "materia": materia,
                        "notas": st.session_state.novas_notas.copy(),
                    }
                    salvar_dados()
                    st.session_state.novas_notas = []
                    st.success(f"Aluno '{nome}' cadastrado com sucesso!")

# ----------------- Edição -----------------
elif aba == "✏️ Edição":
    st.title("✏️ Edição de Alunos")

    if not st.session_state.alunos:
        st.info("Nenhum aluno cadastrado ainda.")
    else:
        nomes = list(st.session_state.alunos.keys())
        selecionado = st.selectbox("Selecione um aluno", nomes)

        if selecionado:
            dados = st.session_state.alunos[selecionado]
            with st.form("form_edicao", clear_on_submit=False):
                novo_nome = st.text_input("Nome", value=dados["nome"])
                idade = st.number_input("Idade", min_value=1, max_value=100, value=int(dados["idade"]))
                email = st.text_input("Email", value=dados["email"])
                telefone = st.text_input("Telefone", value=dados["telefone"])
                turno = st.selectbox("Turno", ["Manhã", "Tarde", "Noite"], index=["Manhã", "Tarde", "Noite"].index(dados.get("turno", "Manhã")))
                turma = st.selectbox("Turma", st.session_state.turmas, index=st.session_state.turmas.index(dados["turma"]))
                materia = st.text_input("Matéria", value=dados["materia"])

                # Edição de notas: visualizar, adicionar, limpar
                st.write("Notas atuais:", ", ".join([f"{n:.1f}" for n in dados.get("notas", [])]) if dados.get("notas") else "-")
                nota_editar = st.number_input("Adicionar nova nota", min_value=0.0, max_value=100.0, step=0.1, format="%.1f")
                add_nota_edicao = st.form_submit_button("➕ Adicionar nota")
                limpar_notas = st.form_submit_button("🗑️ Limpar todas as notas")
                if add_nota_edicao:
                    dados.setdefault("notas", []).append(float(nota_editar))
                    st.success(f"Nota adicionada: {nota_editar:.1f}")
                if limpar_notas:
                    dados["notas"] = []
                    st.success("Todas as notas foram removidas.")

                atualizar = st.form_submit_button("Atualizar")
                excluir = st.form_submit_button("Excluir")

                if atualizar:
                    if not (novo_nome and email and telefone and materia):
                        st.error("Preencha todos os campos obrigatórios.")
                    else:
                        # Se nome mudou, remapeia chave
                        if novo_nome != selecionado:
                            st.session_state.alunos.pop(selecionado)
                        st.session_state.alunos[novo_nome] = {
                            "nome": novo_nome,
                            "idade": int(idade),
                            "email": email,
                            "telefone": telefone,
                            "turno": turno,
                            "turma": turma,
                            "materia": materia,
                            "notas": dados.get("notas", []),
                        }
                        salvar_dados()
                        st.success("Cadastro atualizado com sucesso!")
                        st.stop()

                if excluir:
                    st.session_state.alunos.pop(selecionado)
                    salvar_dados()
                    st.success(f"Aluno '{selecionado}' excluído.")
                    st.stop()