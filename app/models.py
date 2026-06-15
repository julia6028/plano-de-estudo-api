from pydantic import BaseModel
from typing import List


class UsuarioCreate(BaseModel):
    email: str
    senha: str


class UsuarioLogin(BaseModel):
    email: str
    senha: str


class Materia(BaseModel):
    nome: str
    dificuldade: int
    prioridade: int


class CronogramaRequest(BaseModel):
    horas_por_dia: int
    materias: List[Materia]


class EventoGoogleRequest(BaseModel):
    cronograma_id: int
    data: str
    hora_inicio: str
    hora_fim: str


class RecuperarSenhaRequest(BaseModel):
    email: str


class RedefinirSenhaRequest(BaseModel):
    token: str
    nova_senha: str