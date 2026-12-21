"""Avaliação separada do treino, incluindo situações fora do escopo."""
from .modelo import EXEMPLOS, treinar

CASOS = [
    ("infra", "Sem espaço no disco da máquina"),
    ("infra", "O servidor está sem memoria"),
    ("infra", "Falhou a rotina de backup"),
    ("erp", "A fila está cheia de pedidos sem integração"),
    ("erp", "Nota fiscal não aparece no sistema"),
    ("erp", "O ERP deixou de processar o lote"),
    ("acesso", "Minha conta foi bloqueada ontem"),
    ("acesso", "Não tenho permissão na pasta"),
    ("acesso", "Como recuperar a senha de acesso?"),
    ("revisao", "O café acabou"),
    ("revisao", "Erro"),
    ("revisao", "Disco cheio e conta bloqueada"),
    ("infra", "Partição lotada na VM"),
    ("erp", "O lote de documentos eletrônicos travou"),
]


def avaliar():
    prever = treinar(EXEMPLOS)
    acertos = automaticos = corretos = 0
    for alvo, texto in CASOS:
        fila = prever(texto)["fila"]
        acertos += fila == alvo
        automaticos += fila != "revisao"
        corretos += fila != "revisao" and fila == alvo
        print(f"{alvo:9} -> {fila:9} | {texto}")
    print(f"Decisões esperadas: {acertos}/{len(CASOS)}")
    print(f"Sugestões automáticas: {automaticos}/{len(CASOS)}")
    print(f"Sugestões corretas: {corretos}/{automaticos}")


if __name__ == "__main__":
    avaliar()
