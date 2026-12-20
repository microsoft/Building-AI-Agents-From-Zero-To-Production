# Lição 9: Otimize o seu agente com o Agent Optimizer (pré-visualização)

Na [Lição 3](../lesson-3-agent-evals/README.md) avaliou um agente. Agora deixe a Microsoft
Foundry **melhorá-lo por si**. O **otimizador de agentes** executa o seu agente num pequeno conjunto de testes,
avalia as respostas, propõe configurações melhores, também as avalia e indica-lhe qual foi a vencedora.
Analisa a configuração vencedora, aplica-a e volta a implementar o agente.

> **Pré-visualização.** O otimizador de agentes e o comando `azd ai agent optimize` estão em **pré-visualização**
> (A documentação do Microsoft Learn foi consultada em 10 de dezembro de 2026). Para si, isto significa que os comandos, as opções e os resultados podem
> mudar entre versões; aplicam-se os
> [Termos de Utilização Suplementares das Pré-visualizações do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> e a sua subscrição poderá ter de ser autorizada para utilizar esta funcionalidade (O Learn indica um erro HTTP 400 em
> `optimize` como «subscrição não incluída na lista de permissões»). Fixe as versões das ferramentas e volte a consultar a
> `azd ai agent optimize --help` antes de confiar numa opção. Cada execução **invoca os seus modelos e o seu
> agente**, e, por isso, gera custos.

> **O que foi validado neste repositório.** Execução real em 10 de dezembro de 2026 com `azd` 1.40.2 e
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (opções diretas, `gpt-5.1` para ambos os
> modelos, 2 candidatos), `status`, `status --candidate`, `list`, `download`, `apply`, uma
> nova implementação e invocação do vencedor, e os comandos de limpeza (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Não verificado numa execução real:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, nem `cancel` numa tarefa em execução
> (cancel num trabalho concluído devolve um erro). Os testes offline verificam os comandos, as opções e os ficheiros de exemplo.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar o que o otimizador de agentes altera (instruções, descrições das ferramentas, modelo) e o que
  nunca altera (o seu código, a lógica das ferramentas ou os tipos de parâmetros).
- Preparar um agente alojado para ser **otimizado** com `load_config()` e uma pasta `.agent_configs/baseline/` .
- Escrever um pequeno conjunto de dados de avaliação com critérios ao nível das tarefas e executar o ciclo: linha de base, conjunto de dados,
  avaliador, objetivo, candidatos, estado, aplicar ou implementar, transferir, cancelar e listar.
- Ler a tabela de resultados e decidir se o aumento da pontuação é real.
- Escolher entre **otimizar**, **editar as instruções por si** e **executar uma avaliação da Lição 3**.

---

## Pré-requisitos

1. [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) e
   [Lição 4](../lesson-4-agentdeployment/README.md) (implementou um agente alojado a partir do código-fonte).
2. Um projeto do Microsoft Foundry numa região onde os
   [agentes alojados estão disponíveis](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   A otimização de agentes alojados está disponível em todas as regiões onde os agentes alojados estão disponíveis, exceto Noruega Leste.
3. Funções: **Foundry User** no projeto (para implementar, invocar e executar otimizações). Para criar um
   projeto ou uma implementação de modelo, são necessárias permissões adicionais: (Owner ou Contributor, mais uma função que permita atribuir funções).
4. Uma **`gpt-5.1` implementação** no projeto. Nesta lição, é utilizada para o agente, o *modelo de avaliação*
   (avalia as respostas) e o *modelo de otimização* (gera candidatos). Utilize `gpt-5.1` para os três.
   Consulte o [calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   antes de planear a utilização de um modelo.
5. Ferramentas: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** e a extensão
   **`azure.ai.agents` 1.3.1** do (`azd extension install azure.ai.agents`), Python 3.12 ou posterior.
6. **Custos.** Uma execução com 8 tarefas, 1 avaliador e 2 candidatos avalia o agente em
   (1 linha de base + 2 candidatos) × 8 linhas, e o avaliador atribui uma pontuação a cada resposta. A fórmula de estimativa do Learn
   está em [Custos e utilização de tokens do Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nem a estimativa nem o valor apresentado no portal constituem um limite de despesas. Elimine os recursos que criar; (consulte
   [Limpar recursos](#clean-up)).

> **Segurança em primeiro lugar.** Durante uma execução, o otimizador **invoca realmente as ferramentas do agente**, com as
> permissões do agente. Nunca otimize um agente cujas ferramentas escrevam, enviem ou eliminem dados num
> sistema real. As ferramentas utilizadas nesta lição apenas leem dados fictícios mantidos na memória.

---

## 1. O que o otimizador faz (e não faz)

Fornece ao otimizador uma **linha de base** (a configuração que o agente carrega atualmente), um **conjunto de dados**
(com tarefas e verificações), **avaliadores** (que definem como pontuar) e um **objetivo**. Em seguida, o otimizador repete este ciclo:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Altera | Não altera |
| --- | --- |
| **Instruções** (`instructions.md`) | O seu código Python, a estrutura ou o adaptador de alojamento |
| **Descrições das ferramentas** e descrições dos parâmetros (`tools.json`) | A lógica das ferramentas, os tipos de parâmetros, os valores predefinidos e os campos obrigatórios |
| **Competências** (uma pasta `skills/` , apenas para agentes alojados; não é utilizada nesta lição) | Os seus dados, as fontes de conhecimento ou a infraestrutura |
| **Modelo** (apenas se lhe disponibilizar outras implementações para pesquisar `--target-model`) | O conjunto de dados e os avaliadores |

O seu agente carrega `load_config()` no arranque. Sem uma execução ativa, utiliza a linha de base; durante uma
execução, o serviço direciona o *mesmo código* para um candidato, pelo que nunca tem de editar o código para experimentar um.

### Que tipo de agente?

A descrição geral do Learn indica que os **agentes de prompt** são otimizados no portal do Foundry (através do separador **Otimizar**
e que os) e **agentes alojados** são otimizados através da Azure Developer CLI. Esta lição utiliza a CLI, pelo que o alvo é
um pequeno **agente alojado**. Os agentes de prompt não necessitam de alterações ao código e o portal apresenta uma estimativa de custos
antes da submissão, o que constitui uma boa razão para experimentar mais tarde o portal com um agente de prompt
([Início rápido: otimizar um agente de prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Otimizar, editar manualmente ou avaliar?

| Situação | Utilize |
| --- | --- |
| Ainda não sabe se o agente é bom | Uma [avaliação da Lição 3](../lesson-3-agent-evals/README.md) primeiro. Otimizar sem uma linha de base fiável é desperdiçar dinheiro. |
| Um erro evidente (tom incorreto, uma regra em falta) | Edite as instruções por si. É mais rápido e gratuito. |
| Várias falhas pequenas em diferentes tarefas, ou pretende experimentar de forma justa várias reformulações e modelos | O otimizador: testa todos os candidatos com o mesmo conjunto de dados. |
| A falha está no código da ferramenta, nos dados ou na recuperação de informação | Corrija o código ou os dados. O otimizador só altera aquilo que o modelo lê. |
| O agente já obtém uma pontuação próxima do máximo | Não há nada a ganhar: o Learn considera «ruído» os aumentos inferiores a 0,03. |

---

## 2. O exemplo: um agente de integração deliberadamente fraco

`onboarding-agent/` é um pequeno agente alojado para uma empresa fictícia (Contoso). Tem três
ferramentas só de leitura (para localizar colegas, encontrar um percurso de aprendizagem e obter uma lista de verificação). A linha de base é intencionalmente fraca
para que o otimizador tenha algo a corrigir:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` constitui toda a integração:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Como as instruções da linha de base dizem «dez palavras ou menos», o agente não consegue apresentar uma lista de verificação nem
devolver código funcional, pelo que a completude em relação aos critérios de cada tarefa `ground_truth` é baixa. Essa é a lacuna que o otimizador preenche.

### O conjunto de dados

Um conjunto de dados é um ficheiro **JSONL**: com uma tarefa por linha e um identificador exclusivo `name`, um `query`e critérios opcionais
`criteria` (cada um com um `name` e uma condição específica e testável `instruction`). Os avaliadores selecionados são executados em cada
tarefa; os critérios acrescentam verificações específicas a cada tarefa.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Enquanto estiver a aprender, limite o conjunto a 3 a 10 tarefas. Inclua casos extremos (como um tópico desconhecido ou um pedido fora do âmbito
do agente), pois é nessas situações que as instruções fracas falham.

---

## 3. Exercício prático

Execute tudo a partir de `lesson-9-agent-optimizer`. Utilize um **nome de agente novo e exclusivo**. Os agentes do Foundry
têm nomes exclusivos dentro de um projeto, pelo que reutilizar um nome cria uma nova versão desse agente.

### Passo 1. Criar o projeto azd e implementar a linha de base

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Resultado observado: a linha de base responde de forma concisa, com dez palavras ou menos.*

> Se o comando `init` indicar que não tem sessão iniciada ou tentar clonar um modelo do GitHub, execute-o dentro de
> um repositório Git (ou seja, o clone deste curso) e tente novamente; com `--debug` o comando funcionou no nosso caso, quando
> a invocação simples não funcionou. No nosso ambiente, o início de sessão falhou de forma intermitente; este comportamento não está documentado.

### Passo 2. Executar o otimizador

A forma mais simples consiste em fornecer diretamente o conjunto de dados e os avaliadores. `builtin.task_adherence` avalia
se o agente fez o que lhe foi pedido; `builtin.response_completeness` compara cada resposta com os critérios da
linha `ground_truth`, revelando assim uma linha de base demasiado concisa.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Opção | Significado |
| --- | --- |
| `--dataset` | Um ficheiro JSONL local ou um conjunto de dados registado, indicado como `name:version`. |
| `--evaluator` | Um avaliador integrado ou personalizado. Repita a opção para adicionar mais avaliadores. |
| `--eval-model` | O modelo que **avalia** as respostas. |
| `--optimize-model` | O modelo que **gera** candidatos (`gpt-5.1` neste curso). Obrigatório. |
| `--goal` | `improve_quality` (predefinido) ou `reduce_cost`. |
| `--max-candidates` | Número de candidatos a gerar. Segundo o Learn, 2 demoram cerca de 5 a 10 minutos; o valor predefinido é 5. |
| `--target-model` | Outras implementações a pesquisar como modelo de serviço. Utilize esta opção com `--goal reduce_cost`. É excluído qualquer modelo igual ao modelo atual do agente. |
| `--no-wait` | Submete a operação e devolve o respetivo ID sem aguardar pela conclusão. |

> `azd` A versão 1.40.2, com `azure.ai.agents` 1.3.1 **rejeita o agente legado `eval.yaml`**. Se as suas
> notas mais antigas o mencionarem, crie uma avaliação com `azd ai eval init` (consulte
> [Criar um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> e indique `--eval <name>`, ou utilize `--config` com um ficheiro de pedido de otimização.

### Passo 3. Acompanhar a execução

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uma execução com 2 candidatos e 8 tarefas demora cerca de 8 a 16 minutos. O estado de um candidato pode apresentar `-`
se a pesquisa parar antes de concluir a validação; mesmo assim, a execução é bem-sucedida.

### Passo 4. Analisar um candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Passo 5. Aplicar o vencedor, analisar as diferenças e voltar a implementar

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` guarda o candidato em `.agent_configs/<candidate-id>/` e `azd deploy` implementa-o.
`azd ai agent optimize deploy --candidate <candidate-id>` cria a versão diretamente através da
API, sem alterar os seus ficheiros. O Learn recomenda `apply` e, em seguida, `deploy` para tudo o que vá além de um
teste rápido, pois assim a alteração pode ser analisada e fica sob controlo de versões.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Passo 6. Comparar a linha de base com a versão otimizada

Invoque novamente a mesma pergunta e compare o resultado com o do Passo 1.

### Passo 7. Gerir as execuções

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` só funciona enquanto um trabalho estiver na fila ou em execução. `download` obtém um ficheiro que um candidato
indica (por exemplo, um relatório de análise de rastreios); obtenha os caminhos através de
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Analisar os resultados

Execução real da validação (8 tarefas, 2 avaliadores, `--max-candidates 2`cerca de 16 minutos):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Como interpretar os resultados:

- A pontuação é composta, de 0,0 a 1,0. O Learn considera ganhos inferiores a 0,03 como ruído. Este ganho
  (+0.28) é significativo, mas verifica-se em **8 tarefas**, por isso, trate-o como um sinal, não como prova.
- **Custo por tarefa** é importante. O vencedor custa cerca de 2,7 vezes mais por tarefa do que a linha de base.
- **Reveja o diff antes de implementar.** As instruções vencedoras passaram de uma linha para cerca de 66
  e incluem nomes e respostas citados, retirados do conjunto de dados. Isto é **sobreajustamento ao seu conjunto de teste**.
  Volte a testar o agente resultante em tarefas que o otimizador nunca viu (um ficheiro reservado ou uma avaliação da Lição 3
  de avaliação) antes de o disponibilizar.
- Se todos os candidatos obtiverem uma pontuação inferior à da linha de base, não implemente. É um resultado válido.
- Quando a linha de base já tem uma pontuação de 1,0, o trabalho termina mais cedo ("todos os candidatos já obtêm
  pontuações perfeitas)". Duas execuções de validação mostraram isto: uma linha de base que já satisfaz os critérios do avaliador
  não dá ao otimizador nada para melhorar; por isso, torne o conjunto de dados mais difícil ou não faça a otimização.

Conclusões práticas da validação:

- `builtin.task_adherence` por si só obteve 1,0 para uma linha de base sucinta, porque o agente seguiu efetivamente a sua
  própria instrução. Adicionar `builtin.response_completeness` mais um `ground_truth` por linha foi o que
  expôs o ponto fraco. Escolha avaliadores que meçam aquilo que pretende melhorar.
- Nos resultados por tarefa transferidos, as justificações do avaliador não faziam referência ao elemento ao nível da tarefa
  `criteria`; por isso, não confie apenas nelas. Use `ground_truth` e avaliadores.
- O candidato que usava apenas ferramentas obteve uma pontuação inferior à da linha de base numa das execuções. Os candidatos podem ser piores.
- `apply` escreve `.agent_configs/<candidate>/`, uma pasta de `baseline_opt_<job>` e define
  `OPTIMIZATION_CANDIDATE_ID` no serviço `env` em `azure.yaml`, que é a forma como
  `load_config()` seleciona o candidato após `azd deploy <service-name>`.
- A CLI reescreve `metadata.yaml` utilizando a chave `tool_file` (singular).
- `azd ai agent init` escreveu o endpoint do projeto em `azure.yaml`; mantenha esse ficheiro fora do controlo de versões.

---

## Limpeza

As execuções do otimizador deixam recursos no projeto. Elimine-os quando terminar:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Execute-o a partir da pasta do projeto azd. `<service-name>` é a chave em `services:` em `azure.yaml`,
que pode ser diferente da do agente implementado `name:`. O azd rejeita um nome de agente que não seja também um nome de
serviço. Mantenha `--force` depois de o agente ter sido invocado: sem isso, o serviço pode devolver
HTTP 409 porque as sessões impedem a eliminação.

O agente não é a única coisa criada. Cada tarefa também regista uma **avaliação**
(`agent_optimization_eval_...`), um `opt-inline-...` **conjunto de dados**, e um `eval-data-<timestamp>`
conjunto de dados por cada execução de avaliação. Na validação desta lição, três tarefas deixaram 3 avaliações e
43 conjuntos de dados (40 execuções de avaliação). Os comandos de avaliação vêm da `azure.ai.evaluations`
extensão, e os comandos para conjuntos de dados vêm da extensão `azure.ai.dataset` separada. Ambas estão em
**Beta**, e o `microsoft.foundry` pacote não inclui nenhuma delas. Instale-as e, em seguida, elimine os
recursos restantes a partir da pasta do projeto azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

A eliminação de uma avaliação remove as respetivas execuções, mas não os conjuntos de dados, por isso elimine ambos. O prefixo `eval-data-`
também é utilizado em conjuntos de dados deixados por outros `azd ai eval` fluxos de trabalho, por exemplo na
[Lição 13](../lesson-13-agent-cicd/README.md), por isso abra um conjunto de dados e verifique as linhas e a data de criação
antes de o eliminar pelo prefixo. Não existe o comando `optimize delete` na versão 1.3.1, por isso as tarefas permanecem no
`optimize list` histórico.

---

## Resolução de problemas

| Sintoma | Causa provável | Solução |
| --- | --- | --- |
| `optimize` devolve HTTP 400 | A subscrição não está autorizada para a versão de pré-visualização | Peça acesso ao seu contacto da Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Um agente legado `eval.yaml` ou um `--config` ficheiro com uma chave `agent` de nível superior | Utilize opções, `--eval`ou um ficheiro de pedido de otimização atual. |
| `a dataset is required` / `at least one evaluator is required` | Em falta `--dataset` ou `--evaluator` | Indique ambos. |
| `optimization_model ... required` | Sem `--optimize-model` | Indique um modelo `gpt-5.1` implementado. |
| Não foi encontrada nenhuma configuração no arranque | `.agent_configs/baseline` não está implementado | Mantenha a pasta junto de `main.py` e fora de `.agentignore`. |
| Tarefa bloqueada | Problema no serviço | `azd ai agent optimize cancel <operation-id>` e tente novamente. |
| HTTP 429 | Quota partilhada do modelo | Aguarde e tente novamente; utilize menos linhas e candidatos. |

---

## Fontes

- [O que é o otimizador de agentes?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Prepare o seu agente para o otimizador](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Otimize instruções, competências, ferramentas e modelos do agente](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Crie um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Custos e utilização de tokens do otimizador de agentes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Guia de início rápido: otimizar um agente alojado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Passos seguintes

- Voltar a [Lição 3: Avaliações de agentes](../lesson-3-agent-evals/README.md) para criar avaliadores mais eficazes.
- Avançar para [Lição 12: Monitorização em produção](../lesson-12-production-monitoring/README.md) para monitorizar o agente otimizado em produção.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->