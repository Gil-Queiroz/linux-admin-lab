# Operações de TI e triagem de chamados

**[InfraCopilot · Abrir o projeto e as aulas práticas](infracopilot/)** — Compare dois incidentes com 18 pendências, investigue o progresso e teste a triagem com a API FastAPI. [Demonstração para baixar](https://raw.githubusercontent.com/Gil-Queiroz/linux-admin-lab/main/InfraCopilot.html)

Laboratório de infraestrutura Linux e suporte a sistemas. Três exercícios reproduzíveis com Bash, Python e SQLite. Os chamados e pedidos são fictícios. Nenhum exercício exige credenciais, conexão com serviços externos ou acesso de administrador.

| Pergunta | Experimento | Resultado observado |
| --- | --- | --- |
| Para qual equipe encaminhar um chamado? | [Classificação de texto com TF-IDF](triagem/modelo.py) | 9 sugestões e 5 encaminhamentos para revisão em 14 casos sintéticos |
| Uma cópia íntegra preservou os pedidos? | [Ensaio de restauração](scripts/restore_drill.py) | Detectou uma divergência de status que a contagem e o saldo não revelam |
| Há pressão de recursos ou serviços com falha? | [Monitor de Linux](scripts/healthcheck.sh) | Diferencia alerta, falha e ausência de telemetria |

## Demonstração rápida

Na raiz do projeto, use Python 3.10 ou mais recente. Os testes de infraestrutura precisam de Linux com Bash e awk.

```bash
python3 -m triagem.modelo "O ERP deixou de processar o lote"
python3 -m triagem.avaliar
python3 scripts/restore_drill.py
python3 -m unittest discover -s tests -v
```

### 1. Triagem assistida de chamados

O classificador aprende o vocabulário de 12 textos de referência em português. Para cada chamado, calcula a similaridade de cosseno entre vetores TF-IDF e usa o exemplo mais próximo de cada fila. Os números são similaridades, sem interpretação probabilística.

Se há menos de dois termos conhecidos, a melhor similaridade é inferior a 0,35 ou a diferença entre as duas melhores filas fica abaixo de 0,15, o caso segue para revisão humana. Esses limites são heurísticos. A ferramenta só sugere uma ação.

| Exemplo | Saída | Motivo |
| --- | --- | --- |
| O ERP deixou de processar o lote | erp | Coincidência com o vocabulário de processamento do ERP |
| Disco cheio e conta bloqueada | revisao | Duas equipes têm sinais relevantes |
| Partição lotada na VM | revisao | O vocabulário atual não reconhece esses sinônimos |

Na [avaliação com 14 casos](triagem/avaliar.py), 12 decisões coincidiram com o esperado, incluindo três revisões previstas. Das cinco revisões, duas eram chamados classificáveis. As nove sugestões automáticas estavam corretas nesse conjunto pequeno e artificial. O desempenho em chamados reais é desconhecido.

**Próximo experimento** — Comparar essa referência com um modelo de linguagem usando um conjunto novo, registrando erros por fila, cobertura, latência e custo.

### 2. Recuperação de dados

O script cria três pedidos, grava uma cópia temporária, fecha a origem e restaura em outra conexão. Compara a integridade física e o conteúdo ordenado por identificador. As simulações abaixo devem retornar código 2.

```bash
python3 scripts/restore_drill.py --cenario divergente
python3 scripts/restore_drill.py --cenario truncado
```

[Estudo de incidente e critérios de aceite](docs/incidente.md)

### 3. Monitoramento Linux

```bash
bash scripts/healthcheck.sh /
WARN=75 CRIT=90 bash scripts/healthcheck.sh /tmp
```

O monitor amostra CPU por um segundo, considera iowait como espera, calcula memória com MemAvailable e consulta o uso do sistema de arquivos indicado. Lê uptime e conta serviços em falha via systemd. Em contêineres, os dados de /proc podem representar o host.

| Código | Significado |
| --- | --- |
| 0 | Métricas abaixo dos limites e nenhum serviço em falha |
| 1 | Algum recurso atingiu o alerta (80% por padrão) |
| 2 | Recurso no limite crítico (90%) ou serviço em falha |
| 3 | Informação indisponível ou parâmetros inválidos |

Se o systemd estiver indisponível, o monitor mantém alertas de recursos e sinaliza a ausência da contagem. Sem alerta de recursos, retorna 3.

**Validação** — 15 testes locais em Debian 13 com Python 3.12. O ambiente de teste não tinha systemd ativo. Os cenários de serviços e limites usaram dados simulados. Ainda falta validar nas duas VMs.

## Roteiro do laboratório
### Ambiente planejado

| Servidor | Sistema | Recursos |
| --- | --- | --- |
| srv01 | Debian 13 | 2 GB de RAM, 20 GB de disco |
| srv02 | Rocky Linux 9 ou 10 | 2 GB de RAM, 20 GB de disco |

Virtualização: KVM/QEMU com virt-manager.

### Checklist do laboratório

| Etapa | Status |
| --- | --- |
| Base: hostname, fuso America/Sao_Paulo, IP estático e atualizações automáticas de segurança | A fazer |
| Usuários: grupos infra e suporte, sudo restrito e pasta compartilhada com setgid e ACL | A fazer |
| SSH: somente chave, root e senha desativados, fail2ban ativo | A fazer |
| Firewall: ufw no Debian e firewalld no Rocky | A fazer |
| Disco: LVM em segundo disco, montagem por UUID e extensão do volume com o servidor ligado | A fazer |
| Serviços: nginx com página de status e unit systemd própria | A fazer |
| healthcheck.sh: CPU, memória, disco, serviços com falha e uptime | Implementado, validação nas VMs pendente |
| backup.sh: rsync via SSH com retenção de 7 diários e 4 semanais e restore testado | A fazer |
| usuarios.sh: cria e desativa usuários a partir de um CSV | A fazer |
| Agendamento com systemd timers | A fazer |
| Logs: journald persistente e logrotate | A fazer |
| Scripts sem avisos no shellcheck | A fazer |

## Estrutura planejada

Pastas: docs (arquitetura, troubleshooting e prints), scripts (healthcheck.sh, backup.sh e usuarios.sh), systemd (arquivos .service e .timer) e config (exemplos de sshd_config.d e sudoers.d).

## Aviso

Nenhum IP, hostname, senha ou dado real de empresa é publicado neste repositório.

