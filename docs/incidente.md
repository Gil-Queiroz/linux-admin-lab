# Caso simulado · Um pedido desapareceu da fila

**Sintoma.** Após a recuperação, o relatório mostra três pedidos e R$ 257,50, como antes. A fila de envio ficou vazia. O registro 102 deveria aguardar envio.

## Reprodução

Na raiz do repositório, execute `python3 scripts/restore_drill.py --cenario divergente`. O cenário modifica somente uma cópia temporária criada pelo próprio script.

| Verificação | Origem | Cópia restaurada |
| --- | --- | --- |
| Integridade do SQLite | ok | ok |
| Pedidos | 3 | 3 |
| Valor total | R$ 257,50 | R$ 257,50 |
| Pendentes | 1 | 0 |
| Estado do pedido 102 | pendente | enviado |

## Diagnóstico

A alteração de estado preserva a estrutura da base e o valor financeiro. A verificação linha a linha detecta o problema antes de aprovar a cópia. A comparação pressupõe uma referência confiável do mesmo instante do backup.

```sql
SELECT estado, COUNT(*) AS pedidos, SUM(centavos) AS total_centavos
FROM pedidos
GROUP BY estado;
```

A consulta ajuda a localizar a divergência por estado. A comparação por identificador continua necessária, pois dois pedidos podem trocar de estado sem alterar os totais por grupo.

## Decisão operacional

Reprovar a cópia para uso, preservar evidências e conferir o instante da restauração e os registros do destino antes de considerar um reenvio. Reprocessar sem verificar o destino pode duplicar o pedido.

O exercício usa SQLite e tabelas pequenas em memória. Para bases grandes, seria preciso comparar por lotes e definir critérios de consistência com a área responsável. Esta simulação não valida backups de SQL Server.
