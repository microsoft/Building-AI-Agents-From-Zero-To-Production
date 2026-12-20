# Lição 10: Executar agentes segundo um horário ou evento com rotinas (pré-visualização)

> **Pré-visualização.** As rotinas e a extensão `azd ai routine` estão em pré-visualização e podem mudar. Esta lição foi verificada com base no Microsoft Learn e no serviço em funcionamento em 10 de dezembro de 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Até agora, iniciou cada execução do agente. Uma **rotina** indica ao Microsoft Foundry que invoque um agente por si quando um acionador é ativado: a uma determinada hora, segundo um agendamento cron ou quando chega um evento. Nesta lição, vai criar um pequeno agente de «resumo da reunião diária», executá-lo através de uma rotina pontual e de uma rotina cron, inspecionar as execuções e eliminar tudo.

## O que foi validado

| Parte | Estado |
|------|--------|
| Testes offline (`tests/test_routines.py`): esquema YAML, intervalo mínimo do cron, lógica auxiliar, comandos do README, sem identificadores | Aprovado localmente; o CI executa-os em cada pedido de pull |
| Criação do agente e das rotinas com o SDK do Python; uma rotina pontual e uma rotina `*/5` cron foram ambas acionadas e concluídas; `enable`, `disable`, `dispatch`, `list`, `delete` | Execução em direto em 10 de dezembro de 2026 |
| `azd ai routine create --file`, `show`, `delete` | Execução em direto. `list` devolveu «No routines found» apesar de existirem rotinas; utilize o SDK para `list` (consultar [Resolução de problemas](#troubleshooting)) |
| Leitura da resposta do agente para uma execução de rotina | **Não verificado.** O registo da execução fornece um `response_id`, mas a tentativa de o obter através da API Responses devolveu 404 no nosso teste |
| Acionadores de eventos (`github_issue`, Teams `custom`) | **Não executado.** Necessitam de uma ligação do GitHub ou do Teams; são descritos apenas com base no Learn |
| `azd ai routine update`e `create` com `--trigger/--at/--time-zone` sinalizadores | **Não executado em direto** |

## Objetivos de aprendizagem

- Explicar o que é uma rotina e o que não é.
- Escolher um acionador (pontual, recorrente, de evento) e respeitar os respetivos limites.
- Escrever uma rotina num ficheiro YAML ou criá-la através da linha de comandos ou do Python.
- Consultar o histórico de execuções, colocar uma rotina em pausa e **eliminá-la** para deixar de gastar tokens.

## Pré-requisitos

- Lições 1–2 (um agente com prompt) e, para o caso alojado, [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).
- Um projeto do Microsoft Foundry com uma `gpt-5.1` implementação, numa [região suportada](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (não UK West, Switzerland West, Japan West, UAE North ou Norway East).
- A função **Foundry User** ou superior (ou superior) no projeto.
- Python 3.12+, a CLI do Azure (`az login`) e a Azure Developer CLI (`azd`) com a extensão routines: `azd ext install azure.ai.routines`.

> **Custo.** Uma rotina continua a ser acionada e, em cada acionamento, executa o modelo até a eliminar. Elimine todas as rotinas que criar. A secção [Limpeza](#clean-up) deve vir-lhe à cabeça primeiro, não por último.

## 1. O que é uma rotina

Uma rotina é uma regra guardada: **um acionador** mais **uma ação**. Quando o acionador é ativado, o Foundry chama o seu agente com os dados de entrada que guardou. Uma rotina não é:

| Não é | Porquê |
|-----------|-----|
| Uma [A2A](../lesson-7-multi-agent-a2a/README.md) chamada | Uma chamada A2A é um agente a chamar outro enquanto aguarda. Uma rotina não tem quem a chame: mais tarde, quem a chama é a plataforma. |
| Uma tarefa de CI ou um cron no seu computador | É executada no Foundry, com a identidade do agente, mesmo quando o seu portátil está desligado. |
| O próprio ciclo do agente alojado | Um agente alojado executa o seu código quando é chamado. Uma rotina decide *quando* o chamar. Em alternativa, a ferramenta de lembretes, disponível apenas para agentes alojados, permite que um agente se agende a si próprio. |

### Acionadores

| Acionador `type` | É acionado | Limites |
|----------------|-------|--------|
| `schedule` | Com uma expressão cron de 5 campos | Pelo menos 5 minutos entre execuções (o serviço rejeita `*/2 * * * *`); `time_zone` obrigatório (nome IANA ou Windows) |
| `timer` | Uma vez, numa data e hora ISO 8601 com desvio UTC | Uma única vez; não se repete |
| `github_issue` | Quando um problema é aberto ou fechado | Necessita de uma ligação do GitHub, proprietário, repositório e `issue_event` |
| `custom` (Teams) | Quando chega uma nova mensagem de canal | Necessita de uma ligação do Teams e dos dados do canal |

### Ação, entrada e identidade

- A ação é `invoke_agent_responses_api` (protocolo Responses) ou `invoke_agent_invocations_api`. Especifique o destino com exatamente um de `agent_name` ou `agent_endpoint_id`. Os agentes com prompt e alojados são suportados; os agentes de fluxo de trabalho não.
- `input` é o que o agente recebe. Nos acionadores de eventos, os dados do evento substituem-no.
- Por predefinição, a rotina é executada com a **identidade do agente**. `authorization.identity: creator` executa-a com a sua identidade, mas só pode definir isso quando cria a rotina.
- As chamadas falhadas são repetidas (até 5 tentativas). Uma execução é marcada como concluída quando o ponto final do agente aceita a chamada com um estado 2xx, não quando o agente termina o seu trabalho.

### Ficheiro YAML ou linha de comandos?

| Utilize | Quando |
|-----|------|
| Um ficheiro YAML (`--file`, ou `manage_routines.py create FILE`) | Fácil de rever, reutilizável e adequado para controlo de versões |
| Sinalizadores (`azd ai routine create --trigger ...`) | Uma experiência rápida |

**Os nomes dos campos variam consoante a ferramenta.** Os ficheiros em [`routines/`](../../../lesson-10-routines/routines) utilizam os nomes em camelCase `azd` espera (`cronExpression`, `timeZone`, `agentName`). `azd` rejeitados snake_case em `--file` no nosso teste. A API REST e o SDK do Python utilizam snake_case (`cron_expression`), pelo que `manage_routines.py` faz a conversão por si.

## 2. Criar o agente de destino

O agente de exemplo contém apenas instruções: transforma algumas notas num resumo da reunião diária com três pontos. Defina o ponto final e, em seguida, crie o agente.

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

## 3. Pré-visualizar uma rotina sem a enviar

`--dry-run` valida o ficheiro (intervalo mínimo do cron, fuso horário, um acionador, um campo de agente) e apresenta o corpo do SDK. Não é criado nada.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Executar uma vez, daqui a cinco minutos

`--run-in-minutes` substitui a data de marcador de posição do ficheiro por «agora mais N minutos» em UTC.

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

Imediatamente após a criação, `runs` já apresenta uma execução, `Running` na fase `queued`. Volte a consultar depois de passar a hora: passa a `Finished` / `completed`, com `attempt_source` `timer_delivery`, um `response_id` e um `task_id`. No nosso teste, a execução terminou cerca de um segundo após a hora do acionador.

Acione uma rotina a pedido com `dispatch`; os dados de entrada aplicam-se apenas a esta execução:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Executar segundo um agendamento e, em seguida, colocá-lo em pausa

Crie a rotina dos dias úteis, apresente-a e, em seguida, desative-a e volte a ativá-la. Uma rotina desativada nunca é acionada.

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

Os dois `*.disabled.yaml` ficheiros apresentam rotinas criadas com `enabled: false`: um resumo de sexta-feira e outra que utiliza `authorization.identity: creator`. Crie-as desativadas, leia-as com `show`, e ative-as apenas quando for essa a sua intenção.

## 6. O mesmo com `azd`

`azd` lê os mesmos ficheiros. Os comandos necessitam de um ponto final do projeto (`-p`, ou `azd ai project set`) e de uma sessão `az` com início de sessão. Num computador lento, a primeira chamada pode falhar com um erro de início de sessão até o token da CLI do Azure ficar em cache; execute `az account get-access-token` uma vez e tente novamente.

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

Os sinalizadores destinam-se a experiências rápidas, por exemplo `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. O tipo de acionador, o tipo de ação e a identidade de chamada só podem ser definidos na criação; `update` altera o resto. Execute `azd ai routine create --help` para ver a lista completa.

## Limpeza

Elimine **primeiro as rotinas e, em seguida, o agente**. Uma rotina que fique ativa continuará a ser acionada para um agente que já não existe ou, se este ainda existir, continuará a gastar tokens. Os nomes que nunca foram criados simplesmente apresentam «not found».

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

`list` não deverá apresentar nenhum dos seus elementos antes de eliminar o agente.

## Testar as partes offline

Na raiz do repositório: `python -m unittest discover -v -s tests -p test_routines.py`. Não necessita de acesso ao Azure.

## Resolução de problemas

| Sintoma | Causa e solução |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalo cron inferior a 5 minutos. Utilize `*/5` ou um intervalo superior. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | O comando `azd` create recebeu um snake_case ficheiro. Utilize camelCase ou crie-o com `manage_routines.py`. |
| `azd` falha com `AzureDeveloperCLICredential: exit status 1` | Obtenção do token `az` lenta. Execute `az account get-access-token` uma vez e tente novamente. |
| `azd ai routine list` apresenta «No routines found» | Observado na versão 1.0.0 enquanto o serviço tinha rotinas. Utilize `python manage_routines.py list`. |
| Uma rotina pontual nunca é acionada | `at` está no passado, não tem desvio UTC ou a rotina está desativada. |
| 404 ao obter o `response_id` | de uma execução `runs` Observado no nosso teste; leia o registo da execução em |
| Erro de permissões | Necessita da função Foundry User ou superior no projeto. |

## Próximos passos

- Monitorize as execuções, os custos e as falhas das rotinas na [Lição 12: monitorização em produção](../lesson-12-production-monitoring/README.md).
- Compare com chamadas entre agentes em [Lição 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Fontes

- [Executar agentes com rotinas (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Ferramenta de lembretes para agentes alojados (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->