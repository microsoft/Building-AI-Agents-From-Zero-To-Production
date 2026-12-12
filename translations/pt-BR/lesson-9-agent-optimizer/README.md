# Lição 9: Otimize seu agente com o Agent Optimizer (prévia)

Na [Lição 3](../lesson-3-agent-evals/README.md) você mediu um agente. Agora deixe o Microsoft
Foundry **aprimorá-lo para você**. O **otimizador de agentes** executa seu agente em um pequeno conjunto de testes,
avalia as respostas, propõe configurações melhores, também as avalia e informa qual venceu.
Você analisa a vencedora, aplica-a e faz a implantação novamente.

> **Prévia.** O otimizador de agentes e o comando `azd ai agent optimize` estão em **prévia**
> (Microsoft Learn consultado em 10 de dezembro de 2026). Para você, isso significa que comandos, sinalizadores e saídas podem
> mudar entre versões, os
> [Termos de Uso Suplementares para as Versões Prévias do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> se aplicam, e talvez seja necessário permitir o uso na sua assinatura (O Learn lista um erro HTTP 400 em
> `optimize` como “assinatura não está na lista de permissões”). Fixe as versões das ferramentas e leia novamente
> `azd ai agent optimize --help` antes de confiar em um sinalizador. Cada execução **chama seus modelos e seu
> agente**, e, portanto, gera cobranças.

> **O que é validado neste repositório.** Executado ao vivo em 10 de dezembro de 2026 com `azd` 1.40.2 e
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (sinalizadores diretos, `gpt-5.1` para ambos os
> modelos, 2 candidatos), `status`, `status --candidate`, `list`, `download`, `apply`, uma
> nova implantação seguida da invocação da vencedora, além dos comandos de limpeza (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Não verificado ao vivo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, nem `cancel` em um trabalho em execução
> (cancel em um trabalho concluído retorna um erro). Testes offline verificam os comandos, os sinalizadores e os arquivos de exemplo.

## Objetivos de aprendizagem

Ao final desta lição, você será capaz de:

- Explicar o que o otimizador de agentes altera (as instruções, as descrições das ferramentas, o modelo) e o que ele
  nunca altera (seu código, a lógica das ferramentas e os tipos de parâmetros).
- Deixar um agente hospedado **pronto para otimização** com `load_config()` e uma pasta `.agent_configs/baseline/` .
- Criar um pequeno conjunto de dados de avaliação com critérios no nível da tarefa e executar o ciclo: linha de base, conjunto de dados,
  avaliador, objetivo, candidatos, status, aplicar ou implantar, baixar, cancelar e listar.
- Ler a tabela de resultados e decidir se o aumento da pontuação é real.
- Escolher entre **otimizar,**, **editar as instruções por conta própria** e **executar uma avaliação da Lição 3**.

---

## Pré-requisitos

1. [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) e
   [Lição 4](../lesson-4-agentdeployment/README.md) (você implantou um agente hospedado a partir do código-fonte).
2. Um projeto do Microsoft Foundry em uma região onde
   [há agentes hospedados disponíveis](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   A otimização de agentes hospedados está disponível em todos os locais onde há agentes hospedados, exceto Noruega Oriental.
3. Funções: **Foundry User** no projeto (para implantar, invocar e executar otimizações). A criação de um
   projeto ou de uma implantação de modelo exige mais permissões: (Owner ou Contributor mais uma função de atribuição de funções).
4. Uma **`gpt-5.1` implantação** no projeto. Esta lição a usa para o agente, o *modelo de avaliação*
   (avalia as respostas) e o *modelo de otimização* (gera candidatos). Use `gpt-5.1` para os três.
   Consulte o [cronograma de desativação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   antes de planejar o uso de um modelo.
5. Ferramentas: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** e a extensão
   **`azure.ai.agents` 1.3.1** ; Python 3.12 ou superior. (`azd extension install azure.ai.agents`)Python 3.12 ou superior.
6. **Custo.** Uma execução com 8 tarefas, 1 avaliador e 2 candidatos avalia o agente em
   (1 linha de base + 2 candidatos) x 8 linhas, e o avaliador pontua cada resposta. A fórmula de estimativa do Learn
   está em [Custo e uso de tokens do otimizador de agentes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nem a estimativa nem o valor exibido no portal limitam os gastos. Exclua o que criar; (consulte
   [Limpeza](#clean-up)).

> **Segurança em primeiro lugar.** Durante uma execução, o otimizador **chama as ferramentas do seu agente de verdade**, com as
> permissões do agente. Nunca otimize um agente cujas ferramentas gravem, enviem ou excluam dados em um
> sistema real. As ferramentas desta lição apenas leem dados fictícios mantidos na memória.

---

## 1. O que o otimizador faz (e o que não faz)

Você fornece ao otimizador uma **linha de base** (a configuração carregada pelo agente atualmente), um **conjunto de dados**
(tarefas com verificações), **avaliadores** (que definem como pontuar) e um **objetivo**. Em seguida, ele repete o ciclo:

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
| **Instruções** (`instructions.md`) | Seu código Python, framework ou adaptador de hospedagem |
| **Descrições das ferramentas** e descrições dos parâmetros (`tools.json`) | Lógica das ferramentas, tipos de parâmetros, valores padrão e campos obrigatórios |
| **Habilidades** (uma pasta `skills/` , apenas para agentes hospedados; não é usada nesta lição) | Seus dados, fontes de conhecimento ou infraestrutura |
| **Modelo** (somente se você fornecer outras implantações para pesquisar `--target-model`) | O conjunto de dados e os avaliadores |

As chamadas ao agente `load_config()` ocorrem na inicialização. Sem uma execução ativa, retorna a linha de base; durante uma
execução, o serviço direciona o *mesmo código* para um candidato, para que você nunca precise editar o código para testá-lo.

### Qual tipo de agente?

A visão geral do Learn diz que **agentes de prompt** são otimizados pelo portal do Foundry (na **guia**
Optimize) e que **agentes hospedados** são otimizados pela Azure Developer CLI. Esta lição usa a CLI, então o alvo é
um pequeno **agente hospedado**. Agentes de prompt não exigem alterações no código, e o portal exibe uma estimativa de custo
antes do envio, um bom motivo para experimentar o portal com um agente de prompt mais adiante
([Início rápido: otimizar um agente de prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Otimizar, editar manualmente ou avaliar?

| Situação | Use |
| --- | --- |
| Você ainda não sabe se o agente é bom | Uma [avaliação da Lição 3](../lesson-3-agent-evals/README.md) primeiro. Otimizar sem uma linha de base confiável desperdiça dinheiro. |
| Um erro evidente (tom inadequado, uma regra ausente) | Edite as instruções por conta própria. É mais rápido e gratuito. |
| Várias deficiências pequenas em diferentes tarefas, ou você quer testar várias reformulações e modelos de maneira justa | O otimizador: ele testa cada candidato no mesmo conjunto de dados. |
| A deficiência está no código da ferramenta, nos dados ou na recuperação | Corrija o código ou os dados. O otimizador só altera o que o modelo lê. |
| O agente já está perto da pontuação máxima | Não há nada a ganhar: segundo o Learn, ganhos inferiores a 0,03 são “ruído”. |

---

## 2. O exemplo: um agente de integração intencionalmente fraco

`onboarding-agent/` é um pequeno agente hospedado de uma empresa fictícia (Contoso). Ele tem três
ferramentas somente de leitura (para encontrar colegas, encontrar um percurso de aprendizagem e obter uma lista de verificação). Sua linha de base é fraca de propósito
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

Como as instruções da linha de base dizem “dez palavras ou menos”, o agente não consegue listar uma lista de verificação nem
retornar código funcional, então a completude em relação aos critérios de cada tarefa `ground_truth` é baixa. Essa é a lacuna que o otimizador fecha.

### O conjunto de dados

Um conjunto de dados é um arquivo **JSONL**: com uma tarefa por linha, cada uma com um `name`único, um `query`e, opcionalmente, critérios
`criteria` (cada um como um `name` além de uma instrução específica e verificável `instruction`). Os avaliadores escolhidos são executados em cada
tarefa; os critérios acrescentam verificações por tarefa.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limite o conjunto a 3 a 10 tarefas enquanto estiver aprendendo. Inclua casos extremos, como (um tópico desconhecido, uma solicitação fora do escopo
—)pois é nessas situações que instruções fracas falham.

---

## 3. Atividade prática

Execute tudo de `lesson-9-agent-optimizer`. Use um nome de agente **novo e exclusivo**. Os agentes do Foundry
têm nomes exclusivos dentro de um projeto; reutilizar um nome cria uma nova versão desse agente.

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

*Observado: a linha de base responde de forma sucinta, com dez palavras ou menos.*

> Se `init` informar que você não está conectado ou tentar clonar um modelo do GitHub, execute-o dentro de
> um repositório Git (— o clone deste curso —) e tente novamente; com `--debug` funcionou para nós quando
> a chamada simples não funcionou. Isso foi uma falha intermitente de autenticação em nosso ambiente, não um comportamento documentado.

### Etapa 2. Execute o otimizador

A forma mais simples passa diretamente o conjunto de dados e os avaliadores. `builtin.task_adherence` avalia
se o agente fez o que foi solicitado; `builtin.response_completeness` compara cada resposta com o
da linha `ground_truth`, o que revela uma linha de base sucinta demais.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Sinalizador | Significado |
| --- | --- |
| `--dataset` | Um arquivo JSONL local ou um conjunto de dados registrado, como `name:version`. |
| `--evaluator` | Um avaliador integrado ou personalizado. Repita o sinalizador para adicionar mais avaliadores. |
| `--eval-model` | O modelo que **pontua** as respostas. |
| `--optimize-model` | O modelo que **gera** candidatos (`gpt-5.1` neste curso). Obrigatório. |
| `--goal` | `improve_quality` (padrão) ou `reduce_cost`. |
| `--max-candidates` | Quantos candidatos gerar. Segundo o Learn, 2 levam cerca de 5 a 10 minutos; o padrão é 5. |
| `--target-model` | Outras implantações para pesquisar como modelo de serviço. Use-o com `--goal reduce_cost`. Um modelo igual ao modelo atual do agente é descartado. |
| `--no-wait` | Envia a solicitação e retorna o ID da operação, em vez de aguardar. |

> `azd` A versão 1.40.2 com `azure.ai.agents` 1.3.1 **rejeita o agente legado `eval.yaml`**. Se suas
> anotações antigas mencionarem isso, crie uma avaliação com `azd ai eval init` (consulte
> [Criar um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> e passe `--eval <name>`, ou use `--config` com um arquivo de solicitação de otimização.

### Etapa 3. Acompanhe a execução

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uma execução leva aproximadamente de 8 a 16 minutos para 2 candidatos em 8 tarefas. Um candidato pode exibir `-`
se a pesquisa parar antes de concluir a validação; a execução ainda será bem-sucedida.

### Etapa 4. Analise um candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Etapa 5. Aplique a vencedora, analise as diferenças e implante novamente

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` grava o candidato em `.agent_configs/<candidate-id>/` e `azd deploy` faz a implantação.
`azd ai agent optimize deploy --candidate <candidate-id>` cria a versão diretamente pela
API sem tocar nos seus arquivos. O Learn recomenda `apply` e depois `deploy` para qualquer coisa além de um teste rápido,
pois assim a alteração pode ser revisada e fica sob controle do código-fonte.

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

`cancel` só funciona enquanto um trabalho estiver na fila ou em andamento. `download` busca um arquivo que um candidato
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

- A pontuação é uma composição de 0,0 a 1,0. O Learn considera ganhos abaixo de 0,03 como ruído. Esse ganho
  (+0.28) é grande, mas está em **8 tarefas**, portanto, trate-o como um sinal, não como prova.
- **Custo por tarefa** é importante. O vencedor custa cerca de 2,7 vezes mais por tarefa que a linha de base.
- **Revise a diferença antes de implantar.** As instruções vencedoras cresceram de uma linha para cerca de 66
  e nomes e respostas citados do conjunto de dados. Isso é **sobreajuste ao seu conjunto de teste**.
  Teste novamente o agente aplicado em tarefas que o otimizador nunca viu (um arquivo separado ou uma
  avaliação) antes de lançá-lo.
- Se todos os candidatos tiverem pontuação abaixo da linha de base, não implante. Esse é um resultado válido.
- Quando a linha de base já tem pontuação 1,0, o trabalho é interrompido mais cedo (“todos os candidatos já alcançam
  pontuações perfeitas”). Duas execuções de validação mostraram isso: uma linha de base que já satisfaz o avaliador
  não dá nada para o otimizador melhorar; portanto, torne o conjunto de dados mais difícil ou não faça a otimização.

Conclusões práticas da validação:

- `builtin.task_adherence` sozinho obteve pontuação 1,0 para uma linha de base concisa, porque o agente seguiu sua
  própria instrução. Adicionar `builtin.response_completeness` mais `ground_truth` por linha foi o que
  expôs a fraqueza. Escolha avaliadores que meçam aquilo que você quer melhorar.
- Nos resultados por tarefa baixados, as justificativas do avaliador não citavam o nível da tarefa
  `criteria`; portanto, não confie apenas nelas; use `ground_truth` e avaliadores.
- O candidato que usava apenas ferramentas teve pontuação menor que a linha de base em uma execução. Os candidatos podem ser piores.
- `apply` grava `.agent_configs/<candidate>/`, uma `baseline_opt_<job>` pasta de backup e define
  `OPTIMIZATION_CANDIDATE_ID` em `env` em `azure.yaml`, que é como
  `load_config()` escolhe o candidato após `azd deploy <service-name>`.
- A CLI reescreve `metadata.yaml` usando a chave `tool_file` (no singular).
- `azd ai agent init` gravou o endpoint do seu projeto em `azure.yaml`; não inclua esse arquivo no controle de versão.

---

## Limpeza

As execuções do otimizador deixam recursos no seu projeto. Exclua-os quando terminar:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Execute-o na pasta do projeto azd. `<service-name>` é a chave em `services:` em `azure.yaml`,
que pode ser diferente da do agente implantado `name:`. O azd rejeita um nome de agente que não seja também um
nome de serviço. Mantenha `--force` depois que o agente tiver sido invocado: sem isso, o serviço pode responder com
HTTP 409, porque as sessões impedem a exclusão.

O agente não é a única coisa criada. Cada trabalho também registra uma **avaliação**
(`agent_optimization_eval_...`), um `opt-inline-...` **conjunto de dados**, e um `eval-data-<timestamp>`
conjunto de dados para cada execução de avaliação. Na validação desta lição, três trabalhos deixaram 3 avaliações e
43 conjuntos de dados (40 execuções de avaliação). Os comandos de avaliação vêm da `azure.ai.evaluations`
extensão, e os comandos de conjunto de dados vêm da extensão `azure.ai.dataset` separada. Ambas são
**Beta**, e o `microsoft.foundry` pacote não inclui nenhuma delas. Instale-as e, em seguida, exclua os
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
prefixo também é usado para conjuntos de dados deixados por outros `azd ai eval` fluxos de trabalho, por exemplo na
[Lição 13](../lesson-13-agent-cicd/README.md), então abra um conjunto de dados e confira as linhas e o horário de criação
antes de excluir pelo prefixo. Não há um `optimize delete` comando na versão 1.3.1, então os trabalhos permanecem no
`optimize list` histórico.

---

## Solução de problemas

| Sintoma | Causa provável | Solução |
| --- | --- | --- |
| `optimize` retorna HTTP 400 | Assinatura não permitida para a versão prévia | Peça acesso ao seu contato da Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Um agente legado `eval.yaml` ou um `--config` arquivo com uma chave `agent` no nível superior | Use sinalizadores, `--eval`ou um arquivo de solicitação de otimização atual. |
| `a dataset is required` / `at least one evaluator is required` | Ausência de `--dataset` ou de `--evaluator` | Informe ambos. |
| `optimization_model ... required` | Não há `--optimize-model` | Informe um `gpt-5.1` modelo implantado. |
| Nenhuma configuração encontrada na inicialização | `.agent_configs/baseline` não está implantado | Mantenha a pasta ao lado de `main.py` e fora de `.agentignore`. |
| Trabalho travado | Problema no serviço | `azd ai agent optimize cancel <operation-id>` e tente novamente. |
| HTTP 429 | Cota compartilhada do modelo | Aguarde e tente novamente; use menos linhas e candidatos. |

---

## Fontes

- [O que é o otimizador de agentes?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Prepare seu agente para o otimizador](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Otimize instruções, habilidades, ferramentas e modelos de agentes](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Crie um conjunto de dados de avaliação e avaliadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Custos e uso de tokens do otimizador de agentes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Início rápido: otimize um agente hospedado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Próximas etapas

- Voltar para [Lição 3: Avaliações de agentes](../lesson-3-agent-evals/README.md) para criar avaliadores melhores.
- Avançar para [Lição 12: Monitoramento em produção](../lesson-12-production-monitoring/README.md) para monitorar o agente otimizado em produção.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->