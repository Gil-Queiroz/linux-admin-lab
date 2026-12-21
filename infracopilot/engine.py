"""Regras de operação e sugestão textual são independentes."""
from triagem.modelo import EXEMPLOS, treinar

classificar = treinar(EXEMPLOS)

GUIA = {
    "parado": ("Sem progresso", "A fila permaneceu com trabalho pendente e o contador não avançou. O processo ativo não prova que o consumidor consegue concluir tarefas. Confira o último sucesso, os erros e a disponibilidade do destino antes de intervir."),
    "ocioso": ("Fila vazia", "Não há pendências na última amostra. Se eram esperadas entradas, confira também o produtor da fila."),
    "ativo": ("Com progresso", "O contador avançou no último intervalo. Isso não garante que todos os itens tenham sido processados ou que o prazo tenha sido cumprido."),
    "acumulo": ("Acúmulo com progresso", "Houve conclusões, mas a fila cresceu no último intervalo. Compare a taxa de entrada com a capacidade de processamento e confira a idade do item mais antigo."),
    "indefinido": ("Dados insuficientes", "A série é curta, tem lacunas, teve queda do contador ou não mostra cinco minutos contínuos de pendências sem progresso. Recolha outra janela antes de concluir."),
    "offline": ("Serviço inativo", "A última amostra indica processo inativo. Verifique o histórico de parada e a janela de manutenção."),
}


def diagnosticar(amostras):
    """Cada linha tem minuto, pendentes, total acumulado concluído e ativo (0 ou 1)."""
    if not 1 <= len(amostras) <= 60:
        raise ValueError("Use de 1 a 60 amostras.")
    for i, row in enumerate(amostras):
        if (len(row) != 4 or any(type(x) is not int or not 0 <= x <= 10**9 for x in row)
                or row[3] not in (0, 1) or (i and row[0] <= amostras[i-1][0])):
            raise ValueError(f"Linha {i+1} inválida. Use inteiros não negativos, minutos crescentes e ativo 0 ou 1.")
    ultimo = amostras[-1]
    if not ultimo[3]:
        return "offline"
    if ultimo[1] == 0:
        return "ocioso"
    janela = amostras[-6:]
    if any(b[0] - a[0] != 1 or b[2] < a[2] for a, b in zip(janela, janela[1:])):
        return "indefinido"
    if len(janela) >= 2 and ultimo[2] > janela[-2][2]:
        return "acumulo" if ultimo[1] > janela[-2][1] else "ativo"
    if (len(janela) == 6 and all(r[3] and r[1] > 0 for r in janela)
            and ultimo[2] == janela[0][2]):
        return "parado"
    return "indefinido"


def analisar(texto, amostras):
    codigo = diagnosticar(amostras)
    titulo, motivo = GUIA[codigo]
    return dict(codigo=codigo, titulo=titulo, motivo=motivo, triagem=classificar(texto))


def caso(nome, texto, fila, total, inicio=0):
    rows = [[m + inicio, p, t, 1] for m, (p, t) in enumerate(zip(fila, total))]
    return dict(nome=nome, texto=texto, amostras=rows)


CASOS = [
    caso("Integração", "O ERP parou de processar pedidos", [4, 7, 9, 12, 15, 18], [120]*6),
    caso("Sem demanda", "O painel está quieto", [0]*6, [120]*6),
    caso("Pico de entrada", "Fila de integração crescendo", [4, 7, 9, 12, 15, 18], [120, 121, 123, 127, 129, 134]),
    caso("Reinício", "Mudança no servidor linux", [8]*6, [120, 120, 0, 0, 0, 0]),
    caso("Recuperação", "O ERP voltou a processar pedidos", [18, 16, 13, 11, 9, 4], [120, 122, 125, 127, 129, 134]),
]
