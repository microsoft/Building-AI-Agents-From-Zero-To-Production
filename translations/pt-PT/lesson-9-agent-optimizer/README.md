# Lição 9: Otimize o seu agente com o Agent Optimizer (pré-visualização)

Na [Lição 3](../lesson-3-agent-evals/README.md) mediu um agente. Agora, deixa o Microsoft
Foundry **melhorá-lo por si**. O **otimizador de agentes** executa o seu agente num pequeno conjunto de testes,
avalia as respostas, propõe configurações melhores, também as avalia e indica qual venceu.
Analisa a vencedora, aplica-a e volta a implementá-la.

> **Pré-visualização.** O otimizador de agentes e o `azd ai agent optimize` comando estão em **pré-visualização**
> (Microsoft Learn consultado a 10 de dezembro de 2026). Para si, isso significa que os comandos, as opções e os resultados podem
> mudar entre versões; aplicam-se os
> [Termos de Utilização Suplementares das Pré-visualizações do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> e a sua subscrição poderá ter de ser autorizada para tal (Learn indica um erro HTTP 400 em
> `optimize` como «subscrição não incluída na lista de permissões»). Fixe as versões das ferramentas e volte a ler
> `azd ai agent optimize --help` antes de confiar numa opção. Cada execução **chama os seus modelos e o seu
> agente**, e, por isso, gera custos.

> **O que foi validado neste repositório.** Executado em direto a 10 de dezembro de 2026 com `azd` 1.40.2 e
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (opções diretas, `gpt-5.1` para ambos os
> modelos, 2 candidatos), `status`, `status --candidate`, `list`, `download`, `apply`, um
> novo deploy e invocação do vencedor, e comandos de limpeza (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Não verificado em direto:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, nem `cancel` num trabalho em execução
> (cancel numa tarefa concluída devolve um erro). Os testes offline verificam os comandos, as opções e os ficheiros de exemplo.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar o que o otimizador de agentes altera (instruções, descrições de ferramentas, modelo) e o que
  nunca altera (o seu código, a lógica das ferramentas, os tipos de parâmetros).
- Preparar um agente alojado **para otimização** com `load_config()` e uma `.agent_configs/baseline/` pasta.
- Escrever um pequeno conjunto de dados de avaliação com critérios ao nível da tarefa e executar o ciclo: baseline, conjunto de dados,
  avaliador, objetivo, candidatos, estado, aplicar ou implementar, transferir, cancelar e listar.
- Ler a tabela de resultados e decidir se o aumento da pontuação é real.
- Escolher entre **otimizar**, **editar as instruções por si** e **executar uma avaliação da Lição 3**.

---

## Pré-requisitos

1. [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) e
   [Lição 4](../lesson-4-agentdeployment/README.md) (implementou um agente alojado a partir do código-fonte).
2. Um projeto Microsoft Foundry numa região onde
   [os agentes alojados estão disponíveis](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   A otimização de agentes alojados está disponível em todas as regiões onde estes estão disponíveis, exceto Noruega Leste.
3. Funções: **Utilizador do Foundry** no projeto (para implementar, invocar e executar otimizações)Criar um
   projeto ou uma implementação de modelo requer mais permissões: (Proprietário ou Contribuidor e uma função de atribuição de funções).
4. Uma **`gpt-5.1` implementação** no projeto. Esta lição utiliza-a para o agente, o *modelo de avaliação*
   (avalia as respostas) e o *modelo de otimização* (escreve candidatos). Utilize `gpt-5.1` para os três.
   Consulte o [calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   antes de planear com base num modelo.
5. Ferramentas: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** e a
   **`azure.ai.agents` 1.3.1** extensão (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Custo.** Uma execução com 8 tarefas, 1 avaliador e 2 candidatos avalia o agente em
   (1 baseline + 2 candidatos) x 8 linhas, e o avaliador pontua todas as respostas. A fórmula de estimativa do Learn
   está em [Custo e utilização de tokens do otimizador de agentes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nem a estimativa nem o valor apresentado no portal são um limite de gastos. Elimine o que criar (consulte
   [Limpeza](#clean-up)).

> **Segurança em primeiro lugar.** Durante uma execução, o otimizador **invoca realmente as ferramentas do seu agente**, com as
> permissões do agente. Nunca otimize um agente cujas ferramentas escrevam, enviem ou eliminem algo num
> sistema real. As ferramentas desta lição apenas leem dados fictícios em memória.

---

## 1. O que o otimizador faz (e não faz)

Fornece ao otimizador um **baseline** (a configuração que o agente carrega atualmente), um **conjunto de dados**
(tarefas com verificações), **avaliadores** (como pontuar) e um **objetivo**. Em seguida, executa um ciclo:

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
| **Instruções** (`instructions.md`) | O seu código Python, a framework ou o adaptador de alojamento |
| **Descrições das ferramentas** e descrições dos parâmetros (`tools.json`) | Lógica das ferramentas, tipos de parâmetros, valores predefinidos e campos obrigatórios |
| **Competências** (uma `skills/` pasta, apenas agentes alojados; não utilizada nesta lição) | Os seus dados, fontes de conhecimento ou infraestrutura |
| **Modelo** (apenas se lhe fornecer outras implementações para pesquisar `--target-model`) | O conjunto de dados e os avaliadores |

O seu agente chama `load_config()` no arranque. Sem uma execução ativa, devolve o baseline; durante uma
execução, o serviço aponta o *mesmo código* para um candidato, pelo que nunca edita o código para experimentar um.

### Que tipo de agente?

A descrição geral do Learn diz que os **agentes de prompt** são otimizados no portal do Foundry (no separador **Otimizar**
,) e os **agentes alojados** um pequeno
um pequeno **agente alojado**. Os agentes de prompt não requerem alterações de código e o portal apresenta uma estimativa de custos
antes de submeter, uma boa razão para experimentar mais tarde o portal com um agente de prompt
([Início rápido: otimizar um agente de prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Otimizar, editar manualmente ou avaliar?

| Situação | Utilize |
| --- | --- |
| Ainda não sabe se o agente é bom | Uma [avaliação da Lição 3](../lesson-3-agent-evals/README.md) primeiro. Otimizar sem um baseline fiável é desperdiçar dinheiro. |
| Um erro evidente (tom incorreto, uma regra em falta) | Edite as instruções por si. É mais rápido e gratuito. |
| Muitas pequenas fragilidades em várias tarefas, ou pretende experimentar várias reformulações e modelos de forma justa | O otimizador: testa cada candidato com o mesmo conjunto de dados. |
| A fragilidade está no código da ferramenta, nos dados ou na recuperação | Corrija o código ou os dados. O otimizador só altera o que o modelo lê. |
| O agente já tem uma pontuação quase máxima | Não há nada a ganhar: o Learn considera «ruído» ganhos inferiores a 0,03. |

---

## 2. O exemplo: um agente de integração deliberadamente fraco

`onboarding-agent/` é um pequeno agente alojado de uma empresa fictícia (Contoso). Tem três
ferramentas só de leitura (localizar colegas, localizar um percurso de aprendizagem, obter uma lista de verificação). O seu baseline é fraco de
propósito, para que o otimizador tenha algo para corrigir:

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

Como as instruções do baseline dizem «dez palavras ou menos», o agente não consegue listar uma lista de verificação nem
devolver código funcional, pelo que a completude em relação aos critérios de cada tarefa `ground_truth` é baixa. Essa é a lacuna que o otimizador colmata.

### O conjunto de dados

Um conjunto de dados é **JSONL**: uma tarefa por linha com um `name`exclusivo, um `query`e, opcionalmente, critérios ao nível da tarefa
`criteria` (cada um um `name` mais um critério específico e testável `instruction`). Os avaliadores escolhidos são executados em cada
tarefa; os critérios acrescentam verificações por tarefa.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limite-o a 3 a 10 tarefas enquanto aprende. Inclua casos extremos (um tópico desconhecido, um pedido fora do âmbito
pedido), porque é aí que as instruções fracas falham.

---

## 3. Prática

Execute tudo a partir de `lesson-9-agent-optimizer`. Utilize um **nome de agente novo e exclusivo**. Os agentes do Foundry
são exclusivos por nome dentro de um projeto, por isso reutilizar um nome cria uma nova versão desse agente.

### Passo 1. Criar o projeto azd e implementar o baseline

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

*Observado: o baseline responde de forma sucinta, com dez palavras ou menos.*

> Se `init` indicar que não tem sessão iniciada ou tentar clonar um modelo do GitHub, execute-o dentro de
> um repositório git (o seu clone deste curso) e tente novamente; com `--debug` funcionou para nós quando
> a chamada simples não funcionou. A autenticação foi instável no nosso ambiente; não se trata de um comportamento documentado.

### Passo 2. Executar o otimizador

A forma mais simples passa diretamente o conjunto de dados e os avaliadores. `builtin.task_adherence` avalia
se o agente fez o que lhe foi pedido; `builtin.response_completeness` compara cada resposta com os
da linha `ground_truth`, o que evidencia um baseline demasiado sucinto.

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
| `--dataset` | Um ficheiro JSONL local ou um conjunto de dados registado, como `name:version`. |
| `--evaluator` | Um avaliador incorporado ou personalizado. Repita a opção para adicionar mais. |
| `--eval-model` | O modelo que **avalia** as respostas. |
| `--optimize-model` | O modelo que **escreve** candidatos (`gpt-5.1` neste curso). Obrigatório. |
| `--goal` | `improve_quality` (predefinido) ou `reduce_cost`. |
| `--max-candidates` | Número de candidatos a gerar. Segundo o Learn, 2 demoram cerca de 5 a 10 minutos; o valor predefinido é 5. |
| `--target-model` | Outras implementações a pesquisar como modelo de serviço. Utilize com `--goal reduce_cost`. É removido um modelo igual ao modelo atual do agente. |
| `--no-wait` | Submete e devolve o ID da operação em vez de aguardar. |

> `azd` 1.40.2 com `azure.ai.agents` 1.3.1 **rejeita o agente legado `eval.yaml`**. Se as suas
> notas antigas o mencionarem, crie uma avaliação com `azd ai eval init` (consulte
> [Criar um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> e passe `--eval <name>`, ou utilize `--config` com um ficheiro de pedido de otimização.

### Passo 3. Acompanhar a execução

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uma execução demora aproximadamente 8 a 16 minutos para 2 candidatos em 8 tarefas. Um candidato pode apresentar `-`
se a pesquisa parar antes de concluir a validação; a execução continua a ser bem-sucedida.

### Passo 4. Rever um candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Passo 5. Aplicar o vencedor, rever as diferenças e voltar a implementar

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` grava o candidato em `.agent_configs/<candidate-id>/` e `azd deploy` implementa-o.
`azd ai agent optimize deploy --candidate <candidate-id>` cria a versão diretamente através da
API sem tocar nos seus ficheiros. O Learn recomenda `apply` e depois `deploy` para tudo o que vá além de um
teste, porque assim a alteração pode ser revista e fica no controlo de versões.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Passo 6. Comparar o baseline e a versão otimizada

Invoque novamente a mesma pergunta e compare com o Passo 1.

### Passo 7. Gerir execuções

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` só funciona enquanto uma tarefa está na fila ou em curso. `download` obtém um ficheiro que um candidato
declara (por exemplo, um relatório de análise de rastreios); obtenha os caminhos através de
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Ler os resultados

Execução real da validação (8 tarefas, 2 avaliadores, `--max-candidates 2`, cerca de 16 minutos):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Como interpretar:

- A pontuação é um valor composto entre 0,0 e 1,0. O Learn considera ganhos inferiores a 0,03 como ruído. Este ganho
  (+0.28) é significativo, mas diz respeito a **8 tarefas**, por isso, encare-o como um indício, não como prova.
- **Custo por tarefa** é importante. O vencedor custa cerca de 2,7 vezes mais por tarefa do que a linha de base.
- **Reveja as diferenças antes de implementar.** As instruções vencedoras passaram de uma linha para cerca de 66
  e incluíram nomes citados e respostas retirados do conjunto de dados. Isso é **sobreajustamento ao seu conjunto de teste**.
  Volte a testar o agente aplicado em tarefas que o otimizador nunca viu (um ficheiro reservado ou uma avaliação da Lição 3
  de avaliação) antes de o disponibilizar.
- Se todos os candidatos obtiverem uma pontuação inferior à da linha de base, não os implemente. Esse é um resultado válido.
- Quando a linha de base já obtém 1,0, o trabalho é interrompido mais cedo («todos os candidatos já obtêm
  pontuações perfeitas»). Duas execuções de validação demonstraram-no: uma linha de base que já satisfaz o avaliador
  não dá ao otimizador nada para melhorar; por isso, torne o conjunto de dados mais difícil ou não faça a otimização.

Conclusões práticas da validação:

- `builtin.task_adherence` por si só obteve 1,0 com uma linha de base sucinta, porque o agente seguiu a sua
  própria instrução. Adicionar `builtin.response_completeness` mais `ground_truth` por linha foi o que
  expôs a fragilidade. Escolha avaliadores que meçam aquilo que pretende melhorar.
- Nos resultados descarregados por tarefa, as justificações do avaliador não mencionaram o nível da tarefa
  `criteria`, por isso, não confie apenas nelas; use `ground_truth` e avaliadores.
- O candidato que usava apenas ferramentas obteve uma pontuação inferior à da linha de base numa das execuções. Os candidatos podem ser piores.
- `apply` escreve `.agent_configs/<candidate>/`, uma pasta de `baseline_opt_<job>` cópia de segurança e define
  `OPTIMIZATION_CANDIDATE_ID` em `env` do serviço `azure.yaml`, que é a forma como
  `load_config()` escolhe o candidato depois de `azd deploy <service-name>`.
- A CLI reescreve `metadata.yaml` usando a chave `tool_file` (no singular).
- `azd ai agent init` escreveu o ponto final do seu projeto em `azure.yaml`; mantenha esse ficheiro fora do controlo de versões.

---

## Limpeza

As execuções do otimizador deixam recursos no seu projeto. Elimine-os quando terminar:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Execute-o a partir da pasta do projeto azd. `<service-name>` é a chave em `services:` em `azure.yaml`,
que pode ser diferente do `name:`. O azd rejeita um nome de agente que não seja também um
nome de serviço. Mantenha `--force` depois de o agente ter sido invocado: sem este valor, o serviço pode responder com
HTTP 409, porque as sessões impedem a eliminação.

O agente não é o único recurso criado. Cada tarefa também regista uma **avaliação**
(`agent_optimization_eval_...`), um `opt-inline-...` **conjunto de dados**, e um `eval-data-<timestamp>`
conjunto de dados por cada execução de avaliação. Na validação desta lição, três tarefas deixaram 3 avaliações e
43 conjuntos de dados (40 execuções de avaliação). Os comandos de avaliação são fornecidos pela `azure.ai.evaluations`
extensão e os comandos de conjuntos de dados pela extensão `azure.ai.dataset` separada. Ambas estão em
**Beta**, e o `microsoft.foundry` pacote não inclui nenhuma delas. Instale-as e, em seguida, elimine os
recursos restantes da pasta do projeto azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

A eliminação de uma avaliação remove as respetivas execuções, mas não os conjuntos de dados; por isso, elimine ambos. O `eval-data-`
prefixo também é utilizado em conjuntos de dados deixados por outros `azd ai eval` fluxos de trabalho, por exemplo na
[Lição 13](../lesson-13-agent-cicd/README.md), por isso, abra um conjunto de dados e verifique as respetivas linhas e a data de criação
antes de o eliminar pelo prefixo. Não existe um comando `optimize delete` na versão 1.3.1, pelo que as tarefas permanecem no
`optimize list` histórico.

---

## Resolução de problemas

| Sintoma | Causa provável | Solução |
| --- | --- | --- |
| `optimize` devolve HTTP 400 | A subscrição não é permitida para a pré-visualização | Peça acesso ao seu contacto da Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Um agente legado `eval.yaml` ou um ficheiro `--config` com uma chave `agent` de nível superior | Utilize sinalizadores, `--eval`ou um ficheiro de pedido de otimização atual. |
| `a dataset is required` / `at least one evaluator is required` | Em falta `--dataset` ou `--evaluator` | Indique ambos. |
| `optimization_model ... required` | Não existe `--optimize-model` | Indique um modelo `gpt-5.1` implementado. |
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
- [Guia de introdução: otimize um agente alojado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Passos seguintes

- Voltar a [Lição 3: Avaliações de agentes](../lesson-3-agent-evals/README.md) para criar avaliadores mais eficazes.
- Avançar para [Lição 12: Monitorização em produção](../lesson-12-production-monitoring/README.md) para acompanhar o agente otimizado em produção.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->