from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from database import Base, engine
import db_models

from routes import router

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

templates = Jinja2Templates(directory="templates")

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request,
        "login.html"
    )


@app.get("/cadastro")
def cadastro_page(request: Request):

    return templates.TemplateResponse(
        request,
        "cadastro.html"
    )


@app.get("/dashboard")
def dashboard_page(request: Request):

    return templates.TemplateResponse(
        request,
        "dashboard.html"
    )
    
@app.get("/recuperar")
def recuperar_page(request: Request):

    return templates.TemplateResponse(
        request,
        "recuperar.html"
    )


@app.get("/nova-senha")
def nova_senha_page(request: Request):

    return templates.TemplateResponse(
        request,
        "nova_senha.html"
    )