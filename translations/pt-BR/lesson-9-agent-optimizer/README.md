# Lição 9: Otimize seu agente com o Agent Optimizer (versão prévia)

Na [Lição 3](../lesson-3-agent-evals/README.md) você avaliou um agente. Agora, deixe o Microsoft
Foundry **otimizá-lo para você**. O **otimizador de agentes** executa seu agente em um pequeno conjunto de testes,
avalia as respostas, propõe configurações melhores, também as avalia e informa qual venceu.
Você analisa a opção vencedora, aplica-a e implanta novamente.

> **Versão prévia.** O otimizador de agentes e o comando `azd ai agent optimize` estão em **versão prévia**
> (O Microsoft Learn foi consultado em 10 de dezembro de 2026). Para você, isso significa que comandos, opções e saídas podem
> mudar entre versões; os
> [Termos de Uso Complementares das Versões Prévias do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> se aplicam, e talvez seja necessário permitir o uso na sua assinatura (O Learn lista um erro HTTP 400 em
> `optimize` como "assinatura não está na lista de permissões"). Fixe as versões das ferramentas e consulte novamente
> `azd ai agent optimize --help` antes de confiar em uma opção. Cada execução **faz chamadas aos seus modelos e ao seu
> agente**, e, portanto, gera custos.

> **O que foi validado neste repositório.** Executado em 10 de dezembro de 2026 com `azd` 1.40.2 e
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (opções diretas, `gpt-5.1` para ambos os
> modelos, 2 candidatos), `status`, `status --candidate`, `list`, `download`, `apply`, uma
> nova implantação, seguida da invocação da opção vencedora, e os comandos de limpeza (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Não verificado em execução real:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, nem `cancel` em um trabalho em execução
> (cancelar um trabalho concluído retorna um erro). Testes offline verificam os comandos, as opções e os arquivos de exemplo.

## Objetivos de aprendizagem

Ao final desta lição, você será capaz de:

- Explicar o que o otimizador de agentes altera (instruções, descrições de ferramentas, modelo) e o que ele
  nunca altera (seu código, a lógica das ferramentas, os tipos de parâmetros).
- Preparar um agente hospedado **para otimização** com `load_config()` e uma pasta `.agent_configs/baseline/` .
- Escrever um pequeno conjunto de dados de avaliação com critérios no nível da tarefa e executar o ciclo: linha de base, conjunto de dados,
  avaliador, objetivo, candidatos, status, aplicar ou implantar, baixar, cancelar e listar.
- Ler a tabela de resultados e decidir se o aumento na pontuação é real.
- Escolher entre **otimizar,**, **editar as instruções por conta própria** e **executar uma avaliação da Lição 3**.

---

## Pré-requisitos

1. [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) e
   [Lição 4](../lesson-4-agentdeployment/README.md) (você implantou um agente hospedado a partir do código-fonte).
2. Um projeto do Microsoft Foundry em uma região onde
   [há suporte para agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   A otimização de agentes hospedados está disponível em todas as regiões com suporte a agentes hospedados, exceto Norway East.
3. Funções: **Foundry User** no projeto (para implantar, invocar e executar otimizações). Criar um
   projeto ou uma implantação de modelo exige (Owner ou Contributor, além de uma função de atribuição de funções).
4. Uma **`gpt-5.1` implantação** no projeto. Esta lição a utiliza para o agente, o *modelo de avaliação*
   (avalia as respostas) e o *modelo de otimização* (gera candidatos). Use `gpt-5.1` o mesmo modelo para os três.
   Consulte o [cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   antes de planejar o uso de um modelo.
5. Ferramentas: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** e a extensão
   **`azure.ai.agents` 1.3.1** ; Python 3.12 ou posterior. (`azd extension install azure.ai.agents`), Python 3.12 ou posterior.
6. **Custo.** Uma execução com 8 tarefas, 1 avaliador e 2 candidatos avalia o agente em
   (1 linha de base + 2 candidatos) x 8 linhas, e o avaliador pontua cada resposta. A fórmula de estimativa do Learn
   está em [Custo e uso de tokens do Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nem a estimativa nem o valor exibido no portal são um limite de gastos. Exclua o que criar (consulte
   [Limpeza](#clean-up)).

> **Segurança em primeiro lugar.** Durante uma execução, o otimizador **chama de verdade as ferramentas do seu agente**, com as
> permissões do agente. Nunca otimize um agente cujas ferramentas gravem, enviem ou excluam algo em um
> sistema real. As ferramentas desta lição apenas leem dados fictícios armazenados na memória.

---

## 1. O que o otimizador faz (e o que não faz)

Você fornece ao otimizador uma **linha de base** (a configuração que seu agente carrega atualmente), um **conjunto de dados**
(tarefas com verificações), **avaliadores** (como pontuar) e um **objetivo**. Em seguida, ele executa um ciclo:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Ele altera | Ele não altera |
| --- | --- |
| **Instruções** (`instructions.md`) | Seu código Python, sua estrutura de trabalho ou seu adaptador de hospedagem |
| **Descrições de ferramentas** e descrições de parâmetros (`tools.json`) | Lógica das ferramentas, tipos de parâmetros, valores padrão e campos obrigatórios |
| **Habilidades** (uma `skills/` pasta; apenas agentes hospedados, não é usada nesta lição) | Seus dados, fontes de conhecimento ou infraestrutura |
| **Modelo** (somente se você fornecer outras implantações para pesquisar `--target-model`) | O conjunto de dados e os avaliadores |

Seu agente é chamado `load_config()` na inicialização. Quando não há uma execução ativa, ele retorna a linha de base; durante uma
execução, o serviço direciona o *mesmo código* para um candidato, assim você nunca precisa editar o código para testá-lo.

### Qual tipo de agente?

A visão geral do Learn informa que **agentes de prompt** são otimizados pelo portal do Foundry (na **guia Otimizar**
e que) agentes hospedados **são otimizados pela Azure Developer CLI. Esta lição usa a CLI, então o alvo é** um pequeno agente
hospedado **.**. Agentes de prompt não exigem alterações no código, e o portal mostra uma estimativa de custo
antes do envio, um bom motivo para experimentar o portal mais tarde com um agente de prompt
([Início rápido: otimizar um agente de prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Otimizar, editar manualmente ou avaliar?

| Situação | Use |
| --- | --- |
| Você ainda não sabe se o agente é bom | Primeiro, faça uma [avaliação da Lição 3](../lesson-3-agent-evals/README.md) . Otimizar sem uma linha de base confiável é desperdício de dinheiro. |
| Um erro claro (tom inadequado, uma regra ausente) | Edite as instruções por conta própria. É mais rápido e grátis. |
| Vários pontos fracos em diferentes tarefas, ou você quer testar várias reformulações e modelos de forma justa | O otimizador: ele testa cada candidato no mesmo conjunto de dados. |
| O ponto fraco está no código da ferramenta, nos dados ou na recuperação | Corrija o código ou os dados. O otimizador só altera o que o modelo lê. |
| O agente já tem uma pontuação próxima da máxima | Não há ganho a obter: o Learn considera "ruído" os ganhos inferiores a 0,03. |

---

## 2. O exemplo: um agente de integração intencionalmente fraco

`onboarding-agent/` é um pequeno agente hospedado para uma empresa fictícia (Contoso). Ele tem três
ferramentas somente de leitura (para localizar colegas, encontrar um percurso de aprendizagem e obter uma lista de verificação). Sua linha de base é fraca de propósito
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

`main.py` é toda a integração:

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

Como as instruções da linha de base dizem "dez palavras ou menos", o agente não consegue listar uma lista de verificação nem
retornar código funcional; por isso, a completude em relação aos critérios de cada tarefa `ground_truth` é baixa. Essa é a lacuna que o otimizador corrige.

### O conjunto de dados

Um conjunto de dados é um arquivo **JSONL**: com uma tarefa por linha, um identificador exclusivo `name`, um `query`e critérios opcionais no nível da tarefa
`criteria` (cada um com um `name` específico e testável `instruction`). Os avaliadores escolhidos são executados em cada
tarefa; os critérios acrescentam verificações por tarefa.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Use de 3 a 10 tarefas enquanto aprende. Inclua casos extremos, como (um tópico desconhecido ou uma solicitação fora do escopo
;)pois é nesses casos que as instruções fracas falham.

---

## 3. Exercício prático

Execute tudo a partir de `lesson-9-agent-optimizer`. Use um nome de agente **novo e exclusivo**. Os agentes do Foundry
têm nomes exclusivos dentro de um projeto; portanto, reutilizar um nome cria uma nova versão desse agente.

### Etapa 1. Crie o projeto azd e implante a linha de base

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

*Observação: a linha de base responde de forma sucinta, com dez palavras ou menos.*

> Se `init` informar que você não está conectado ou tentar clonar um modelo do GitHub, execute-o dentro de
> um repositório Git (do seu clone deste curso) e tente novamente; com `--debug` a execução funcionou para nós quando
> a chamada simples não funcionou. No nosso ambiente, isso foi uma falha intermitente de autenticação, não um comportamento documentado.

### Etapa 2. Execute o otimizador

A forma mais simples passa diretamente o conjunto de dados e os avaliadores. `builtin.task_adherence` avalia
se o agente fez o que foi pedido; `builtin.response_completeness` compara cada resposta com a
linha correspondente do `ground_truth`, o que revela uma linha de base sucinta demais.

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
| `--dataset` | Um arquivo JSONL local ou um conjunto de dados registrado como `name:version`. |
| `--evaluator` | Um avaliador interno ou personalizado. Repita a opção para adicionar mais. |
| `--eval-model` | O modelo que **avalia** as respostas. |
| `--optimize-model` | O modelo que **gera** candidatos (`gpt-5.1` neste curso). Obrigatório. |
| `--goal` | `improve_quality` (padrão) ou `reduce_cost`. |
| `--max-candidates` | Quantos candidatos gerar. Segundo o Learn, 2 levam cerca de 5 a 10 minutos; o padrão é 5. |
| `--target-model` | Outras implantações a serem pesquisadas como modelo de serviço. Use com `--goal reduce_cost`. Um modelo igual ao atual do agente é descartado. |
| `--no-wait` | Envia e retorna o ID da operação, em vez de aguardar. |

> `azd` 1.40.2 com `azure.ai.agents` 1.3.1 **rejeita o agente legado `eval.yaml`**. Se suas
> anotações antigas mencionarem isso, crie uma avaliação com `azd ai eval init` (consulte
> [Criar um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> e passe `--eval <name>`, ou use `--config` um arquivo de solicitação de otimização.

### Etapa 3. Acompanhe a execução

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uma execução com 2 candidatos e 8 tarefas leva aproximadamente de 8 a 16 minutos. Um candidato pode exibir `-`
se a busca parar antes de concluir a validação; ainda assim, a execução será bem-sucedida.

### Etapa 4. Analise um candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Etapa 5. Aplique a opção vencedora, analise as diferenças e implante novamente

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` grava o candidato em `.agent_configs/<candidate-id>/` e `azd deploy` o implanta.
`azd ai agent optimize deploy --candidate <candidate-id>` cria a versão diretamente pela
API sem tocar nos seus arquivos. O Learn recomenda `apply` e depois `deploy` para qualquer coisa além de um teste
rápido, pois assim a alteração pode ser revisada e fica no controle do código-fonte.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Etapa 6. Compare a linha de base com a versão otimizada

Invoque novamente a mesma pergunta e compare com a Etapa 1.

### Etapa 7. Gerencie as execuções

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` só funciona enquanto um trabalho está na fila ou em andamento. `download` recupera um arquivo que um candidato
declara (por exemplo, um relatório de análise de rastreamento); obtenha os caminhos em
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Leia os resultados

Execução real da validação (8 tarefas, 2 avaliadores, `--max-candidates 2`, cerca de 16 minutos):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Como interpretar:

- A pontuação é composta, de 0,0 a 1,0. O Learn considera ganhos inferiores a 0,03 como ruído. Esse ganho
  (+0.28) é grande, mas aparece em **8 tarefas**, portanto, trate-o como um sinal, não como prova.
- **Custo por tarefa** também importa. O vencedor custa cerca de 2,7 vezes mais por tarefa do que a linha de base.
- **Revise as diferenças antes de implantar.** As instruções vencedoras passaram de uma linha para cerca de 66
  e incluem nomes e respostas citados do conjunto de dados. Isso é **sobreajuste ao conjunto de teste**.
  Teste novamente o agente aplicado em tarefas que o otimizador nunca viu (um arquivo reservado ou uma avaliação da Lição 3
  de avaliação) antes de colocá-lo em produção.
- Se todos os candidatos tiverem pontuação inferior à da linha de base, não implante. Esse é um resultado válido.
- Quando a linha de base já obtém pontuação 1,0, o trabalho é interrompido antes do previsto (“todos os candidatos já obtêm
  pontuações perfeitas”). Duas execuções de validação mostraram isso: uma linha de base que já satisfaz o avaliador
  não oferece nada para o otimizador melhorar; portanto, torne o conjunto de dados mais difícil ou ignore a otimização.

Conclusões práticas da validação:

- `builtin.task_adherence` por si só obteve pontuação 1,0 para uma linha de base sucinta, pois o agente seguiu sua
  própria instrução. Adicionar `builtin.response_completeness` junto com um `ground_truth` por linha é o que
  expôs a fragilidade. Escolha avaliadores que meçam o que você deseja melhorar.
- Nos resultados baixados por tarefa, as justificativas do avaliador não mencionaram o nível da tarefa
  `criteria`; portanto, não confie apenas nelas: use `ground_truth` e avaliadores.
- Em uma execução, o candidato que usava apenas ferramentas obteve pontuação inferior à da linha de base. Os candidatos podem ser piores.
- `apply` grava `.agent_configs/<candidate>/`, uma `baseline_opt_<job>` pasta de backup e define
  `OPTIMIZATION_CANDIDATE_ID` em serviço `env` em `azure.yaml`, que é como
  `load_config()` seleciona o candidato depois de `azd deploy <service-name>`.
- A CLI reescreve `metadata.yaml` usando a chave `tool_file` (singular).
- `azd ai agent init` gravou o endpoint do seu projeto em `azure.yaml`; mantenha esse arquivo fora do controle de versão.

---

## Limpeza

As execuções do otimizador deixam recursos no seu projeto. Exclua-os quando terminar:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Execute-o na pasta do projeto azd. `<service-name>` é a chave em `services:` em `azure.yaml`,
que pode ser diferente da do agente implantado `name:`. O azd rejeita um nome de agente que também não seja um nome de
serviço. Mantenha `--force` depois que o agente tiver sido invocado: sem isso, o serviço pode responder
HTTP 409 porque as sessões impedem a exclusão.

O agente não é a única coisa criada. Cada trabalho também registra uma **avaliação**
(`agent_optimization_eval_...`), um `opt-inline-...` **conjunto de dados**, e um `eval-data-<timestamp>`
conjunto de dados para cada execução de avaliação. Na validação desta lição, três trabalhos deixaram 3 avaliações e
43 conjuntos de dados (40 execuções de avaliação). Os comandos de avaliação vêm da `azure.ai.evaluations`
extensão, e os comandos de conjunto de dados vêm da extensão `azure.ai.dataset` separada. Ambas estão em
**Beta**, e o `microsoft.foundry` pacote não inclui nenhuma delas. Instale-as e exclua os
itens restantes na pasta do projeto azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Excluir uma avaliação remove suas execuções, mas não seus conjuntos de dados; portanto, exclua ambos. O `eval-data-`
prefixo também é usado em conjuntos de dados deixados por outros `azd ai eval` fluxos de trabalho, por exemplo, na
[Lição 13](../lesson-13-agent-cicd/README.md). Portanto, abra um conjunto de dados e confira suas linhas e o horário de criação
antes de excluí-lo pelo prefixo. Não há um comando `optimize delete` na versão 1.3.1; por isso, os trabalhos permanecem no
`optimize list` histórico.

---

## Solução de problemas

| Sintoma | Causa provável | Solução |
| --- | --- | --- |
| `optimize` retorna HTTP 400 | Assinatura não autorizada para a versão prévia | Peça acesso ao seu contato da Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Um agente legado `eval.yaml` ou um arquivo `--config` com uma chave `agent` de nível superior | Use sinalizadores, `--eval`ou um arquivo de solicitação de otimização atual. |
| `a dataset is required` / `at least one evaluator is required` | Ausência de `--dataset` ou `--evaluator` | Passe ambos. |
| `optimization_model ... required` | Ausência de `--optimize-model` | Passe um modelo `gpt-5.1` implantado. |
| Nenhuma configuração encontrada na inicialização | `.agent_configs/baseline` não está implantado | Mantenha a pasta ao lado de `main.py` e fora de `.agentignore`. |
| Trabalho travado | Problema no serviço | `azd ai agent optimize cancel <operation-id>` e tente novamente. |
| HTTP 429 | Cota compartilhada do modelo | Aguarde e tente novamente; use menos linhas e candidatos. |

---

## Fontes

- [O que é o otimizador de agentes?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Prepare seu agente para o otimizador](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Otimize instruções, habilidades, ferramentas e modelos do agente](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Crie um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Custo e uso de tokens do otimizador de agentes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Início rápido: otimize um agente hospedado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Próximas etapas

- Voltar para [Lição 3: Avaliações de agentes](../lesson-3-agent-evals/README.md) para criar avaliadores mais robustos.
- Avançar para [Lição 12: Monitoramento em produção](../lesson-12-production-monitoring/README.md) para monitorar o agente otimizado em produção.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->