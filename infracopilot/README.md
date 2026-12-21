# InfraCopilot · Diagnóstico de filas

Um processo está ativo, mas o atendimento relata que os pedidos ficaram parados. O painel separa duas perguntas. **A fila está avançando?** A resposta vem das métricas. **Quem deve investigar?** A sugestão vem da semelhança do chamado com exemplos classificados.

[Baixar demonstração offline](https://raw.githubusercontent.com/Gil-Queiroz/linux-admin-lab/main/InfraCopilot.html) · [Regras em Python](engine.py) · [API](app.py) · [Testes](test_app.py)

Salve o HTML e abra no navegador. Os cinco casos já foram processados em Python. A versão com API também aceita outros chamados e amostras. Use somente dados sintéticos.

## Aula 1 · Processo ativo não garante progresso

1. Abra **Integração** e expanda a tabela de amostras. Observe os valores do minuto 0 e do minuto 5.
2. Calcule o avanço com `total_final - total_inicial`. Compare com a variação da fila.
3. Escolha uma hipótese e clique em **Conferir diagnóstico**. Repita em **Pico de entrada**.
4. Explique para outra pessoa por que um reinício imediato seria prematuro.

<details><summary>Gabarito comentado</summary>

Nos dois casos, a fila cresce de 4 para 18. No primeiro, o contador de conclusões permanece em 120. No segundo, sobe de 120 para 134. O segundo consumidor trabalhou, embora as entradas tenham superado as saídas. Se houver cancelamentos ou reenvios, os contadores sozinhos não determinam quantas entradas ocorreram. Em ambos, investigue o item mais antigo, o histórico de erros e a dependência externa antes de alterar o serviço.

A regra de cinco minutos é uma hipótese do laboratório. Um trabalho com duração típica de vinte minutos precisaria de outra janela. Quando o contador cai, pode ter ocorrido um reinício. O painel evita calcular uma taxa negativa.

</details>

## Executar no Windows com PowerShell

Com Git e Python 3.12 instalados, a partir da pasta onde deseja guardar o projeto, execute os comandos abaixo. Se já clonou o repositório, abra a pasta atualizada e comece na terceira linha.

```powershell
git clone https://github.com/Gil-Queiroz/linux-admin-lab.git
Set-Location linux-admin-lab
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r infracopilot/requirements.txt
.\.venv\Scripts\python.exe -m unittest infracopilot.test_app -v
.\.venv\Scripts\python.exe -m uvicorn infracopilot.app:app --host 127.0.0.1 --port 8000
```

Abra [o painel](http://127.0.0.1:8000) ou a [documentação interativa](http://127.0.0.1:8000/docs). Para encerrar, pressione Ctrl+C. No Linux, use `python3 -m venv .venv` e substitua o executável do ambiente por `.venv/bin/python`. Para atualizar o HTML offline, execute `python -m infracopilot.build` usando o Python do ambiente na raiz do projeto.

## Aula 2 · A API e o modelo têm tarefas distintas

Envie este exemplo em POST /analisar pela documentação interativa.

```json
{
  "texto": "Conta bloqueada no portal",
  "amostras": [[0,4,120,1],[1,7,120,1],[2,9,120,1],[3,12,120,1],[4,15,120,1],[5,18,120,1]]
}
```

Cada linha representa minuto, pendentes, total acumulado de conclusões e indicador de processo ativo. Troque apenas o texto por “Fila de integração do ERP”. Qual campo da resposta mudou? Por quê?

O [classificador](../triagem/modelo.py) usa TF-IDF e vizinho mais próximo. A triagem muda de acesso para ERP, mas o código operacional permanece `parado`. O exemplo força uma contradição para mostrar por que é preciso confirmar que o chamado e a telemetria se referem ao mesmo sistema. A similaridade não é uma probabilidade.

## Aula 3 · Seu primeiro teste

Dentro de `Operacao` em [test_app.py](test_app.py), adicione o método abaixo e rode novamente os testes.

```python
    def test_fila_esvaziou_no_meio(self):
        rows = [linha.copy() for linha in self.rows]
        rows[3][1] = 0
        self.assertEqual(diagnosticar(rows), "indefinido")
```

O teste deve passar. A fila não permaneceu ocupada por cinco minutos completos. Agora faça uma cópia local de `engine.py` e mude o critério `r[1] > 0` para `r[1] >= 0`. Rode os testes outra vez, identifique o falso alerta e reverta essa linha. Esse é um teste de regressão.

## Escopo da versão 0.1

- Entrada de uma a 60 amostras. As últimas seis devem estar espaçadas de um minuto para caracterizar ausência de progresso durante cinco minutos.
- Na API, processos inativos e filas vazias são identificados pela última leitura. Acúmulo e progresso usam o intervalo mais recente depois das verificações de continuidade.
- O painel usa dados fictícios e opera localmente, sem LLM ou serviço pago. Não lê servidores de produção, não reinicia processos e não armazena chamados em banco.
- Ainda faltam validação em telemetria representativa e avaliação independente com outro conjunto de textos. A triagem textual não identifica a causa raiz.
