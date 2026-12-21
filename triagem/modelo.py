"""Classificador por vizinho mais próximo com TF-IDF e similaridade de cosseno."""
import argparse
from collections import Counter
import json
from math import log, sqrt
import re
import unicodedata

EXEMPLOS = {
    "infra": ["servidor linux com disco cheio e pouco espaço", "serviço parado no servidor após reinício",
              "memória esgotada no servidor linux", "backup falhou durante a restauração"],
    "erp": ["integração ERP parou de processar pedidos", "erro no faturamento da nota fiscal",
            "pedido pendente na fila de integração", "falha na emissão de nota fiscal"],
    "acesso": ["usuário com conta bloqueada no portal", "permissão negada ao abrir pasta compartilhada",
               "usuário esqueceu senha de acesso", "licença do Microsoft 365 ausente"],
}
DESTINO = {"infra": "Conferir métricas e estado dos serviços.",
           "erp": "Conferir fila, logs e último processamento.",
           "acesso": "Validar identidade e permissões pelo processo da equipe.",
           "revisao": "Pedir contexto e encaminhar para análise humana."}


def tokens(texto):
    normal = unicodedata.normalize("NFKD", texto.casefold()).encode("ascii", "ignore").decode()
    return [w for w in re.findall(r"[a-z0-9]+", normal)
            if len(w) >= 3 and w not in {"com", "para", "uma", "dos", "das", "apos", "durante"}]


def treinar(exemplos):
    dados = [(classe, tokens(doc)) for classe, docs in exemplos.items() for doc in docs]
    df = Counter(p for _, termos in dados for p in set(termos))
    idf = {p: 1 + log((1 + len(dados)) / (1 + n)) for p, n in df.items()}

    def vetor(termos):
        pesos = {p: n * idf[p] for p, n in Counter(termos).items() if p in idf}
        norma = sqrt(sum(v*v for v in pesos.values()))
        return {p: v / norma for p, v in pesos.items()}

    base = [(classe, vetor(termos)) for classe, termos in dados]

    def prever(texto):
        consulta = vetor(tokens(texto))
        scores = dict.fromkeys(exemplos, 0.0)
        for classe, doc in base:
            sim = sum(peso * doc.get(p, 0) for p, peso in consulta.items())
            scores[classe] = max(scores[classe], sim)
        primeira, segunda = sorted(scores, key=scores.get, reverse=True)[:2]
        if (len(consulta) < 2 or scores[primeira] < 0.35
                or scores[primeira] - scores[segunda] < 0.15):
            primeira = "revisao"
        return {"fila": primeira, "acao_sugerida": DESTINO[primeira],
                "similaridades": {k: round(v, 3) for k, v in scores.items()}}
    return prever


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chamado", help="Use apenas exemplos fictícios")
    print(json.dumps(treinar(EXEMPLOS)(parser.parse_args().chamado), ensure_ascii=False, indent=2))
