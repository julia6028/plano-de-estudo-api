from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from database import Base


class UsuarioDB(Base):

    __tablename__ = "usuarios"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    senha = Column(
        String,
        nullable=False
    )


class CronogramaDB(Base):

    __tablename__ = "cronogramas"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    usuario_email = Column(
        String,
        index=True,
        nullable=False
    )

    conteudo = Column(
        String,
        nullable=False
    )


class RecuperacaoSenhaDB(Base):

    __tablename__ = "recuperacao_senha"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email = Column(
        String,
        index=True,
        nullable=False
    )

    token = Column(
        String,
        unique=True,
        nullable=False
    )