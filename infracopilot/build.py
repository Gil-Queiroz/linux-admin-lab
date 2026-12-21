"""Exporta a versão autocontida. Casos fictícios avaliados pelo mesmo motor da API."""
import json
from pathlib import Path
from .engine import CASOS, analisar


def render():
    dados = [dict(c, resultado=analisar(c["texto"], c["amostras"])) for c in CASOS]
    payload = json.dumps(dados, ensure_ascii=False).replace("<", r"\u003c")
    return Path(__file__).with_name("painel.html").read_text(encoding="utf8").replace("__CASOS__", payload)


if __name__ == "__main__":
    Path("InfraCopilot.html").write_text(render(), encoding="utf8")
