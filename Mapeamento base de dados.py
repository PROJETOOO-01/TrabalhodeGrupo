from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# Criar base
Base = declarative_base()

# Criar classe mapeada
class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nome = Column(String)
    email = Column(String)

# Criar conexão (SQLite)
engine = create_engine("sqlite:///testedatabasedoc.db")

# Criar tabelas no banco
Base.metadata.create_all(engine)