from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, StrictInt

from .engine import analisar
from .build import render

app = FastAPI(title="InfraCopilot", version="0.1.0")


class Entrada(BaseModel):
    texto: str = Field(max_length=500)
    amostras: list[list[StrictInt]] = Field(min_length=1, max_length=60)


@app.get("/", response_class=HTMLResponse)
def inicio():
    return render()


@app.post("/analisar")
def executar(entrada: Entrada):
    try:
        return analisar(entrada.texto, entrada.amostras)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
