# Lição 10: execute agentes em um horário ou evento com rotinas (prévia)

> **Prévia.** As Rotinas e a `azd ai routine` extensão estão em prévia e podem mudar. Esta lição foi conferida com o Microsoft Learn e o serviço ativo em 10 de dezembro de 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Até agora, você iniciava cada execução do agente por conta própria. Uma **rotina** instrui o Microsoft Foundry a invocar um agente quando um gatilho é acionado: em um horário, de acordo com um cronograma cron ou quando um evento chega. Nesta lição, você cria um pequeno agente de “resumo da reunião diária”, executa-o com uma rotina única e uma rotina cron, inspeciona as execuções e exclui tudo.

## O que foi validado

| Parte | Status |
|------|--------|
| Testes offline (`tests/test_routines.py`): esquema YAML, intervalo mínimo do cron, lógica auxiliar, comandos do README, sem identificadores | Aprovado localmente; a CI os executa a cada solicitação de pull |
| Criação do agente e das rotinas com o SDK do Python; uma rotina única e uma rotina `*/5` cron foram acionadas e concluídas; `enable`, `disable`, `dispatch`, `list`, `delete` | Execução ativa em 10 de dezembro de 2026 |
| `azd ai routine create --file`, `show`, `delete` | Execução ativa. `list` retornou “Nenhuma rotina encontrada” enquanto havia rotinas; use o SDK para `list` (consultar [Solução de problemas](#troubleshooting)) |
| Leitura da resposta do agente para uma execução de rotina | **Não verificado.** O registro da execução fornece um `response_id`, mas a busca por ele na API Responses retornou 404 em nosso teste |
| Gatilhos de evento (`github_issue`, Teams `custom`) | **Não executado.** Eles exigem uma conexão com o GitHub ou o Teams; são descritos apenas com base no Learn |
| `azd ai routine update`, e `create` com `--trigger/--at/--time-zone` sinalizadores | **Não executado em ambiente ativo** |

## Objetivos de aprendizagem

- Explique o que é uma rotina e o que ela não é.
- Escolha um gatilho (único, recorrente, de evento) e respeite seus limites.
- Escreva uma rotina como arquivo YAML ou crie-a pela linha de comando ou com o Python.
- Leia o histórico de execuções, pause uma rotina e **exclua-a** para interromper o consumo de tokens.

## Pré-requisitos

- Lições 1–2 (um agente de prompt) e, para o caso hospedado, [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).
- Um projeto do Microsoft Foundry com uma `gpt-5.1` implantação, em uma [região compatível](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (não no Reino Unido Oeste, Suíça Oeste, Japão Oeste, Emirados Árabes Unidos Norte ou Noruega Leste).
- A função **Foundry User** ou superior (ou superior) no projeto.
- Python 3.12+, a CLI do Azure (`az login`) e a CLI do Desenvolvedor do Azure (`azd`) com a extensão de rotinas: `azd ext install azure.ai.routines`.

> **Custo.** Uma rotina continua sendo acionada, e cada acionamento executa o modelo, até que você a exclua. Exclua todas as rotinas que criar. A seção [Limpeza](#clean-up) deve vir primeiro à sua mente, não por último.

## 1. O que é uma rotina

Uma rotina é uma regra armazenada: **um gatilho** mais **uma ação**. Quando o gatilho é acionado, o Foundry chama seu agente com a entrada que você armazenou. Uma rotina não é:

| Não é | Por quê |
|-----------|-----|
| Uma [A2A](../lesson-7-multi-agent-a2a/README.md) chamada | A2A é um agente chamando outro enquanto você aguarda. Uma rotina não tem um chamador: a plataforma é o chamador, posteriormente. |
| Uma tarefa de CI ou um cron na sua máquina | Ela é executada no Foundry, com a identidade do agente, mesmo quando seu laptop está desligado. |
| O próprio loop do agente hospedado | Um agente hospedado executa seu código quando é chamado. Uma rotina decide *quando* chamá-lo. Em vez disso, a ferramenta de lembretes exclusiva para agentes hospedados permite que um agente agende a si mesmo. |

### Gatilhos

| Gatilho `type` | Acionamento | Limites |
|----------------|-------|--------|
| `schedule` | Em uma expressão cron de 5 campos | Pelo menos 5 minutos entre execuções (o serviço rejeita `*/2 * * * *`); `time_zone` necessário (Nome IANA ou Windows) |
| `timer` | Uma vez, em um horário ISO 8601 com deslocamento UTC | Execução única; não se repete |
| `github_issue` | Quando um problema é aberto ou fechado | Requer uma conexão com o GitHub, proprietário, repositório e `issue_event` |
| `custom` (Teams) | Em uma nova mensagem de canal | Requer uma conexão com o Teams e os detalhes do canal |

### Ação, entrada e identidade

- A ação é `invoke_agent_responses_api` (protocolo Responses) ou `invoke_agent_invocations_api`. Nomeie o destino usando exatamente um de `agent_name` ou `agent_endpoint_id`. Agentes de prompt e hospedados funcionam; agentes de fluxo de trabalho não.
- `input` é o que o agente recebe. Para gatilhos de evento, o conteúdo do evento a substitui.
- Por padrão, a rotina é executada como a **identidade do agente**. `authorization.identity: creator` é executada como você, mas você só pode definir isso ao criar a rotina.
- As tentativas de despacho com falha são repetidas (até 5 tentativas). Uma execução é marcada como concluída quando o endpoint do agente aceita a chamada com um status 2xx, não quando o agente termina seu trabalho.

### Arquivo YAML ou linha de comando?

| Use | Quando |
|-----|------|
| Um arquivo YAML (`--file`, ou `manage_routines.py create FILE`) | Fácil de revisar e repetir; pode ser incluído no controle do código-fonte |
| Sinalizadores (`azd ai routine create --trigger ...`) | Um experimento rápido |

**Os nomes dos campos variam de acordo com a ferramenta.** Os arquivos em [`routines/`](../../../lesson-10-routines/routines) usam os nomes em camelCase `azd` espera (`cronExpression`, `timeZone`, `agentName`). `azd` rejeitado snake_case em `--file` em nosso teste. A API REST e o SDK do Python usam snake_case (`cron_expression`), então `manage_routines.py` converte para você.

## 2. Crie o agente de destino

O agente de exemplo contém apenas instruções: ele transforma algumas anotações em um resumo da reunião diária com três tópicos. Defina o endpoint e crie o agente.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Visualize uma rotina sem enviá-la

`--dry-run` valida o arquivo (intervalo mínimo do cron, fuso horário, um gatilho, um campo de agente) e imprime o corpo do SDK. Nada é criado.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Execute uma vez, daqui a cinco minutos

`--run-in-minutes` substitui a data provisória do arquivo por “agora mais N minutos” em UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Logo após a criação, `runs` já mostra uma execução, `Running` na fase `queued`. Execute novamente depois que o horário passar: ela se torna `Finished` / `completed`, com `attempt_source` `timer_delivery`, um `response_id` e um `task_id`. Em nosso teste, a execução terminou cerca de um segundo depois do horário do gatilho.

Acione uma rotina sob demanda com `dispatch`; a entrada se aplica somente a esta execução:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Execute de acordo com um cronograma e depois pause

Crie a rotina para dias úteis, liste-a e, em seguida, desabilite-a e habilite-a novamente. Uma rotina desabilitada nunca é acionada.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Os dois `*.disabled.yaml` arquivos mostram rotinas criadas com `enabled: false`: um resumo de sexta-feira e outro que usa `authorization.identity: creator`. Crie-as desabilitadas, leia-as com `show`e habilite-as somente quando essa for sua intenção.

## 6. O mesmo com `azd`

`azd` lê os mesmos arquivos. Os comandos precisam de um endpoint de projeto (`-p`, ou `azd ai project set`) e de uma sessão `az` com login. Em uma máquina lenta, a primeira chamada pode falhar com um erro de login até que o token da CLI do Azure seja armazenado em cache; execute `az account get-access-token` uma vez e tente novamente.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Os sinalizadores são para experimentos rápidos, por exemplo `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. O tipo de gatilho, o tipo de ação e a identidade de despacho só podem ser definidos durante a criação; `update` altera o restante. Execute `azd ai routine create --help` para ver a lista completa.

## Limpeza

Exclua **primeiro as rotinas e depois o agente**. Uma rotina esquecida continua sendo acionada para um agente que já não existe ou, se ele ainda existir, continua consumindo tokens. Nomes que nunca foram criados simplesmente exibem “não encontrado”.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` deve mostrar que não há nada seu antes de você excluir o agente.

## Teste as partes offline

Na raiz do repositório: `python -m unittest discover -v -s tests -p test_routines.py`. Não é necessário ter acesso ao Azure.

## Solução de problemas

| Sintoma | Causa e solução |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalo cron inferior a 5 minutos. Use `*/5` ou mais lento. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Você forneceu ao comando `azd` de criação um arquivo snake_case . Use camelCase ou crie-o com `manage_routines.py`. |
| `azd` falha com `AzureDeveloperCLICredential: exit status 1` | Busca lenta do `az` token. Execute `az account get-access-token` uma vez e tente novamente. |
| `azd ai routine list` exibe “Nenhuma rotina encontrada” | Observado na versão 1.0.0 enquanto o serviço tinha rotinas. Use `python manage_routines.py list`. |
| Uma rotina única nunca é acionada | `at` está no passado, não tem deslocamento UTC ou a rotina está desabilitada. |
| 404 ao buscar a `response_id` | execução. Observado em nosso teste; leia o registro da execução em `runs` em vez disso. |
| Erro de permissão | Você precisa da função Foundry User ou superior no projeto. |

## Próximas etapas

- Acompanhe as execuções, os custos e as falhas das rotinas em [Lição 12: monitoramento em produção](../lesson-12-production-monitoring/README.md).
- Compare com chamadas entre agentes em [Lição 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Fontes

- [Executar agentes com rotinas (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Ferramenta de lembretes para agentes hospedados (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->