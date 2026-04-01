import datetime
import re
import streamlit as st
from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------------------------
# Configuração da base de dados
# ---------------------------

engine = create_engine("sqlite:///Base_de_dados_putativa.db", echo=False)
Base = declarative_base()

class Documento(Base):
    __tablename__ = "documentos"
    id = Column(Integer, primary_key=True)
    tipodoc = Column(String)
    ndocumento = Column(String)
    titular = Column(String)
    data_de_emissao = Column(Date)
    data_de_validade = Column(Date)
    pessoa_col_emissora = Column(String)
    local_de_emissao = Column(String)

    def __repr__(self):
        data_emissao_str = self.data_de_emissao.strftime("%d/%m/%Y") if self.data_de_emissao else ""
        data_validade_str = self.data_de_validade.strftime("%d/%m/%Y") if self.data_de_validade else ""
        return (f"\nDocumento ID: {self.id} \nTipo de documento: {self.tipodoc} \nN.º documento:{self.ndocumento} \nTitular: {self.titular} - "
                f"\nData de emissão:{data_emissao_str} \nData de validade:{data_validade_str} "
                f"\nPessoa coletiva emissora:{self.pessoa_col_emissora} \nLocal de emissão:{self.local_de_emissao}")

    def repr_markdown(self):
        """Retorna uma versão formatada em Markdown do documento para exibição no Streamlit."""
        data_emissao_str = self.data_de_emissao.strftime("%d/%m/%Y") if self.data_de_emissao else "—"
        data_validade_str = self.data_de_validade.strftime("%d/%m/%Y") if self.data_de_validade else "—"

        return (
            f"**ID do documento:** {self.id}  \n"
            f"**Tipo de documento:** {self.tipodoc}  \n"
            f"**N.º documento:** {self.ndocumento}  \n"
            f"**Titular:** {self.titular}  \n"
            f"**Data de emissão:** {data_emissao_str}  \n"
            f"**Data de validade:** {data_validade_str}  \n"
            f"**Pessoa coletiva emissora:** {self.pessoa_col_emissora}  \n"
            f"**Local de emissão:** {self.local_de_emissao}"
        )

class Morada(Base):
    __tablename__ = "moradas"
    id = Column(Integer, primary_key=True)
    tipo_de_via = Column(String)
    nome_de_via = Column(String)
    numero_de_porta = Column(String)
    andar = Column(String)
    localidade = Column(String)
    divisao_politica = Column(String)
    codigo_postal = Column(String)
    latitude = Column(String)
    longitude = Column(String)
    observacoes_morada = Column(String)

    def __repr__(self):
        return (
            f"\nMorada ID:{self.id} \nTipo de via: {self.tipo_de_via} \nNome de via: {self.nome_de_via} "
            f"\nNº Porta: {self.numero_de_porta} \nAndar: {self.andar} "
            f"\nLocalidade: {self.localidade} \nDivisão Política: {self.divisao_politica} "
            f"\nCódigo Postal: {self.codigo_postal} \nLatitude: {self.latitude} "
            f"\nLongitude: {self.longitude} \nObservações: {self.observacoes_morada}"
        )

    def repr_markdown(self):
        return (
            f"**ID da Morada:** {self.id}  \n"
            f"**Tipo de via:** {self.tipo_de_via}  \n"
            f"**Nome de via:** {self.nome_de_via}  \n"
            f"**Nº Porta:** {self.numero_de_porta}  \n"
            f"**Andar:** {self.andar}  \n"
            f"**Localidade:** {self.localidade}  \n"
            f"**Divisão Política:** {self.divisao_politica}  \n"
            f"**Código Postal:** {self.codigo_postal}  \n"
            f"**Latitude:** {self.latitude}  \n"
            f"**Longitude:** {self.longitude}  \n"
            f"**Observações:** {self.observacoes_morada}"
        )


class Contato(Base):
    __tablename__ = "contatos"
    id = Column(Integer, primary_key=True)
    tipo = Column(String)
    contacto = Column(String)

    def __repr__(self):
        return f"\nContato ID: {self.id} \nTipo: {self.tipo} \nContacto:{self.contacto}"

    def repr_markdown(self):
        return (
            f"**ID do Contato:** {self.id}  \n"
            f"**Tipo:** {self.tipo}  \n"
            f"**Contato:** {self.contacto}"
        )


Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# ---------------------------
# Funções Streamlit - Documento
# ---------------------------

def inserir_documento_st():
    st.subheader("Inserir novo Documento")

    with st.form("form_documento"):
        tipodoc = st.text_input("Tipo de documento")
        ndocumento = st.text_input("N.º documento")
        titular = st.text_input("Titular")
        data_emissao = st.date_input("Data de emissão", format="DD/MM/YYYY")
        data_validade = st.date_input("Data de validade", format="DD/MM/YYYY")
        pessoa_emissora = st.text_input("Pessoa coletiva emissora")
        local_emissao = st.text_input("Local de emissão")
        submit = st.form_submit_button("💾 Guardar")

    if submit:
        novo_doc = Documento(
            tipodoc=tipodoc,
            ndocumento=ndocumento,
            titular=titular,
            data_de_emissao=data_emissao,
            data_de_validade=data_validade,
            pessoa_col_emissora=pessoa_emissora,
            local_de_emissao=local_emissao
        )

        session.add(novo_doc)
        session.commit()

        st.success("Documento inserido com sucesso!")


def listar_documento_st():
    st.subheader("Lista de Documentos")
    docs = session.query(Documento).all()
    if not docs:
        st.info("Sem documentos registados.")
        return
    for d in docs:
        with st.expander(f"ID {d.id}"):
            st.markdown(d.repr_markdown())


def atualizar_documento_st():
    st.subheader("🔄 Atualizar Documento")

    docs = session.query(Documento).all()
    if not docs:
        st.info("Sem documentos.")
        return

    modo = st.radio("🔧 Modo:", ["📝 Documento específico", "🌐 Substituir TODOS"])

    # --- Dicionário com nomes amigáveis ---
    campos_amigaveis = {
        'N.º documento': 'ndocumento',
        'Titular': 'titular',
        'Data emissão': 'data_de_emissao',
        'Data validade': 'data_de_validade',
        'Emissor': 'pessoa_col_emissora',
        'Local': 'local_de_emissao'
    }

    # Todos os campos do Documento
    campos_db = [c.name for c in Documento.__table__.columns]

    for c in campos_db:
        if c not in campos_amigaveis.values() and c != "id":
            campos_amigaveis[c.capitalize().replace('_', ' ')] = c

    if modo == "📝 Documento específico":
        # Lista de opções de documentos
        opcoes = [f"ID {d.id} - {d.titular}" for d in docs]
        escolha = st.selectbox("Documento:", opcoes)
        doc = docs[opcoes.index(escolha)]

        # Selectbox com todos os campos (sem 'id')
        campo_nome = st.selectbox("Campo:", list(campos_amigaveis.keys()))
        campo_db = campos_amigaveis[campo_nome]
        valor_atual = getattr(doc, campo_db)
        try:
            valor_formatado = valor_atual.strftime('%d/%m/%Y')
        except:
            valor_formatado = valor_atual

        st.info(f"**Atual:** {valor_formatado}")

        with st.form(f"doc_update_{doc.id}_{campo_db}"):
            col1, col2 = st.columns(2)
            with col1:
                if campo_db == 'ndocumento':
                    novo_valor = st.text_input(
                        "Novo valor",
                        value=str(valor_atual or ""))
                elif 'data' in campo_db:
                    novo_valor = st.date_input(
                        "Novo valor",
                        value=valor_atual or datetime.date.today(),
                        format="DD/MM/YYYY"
                    )
                else:
                    novo_valor = st.text_input(
                        "Novo valor",
                        value=str(valor_atual or "")
                    )
            if st.form_submit_button("🔄 Atualizar", use_container_width=True):
                setattr(doc, campo_db, novo_valor)
                session.commit()
                st.success("✅ Documento atualizado!")


    else:  # 🌐 MODO GLOBAL
        st.info("Qualquer ação tomada aqui verifica-se em TODOS os documentos que contenham o valor procurado!")

        col1, col2, col3 = st.columns(3)
        with col1:
            campo_nome = st.selectbox("Campo:", list(campos_amigaveis.keys()))
        campo_db = campos_amigaveis[campo_nome]
        with col2:
            procurar = st.text_input("🔍 Procurar:")
        with col3:
            por = st.text_input("➜ Substituir por:")

        # Preview detalhado
        if st.button("🔎 PROCURAR e PREVISÃO") and procurar:
            campos_inverso = {v: k for k, v in campos_amigaveis.items()}

            resultados = []
            campos_para_checar = [campo_db]  # apenas o campo selecionado
            for d in docs:
                for c in campos_para_checar:
                    val = getattr(d, c) or ""
                    if procurar.lower() in str(val).lower():
                        friendly = campos_inverso.get(c, c)
                        novo_val = replace_case_insensitive(str(val), procurar, por)
                        # Guarda só para contar
                        resultados.append((d.id, val, friendly, novo_val))

            # Mostrar resultados
            if resultados:
                st.success(f"✅ {len(resultados)} ocorrências encontradas!")
                for d_id, val, friendly, novo_val in resultados:
                    st.markdown(
                        f"ID {d_id} - Valor encontrado: **{val}** -> alterar **'{friendly}'** por: **{novo_val}**")
            else:
                st.info("❌ Nenhuma ocorrência encontrada.")

        col1, col2 = st.columns(2)
        if col1.checkbox("⚠️ Confirma que deseja prosseguir com a ação pretendida?"):
            if col2.button("🚀 SUBSTITUIR TODOS", type="primary") and procurar and por:
                alterados = 0
                campos_para_alterar = [campo_db]

                for d in docs:
                    for c in campos_para_alterar:
                        val = getattr(d, c) or ""

                        if procurar.lower() in str(val).lower():  # deteta insensível a maiúsculas
                            novo_val = replace_case_insensitive(str(val), procurar, por)

                            if novo_val != str(val):  # só altera se mudou mesmo
                                setattr(d, c, novo_val)
                                alterados += 1

                session.commit()
                st.success(f"**{alterados} campos alterados!**")


#Funções streamlit

def inserir_morada_st():
    st.subheader("🏠 Inserir nova Morada")

    with st.form("form_morada"):
        col1, col2 = st.columns(2)
        with col1:
            tipo_de_via = st.text_input("Tipo de via")
            nome_de_via = st.text_input("Nome de via")
            numero_de_porta = st.text_input("N.º Porta")
            andar = st.text_input("Andar")
        with col2:
            localidade = st.text_input("Localidade")
            divisao_politica = st.text_input("Divisão política")
            codigo_postal = st.text_input("Código postal")

        col1, col2 = st.columns(2)
        with col1:
            latitude = st.text_input("Latitude")
            longitude = st.text_input("Longitude")
        with col2:
            observacoes_morada = st.text_area("Observações")

        submit = st.form_submit_button("💾 Guardar", use_container_width=True)

    if submit:
        nova_morada = Morada(
            tipo_de_via=tipo_de_via.strip() if tipo_de_via else "",
            nome_de_via=nome_de_via.strip() if nome_de_via else "",
            numero_de_porta=numero_de_porta.strip() if numero_de_porta else "",
            andar=andar.strip() if andar else "",
            localidade=localidade.strip() if localidade else "",
            divisao_politica=divisao_politica.strip() if divisao_politica else "",
            codigo_postal=codigo_postal.strip() if codigo_postal else "",
            latitude=latitude.strip() if latitude else "",
            longitude=longitude.strip() if longitude else "",
            observacoes_morada=observacoes_morada.strip() if observacoes_morada else ""
        )
        session.add(nova_morada)
        session.commit()
        st.success("✅ Morada inserida com sucesso!")
        st.info(
            f"🏠 **Rua / Nº:** {nome_de_via}, {numero_de_porta}\n"
            f"🏙️ **Cidade/Divisão Política:** {divisao_politica}\n"
            f"📮 **Código Postal:** {codigo_postal}\n"
        )

def listar_moradas_st():
    st.subheader("Lista de Moradas")
    moradas = session.query(Morada).all()
    if not moradas:
        st.info("Sem moradas registadas.")
    else:
        for m in moradas:
            with st.expander(f"ID {m.id}"):
                st.markdown(m.repr_markdown())


def atualizar_morada_st():
    st.subheader("🔄 Atualizar Morada")

    moradas = session.query(Morada).all()
    if not moradas:
        st.info("Sem moradas para atualizar.")
        return

    modo = st.radio("🔧 Modo de atualização:", ["📝 Uma morada específica", "🌐 Substituir TODOS por expressão"])

    if modo == "📝 Uma morada específica":

        # =================== CÓDIGO ORIGINAL ===================
        campos_morada = {
            'Tipo de via': 'tipo_de_via',
            'Nome de via': 'nome_de_via',
            'Número de porta': 'numero_de_porta',
            'Andar': 'andar',
            'Localidade': 'localidade',
            'Divisão política': 'divisao_politica',
            'Código postal': 'codigo_postal',
            'Latitude': 'latitude',
            'Longitude': 'longitude',
            'Observações': 'observacoes_morada'
        }

        opcoes = [f"ID {m.id} - {m.tipo_de_via} - {m.nome_de_via} - {m.numero_de_porta} - {m.andar}" for m in moradas]
        escolha = st.selectbox("Morada:", opcoes)
        idx = opcoes.index(escolha)
        morada = moradas[idx]

        campo_exibido = st.selectbox("Campo:", list(campos_morada.keys()))
        nome_campo_db = campos_morada[campo_exibido]
        valor_atual = getattr(morada, nome_campo_db)

        st.write(f"**Valor atual:** {valor_atual}")

        with st.form(f"form_morada_update_{morada.id}_{nome_campo_db}"):
            novo_valor = st.text_input("Novo valor", value=str(valor_atual or ""))
            if st.form_submit_button("🔄 Atualizar", use_container_width=True):
                setattr(morada, nome_campo_db, novo_valor.strip())
                session.commit()
                st.success("✅ Morada atualizada!")

        # ========================================================

    else:  # GLOBAL
        st.markdown("*** Substitua UMA expressão por OUTRA em TODAS as moradas existentes! ***")

        # 1️ ESCOLHA DE CAMPO
        campos_morada = {
            'Tipo de via': 'tipo_de_via',
            'Nome de via': 'nome_de_via',
            'Número de porta': 'numero_de_porta',
            'Andar': 'andar',
            'Localidade': 'localidade',
            'Divisão política': 'divisao_politica',
            'Código postal': 'codigo_postal',
            'Latitude': 'latitude',
            'Longitude': 'longitude',
            'Observações': 'observacoes_morada',
            'TODOS os campos': 'todos'
        }

        col1, col2, col3 = st.columns(3)
        with col1:
            campo_exibido = st.selectbox("Campo", list(campos_morada.keys()))
            nome_campo_db = campos_morada[campo_exibido]
        with col2:
            procurar = st.text_input("🔎 Procurar (ex: 'Rua das Flores')")
        with col3:
            substituir_por = st.text_input("✨ Substituir por (ex: 'Rua Flores')")

        # 2️ MOSTRAR RESULTADOS DA BUSCA
        if st.button("🔍 PROCURAR e PREVISÃO", type="secondary") and procurar:
            resultados = []
            total_moradas = 0

            for m in moradas:
                encontrou = False
                if nome_campo_db == 'Todos':
                    for campo in ['tipo_de_via', 'nome_de_via', 'numero_de_porta', 'andar', 'localidade',
                                  'divisao_politica', 'codigo_postal', 'latitude', 'longitude', 'observacoes_morada']:
                        valor = getattr(m, campo) or ""
                        if procurar.lower() in str(valor).lower():
                            resultados.append((m, campo, valor))
                            encontrou = True
                else:
                    valor = getattr(m, nome_campo_db) or ""
                    if procurar.lower() in str(valor).lower():
                        resultados.append((m, nome_campo_db, valor))
                        encontrou = True

                if encontrou:
                    total_moradas += 1

            if resultados:
                st.success(f"✅ {len(resultados)} ocorrências encontradas!")

                for morada, campo, valor_antigo in resultados:
                    novo_valor = str(valor_antigo).replace(procurar, substituir_por)
                    with st.expander(f"ID {morada.id}"):
                        st.markdown(f"""
                    **Tipo de via:** {morada.tipo_de_via}  
                    **Nome de via:** {morada.nome_de_via}  
                    **Porta n.º:** {morada.numero_de_porta}  
                    **Andar:** {morada.andar}  
                    **Localidade:** {morada.localidade}  
                    **Divisão Política:** {morada.divisao_politica}  
                    **Código Postal:** {morada.codigo_postal}  
                    **Latitude:** {morada.latitude}  
                    **Longitude:** {morada.longitude} 
                    **Observações da morada:** {morada.observacoes_morada}
                     
                    **Alteração:** '{valor_antigo}' → '{novo_valor}'
                    """)
            else:
                st.warning("❌ Nenhuma morada encontrada.")

        # 3️ EXECUTAR SUBSTITUIÇÃO
        col1, col2 = st.columns(2)
        with col1:
            confirmacao = st.checkbox("⚠️ Confirma que deseja prosseguir com a ação pretendida?")
        with col2:
            limpar_campo = st.checkbox("🗑️ Limpar campos (vazio)")

        if st.button("🚀 SUBSTITUIR TODOS", type="primary",
                     use_container_width=True) and procurar and substituir_por and confirmacao:
            alterados = 0
            for m in moradas:
                if nome_campo_db == 'todos':
                    for campo in ['tipo_de_via', 'nome_de_via', 'numero_de_porta', 'andar', 'localidade',
                                  'divisao_politica', 'codigo_postal', 'latitude', 'longitude', 'observacoes_morada']:
                        valor = getattr(m, campo) or ""
                        if procurar.lower() in str(valor).lower():
                            novo_valor = "" if limpar_campo else str(valor).replace(procurar, substituir_por)
                            setattr(m, campo, novo_valor.strip())
                            alterados += 1
                else:
                    valor = getattr(m, nome_campo_db) or ""
                    if procurar.lower() in str(valor).lower():
                        novo_valor = "" if limpar_campo else str(valor).replace(procurar, substituir_por)
                        setattr(m, nome_campo_db, novo_valor.strip())
                        alterados += 1

            session.commit()
            st.success(f"✅ {alterados} campos substituídos!")


        st.info("💡 Ex: 'Rua das Flores' → 'Rua Flores' | 'Lisboa' → 'LIS'")


# ---------------------------
# Funções Streamlit - Contato
# ---------------------------

def inserir_contato_st():
    st.subheader("Inserir Contato")

    with st.form("form_contato"):
        tipo = st.selectbox("Tipo:", ["Telefone", "Email", "Outro"])
        contacto = st.text_input("Contato:")
        submit = st.form_submit_button("💾 Guardar")

    if submit:
        if not contacto.strip():
            st.warning("⚠️ Por favor, insira um valor válido para o contacto.")
        else:
            novo_contato = Contato(tipo=tipo, contacto=contacto)
            session.add(novo_contato)
            session.commit()
            # Mensagem de confirmação mais clara
            st.success(f"✅ {tipo} '{contacto}' inserido com sucesso!")
            st.info(
                f"📌 {tipo} '{contacto}' adicionado à base de dados.\n"
                f"Você pode continuar a inserir ou atualizar contatos.")


def listar_contatos_st():
    st.subheader("Lista de contatos")
    contatos = session.query(Contato).all()
    if not contatos:
        st.info("Sem contatos.")
    else:
        for c in contatos:
            with st.expander(f"ID {c.id}"):
                st.markdown(c.repr_markdown())


def atualizar_contato_st():
    st.subheader("🔄 Atualizar Contato")

    contatos = session.query(Contato).all()
    if not contatos:
        st.info("Sem contatos.")
        return

    modo = st.radio("🔧 Modo:", ["📝 Contato específico", "🌐 Substituir TODOS"])

    if modo == "📝 Contato específico":
        # SEU CÓDIGO ORIGINAL (corrigido com form)
        opcoes = [f"ID {c.id} - {c.tipo} - {c.contacto}" for c in contatos]
        escolha = st.selectbox("Contato:", opcoes)
        idx = opcoes.index(escolha)
        contato = contatos[idx]

        with st.form(f"form_contato_{contato.id}"):

            col1, col2 = st.columns(2)

            tipos = ["Telefone", "Email", "Desconhecido", "Outro"]
            tipo_atual = (contato.tipo or "").strip()
            index_tipo = tipos.index(tipo_atual) if tipo_atual in tipos else 0

            with col1:
                novo_tipo = st.selectbox("Tipo:", tipos, index=index_tipo)

            with col2:
                novo_contacto = st.text_input("Contato:", value=contato.contacto)

            submit = st.form_submit_button("🔄 Atualizar")

            if submit:
                contato.tipo = novo_tipo
                contato.contacto = novo_contacto.strip()
                session.commit()
                st.success("✅ Contato atualizado!")


    else:  # 🌐 MODO GLOBAL

        st.info("Substitua em TODOS os contactos!")

        col1, col2, col3 = st.columns(3)

        with col1:

            campo = st.selectbox("Campo", ["Todos", "Tipo", "Contacto"])

        with col2:

            procurar = st.text_input("🔍 Procurar:")

        with col3:

            por = st.text_input("➜ Por:")

        # 🔎 PREVIEW

        if st.button("🔎 Preview") and procurar:

            count = 0

            for c in contatos:

                if campo == "Todos":

                    if (procurar.lower() in (c.tipo or "").lower() or

                            procurar.lower() in (c.contacto or "").lower()):
                        count += 1

                else:

                    valor = getattr(c, campo) or ""

                    if procurar.lower() in valor.lower():
                        count += 1

            st.success(f"✅ {count} ocorrências encontradas!")

        # 🚀 EXECUÇÃO

        col1, col2 = st.columns(2)

        if col1.checkbox("⚠️ Confirma que deseja prosseguir com a ação pretendida?"):

            if col2.button("SUBSTITUIR TODOS", type="primary") and procurar and por:

                alterados = 0

                for c in contatos:

                    if campo == "Todos":

                        for attr in ["Tipo", "Contacto"]:

                            valor = getattr(c, attr) or ""

                            if procurar.lower() in valor.lower():
                                setattr(c, attr, valor.replace(procurar, por))

                                alterados += 1

                    else:

                        valor = getattr(c, campo) or ""

                        if procurar.lower() in valor.lower():
                            setattr(c, campo, valor.replace(procurar, por))

                            alterados += 1

                session.commit()

                st.success(f"🎉 **{alterados} campos alterados!**")


# ---------------------------
# EXPORTAR PARA BD POLICIAL
# ---------------------------

def exportar_bd_policial():
    docs = session.query(Documento).all()
    moradas = session.query(Morada).all()
    contatos = session.query(Contato).all()

    script = """-- BD POLICIAL - SICPJ
-- ========================================
CREATE TABLE IF NOT EXISTS documentos (
    id INTEGER PRIMARY KEY,
    ndocumento INTEGER,
    titular VARCHAR(255),
    data_de_emissao DATE,
    data_de_validade DATE,
    pessoa_col_emissora VARCHAR(255),
    local_de_emissao VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS moradas (
    id INTEGER PRIMARY KEY,
    tipo_de_via VARCHAR(100),
    nome_de_via VARCHAR(255),
    numero_de_porta VARCHAR(20),
    andar VARCHAR(20),
    localidade VARCHAR(100),
    divisao_politica VARCHAR(100),
    codigo_postal VARCHAR(20),
    latitude VARCHAR(20),
    longitude VARCHAR(20),
    observacoes_morada TEXT
);

CREATE TABLE IF NOT EXISTS contatos (
    id INTEGER PRIMARY KEY,
    tipo VARCHAR(50),
    contacto VARCHAR(255)
);

-- DADOS NORMALIZADOS
"""

    # Documentos
    for d in docs:
        titular_esc = d.titular.replace("'", "''")
        emissora_esc = d.pessoa_col_emissora.replace("'", "''") if d.pessoa_col_emissora else ""
        local_esc = d.local_de_emissao.replace("'", "''") if d.local_de_emissao else ""
        script += f"INSERT INTO documentos VALUES ({d.id}, {d.ndocumento}, '{titular_esc}', '{d.data_de_emissao}', '{d.data_de_validade}', '{emissora_esc}', '{local_esc}');\n"

    # Moradas
    for m in moradas:
        valores = [
            m.id,
            m.tipo_de_via or "",
            m.nome_de_via or "",
            m.numero_de_porta or "",
            m.andar or "",
            m.localidade or "",
            m.divisao_politica or "",
            m.codigo_postal or "",
            m.latitude or "",
            m.longitude or "",
            (m.observacoes_morada or "").replace("'", "''")
        ]
        script += f"INSERT INTO moradas VALUES ({', '.join(f'\"{v}\"' if isinstance(v, str) else str(v) for v in valores)});\n"

    # Contactos
    for c in contatos:
        contacto_esc = c.contacto.replace("'", "''")
        script += f"INSERT INTO contatos VALUES ({c.id}, '{c.tipo}', '{contacto_esc}');\n"

    st.download_button(
        label="🚨 EXPORTAR BD POLICIAL SICPJ",
        data=script,
        file_name="bd_policial_sicpj.sql",
        mime="text/sql"
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Documentos", len(docs))
    col2.metric("Moradas", len(moradas))
    col3.metric("Contactos", len(contatos))

# FUNÇÃO PARA SER CASE_INSENSITIVE

def replace_case_insensitive(text, procurar, por):
    # Substitui todas as ocorrências, ignorando maiúsc/minúsc
    return re.sub(re.escape(procurar), por, text, flags=re.IGNORECASE)
# ---------------------------
# Interface Principal
# ---------------------------

def main():

    if "tema" not in st.session_state:
        st.session_state.tema = "dark"

    st.set_page_config(page_title="BD Policial SICPJ", layout="wide")

    # Título + botão no canto direito
    col1, col2 = st.columns([10, 1])

    with col1:
        st.title("🛡️ Sistema de Identificação - Normalização de Dados")

    with col2:
        if st.button("🌙" if st.session_state.tema == "dark" else "☀️"):
            st.session_state.tema = "light" if st.session_state.tema == "dark" else "dark"
            st.rerun()

    st.markdown("---")

    # COR DE TEMA

    if st.session_state.tema == "dark":
        st.markdown("""
        <style>
        /* =========================
           TEMA ESCURO - CONTEÚDO PRINCIPAL
           ========================= */

        /* FUNDO DO CONTEÚDO PRINCIPAL */
        .stApp > :not(section[data-testid="stSidebar"]) {
            background-color: #0e1117 !important;
            color: white !important;
        }

        /* LABELS DE TODOS OS WIDGETS (EXCETO SIDEBAR) */
        .stApp > :not(section[data-testid="stSidebar"])) label,
        .stApp > :not(section[data-testid="stSidebar"])) .stMarkdownContainer label,
        .stApp > :not(section[data-testid="stSidebar"])) div[data-testid$="-label"] {
            color: white !important;
        }

        /* INPUTS / TEXTAREA - texto escuro, fundo claro */
        input, textarea {
            color: black !important;
            background-color: white !important;
        }

        /* RADIO BUTTONS - texto escuro, fundo padrão */
        div[role="radiogroup"] label {
            color: black !important;
        }

        /* SELECTBOX - apenas a label branca, dropdown texto escuro */
        div[data-baseweb="select"] > label {
            color: white !important;
        }
        div[data-baseweb="select"] span {
            color: white !important;
        }

        /* TABS - texto escuro */
        button[role="tab"] {
            color: white !important;
        }

        /* EXPANDERS */
        .stApp > :not(section[data-testid="stSidebar"])) details {
            background-color: #1c1e26 !important;
            border: 1px solid #444 !important;
            border-radius: 8px !important;
        }
        .stApp > :not(section[data-testid="stSidebar"])) summary {
            color: white !important;
        }

        /* METRICS */
        .stApp > :not(section[data-testid="stSidebar"])) [data-testid="stMetric"] {
            color: white !important;
        }

        /* BOTÕES */
        .stApp > :not(section[data-testid="stSidebar"])) button {
            color: white !important;
        }

        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<style></style>", unsafe_allow_html=True)

    # =========================
    # 📌 SIDEBAR
    # =========================
    st.sidebar.title("Operações")

    Objecto_elementar = st.sidebar.selectbox(
        "Objecto elementar",
        ["Documento", "Morada", "Contato"],
        key="ent"
    )

    acao = st.sidebar.radio(
        "Ação",
        ["Inserir", "Listar", "Atualizar"]
    )

    # =========================
    # 📑 TABS
    # =========================
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Página principal",
        "📊 Resumo",
        "💾 Exportar",
        "ℹ️ Info"
    ])

    # -------------------------
    # 📋 PRINCIPAL
    # -------------------------
    with tab1:
        if Objecto_elementar == "Documento":
            if acao == "Inserir":
                inserir_documento_st()
            elif acao == "Listar":
                listar_documento_st()
            elif acao == "Atualizar":
                atualizar_documento_st()

        elif Objecto_elementar == "Morada":
            if acao == "Inserir":
                inserir_morada_st()
            elif acao == "Listar":
                listar_moradas_st()
            elif acao == "Atualizar":
                atualizar_morada_st()

        else:
            if acao == "Inserir":
                inserir_contato_st()
            elif acao == "Listar":
                listar_contatos_st()
            elif acao == "Atualizar":
                atualizar_contato_st()

    # -------------------------
    # 📊 RESUMO
    # -------------------------
    with tab2:
        col1, col2, col3 = st.columns(3)

        with col1:
            docs = len(session.query(Documento).all())
            st.metric("Documentos", docs)

        with col2:
            moradas = len(session.query(Morada).all())
            st.metric("Moradas", moradas)

        with col3:
            contatos = len(session.query(Contato).all())
            st.metric("Contactos", contatos)

    # -------------------------
    # 💾 EXPORTAR
    # -------------------------
    with tab3:
        st.subheader("Exportar para BD Policial")

        if st.button("🚨 Gerar Exportação SICPJ", type="primary", use_container_width=True):
            exportar_bd_policial()

    # -------------------------
    # ℹ️ INFO
    # -------------------------
    with tab4:
        st.markdown("""
        ### Como usar:
        1. **Introduza/normalize** os dados na página principal  
        2. Consulte o total na aba **Resumo**  
        3. Vá a **Exportar** e clique em "🚨 Gerar Exportação SICPJ"  
        4. Descarregue `bd_policial_sicpj.sql`  
        5. Execute o ficheiro SQL  

        **Inclui:**
        - CREATE TABLE  
        - INSERT com todos os dados  
        - Estrutura pronta para BD policial  
        """)


if __name__ == "__main__":
    main()