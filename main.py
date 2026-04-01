import datetime
from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import declarative_base, sessionmaker

# Conexão com a base de dados criada para o efeito
engine = create_engine("sqlite:///testedatabasedoc.db", echo=False)
Base = declarative_base()

# Objetos elementares e os atributos de cada um

class Documento(Base):
    __tablename__ = "documentos"
    id = Column(Integer, primary_key=True)
    ndocumento = Column(Integer)
    titular = Column(String)
    data_de_emissao = Column(Date)
    data_de_validade = Column(Date)
    pessoa_col_emissora = Column(String)
    local_de_emissao = Column(String)

    def __repr__(self):
        return (f"\nDocumento ID: {self.id} \nN.º documento:{self.ndocumento} \nTitular: {self.titular} - "
                f"\nData de emissão:{self.data_de_emissao} \nData de validade:{self.data_de_validade} "
                f"\nPessoa coletiva emissora:{self.pessoa_col_emissora} \nLocal de emissão:{self.local_de_emissao}")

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
        return (f"\nMorada ID:{self.id} \nTipo de via: {self.tipo_de_via} \nNome de via: {self.nome_de_via} "
                f"\nNº Porta: {self.numero_de_porta} \nAndar: {self.andar} "
                f"\nLocalidade: {self.localidade} \nDivisão Política: {self.divisao_politica} "
                f"\nCódigo Postal: {self.codigo_postal} \nLatitude: {self.latitude} "
                f"\nLongitude: {self.longitude} \nObservações: {self.observacoes_morada}")

class Contato(Base):
    __tablename__ = "contatos"
    id = Column(Integer, primary_key=True)
    tipo = Column(String)
    contacto = Column(String)

    def __repr__(self):
        return f"\nContato ID: {self.id} \nTipo: {self.tipo} \nContacto:{self.contacto}"

# Cria a ligação com a base de dados e as operações pretendidas (INSERIR, ATUALIZAR e LISTAR).
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Função auxiliar da data
def converter_data(data_str):
    return datetime.datetime.strptime(data_str, "%d/%m/%Y").date()

# Funções de inserção
def inserir_documento():
    print("Inserir novo Documento:")
    ndocumento = int(input("N.º documento: "))
    titular = input("Titular: ")
    data_emissao_str = input("Data de emissão (dd/mm/aaaa): ")
    data_validade_str = input("Data de validade (dd/mm/aaaa): ")
    pessoa_emissora = input("Pessoa coletiva emissora: ")
    local_emissao = input("Local de emissão: ")

    data_emissao = converter_data(data_emissao_str)
    data_validade = converter_data(data_validade_str)

    novo_doc = Documento(
        ndocumento=ndocumento,
        titular=titular,
        data_de_emissao=data_emissao,
        data_de_validade=data_validade,
        pessoa_col_emissora=pessoa_emissora,
        local_de_emissao=local_emissao
    )
    session.add(novo_doc)
    session.commit()
    print("Documento inserido com sucesso!")

def inserir_morada():
    print(""
          "Inserir nova Morada:")
    tipo_de_via = input("Tipo de via: ")
    nome_de_via = input("Nome de via: ")
    numero_de_porta = input("N.º Porta: ")
    andar = input("Andar: ")
    localidade = input("Localidade: ")
    divisao_politica = input("Divisão política: ")
    codigo_postal = input("Código postal: ")
    latitude = input("Latitude: ")
    longitude = input("Longitude: ")
    observacoes_morada = input("Observações morada: ")

    nova_morada = Morada(
        tipo_de_via=tipo_de_via,
        nome_de_via=nome_de_via,
        numero_de_porta=numero_de_porta,
        andar=andar,
        localidade=localidade,
        divisao_politica=divisao_politica,
        codigo_postal=codigo_postal,
        latitude=latitude,
        longitude=longitude,
        observacoes_morada=observacoes_morada
    )
    session.add(nova_morada)
    session.commit()
    print("Morada inserida com sucesso!")

def inserir_contato():
    print("Inserir novo Contato:")
    tipo = input("Tipo: ")
    contacto = input("Contacto: ")
    novo_contato = Contato(tipo=tipo, contacto=contacto)
    session.add(novo_contato)
    session.commit()
    print("Contato inserido com sucesso!")

# Função de listar
def listar_documento():
    for d in session.query(Documento):
        print(d)

def listar_moradas():
    for m in session.query(Morada):
        print(m)

def listar_contatos():
    for c in session.query(Contato):
        print(c)

def atualizar_por_campo(session, classe, nome_campo, nome_objeto_elementar, nome_exibido):
    listar_func = {
        'Documento': listar_documento,
        'Morada': listar_moradas,
        'Contato': listar_contatos
    }
    listar_func[nome_objeto_elementar]()
    print(f"\nA atualizar o/a '{nome_exibido}' do/a {nome_objeto_elementar}...")
    valor_antigo = input(f"Escreva a expressão/valor que deseja substituir: ")

    # Filtrar registros
    registos = session.query(classe).filter(getattr(classe, nome_campo).like(f"%{valor_antigo}%")).all()

    if not registos:
        print("Não foram encontrados registos com essa expressão/valor.")
        return

    print(f"Foram encontrados {len(registos)} registos com esse valor.")
    nova_expr = input("Digite a nova expressão/valor para substituir essa parte: ")

    for reg in registos:
        valor_campo = getattr(reg, nome_campo)

        # Se for uma data, tratar
        if 'data' in nome_campo:
            nova_expr_tratada = converter_data(nova_expr)
        elif 'ndocumento' in nome_campo:
            nova_expr_tratada = int(nova_expr)
        else:
            nova_expr_tratada = nova_expr

        # Substituir a parte correspondente no valor do campo
        valor_atualizado = valor_campo.replace(valor_antigo, str(nova_expr_tratada))
        setattr(reg, nome_campo, valor_atualizado)

    session.commit()
    print("Atualização concluída!")

campos_documento_dic = {
    'N.º documento': 'ndocumento',
    'Titular': 'titular',
    'Data de emissão': 'data_de_emissao',
    'Data de validade': 'data_de_validade',
    'Pessoa coletiva emissora': 'pessoa_col_emissora',
    'Local de emissão': 'local_de_emissao'
}
campos_documento_exibir = list(campos_documento_dic.keys())

campos_morada_dic = {
    'Tipo de via': 'tipo_de_via',
    'Nome de via': 'nome_de_via',
    'N.º Porta': 'numero_de_porta',
    'Andar': 'andar',
    'Localidade': 'localidade',
    'Divisão política': 'divisao_politica',
    'Código postal': 'codigo_postal',
    'Latitude': 'latitude',
    'Longitude': 'longitude',
    'Observacões morada': 'observacoes_morada'
}
campos_morada_exibir = list(campos_morada_dic.keys())

campos_contato_dic = {
    'Tipo': 'tipo',
    'Contacto': 'contacto'
}
campos_contato_exibir = list(campos_contato_dic.keys())

# Menu principal
while True:
    print("\n=== MENU ===")
    print("1 - Documento")
    print("2 - Morada")
    print("3 - Contato")
    print("0 - Sair")
    entidade = input("Escolha a entidade: ")

    if entidade == '0':
        print("Programa encerrado.")
        break

    print("\nSelecione a ação:")
    print("1 - Inserir")
    print("2 - Atualizar")
    print("3 - Listar")
    acao = input("Escolha a ação: ")

    if entidade == '1':
        if acao == '1':
            inserir_documento()
        elif acao == '2':
            print("\nCampos disponíveis para Documento:")
            for idx, campo in enumerate(campos_documento_exibir, start=1):
                print(f"{idx} - {campo}")
            try:
                escolha = int(input("\nDigite o número do campo que deseja alterar: "))
                if 1 <= escolha <= len(campos_documento_exibir):
                    nome_exibido = campos_documento_exibir[escolha - 1]
                    nome_campo = campos_documento_dic[nome_exibido]
                    atualizar_por_campo(session, Documento, nome_campo, 'Documento', nome_exibido)
                else:
                    print("Número inválido.")
            except ValueError:
                print("Entrada inválida. Por favor, digite um número.")
        elif acao == '3':
            listar_documento()
        else:
            print("Opção inválida.")
    elif entidade == '2':
        if acao == '1':
            inserir_morada()
        elif acao == '2':
            print("\nCampos disponíveis para Morada:")
            for idx, campo in enumerate(campos_morada_exibir, start=1):
                print(f"{idx} - {campo}")
            try:
                escolha = int(input("Digite o número do campo que deseja alterar: "))
                if 1 <= escolha <= len(campos_morada_exibir):
                    nome_exibido = campos_morada_exibir[escolha - 1]
                    nome_campo = campos_morada_dic[nome_exibido]
                    atualizar_por_campo(session, Morada, nome_campo, 'Morada', nome_exibido)
                else:
                    print("Número inválido.")
            except ValueError:
                print("Entrada inválida. Por favor, digite um número.")
        elif acao == '3':
            listar_moradas()
        else:
            print("Opção inválida.")
    elif entidade == '3':
        if acao == '1':
            inserir_contato()
        elif acao == '2':
            print("\nCampos disponíveis para Contato:")
            for idx, campo in enumerate(campos_contato_exibir, start=1):
                print(f"{idx} - {campo}")
            try:
                escolha = int(input("\nDigite o número do campo que deseja alterar: "))
                if 1 <= escolha <= len(campos_contato_exibir):
                    nome_exibido = campos_contato_exibir[escolha - 1]
                    nome_campo = campos_contato_dic[nome_exibido]
                    atualizar_por_campo(session, Contato, nome_campo, 'Contato', nome_exibido)
                else:
                    print("Número inválido.")
            except ValueError:
                print("Entrada inválida. Por favor, digite um número.")
        elif acao == '3':
            listar_contatos()
        else:
            print("Opção inválida.")
    else:
        print("Opção inválida.")