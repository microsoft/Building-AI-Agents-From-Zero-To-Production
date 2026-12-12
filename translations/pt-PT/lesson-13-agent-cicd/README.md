# Lição 13: Entregar agentes com CI/CD

Nas Lições 4 e 5, implementou manualmente o agente Developer Onboarding com `azd deploy`. Isso funciona para uma primeira versão. Não funciona para a décima: ninguém se lembra de que versão está ativa, ninguém volta a executar as verificações e uma alteração defeituosa ao prompt chega aos utilizadores antes de alguém a ler.

Nesta lição, vai criar um pipeline em torno do mesmo agente. Todos os pedidos pull são avaliados. Cada integração é compilada, testada, implementada em preparação, testada superficialmente e promovida para produção apenas depois de uma pessoa a aprovar. Vai obter dois fluxos de trabalho do GitHub Actions prontos a copiar, um ficheiro de testes superficiais que pode voltar a executar no seu computador, uma pequena avaliação e um procedimento de reversão.

> **Estado:** verificado a 10 de dezembro de 2026. O `azd ai eval` comando (extensão `azure.ai.evaluations` 1.0.0-beta.2) e a `microsoft/ai-agent-evals` ação do GitHub estão em **beta**, e partes das orientações do Learn sobre CI/CD para agentes alojados estão marcadas como **(pré-visualização)**. Os comandos e os resultados podem mudar. As páginas do Learn estão listadas em [Fontes](#sources).

> **O que foi validado:** os testes offline em `tests/test_agent_cicd.py` e `actionlint` verificam ambos os modelos de fluxo de trabalho. Os comandos executados pelos fluxos de trabalho foram reproduzidos manualmente num projeto descartável do Microsoft Foundry com azd 1.40.2 e `azure.ai.agents` 1.3.1. **Não foi executada nenhuma execução de fluxo de trabalho alojada no GitHub e `azd pipeline config` não foi executado.** A lista completa está em [O que foi validado](#what-is-validated).

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar de que forma a entrega de um agente difere da entrega de uma aplicação normal.
- Configurar o início de sessão sem palavra-passe entre o GitHub e o Azure (OIDC)e saber exatamente o que `azd pipeline config` cria.
- Impedir a integração de pedidos pull que não atinjam a taxa de aprovação da avaliação com `azd ai eval`.
- Implementar em preparação, testar superficialmente e promover para produção mediante aprovação, sem enviar tráfego para uma versão não testada.
- Reverter apontando o ponto final para uma versão comprovadamente funcional.
- Manter o pipeline económico, seguro para pedidos pull de forks e protegido contra ataques à cadeia de fornecimento.

## Pré-requisitos

| Precisa de | Motivo |
| --- | --- |
| O agente alojado da Lição 4, implementado pelo menos uma vez | O pipeline implementa `lesson-4-agentdeployment/hosted-agent`. |
| [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) | O controlo reutiliza a ideia de avaliadores pontuados por um juiz. |
| Um repositório do GitHub que possa administrar, com ambientes | Os ambientes contêm as aprovações e as variáveis por fase. No plano GitHub Free, os ambientes só estão disponíveis para repositórios públicos. |
| Azure Developer CLI (`azd`) 1.40.2 ou posterior | Os modelos fixam a versão 1.40.2. |
| A `azure.ai.agents` extensão (1.3.1) | Instale-a com `azd extension install azure.ai.agents --version 1.3.1`. |
| A `azure.ai.evaluations` extensão (**beta**, 1.0.0-beta.2) | Instale-a com `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. O pacote da `microsoft.foundry` extensão não a inclui, pelo que tem de a instalar explicitamente. |
| Python 3.13 | Os testes do agente da Lição 4 são executados no CI com a versão 3.13. |
| GitHub CLI (`gh`) | Define variáveis e verifica as referências fixas das ações. |
| `jq` e `yq` (opcional) | Reproduza os passos do fluxo de trabalho no seu computador. Os modelos utilizam as cópias já disponíveis nos executores alojados no GitHub. |
| Permissão para criar um registo de aplicações do Microsoft Entra e atribuir funções no projeto do Foundry | O OIDC precisa de uma identidade para o pipeline. Peça ajuda a um administrador se não a puder criar. |

Os modelos leem o nome da implementação do modelo a partir da `MODEL_DEPLOYMENT` variável, e o curso utiliza `gpt-5.1` para o chat e para o juiz de avaliação. Os modelos são retirados de serviço segundo um calendário publicado, por isso consulte o [calendário de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de escolher uma implementação para um pipeline que será executado durante meses.

## Como a entrega de agentes difere da entrega de aplicações

Um pipeline de agentes tem as mesmas fases que qualquer outro: compilar, testar, implementar, lançar. O que muda é aquilo que cada fase pode garantir.

| Aspeto | Pipeline de aplicação normal | Pipeline de agentes |
| --- | --- | --- |
| O que significa um teste aprovado | A mesma entrada, a mesma saída. Confirma-se a igualdade. | O mesmo pedido obtém uma formulação diferente de cada vez. **Os casos de teste superficial** usam correspondências parciais, flexíveis e sem distinção entre maiúsculas e minúsculas, para comprovar que o agente está operacional e dentro do âmbito. Uma **avaliação** avalia a qualidade: um modelo juiz classifica as respostas num conjunto de dados, e o controlo baseia-se numa taxa de aprovação, não em «tudo verde». |
| O que muda sem uma integração | Quase nada: as dependências estão bloqueadas. | As versões da implementação do modelo (são retiradas de serviço, as quotas mudam), assim como os pontos finais das ferramentas e os conteúdos dos armazenamentos vetoriais. A mesma integração pode comportar-se de forma diferente na semana seguinte, por isso execute também verificações segundo um calendário ([Lição 12](../lesson-12-production-monitoring/README.md)). |
| Implementar versus lançar | A implementação é o lançamento. | `azd deploy` cria uma nova versão de agente imutável **versão**. O ponto final do agente disponibiliza a versão mais recente, salvo se fixar uma versão específica. O lançamento é uma alteração de encaminhamento, por isso fixe primeiro a versão de produção. |
| Reversão | Volte a implementar a compilação antiga. | Aponte o ponto final para uma versão anterior. As versões permanecem até serem eliminadas e os números de versão nunca são reutilizados. |
| Identidades | Uma identidade de implementação. | A identidade do pipeline implementa. A identidade própria de cada agente chama os modelos e as ferramentas durante a execução. Atribua a cada uma apenas as funções de que precisa. |
| Ambientes | Muitas vezes, uma aplicação com várias ranhuras. | O Learn recomenda um projeto do Foundry por ambiente. |
| Custo de uma execução de teste | Minutos de CPU. | Também tokens de modelo. Uma avaliação de cinco linhas utilizou cerca de 10 a 12 mil tokens do juiz e demorou cerca de um minuto na reprodução desta lição. |

## O que inclui esta lição

| Percurso | O que é |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Enviar para `main`: compilar e testar, implementar em preparação, testar superficialmente e, em seguida, promover para produção após uma aprovação. |
| `workflows/evaluate-agent.yml` | Controlo de pedidos pull: verificações offline para todos e uma avaliação em direto para pedidos pull do mesmo repositório. |
| `smoke-cases.json` | Cinco casos de teste superficial reproduzíveis, no formato utilizado pelo fluxo de trabalho de testes superficiais do curso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | A definição da avaliação e o conjunto de dados de cinco linhas. |
| `evals/evidence.jq` | Cria o artefacto de evidências a partir de uma lista de permissões, para que as respostas do agente nunca saiam da execução. |
| `rollback.md` | O procedimento de reversão. |

Os fluxos de trabalho estão nesta pasta, não em `.github/workflows/`, pelo que nunca são executados no repositório do curso. Copie-os para o seu próprio repositório para os utilizar ([passo 5](#step-5-copy-and-adapt-the-templates)).

## Visão geral do pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Controlo | Local | O pipeline é interrompido quando |
| --- | --- | --- |
| Testes unitários | `build-test`, `offline-checks` | um teste do agente falha ou o agente não tem testes. |
| `azd ai agent doctor --local-only` | `build-test` | A definição do projeto ou os ficheiros de empacotamento estão danificados. Não é necessário iniciar sessão no Azure. |
| Casos de teste superficial | `deploy-staging`, `promote-production` | uma versão implementada não responde ou excede o âmbito da função. |
| Taxa de aprovação da avaliação | `live-eval` | menos de 80 por cento das linhas são aprovadas. |
| Aprovação do ambiente | `evaluation`, `production` | um revisor obrigatório ainda não aprovou. |
| Verificação da versão disponibilizada | `promote-production` | o ponto final não disponibiliza a versão que acabou de promover. |

## Passo 1: Executar as verificações no seu computador

Execute o que o trabalho de `build-test` executa, para que um pipeline com falhas nunca o apanhe de surpresa.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Em seguida, execute a verificação offline do projeto. Não precisa de iniciar sessão: valores de marcador de posição são utilizados em vez do projeto do Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

O comando termina com o código 0 quando pelo menos uma verificação é aprovada e nenhuma falha, com o código 1 quando qualquer verificação falha e com o código 2 quando todas são ignoradas. `azd env new` define o novo ambiente como predefinido, por isso, quando terminar, elimine a pasta `.azure/offline` e execute `azd env select <your-environment>` para voltar ao seu ambiente.

## Passo 2: Reproduzir os casos de teste superficial

`smoke-cases.json` tem o mesmo formato que o ficheiro utilizado pelo fluxo de trabalho de testes superficiais do curso. Cada caso envia um pedido ao ponto final Responses do agente e verifica a resposta:

| Asserção | Significado |
| --- | --- |
| `status` | O estado HTTP tem de corresponder. |
| `contains_any` | Tem de aparecer pelo menos uma das palavras. |
| `contains_all` | Têm de aparecer todas as palavras. |
| `contains_none` | Não pode aparecer nenhuma das palavras. |

A correspondência não distingue maiúsculas de minúsculas, pelo que tolera que o agente formule a resposta de outra maneira. `save_response_id_as` e `use_previous_response_id` encadeiam duas interações, que é a forma como `threading-turn-2` verifica se o agente se lembra do que disse.

Mantenha os casos de teste superficial poucos e económicos. Comprovam que o agente está operacional e dentro do âmbito. A avaliação avalia a qualidade.

O pipeline executa estes casos com a `JFolberth/ai-smoketest` ação. Pode executar o mesmo script de teste, fixado na mesma confirmação, a partir do seu computador. Primeiro, implemente o agente e leia a versão que criou:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

O resultado de `show` inclui IDs, por isso leia apenas os campos de que precisa: `name`, `version` e `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Substitua `--agent-version 1` pela versão `show` indicada. Omita a opção para testar a versão disponibilizada pelo ponto final. Defina `FOUNDRY_PROJECT_ENDPOINT` como `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Elimine `smoke-tests.py` quando terminar. É uma cópia transferida, não faz parte da lição.

## Passo 3: Permitir que o GitHub inicie sessão no Azure sem um segredo

OpenID Connect (OIDC) permite que um fluxo de trabalho troque um token GitHub de curta duração por um token Azure. Não armazena qualquer palavra-passe. O Azure confia numa **credencial federada** que indica que os tokens deste repositório, com este assunto, podem atuar como esta aplicação. A `azure/login` ação efetua a troca. `azd config set auth.useAzCliAuth true` Em seguida, faz com que o azd reutilize essa sessão da CLI do Azure.

Há duas formas de criar a identidade:

| | `azd pipeline config` | Manual (portal ou `az`) |
| --- | --- | --- |
| Esforço | Um comando interativo. | Mais passos. |
| Funções | Atribui por predefinição as funções Colaborador e Administrador do Acesso de Utilizadores. `--principal-role` permite alterar as funções. | Atribui as funções indicadas pelo Learn: **Utilizador do Foundry** e **Colaborador** no projeto do Foundry. |
| Credenciais federadas | Apenas assuntos de ramificação e de pedido pull. | Uma por cada assunto utilizado, incluindo ambientes. |
| Variáveis | Escreve variáveis do repositório. | Escreve-as manualmente. |
| Adequado para | Aprendizagem numa subscrição de sandbox. | Subscrições partilhadas e de produção. |

### O que `azd pipeline config` faz

`azd pipeline config` é interativo. Não pode ser executado com `--no-prompt`, mesmo quando o azd ativa automaticamente o modo sem pedidos durante o CI. Como altera o seu inquilino, esta lição não **o** executou. A descrição abaixo baseia-se na ajuda do comando e no código-fonte do azd 1.40.2.

```bash
azd pipeline config
```

O comando:

1. Cria ou reutiliza (`--principal-id`, `--principal-name`)um registo de aplicações do Microsoft Entra e um principal de serviço.
2. Atribui-lhe funções. Por predefinição, são as funções Colaborador e Administrador do Acesso de Utilizadores na sua subscrição, o que excede largamente as necessidades de um pipeline de implementação.
3. Adiciona credenciais federadas com o emissor `https://token.actions.githubusercontent.com` e o público `api://AzureADTokenExchange`. Os assuntos são `repo:<owner>/<repo>:pull_request`, a sua ramificação atual e `main`.
4. Define as **variáveis**, do repositório, não segredos: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` e `AZURE_CLIENT_ID`. Estes IDs não são credenciais. Os segredos só vêm de `pipeline.secrets` em `azure.yaml`.
5. Adiciona um ficheiro `.github/workflows/azure-dev.yml` inicial quando o repositório ainda não tem nenhum. Não tem referências fixas e inclui um `id-token: write`de nível superior, por isso utilize os modelos desta lição.

Não **cria** credenciais federadas para ambientes do GitHub. Se utilizou uma versão mais antiga do azd e os parâmetros Bicep ou Terraform contiverem aspas, barras invertidas ou quebras de linha, volte a executá-lo depois de atualizar para o azd 1.40.2, porque esta versão alterou a forma como esses valores são armazenados (consulte as notas de lançamento em [Fontes](#sources)).

Não utilize `--auth-type client-credentials` para este pipeline. Cria um segredo de longa duração, precisamente aquilo que o OIDC evita.

### Adicione as credenciais do ambiente

Uma tarefa que declara `environment:` obtém o assunto OIDC `repo:<owner>/<repo>:environment:<name>`. Cada um dos três ambientes nos modelos precisa da sua própria credencial federada:

| Tarefa | Ambiente | Assunto |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Guarde isto como `credential-production.json`, e depois repita para os outros dois, com o respetivo nome e assunto. Este passo não foi executado para a lição:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Em seguida, atribua à identidade as funções que o Learn indica para a implementação de código, **Utilizador do Foundry** e **Colaborador**, no projeto do Foundry de destino. Atribua a função ao âmbito do projeto, não da subscrição. As implementações de contentores precisam de funções adicionais do Azure Container Registry. Utilize um projeto do Foundry separado e, idealmente, uma identidade separada para produção.

## Passo 4: Criar os ambientes e as variáveis

Crie os ambientes em **Definições** > **Ambientes**:

| Ambiente | Utilizado por | Proteção |
| --- | --- | --- |
| `evaluation` | A avaliação em direto do pedido de pull | Revisores obrigatórios. Um pedido de pull do mesmo repositório pode editar o ficheiro do fluxo de trabalho, pelo que esta aprovação é o controlo que impede que código não revisto aceda ao Azure. |
| `staging` | Implementar em preparação | Ramos de implementação: `main` apenas. |
| `production` | Promover para produção | Revisores obrigatórios (até seis), **Impedir a auto-revisão**, ramos de implementação: `main` apenas. |

A `environment:` determina as variáveis e os segredos de que ambiente são lidos, e os segredos do ambiente só ficam disponíveis para uma tarefa depois de as respetivas aprovações serem concedidas. É por isso que os modelos leem os valores do Foundry de cada ambiente. A única exceção é `AGENT_EVAL_ENABLED`: a `live-eval` da tarefa `if:` é avaliado **do repositório** variável.

Adicione estas variáveis a **cada** ambiente, com os valores próprios desse ambiente. Utilize `gh variable set` ou a página de definições:

| Nome | Valor |
| --- | --- |
| `AZURE_CLIENT_ID` | O identificador de aplicação do registo de aplicações (cliente) . |
| `AZURE_TENANT_ID` | O ID do inquilino do Entra. |
| `AZURE_SUBSCRIPTION_ID` | A subscrição que contém o projeto do Foundry. |
| `AZURE_LOCATION` | A região do projeto, por exemplo `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | O ID de recurso do Azure do projeto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | O nome da implementação do modelo nesse projeto, por exemplo `gpt-5.1`. |
| `VECTOR_STORE_ID` | O arquivo vetorial que o agente da Lição 4 pesquisa. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Em seguida, ative a avaliação em direto. Está desativada até definir esta variável do repositório:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Segredos ou variáveis?

| Valor | Armazenar como | Motivo |
| --- | --- | --- |
| IDs de cliente, inquilino e subscrição | Variável (ou um segredo do ambiente, se for essa a preferência da sua organização) | Identificam a identidade. Não são credenciais: é o assunto da credencial federada que determina quem pode iniciar sessão. Os modelos leem `secrets.X || vars.X`, pelo que qualquer uma das opções funciona. |
| Ponto final do Foundry, ID do projeto, nome do modelo | Variável | Configuração. |
| Palavras-passe, chaves, segredos de cliente | Em lado nenhum. | O OIDC elimina-os. Se adicionar algum, guarde-o como segredo do ambiente e nunca o imprima. |

## Passo 5: Copiar e adaptar os modelos

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Altere estes elementos antes de fazer push:

| Localização | O quê |
| --- | --- |
| `env:` no início de cada ficheiro | `AGENT_DIR`, `SERVICE` (o nome do serviço em `azure.yaml`), `SMOKE_CASES`, e as versões fixadas. |
| `paths:` filtros | Os filtros não conseguem ler `env`, por isso altere também os caminhos literais. |
| `PASS_RATE`, `MAX_ROWS` | O limiar do controlo e o limite de tamanho do conjunto de dados em `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` e o seu próprio conjunto de dados. |

Todas as ações nos modelos estão fixadas a um SHA de confirmação completo, com a versão num comentário no fim. Verifique por si próprio qualquer fixação. O comando imprime a confirmação para a qual a etiqueta aponta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para `actions/checkout` em `v7.0.1` imprime `3d3c42e5aac5ba805825da76410c181273ba90b1`, o valor nos modelos.

## Como funciona o fluxo de trabalho de implementação

`deploy-hosted-agent.yml` é executado quando há um push para `main` que altere o agente, os casos de teste rápido ou o fluxo de trabalho, e quando é acionado a pedido. Os `permissions` de nível superior estão vazios. Cada tarefa pede apenas o que precisa e apenas as duas tarefas de implementação recebem `id-token: write`.

### Compilar e testar

`build-test` não tem acesso ao Azure. Instala as dependências do agente, executa os respetivos testes unitários (e falha se não houver nenhum, porque um pipeline sem testes não controla nada), valida `smoke-cases.json` com `jq`e, em seguida, executa `azd ai agent doctor --local-only` com valores de marcador de posição.

### Implementar em preparação

`deploy-staging` é executada no `staging` ambiente, uma de cada vez (`cancel-in-progress: false`, pelo que uma execução mais recente aguarda em vez de interromper uma implementação a meio). Inicia sessão com OIDC e, em seguida:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` é executada num executor novo, pelo que o fluxo de trabalho define todos os valores de que o agente `azure.yaml` precisa: o inquilino, o ponto final e o ID do projeto, a implementação do modelo e o arquivo vetorial. O fluxo de trabalho grava a saída de `show` num ficheiro em `$RUNNER_TEMP` e imprime apenas a versão e o estado. O estado tem de ser `active`. Em seguida, os casos de teste rápido são executados exatamente nessa versão.

Antes da implementação, o fluxo de trabalho garante que `azure.yaml` está listado no `.agentignore`do agente. O azd empacota `azure.yaml` com o código, a menos que o exclua, e a tarefa de produção edita `azure.yaml` na área de trabalho do executor. Sem a exclusão, uma alteração de encaminhamento modificaria o pacote e criaria uma versão nova.

### Promover para produção

`promote-production` aguarda a aprovação de um revisor. Um revisor pode aprovar horas depois do push, pelo que a tarefa começa com uma verificação: se `main` tiver uma confirmação mais recente do que aquela que esta execução compilou, a tarefa é interrompida. Aprove a execução mais recente. Em seguida:

1. **Localizar a versão que está a ser servida em produção.** Um executor novo não tem estado do azd para o agente, pelo que a tarefa consulta a API REST do Foundry para saber que versão o ponto final está a servir. Uma resposta 404 significa que se trata da primeira versão.
2. **Fixar a produção nessa versão.** O ponto final segue a versão mais recente, a menos que um seletor de versão indique o contrário, e `azd deploy` aplica o seletor em `azure.yaml`. Por isso, a tarefa grava uma regra de 100 por cento para a versão atual em `azure.yaml`, executa depois `azd ai agent endpoint update "$SERVICE" --force --no-prompt` e verifica o resultado com `azd ai agent endpoint show "$SERVICE" -o json`. Não é criada nenhuma versão nova.
3. **Implementar a versão candidata.** `azd deploy --no-prompt` cria a versão nova. A produção continua a servir a versão fixada.
4. **Testar a versão candidata** através de uma sessão fixada numa versão. Uma sessão fixada mantém-se na versão candidata enquanto a respetiva computação está em execução. Após o tempo limite de inatividade (15 minutos por predefinição) retoma na versão do ponto final.
5. **Promover.** Grave uma regra de 100 por cento para a versão candidata e execute `endpoint update` novamente.
6. **Verificar.** Um novo pedido sem sessão tem de receber uma resposta da versão promovida. A resposta indica-a em `agent_reference.version`.
7. **Voltar a executar o teste rápido como os clientes a veem**, sem uma versão.
8. **Reverter em caso de falha.** Se algum passo após a promoção falhar, a tarefa volta a fixar a versão anterior. Nunca elimina a versão candidata. Consulte [rollback.md](rollback.md).

Há três detalhes importantes, e a repetição desta lição observou cada um deles:

- O seletor é literal. O azd não expande `${VAR}` dentro de `agentEndpoint`, pelo que a tarefa edita o ficheiro na área de trabalho do executor. A edição nunca é confirmada.
- O seletor aceita uma regra a 100 por cento. Uma divisão em duas regras foi rejeitada com HTTP 400, pelo que os modelos encaminham todo o tráfego para uma única versão.
- A primeira versão não pode ser sujeita a controlo. Não há nenhuma versão para fixar e o seletor predefinido serve a versão mais recente. A aprovação e o teste rápido em preparação continuam a protegê-la.

## Passo 6: Controlar os pedidos de pull com uma avaliação

`evaluate-agent.yml` tem duas tarefas.

**`offline-checks`** é executada para todos os pedidos de pull, incluindo os provenientes de forks. Executa os testes do agente, valida os casos de teste rápido, verifica se a definição da avaliação tem um destino de agente e pelo menos um avaliador, e falha se o conjunto de dados estiver vazio, tiver uma linha sem `query`, ou tiver mais de `MAX_ROWS` linhas. Não consome tokens.

**`live-eval`** é executada apenas quando todas estas condições se verificam: a variável do repositório `AGENT_EVAL_ENABLED` está `true`, o pedido de pull provém do mesmo repositório, não é um rascunho e o autor não é o Dependabot. Os pedidos de pull de forks e do Dependabot não recebem segredos nem um token OIDC, pelo que nunca chegam a esta tarefa. A tarefa:

1. Implementa o código do pedido de pull como um **agente temporário** com o nome `<agent>-pr<number>-<run id>`, atribuindo ao serviço um nome novo na cópia de `azure.yaml`do executor. Cada pedido de pull testa o seu próprio código e nunca toca no agente real.
2. Executa testes rápidos no agente temporário. Cinco pedidos de baixo custo comprovam que a implementação funciona antes de a avaliação consumir tokens de juiz.
3. Regista a avaliação com um nome exclusivo da execução, inicia-a e aguarda:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Cria um artefacto de **evidências** com `evals/evidence.jq`, escreve uma tabela de resumo na tarefa e falha a verificação se o controlo falhar.
5. Sempre, mesmo em caso de falha ou cancelamento, elimina a avaliação e o agente temporário:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Como funciona a taxa de aprovação

`--fail-on "pass-rate=0.8"` divide o número de linhas aprovadas pelo total de linhas. As linhas com falhas, erros ou ignoradas contam todas contra a execução, pelo que uma linha avariada custa tanto como uma resposta errada.

A definição em `evals/azure.eval.yaml` utiliza o avaliador incorporado `builtin.relevance` , que atribui uma pontuação de 1 a 5 a cada resposta. Uma linha é aprovada quando a respetiva pontuação atinge o limiar do avaliador, que é 3, a menos que defina `initializationParameters.threshold`. A repetição confirmou que é respeitado um limiar por avaliador. O modelo de avaliação é obtido de `MODEL_DEPLOYMENT`, pelo que a execução não precisa de outra implementação.

Dois detalhes consumiram tempo na repetição:

- **Mapear a resposta para `{{sample.output_text}}`.** O mapeamento predefinido envia `sample.output_items`, o que gera um erro nas linhas em que o agente chamou a ferramenta MCP alojada. As linhas com erros contam contra a taxa de aprovação.
- **Utilizar o nome da avaliação, não o respetivo ID, na primeira execução.** `azd ai eval run start` precisa de `--eval <name>` e de `--path`. O `create` de um executor novo cria sempre um novo grupo de avaliação, e é por isso que cada execução tem o seu próprio nome e o elimina.

### Códigos de saída

O Learn diz que o comando termina com o código 1 em caso de incumprimento de qualidade e de falha operacional. Na repetição, o azd 1.40.2 com `azure.ai.evaluations` 1.0.0-beta.2 terminou com **2** em caso de incumprimento de qualidade e **1** em caso de erro operacional. O fluxo de trabalho trata qualquer código de saída diferente de zero como uma falha, pelo que não depende dessa diferença. Os seus próprios scripts devem fazer o mesmo.

### O que as evidências contêm

A exportação em bruto contém todas as respostas do agente, um link para um relatório e um nome de utilizador, pelo que o fluxo de trabalho nunca a carrega. `evals/evidence.jq` copia apenas uma lista de permissões: as definições do gate, o estado e as contagens da execução, a utilização de tokens e, para cada linha, a consulta, a versão do agente, o avaliador, a pontuação, o limiar, o rótulo e uma justificação do avaliador limitada a 300 caracteres. A justificação pode citar algumas palavras da resposta, por isso trate o artefacto como sensível. É mantido durante 14 dias. Os ficheiros em bruto são eliminados na etapa de limpeza.

### Execute o gate por sua conta

Antes de confiar na CI, execute o gate no agente implementado. `evals/azure.eval.yaml` destinos `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Obtenha `<run-id>` da saída `run start` Passe o código de saída do gate para `--arg gate_exit`. `export.json` contém todas as respostas e um link para um relatório, pelo que está excluído do Git. Elimine-o quando terminar. No PowerShell, substitua `"$FOUNDRY_PROJECT_ENDPOINT"` por `$env:FOUNDRY_PROJECT_ENDPOINT` e use `cd lesson-13-agent-cicd\evals`.

### Alternativas (Beta)

Learn também descreve a `microsoft/ai-agent-evals` Ação do GitHub (`v3-beta`), que recebe os IDs dos agentes como `name:version`. Está em **Beta**, é uma etiqueta móvel, e esta lição não a executou. Se a adotar, fixe-a a um commit revisto, como qualquer outra ação aqui.

### Uma nota sobre a API Evals

O SDK de Python da OpenAI apresenta um aviso de que a API Evals da plataforma OpenAI foi descontinuada, com data de encerramento a 30 de novembro de 2026. As execuções de avaliação desta lição ainda foram bem-sucedidas a 10 de dezembro de 2026, e as páginas Learn para `azd ai eval` e a Ação do GitHub, consultadas nesse dia, não mencionam a descontinuação. Esta lição utiliza `azd ai eval`, o método documentado pelo Learn para pipelines. Volte a consultar as páginas Learn em [Fontes](#sources) antes de se basear nele, e esteja atento a alterações.

## Proteção de branches

Proteja `main` em **Definições** > **Branches** (ou um conjunto de regras):

- Exija um pedido de pull antes da integração e exija aprovação dos Code Owners. Adicione uma `CODEOWNERS` entrada para `.github/workflows/` para que as alterações aos fluxos de trabalho exijam uma revisão das pessoas responsáveis pelo pipeline.
- Exija as verificações de estado **Verificações offline** e **Avaliar o agente do pedido de pull**.
- Exija que os branches estejam atualizados antes da integração.
- Impeça os envios forçados e as eliminações.

Um trabalho obrigatório que é **ignorado** é indicado como `Success` e não impede a integração. É assim que os pedidos de pull de forks, os pedidos de pull em rascunho e os casos em que `AGENT_EVAL_ENABLED` não está definido passam pelo gate ativo. Para contribuições de forks, reveja a alteração e, em seguida, envie o branch para o seu repositório, para que o pedido de pull tenha origem no mesmo repositório e execute o gate. Considere a ausência de `AGENT_EVAL_ENABLED` como um gate desativado, não como um gate aprovado.

## Controlo de custos

| Medida | Como os modelos a utilizam |
| --- | --- |
| Filtros de caminho | Ambos os fluxos de trabalho só são executados quando o agente, a avaliação, os casos de teste rápidos ou o ficheiro do fluxo de trabalho são alterados. |
| Simultaneidade | A avaliação cancela uma execução anterior do mesmo pedido de pull. Em contrapartida, os trabalhos de implementação ficam em fila, para que uma implementação nunca seja interrompida a meio. |
| Regras de exclusão | Os pedidos de pull em rascunho, os pedidos de pull de forks e os pedidos de pull do Dependabot nunca iniciam o trabalho ativo. |
| Um interruptor | O trabalho ativo permanece desativado até que `AGENT_EVAL_ENABLED` esteja `true`. |
| Um limite de linhas | `MAX_ROWS` (25) faz falhar o trabalho offline antes de gastar tokens. |
| Conjuntos de dados pequenos | Uma avaliação de cinco linhas utilizou cerca de 10 a 12 mil tokens do avaliador e demorou 50 a 75 segundos. |

As chamadas ao avaliador contam para a quota de tokens por minuto da implementação, pelo que dois pedidos de pull a serem avaliados em simultâneo podem receber um erro HTTP 429 numa implementação pequena. Se isso acontecer, utilize uma implementação separada para a CI. Se um executor parar antes da etapa de limpeza, o agente temporário e a avaliação ficam por eliminar. Ocasionalmente, procure e elimine os que sobrarem: os agentes têm o nome `<agent>-pr<number>-<run id>`, as avaliações `pr<number>-<run id>-<attempt>`. Eliminar uma avaliação não elimina o conjunto de dados que leu: depois de repetir os comandos desta lição, os conjuntos de dados com o nome `eval-data-<timestamp>` cujas linhas correspondiam a `evals/dataset.jsonl` continuavam no projeto, pelo que também deve procurar e eliminar esses (consulte [Limpeza](#clean-up)). Não volte a executar gates de pedidos de pull segundo um agendamento. A avaliação contínua da produção é [Lição 12](../lesson-12-production-monitoring/README.md).

## Reversão

`rollback.md` é o manual de operações. Em resumo: uma reversão é uma alteração de encaminhamento, não uma nova implementação. Fixe o ponto final à última versão funcional com `azd ai agent endpoint update`e, em seguida, verifique que versão responde. Não elimine a versão com problemas à pressa. O Learn é explícito: eliminar não é reverter.

## Reforce o pipeline

| Prática | Motivo |
| --- | --- |
| Fixe cada ação a um SHA de commit completo, com a versão num comentário no final | As etiquetas mudam. Uma etiqueta comprometida é executada no seu pipeline com as suas permissões. |
| Permita que o Dependabot atualize as referências fixas | Consulte o excerto abaixo. Atualiza o SHA e o comentário em conjunto. |
| Ative a política do repositório que exige SHAs de commit completos para as ações | Assim, a plataforma rejeita uma ação sem SHA fixo, em vez de depender da revisão. |
| `permissions: {}` no topo e, em seguida, por trabalho | Um trabalho não recebe nada que não tenha solicitado. `id-token: write` só aparece nos trabalhos que iniciam sessão no Azure. |
| `persist-credentials: false` no checkout | O token do trabalho não fica no repositório extraído. |
| Nunca utilize `pull_request_target` com código do pedido de pull | É executado com segredos. Estes modelos utilizam `pull_request`. |
| Nunca coloque `${{ github.event.* }}` texto dentro de `run:` | Os títulos e nomes de branch não fidedignos tornam-se código de shell. Passe-os através de `env:`. |
| Não apresente `azd env get-values` nem a saída em bruto de `azd ai agent show` saída | Incluem IDs e pontos finais. Apresente apenas os dois campos de que precisa. |
| Mantenha os IDs fora dos blocos `env:` de etapas que não pode ocultar | O GitHub apresenta os valores de `env:` de uma etapa no início do respetivo registo, pelo que os modelos passam os IDs de execução através de ficheiros em `$RUNNER_TEMP`. |
| Reveja as alterações a `.github/workflows/` através dos Code Owners | Um pedido de pull do mesmo repositório pode editar o fluxo de trabalho que obtém acesso ao Azure. O `evaluation` processo de aprovação do ambiente é o segundo controlo. |

O Dependabot só lê fluxos de trabalho em `.github/workflows/`, por isso, copie primeiro os modelos. Guarde isto como `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Resolução de problemas

| Sintoma | Causa | Solução |
| --- | --- | --- |
| `azure/login` falha com `AADSTS70021`, sem registo de identidade federada correspondente | O assunto OIDC do trabalho não tem uma credencial federada. Os trabalhos com `environment:` utilizam um assunto de ambiente, e `azd pipeline config` não cria esses assuntos. | Adicione uma credencial para `repo:<owner>/<repo>:environment:<name>` ([etapa 3](#add-the-environment-credentials)). |
| `azure/login` não consegue obter um token de ID | O trabalho não tem a permissão `id-token: write`. | Adicione a permissão apenas a esse trabalho. |
| `azd deploy` ou `azd ai agent delete` falha com um erro de autorização (normalmente HTTP 403) | A identidade não tem a função Foundry User nem Contributor no projeto. | Atribua ambas as funções ao nível do projeto. |
| `azd ai agent show` falha num ambiente azd novo | `show` lê valores que `azd deploy` escreve no ambiente azd, e um executor novo ainda não tem nenhum valor. | Execute `show` depois de `azd deploy` no mesmo trabalho. `azd ai agent endpoint show` funciona num ambiente novo. |
| `azd ai agent doctor` (sem `--local-only`) falha em **Os agentes alojados estão ativos** | O agente ainda não foi implementado nesse projeto. | Execute `azd deploy`. O pipeline só utiliza `--local-only` antes da implementação. |
| «Pare se tiver sido integrado um commit mais recente» | Aprovou ou voltou a executar uma execução mais antiga. | Aprove a execução mais recente. Uma reversão consiste em voltar a fixar a versão, não em voltar a executar ([rollback.md](rollback.md)). |
| Um caso de teste rápido falha em `contains_any` | Ou existe uma regressão real ou a formulação mudou. | Leia a resposta no registo do trabalho e execute o mesmo caso no seu computador ([etapa 2](#step-2-replay-the-smoke-cases)), depois corrija as instruções ou alargue os termos. |
| A avaliação tem `errored` linhas | O mapeamento de respostas predefinido gera erros nas linhas de chamadas a ferramentas. | Mapeie `response` para `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` falha | A primeira execução precisa do nome da avaliação e `--path`. | Passe o nome, tal como faz o fluxo de trabalho. |
| A etapa do gate termina com o código 2 | Uma violação de qualidade (consulte [Códigos de saída](#exit-codes)). | Leia a tabela de resumo do trabalho e, em seguida, corrija o agente ou o limiar. |
| `azd ai eval` avisa que não foi possível ler o estado da extensão | `delete` foi executado fora de um projeto azd. O aviso não tem consequências. | Ignore-o. Confirme que a avaliação foi eliminada. |
| A avaliação recebe um erro HTTP 429 | A quota da implementação do avaliador esgotou-se. | Aguarde e volte a executar, aumente a quota ou utilize uma implementação separada para a CI. |
| Erro «No tests/test_*.py» | O agente não tem testes unitários. | Adicione testes. Um pipeline sem testes não controla nada. |
| Agentes que sobraram com o nome `<agent>-pr<number>-<run id>` | A etapa de limpeza não foi executada. | Elimine-os no portal do Foundry. |

## Limpeza

Se criou um pipeline real para praticar, remova o que criou:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

O primeiro comando elimina o agente que o serviço `dev-onboarding` em `azure.yaml` descreve, com todas as respetivas versões. Execute-o na pasta do agente: o azd procura o nome do serviço em `azure.yaml`, pelo que rejeita um nome de agente diferente do nome do serviço. Adicione `--version <number>` para eliminar uma versão. `azd ai eval delete` remove a avaliação e as respetivas execuções, mas não o conjunto de dados lido. Os conjuntos de dados com o nome `eval-data-<timestamp>` cujas linhas correspondam ao seu `evals/dataset.jsonl` permanecem no projeto, por isso, enumere-os e elimine-os também. Os comandos para conjuntos de dados são fornecidos pela extensão Beta separada `azure.ai.dataset` e a [Lição 9](../lesson-9-agent-optimizer/README.md#clean-up) mostra como a instalar, quais são os comandos e por que razão deve verificar as linhas de um conjunto de dados antes de o eliminar com base no respetivo prefixo. Em seguida, elimine os ambientes em **Definições** > **Ambientes** e a variável `AGENT_EVAL_ENABLED` , e remova os fluxos de trabalho copiados. Ao eliminar o registo da aplicação, são removidas as respetivas credenciais federadas.

## O que foi validado

Verificado a 10 de dezembro de 2026 com azd 1.40.2, `azure.ai.agents` 1.3.1 e `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Executar em produção** num projeto Microsoft Foundry descartável, executando manualmente, com uma identidade de programador, os comandos utilizados pelos fluxos de trabalho:

- Adotar a `azure.yaml` da Lição 4 numa pasta temporária com `azd ai agent init --template`e, em seguida, `azd deploy --no-prompt`.
- Os cinco casos de teste rápido (5 em 5 passaram), tanto através do script de execução em [Etapa 2](#step-2-replay-the-smoke-cases) como através do pedido simples em [`rollback.md`](rollback.md), em bash e PowerShell.
- Fixar o ponto final a uma versão, implementar uma nova versão, promovê-la, verificar a versão servida através de `agent_reference.version`, reverter e `azd ai agent delete --version`.
- A `.agentignore` alteração: o próprio `.agentignore`, `azd package` da Lição 4 coloca `azure.yaml` no pacote de código. Com `azure.yaml` excluído, alterar o seletor de versão e executar `azd deploy --no-prompt` novamente não criou nenhuma versão nova.
- O gate de avaliação: `create`, `run start`, `run show --wait --fail-on`, `run output export`, e `delete`, incluindo o filtro de evidências, um limiar por avaliador e os códigos de saída.
- O fluxo de trabalho de agente temporário por pedido de pull, com limpeza.
- `azd ai agent doctor --local-only` (7 aprovados, 0 falhados, 8 ignorados).

**Verificado offline:** `tests/test_agent_cicd.py` analisa ambos os fluxos de trabalho e verifica os pins, as permissões, os acionadores, os casos de teste de fumo, os ficheiros de avaliação, o filtro de evidências e os comandos e sinalizadores neste README. `actionlint` A versão 1.7.12, com o ShellCheck, não assinalou problemas em nenhum dos modelos.

**Não executado:**

- Uma execução de fluxo de trabalho alojada no GitHub, pelo que não foram testadas as aprovações de ambiente, a autenticação OIDC a partir de um executor, o comportamento da concorrência enquanto uma tarefa aguarda aprovação e o carregamento de artefactos.
- `azd pipeline config` e `az ad app federated-credential create`. As respetivas descrições provêm do texto de ajuda e do código-fonte do azd.
- A `microsoft/ai-agent-evals` ação.
- O conjunto mínimo de funções do Azure. A reprodução utilizou uma identidade de programador.
- Se a eliminação de um agente também remove a respetiva identidade de agente do Entra.
- Projetos de preparação e produção separados. A reprodução utilizou um único projeto para ambas as fases.

## Fontes

- [Configurar CI/CD para agentes alojados com a CLI do Azure Developer](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pré-visualização)
- [Configurar CI/CD para um agente alojado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Como executar uma avaliação numa GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pré-visualização)
- [Executar avaliações de agentes com a CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pré-visualização)
- [Descrição geral da extensão de avaliações do Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promover agentes alojados para produção com a CLI do Azure Developer](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gerir agentes alojados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo de vida do desenvolvimento de agentes no Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agentes alojados no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autenticar no Azure a partir do GitHub Actions através do OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorar o suporte do Azure Developer CLI para CI/e CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notas de versão do azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Sobre o reforço da segurança com OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gerir ambientes para implementação](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referência de utilização segura](https://docs.github.com/en/actions/reference/security/secure-use)
- [Manter as suas ações atualizadas com o Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Utilizar condições para controlar a execução de tarefas](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) e [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Próximos passos

- Monitorize o agente após o lançamento: [Lição 12: monitorização em produção](../lesson-12-production-monitoring/README.md).
- Melhore o agente com base nos respetivos rastos antes do próximo lançamento: [Lição 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Execute tarefas agendadas no seu agente: [Lição 10: rotinas](../lesson-10-routines/README.md).
- Dê memória e competências ao agente: [Lição 14: memória e competências](../lesson-14-memory-and-skills/README.md).
- Reveja a própria implementação: [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->