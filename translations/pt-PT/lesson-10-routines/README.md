# Lição 10: Executar agentes de acordo com um horário ou um evento com rotinas (pré-visualização)

> **Pré-visualização.** As rotinas e a extensão `azd ai routine` estão em pré-visualização e podem mudar. Esta lição foi verificada com base no Microsoft Learn e no serviço ativo em 10 de dezembro de 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Até agora, iniciou pessoalmente todas as execuções de agentes. Uma **rotina** indica ao Microsoft Foundry que invoque um agente quando um acionador é ativado: a uma determinada hora, de acordo com um horário cron ou quando chega um evento. Nesta lição, cria um pequeno agente de «resumo diário», executa-o a partir de uma rotina única e de uma rotina cron, inspeciona as execuções e elimina tudo.

## O que foi validado

| Parte | Estado |
|------|--------|
| Testes offline (`tests/test_routines.py`): esquema YAML, intervalo cron mínimo, lógica auxiliar, comandos README, sem identificadores | Aprovados localmente; o CI executa-os em cada pedido de incorporação |
| Criação do agente e das rotinas com o SDK do Python; uma rotina única e uma rotina `*/5` cron foram ambas ativadas e concluídas; `enable`, `disable`, `dispatch`, `list`, `delete` | Execução no serviço ativo em 10 de dezembro de 2026 |
| `azd ai routine create --file`, `show`, `delete` | Execução no serviço ativo. `list` devolveu «Não foram encontradas rotinas» apesar de existirem rotinas; use o SDK `list` (consulte [Resolução de problemas](#troubleshooting)) |
| Leitura da resposta do agente para uma execução de rotina | **Não verificado.** O registo da execução fornece um `response_id`, mas a tentativa de o obter através da API Responses devolveu 404 no nosso teste |
| Acionadores de eventos (`github_issue`, Teams `custom`) | **Não executado.** Necessitam de uma ligação ao GitHub ou ao Teams; são descritos apenas com base no Learn |
| `azd ai routine update`, e `create` com `--trigger/--at/--time-zone` sinalizadores | **Não executado no serviço ativo** |

## Objetivos de aprendizagem

- Explicar o que é uma rotina e o que não é.
- Escolher um acionador (único, recorrente, de evento) e respeitar os respetivos limites.
- Escrever uma rotina num ficheiro YAML ou criá-la a partir da linha de comandos ou do Python.
- Ler o histórico de execuções, colocar uma rotina em pausa e **eliminá-la** para deixar de gastar tokens.

## Pré-requisitos

- Lições 1-2 (um agente de pedidos) e, para o caso alojado, [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).
- Um projeto do Microsoft Foundry com uma `gpt-5.1` implementação, numa [região suportada](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (não UK West, Switzerland West, Japan West, UAE North ou Norway East).
- A função **Foundry User** ou superior (ou superior) no projeto.
- Python 3.12+, a CLI do Azure (`az login`) e a CLI do Azure Developer (`azd`) com a extensão routines: `azd ext install azure.ai.routines`.

> **Custo.** Uma rotina continua a ser ativada e cada ativação executa o modelo até a eliminar. Elimine todas as rotinas que criar. A secção [Limpeza](#clean-up) deve estar presente na sua mente desde o início, não apenas no fim.

## 1. O que é uma rotina

Uma rotina é uma regra armazenada: **um acionador** mais **uma ação**. Quando o acionador é ativado, o Foundry chama o seu agente com a entrada que armazenou. Uma rotina não é:

| Não é | Porquê |
|-----------|-----|
| Uma [A2A](../lesson-7-multi-agent-a2a/README.md) chamada | A2A é um agente a chamar outro enquanto aguarda. Uma rotina não tem autor da chamada: mais tarde, quem chama é a plataforma. |
| Um trabalho de CI ou cron no seu computador | É executada no Foundry, com a identidade do agente, mesmo quando o portátil está desligado. |
| O ciclo próprio do agente alojado | Um agente alojado executa o seu código quando é chamado. Uma rotina decide *quando* o chamar. Em vez disso, a ferramenta de lembretes exclusiva dos agentes alojados permite que um agente se agende a si próprio. |

### Acionadores

| Acionador `type` | Ativação | Limites |
|----------------|-------|--------|
| `schedule` | Com uma expressão cron de 5 campos | Pelo menos 5 minutos entre execuções (o serviço rejeita `*/2 * * * *`); `time_zone` obrigatório (nome IANA ou Windows) |
| `timer` | Uma vez, numa hora ISO 8601 com desvio UTC | Execução única; não se repete |
| `github_issue` | Quando um problema é aberto ou fechado | Necessita de uma ligação ao GitHub, proprietário, repositório e `issue_event` |
| `custom` (Teams) | Quando chega uma nova mensagem ao canal | Necessita de uma ligação ao Teams e dos detalhes do canal |

### Ação, entrada e identidade

- A ação é `invoke_agent_responses_api` (protocolo Responses) ou `invoke_agent_invocations_api`. Indique o destino com exatamente um de `agent_name` ou `agent_endpoint_id`. Os agentes de pedidos e alojados funcionam; os agentes de fluxo de trabalho não.
- `input` é o que o agente recebe. Nos acionadores de eventos, o conteúdo do evento substitui-a.
- Por predefinição, a rotina é executada com a **identidade do agente**. `authorization.identity: creator` executa-a como se fosse você, mas só pode defini-la ao criar a rotina.
- As distribuições com falhas são repetidas (até 5 tentativas). Uma execução é marcada como concluída quando o ponto final do agente aceita a chamada com um estado 2xx, não quando o agente termina o trabalho.

### Ficheiro YAML ou linha de comandos?

| Utilize | Quando |
|-----|------|
| Um ficheiro YAML (`--file`, ou `manage_routines.py create FILE`) | Revisável, repetível, pode ser incluído no controlo de versões |
| Sinalizadores (`azd ai routine create --trigger ...`) | Uma experiência rápida |

**Os nomes dos campos diferem consoante a ferramenta.** Os ficheiros em [`routines/`](../../../lesson-10-routines/routines) utilizam os nomes camelCase `azd` espera (`cronExpression`, `timeZone`, `agentName`). `azd` rejeitado snake_case em `--file` no nosso teste. A API REST e o SDK do Python utilizam snake_case (`cron_expression`), por isso `manage_routines.py` converte-os por si.

## 2. Criar o agente de destino

O agente de exemplo contém apenas instruções: transforma algumas notas num resumo diário de três pontos. Defina o ponto final e, em seguida, crie-o.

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

`--dry-run` valida o ficheiro (intervalo cron mínimo, fuso horário, um acionador, um campo de agente) e apresenta o corpo do SDK. Nada é criado.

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

Imediatamente após a criação, `runs` já apresenta uma execução, `Running` na fase `queued`. Volte a executá-la depois de passar a hora: passa a `Finished` / `completed`, com `attempt_source` `timer_delivery`, um `response_id` e um `task_id`. No nosso teste, a execução terminou cerca de um segundo após a hora do acionador.

Ative uma rotina a pedido com `dispatch`; a entrada aplica-se apenas a esta execução:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Executar de acordo com um horário e, em seguida, colocá-la em pausa

Crie a rotina para os dias úteis, apresente-a numa lista e, em seguida, desative-a e volte a ativá-la. Uma rotina desativada nunca é ativada.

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

Os dois ficheiros `*.disabled.yaml` mostram rotinas criadas com `enabled: false`: um resumo de sexta-feira e outro que utiliza `authorization.identity: creator`. Crie-os desativados, leia-os com `show`e ative-os apenas quando for essa a sua intenção.

## 6. O mesmo com `azd`

`azd` lê os mesmos ficheiros. Os comandos precisam de um ponto final de projeto (`-p`, ou `azd ai project set`) e de uma sessão `az` com início de sessão. Num computador lento, a primeira chamada pode falhar com um erro de início de sessão até o token da CLI do Azure ficar em cache; execute `az account get-access-token` uma vez e tente novamente.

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

Os sinalizadores destinam-se a experiências rápidas, por exemplo `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Só é possível definir o tipo de acionador, o tipo de ação e a identidade de distribuição ao criar; `update` altera o resto. Execute `azd ai routine create --help` para ver a lista completa.

## Limpeza

Elimine **primeiro as rotinas e, em seguida, o agente**. Uma rotina que fique para trás continua a ser ativada para um agente que já não existe ou, se existir, continua a gastar tokens. Os nomes que nunca foram criados simplesmente apresentam «não encontrado».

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

`list` deve deixar de apresentar quaisquer elementos seus antes de eliminar o agente.

## Testar as partes offline

A partir da raiz do repositório: `python -m unittest discover -v -s tests -p test_routines.py`. Não necessita de acesso ao Azure.

## Resolução de problemas

| Sintoma | Causa e solução |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalo cron inferior a 5 minutos. Utilize `*/5` ou um intervalo superior. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Forneceu o `azd` comando de criação com um snake_case ficheiro. Utilize camelCase ou crie-o com `manage_routines.py`. |
| `azd` falha com `AzureDeveloperCLICredential: exit status 1` | Token lento `az` a obter. Execute `az account get-access-token` uma vez e, em seguida, tente novamente. |
| `azd ai routine list` apresenta «Não foram encontradas rotinas» | Observado na versão 1.0.0 enquanto o serviço tinha rotinas. Utilize `python manage_routines.py list`. |
| Uma rotina única nunca é ativada | `at` está no passado, não tem desvio UTC ou a rotina está desativada. |
| 404 ao obter o `response_id` | de uma execução. Observado no nosso teste; leia o registo da execução a partir de `runs` em vez disso. |
| Erro de permissão | Necessita da função Foundry User ou superior no projeto. |

## Passos seguintes

- Monitorize as execuções, os custos e as falhas das rotinas em [Lição 12: monitorização em produção](../lesson-12-production-monitoring/README.md).
- Compare com chamadas entre agentes em [Lição 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Fontes

- [Executar agentes com rotinas (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Ferramenta de lembretes para agentes alojados (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->