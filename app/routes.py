import json
import uuid
import random

from email_service import enviar_email_recuperacao

from fastapi import APIRouter, Header, HTTPException
from jose import jwt, JWTError

from models import (
    CronogramaRequest,
    UsuarioCreate,
    UsuarioLogin,
    EventoGoogleRequest,
    RecuperarSenhaRequest,
    RedefinirSenhaRequest
)

from scheduler import gerar_cronograma
from database import SessionLocal

from db_models import (
    UsuarioDB,
    CronogramaDB,
    RecuperacaoSenhaDB
)

from auth import gerar_hash, verificar_senha
from google_calendar import criar_evento_google


router = APIRouter()

SECRET_KEY = "minha_chave_super_secreta"
ALGORITHM = "HS256"


@router.post("/register")
def register(usuario: UsuarioCreate):

    db = SessionLocal()

    email_normalizado = usuario.email.strip().lower()

    usuario_existente = db.query(UsuarioDB).filter(
        UsuarioDB.email == email_normalizado
    ).first()

    if usuario_existente:
        db.close()
        raise HTTPException(
            status_code=400,
            detail="Esse email já está cadastrado"
        )

    novo_usuario = UsuarioDB(
        email=email_normalizado,
        senha=gerar_hash(usuario.senha)
    )

    db.add(novo_usuario)
    db.commit()
    db.close()

    return {
        "mensagem": "Usuário cadastrado"
    }


@router.post("/login")
def login(usuario: UsuarioLogin):

    db = SessionLocal()

    email_normalizado = usuario.email.strip().lower()

    usuario_db = db.query(UsuarioDB).filter(
        UsuarioDB.email == email_normalizado
    ).first()

    db.close()

    if usuario_db and verificar_senha(
        usuario.senha,
        usuario_db.senha
    ):
        token = jwt.encode(
            {
                "email": email_normalizado
            },
            SECRET_KEY,
            algorithm=ALGORITHM
        )

        return {
            "token": token
        }

    raise HTTPException(
        status_code=401,
        detail="Email ou senha inválidos"
    )


@router.post("/gerar")
def gerar(
    data: CronogramaRequest,
    authorization: str = Header(None)
):

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Token não enviado"
        )

    token = authorization.replace("Bearer ", "")

    try:
        dados_token = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email_usuario = dados_token["email"]

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    cronograma = gerar_cronograma(
        data.materias,
        data.horas_por_dia
    )

    db = SessionLocal()

    novo_cronograma = CronogramaDB(
        usuario_email=email_usuario,
        conteudo=json.dumps(cronograma)
    )

    db.add(novo_cronograma)
    db.commit()
    db.close()

    return {
        "mensagem": "Cronograma gerado e salvo",
        "usuario": email_usuario,
        "cronograma": cronograma
    }


@router.get("/meus-cronogramas")
def meus_cronogramas(
    authorization: str = Header(None)
):

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Token não enviado"
        )

    token = authorization.replace("Bearer ", "")

    try:
        dados_token = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email_usuario = dados_token["email"]

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    db = SessionLocal()

    cronogramas = db.query(CronogramaDB).filter(
        CronogramaDB.usuario_email == email_usuario
    ).all()

    db.close()

    return {
        "usuario": email_usuario,
        "cronogramas": [
            {
                "id": c.id,
                "conteudo": json.loads(c.conteudo)
            }
            for c in cronogramas
        ]
    }


@router.delete("/cronograma/{cronograma_id}")
def deletar_cronograma(
    cronograma_id: int,
    authorization: str = Header(None)
):

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Token não enviado"
        )

    token = authorization.replace("Bearer ", "")

    try:
        dados_token = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email_usuario = dados_token["email"]

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    db = SessionLocal()

    cronograma = db.query(CronogramaDB).filter(
        CronogramaDB.id == cronograma_id,
        CronogramaDB.usuario_email == email_usuario
    ).first()

    if not cronograma:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Cronograma não encontrado"
        )

    db.delete(cronograma)
    db.commit()
    db.close()

    return {
        "mensagem": "Cronograma apagado"
    }


@router.post("/google-agenda")
def google_agenda(
    dados: EventoGoogleRequest,
    authorization: str = Header(None)
):

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Token não enviado"
        )

    token = authorization.replace("Bearer ", "")

    try:
        dados_token = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email_usuario = dados_token["email"]

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    db = SessionLocal()

    cronograma = db.query(CronogramaDB).filter(
        CronogramaDB.id == dados.cronograma_id,
        CronogramaDB.usuario_email == email_usuario
    ).first()

    db.close()

    if not cronograma:
        raise HTTPException(
            status_code=404,
            detail="Cronograma não encontrado"
        )

    conteudo = json.loads(cronograma.conteudo)

    descricao = ""

    for item in conteudo:
        descricao += f"{item['materia']} - {item['horas']}h\n"

    inicio = f"{dados.data}T{dados.hora_inicio}:00-03:00"
    fim = f"{dados.data}T{dados.hora_fim}:00-03:00"

    evento = criar_evento_google(
        titulo="Cronograma de Estudos",
        descricao=descricao,
        inicio=inicio,
        fim=fim
    )

    return {
        "mensagem": "Evento criado",
        "link": evento.get("htmlLink")
    }


@router.post("/recuperar-senha")
def recuperar_senha(dados: RecuperarSenhaRequest):

    db = SessionLocal()

    email_normalizado = dados.email.strip().lower()

    usuario = db.query(UsuarioDB).filter(
        UsuarioDB.email == email_normalizado
    ).first()

    if not usuario:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Email não encontrado"
        )

    token = str(random.randint(100000, 999999))

    recuperacao = RecuperacaoSenhaDB(
        email=email_normalizado,
        token=token
    )

    db.add(recuperacao)
    db.commit()
    db.close()

    enviar_email_recuperacao(
        email_normalizado,
        token
    )

    return {
        "mensagem": "Token enviado para seu email"
    }

@router.post("/redefinir-senha")
def redefinir_senha(dados: RedefinirSenhaRequest):

    db = SessionLocal()

    recuperacao = db.query(RecuperacaoSenhaDB).filter(
        RecuperacaoSenhaDB.token == dados.token
    ).first()

    if not recuperacao:
        db.close()
        raise HTTPException(
            status_code=400,
            detail="Token inválido"
        )

    usuario = db.query(UsuarioDB).filter(
        UsuarioDB.email == recuperacao.email
    ).first()

    usuario.senha = gerar_hash(dados.nova_senha)

    db.delete(recuperacao)
    db.commit()
    db.close()

    return {
        "mensagem": "Senha redefinida com sucesso"
    }