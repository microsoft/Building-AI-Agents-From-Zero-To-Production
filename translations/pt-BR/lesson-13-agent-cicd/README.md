# Lição 13: Entregue agentes com CI/CD

Nas Lições 4 e 5, você implantou manualmente o agente de integração de novos desenvolvedores com `azd deploy`. Isso funciona para uma primeira versão. Não funciona para a décima: ninguém se lembra de qual versão está em produção, ninguém executa as verificações novamente, e uma alteração ruim no prompt chega aos usuários antes que alguém a revise.

Nesta lição, você cria um pipeline para o mesmo agente. Cada pull request é avaliado. Cada merge é compilado, testado, implantado em staging, submetido a testes de fumaça e promovido à produção somente depois que uma pessoa o aprova. Você terá dois workflows do GitHub Actions prontos para copiar, um arquivo de teste de fumaça que pode ser executado novamente no seu laptop, uma pequena avaliação e um runbook de reversão.

> **Status:** verificado em 10 de dezembro de 2026. O `azd ai eval` comando (extensão `azure.ai.evaluations` 1.0.0-beta.2) e a `microsoft/ai-agent-evals` ação do GitHub estão em **beta**, e partes das orientações de CI/CD do Learn para agentes hospedados estão marcadas como **(prévia)**. Os comandos e a saída podem mudar. As páginas do Learn estão listadas em [Fontes](#sources).

> **O que foi validado:** os testes offline em `tests/test_agent_cicd.py` e `actionlint` verificam os dois modelos de workflow. Os comandos executados pelos workflows foram reproduzidos manualmente em um projeto descartável do Microsoft Foundry com azd 1.40.2 e `azure.ai.agents` 1.3.1. **Nenhuma execução de workflow hospedada pelo GitHub foi realizada, e `azd pipeline config` não foi executado.** A lista completa está em [O que foi validado](#what-is-validated).

## Objetivos de aprendizagem

Ao final desta lição, você poderá:

- Explicar como a entrega de um agente difere da entrega de um aplicativo comum.
- Configurar a autenticação sem senha entre GitHub e Azure (OIDC), e saber exatamente o que `azd pipeline config` cria.
- Impedir o merge de pull requests se a taxa de aprovação da avaliação não atingir o limite usando `azd ai eval`.
- Implantar em staging, executar um teste de fumaça e promover à produção mediante aprovação, sem enviar tráfego para uma versão não testada.
- Reverter apontando o endpoint para uma versão comprovadamente boa.
- Manter o pipeline econômico, seguro para pull requests de forks e protegido contra ataques à cadeia de suprimentos.

## Pré-requisitos

| Você precisa de | Por quê |
| --- | --- |
| O agente hospedado da Lição 4, implantado pelo menos uma vez | O pipeline implanta `lesson-4-agentdeployment/hosted-agent`. |
| [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) | A barreira reutiliza a ideia de avaliadores pontuados por um juiz. |
| Um repositório do GitHub que você possa administrar, com ambientes | Os ambientes armazenam as aprovações e as variáveis por etapa. No plano GitHub Free, os ambientes estão disponíveis apenas para repositórios públicos. |
| Azure Developer CLI (`azd`) 1.40.2 ou posterior | Os modelos fixam a versão 1.40.2. |
| A `azure.ai.agents` extensão (1.3.1) | Instale com `azd extension install azure.ai.agents --version 1.3.1`. |
| A `azure.ai.evaluations` extensão (**beta**, 1.0.0-beta.2) | Instale com `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. O pacote da `microsoft.foundry` extensão não a inclui, então instale-a explicitamente. |
| Python 3.13 | Os testes do agente da Lição 4 são executados no Python 3.13 na CI. |
| GitHub CLI (`gh`) | Define variáveis e verifica as referências fixas das ações. |
| `jq` e `yq` (opcional) | Reproduza as etapas do workflow na sua máquina. Os modelos usam as cópias já disponíveis nos executores hospedados pelo GitHub. |
| Permissão para criar um registro de aplicativo do Microsoft Entra e atribuir funções no projeto do Foundry | O OIDC precisa de uma identidade para o pipeline. Peça ajuda a um administrador se você não puder criá-la. |

Os modelos leem o nome da implantação do modelo da variável `MODEL_DEPLOYMENT` , e o curso usa `gpt-5.1` para chat e para o juiz da avaliação. Os modelos são desativados de acordo com um cronograma publicado, então consulte o [cronograma de desativação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de escolher uma implantação para um pipeline que será executado por meses.

## Como a entrega de agentes difere da entrega de aplicativos

Um pipeline de agente tem as mesmas etapas que qualquer outro: compilação, teste, implantação e lançamento. O que muda é o que cada etapa pode garantir.

| Aspecto | Pipeline de aplicativo comum | Pipeline de agente |
| --- | --- | --- |
| O que significa um teste aprovado | Mesma entrada, mesma saída. Você verifica a igualdade. | O mesmo prompt gera uma formulação diferente a cada vez. **Casos de fumaça** verificam substrings flexíveis, sem distinguir maiúsculas de minúsculas, para comprovar que o agente está ativo e dentro do escopo. Uma **avaliação** pontua a qualidade: um modelo juiz avalia as respostas em um conjunto de dados, e o critério é uma taxa de aprovação, não "tudo verde". |
| O que muda sem um commit | Quase nada: as dependências estão fixadas. | As versões de implantação do modelo (são desativadas, a cota muda), assim como os endpoints das ferramentas e o conteúdo do armazenamento vetorial. O mesmo commit pode se comportar de maneira diferente na semana seguinte, então também execute verificações periodicamente ([Lição 12](../lesson-12-production-monitoring/README.md)). |
| Implantação versus lançamento | A implantação é o lançamento. | `azd deploy` cria uma nova versão imutável do agente **versão**. O endpoint do agente atende à versão mais recente, a menos que você fixe uma versão específica. Lançar é uma alteração de roteamento, então primeiro fixe a versão de produção. |
| Reversão | Reimplante a compilação anterior. | Aponte o endpoint para uma versão anterior. As versões permanecem até serem excluídas, e os números de versão nunca são reutilizados. |
| Identidades | Uma identidade de implantação. | A identidade do pipeline faz a implantação. A identidade própria de cada agente chama modelos e ferramentas durante a execução. Conceda a cada uma apenas as funções necessárias. |
| Ambientes | Muitas vezes, um aplicativo com vários slots. | O Learn recomenda um projeto do Foundry por ambiente. |
| Custo de uma execução de teste | Minutos de CPU. | Também há tokens de modelo. Uma avaliação de cinco linhas usou cerca de 10 a 12 mil tokens do juiz e levou aproximadamente um minuto na reprodução desta lição. |

## O que esta lição contém

| Caminho | O que é |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push para `main`: compila e testa, implanta em staging, executa um teste de fumaça e, depois de uma aprovação, promove à produção. |
| `workflows/evaluate-agent.yml` | Barreira de pull request: verificações offline para todos e uma avaliação ativa para pull requests do mesmo repositório. |
| `smoke-cases.json` | Cinco casos de fumaça reproduzíveis, no formato usado pelo workflow de fumaça do curso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | A definição da avaliação e seu conjunto de dados de cinco linhas. |
| `evals/evidence.jq` | Cria o artefato de evidências a partir de uma lista de permissões, para que as respostas do agente nunca saiam da execução. |
| `rollback.md` | O runbook de reversão. |

Os workflows ficam nesta pasta, não em `.github/workflows/`, portanto nunca são executados no repositório do curso. Copie-os para o seu próprio repositório para usá-los ([etapa 5](#step-5-copy-and-adapt-the-templates)).

## Visão geral do pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Barreira | Onde | O pipeline é interrompido quando |
| --- | --- | --- |
| Testes unitários | `build-test`, `offline-checks` | Um teste do agente falha ou o agente não tem testes. |
| `azd ai agent doctor --local-only` | `build-test` | A definição do projeto ou os arquivos de empacotamento estão com problemas. Não é necessário entrar no Azure. |
| Casos de fumaça | `deploy-staging`, `promote-production` | Uma versão implantada não responde ou sai do seu escopo. |
| Taxa de aprovação da avaliação | `live-eval` | Menos de 80% das linhas são aprovadas. |
| Aprovação do ambiente | `evaluation`, `production` | Um revisor obrigatório ainda não aprovou. |
| Verificação da versão atendida | `promote-production` | O endpoint não atende à versão que você acabou de promover. |

## Etapa 1: execute as verificações na sua máquina

Execute o que o job `build-test` executa, para que um pipeline com falha não pegue você de surpresa.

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

Em seguida, execute a verificação offline do projeto. Ela não exige autenticação: valores de espaço reservado substituem os do projeto do Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

O comando termina com 0 quando pelo menos uma verificação é aprovada e nenhuma falha, com 1 quando qualquer verificação falha e com 2 quando todas são ignoradas. `azd env new` define o novo ambiente como padrão; portanto, ao terminar, exclua a pasta `.azure/offline` e execute `azd env select <your-environment>` para voltar ao seu próprio ambiente.

## Etapa 2: reproduza os casos de fumaça

`smoke-cases.json` tem o mesmo formato do arquivo usado pelo workflow de fumaça do curso. Cada caso envia um prompt ao endpoint Responses do agente e verifica a resposta:

| Verificação | Significado |
| --- | --- |
| `status` | O status HTTP deve corresponder. |
| `contains_any` | Pelo menos uma das palavras deve aparecer. |
| `contains_all` | Todas as palavras devem aparecer. |
| `contains_none` | Nenhuma das palavras pode aparecer. |

A correspondência não diferencia maiúsculas de minúsculas, então tolera que o agente reformule uma resposta. `save_response_id_as` e `use_previous_response_id` encadeiam dois turnos, que é como `threading-turn-2` verifica se o agente se lembra do que você disse.

Mantenha os casos de fumaça poucos e baratos. Eles comprovam que o agente está ativo e dentro do escopo. A avaliação julga a qualidade.

O pipeline executa esses casos com a ação `JFolberth/ai-smoketest` . Você pode executar o mesmo script de execução, fixado no mesmo commit, no seu laptop. Primeiro, implante o agente e leia a versão que ele criou:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

A `show` saída inclui IDs, então leia apenas os campos necessários: `name`, `version` e `status`.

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

Substitua `--agent-version 1` pela versão `show` informada. Deixe a opção de fora para testar a versão atendida pelo endpoint. Defina `FOUNDRY_PROJECT_ENDPOINT` como `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Exclua `smoke-tests.py` quando terminar. É uma cópia baixada, não faz parte da lição.

## Etapa 3: permita que o GitHub entre no Azure sem um segredo

OpenID Connect (OIDC) permite que um workflow troque um token de curta duração do GitHub por um token do Azure. Você não armazena uma senha. O Azure confia em uma **credencial federada** que especifica: tokens deste repositório, com este assunto, podem atuar como este aplicativo. A `azure/login` ação realiza a troca. `azd config set auth.useAzCliAuth true` Em seguida, faz o azd reutilizar essa sessão da CLI do Azure.

Há duas maneiras de criar a identidade:

| | `azd pipeline config` | Manual (portal ou `az`) |
| --- | --- | --- |
| Esforço | Um comando interativo. | Mais etapas. |
| Funções | Concede Contributor e User Access Administrator por padrão. `--principal-role` define as funções. | Você concede as funções listadas pelo Learn: **Foundry User** e **Contributor** no projeto do Foundry. |
| Credenciais federadas | Somente assuntos de branches e pull requests. | Uma para cada assunto usado, inclusive ambientes. |
| Variáveis | Grava variáveis do repositório. | Você as grava. |
| Indicado para | Aprender em uma assinatura de sandbox. | Assinaturas compartilhadas e de produção. |

### O que `azd pipeline config` faz

`azd pipeline config` é interativo. Ele não pode ser executado com `--no-prompt`, mesmo quando o próprio azd ativa o modo sem prompts na CI. Como ele altera seu locatário, esta lição **não** o executou. A descrição abaixo vem da ajuda do comando e do código-fonte do azd 1.40.2.

```bash
azd pipeline config
```

O comando:

1. Cria ou reutiliza (`--principal-id`, `--principal-name`), um registro de aplicativo e uma entidade de serviço do Microsoft Entra.
2. Atribui funções a ele. Por padrão, são Contributor e User Access Administrator na sua assinatura, muito mais do que um pipeline de implantação precisa.
3. Adiciona credenciais federadas com o emissor `https://token.actions.githubusercontent.com` e o público `api://AzureADTokenExchange`. Os assuntos são `repo:<owner>/<repo>:pull_request`, sua branch atual e `main`.
4. Define variáveis do **repositório**, não segredos: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` e `AZURE_CLIENT_ID`. Esses IDs não são credenciais. Os segredos vêm somente de `pipeline.secrets` em `azure.yaml`.
5. Adiciona um `.github/workflows/azure-dev.yml` inicializador quando o repositório ainda não tem nenhum. Ele não fixa as versões e tem uma chave `id-token: write`de nível superior, então use os modelos desta lição.

Ele **não** cria credenciais federadas para ambientes do GitHub. Se você usou uma versão anterior do azd e seus parâmetros do Bicep ou Terraform contêm aspas, barras invertidas ou quebras de linha, execute-o novamente após atualizar para o azd 1.40.2, pois essa versão mudou a forma como esses valores são armazenados (consulte as notas da versão em [Fontes](#sources)).

Não use `--auth-type client-credentials` neste pipeline. Ele cria um segredo de longa duração, exatamente o que o OIDC evita.

### Adicionar as credenciais do ambiente

Um job que declara `environment:` obtém o subject OIDC `repo:<owner>/<repo>:environment:<name>`. Cada um dos três ambientes nos modelos precisa de sua própria credencial federada:

| Job | Ambiente | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salve isto como `credential-production.json`, depois repita para os outros dois com seus próprios nomes e subjects. Esta etapa não foi executada para a lição:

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

Em seguida, conceda à identidade as funções que o Learn lista para a implantação de código: **Foundry User** e **Contributor**, no projeto do Foundry de destino. Defina o escopo da atribuição para o projeto, não para a assinatura. As implantações de contêineres precisam de funções adicionais do Azure Container Registry. Use um projeto do Foundry separado e, de preferência, uma identidade separada para produção.

## Etapa 4: criar os ambientes e as variáveis

Crie os ambientes em **Configurações** > **Ambientes**:

| Ambiente | Usado por | Proteção |
| --- | --- | --- |
| `evaluation` | A avaliação em tempo real da solicitação de pull | Revisores obrigatórios. Uma solicitação de pull do mesmo repositório pode editar o arquivo de workflow, então esta aprovação é o controle que impede que código não revisado acesse o Azure. |
| `staging` | Implantar em staging | Branches de implantação: `main` somente. |
| `production` | Promover para produção | Revisores obrigatórios (até seis), **Impedir autoavaliação**, branches de implantação: `main` somente. |

O `environment:` de um job determina de qual ambiente ele lê variáveis e segredos, e os segredos do ambiente só ficam disponíveis para um job depois que suas aprovações são concedidas. Por isso, os modelos leem os valores do Foundry de cada ambiente. A única exceção é `AGENT_EVAL_ENABLED`: o `live-eval` do job `if:` é avaliado antes de o ambiente ser conhecido, então essa opção precisa ser uma variável do **repositório** .

Adicione estas variáveis a **cada** ambiente, com os valores próprios daquele ambiente. Use `gh variable set` ou a página de configurações:

| Nome | Valor |
| --- | --- |
| `AZURE_CLIENT_ID` | O (cliente) da aplicação do registro de aplicativos. |
| `AZURE_TENANT_ID` | O ID do locatário do Entra. |
| `AZURE_SUBSCRIPTION_ID` | A assinatura que contém o projeto do Foundry. |
| `AZURE_LOCATION` | A região do projeto, por exemplo `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | O ID de recurso do Azure do projeto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | O nome da implantação do modelo nesse projeto, por exemplo `gpt-5.1`. |
| `VECTOR_STORE_ID` | O armazenamento vetorial pesquisado pelo agente da Lição 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Em seguida, ative a avaliação em tempo real. Ela fica desativada até você definir esta variável do repositório:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Segredos ou variáveis?

| Valor | Armazenar como | Por quê |
| --- | --- | --- |
| IDs de cliente, locatário e assinatura | Variável (ou um segredo do ambiente, se sua organização preferir) | Eles identificam a identidade. Não são credenciais: o subject da credencial federada determina quem pode entrar. Os modelos leem `secrets.X || vars.X`, então qualquer uma das opções funciona. |
| Endpoint do Foundry, ID do projeto, nome do modelo | Variável | Configuração. |
| Senhas, chaves, segredos do cliente | Em lugar nenhum. | O OIDC os elimina. Se você adicionar um, armazene-o como segredo do ambiente e nunca o imprima. |

## Etapa 5: copiar e adaptar os modelos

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

Altere estes valores antes de enviar as alterações:

| Onde | O quê |
| --- | --- |
| `env:` no início de cada arquivo | `AGENT_DIR`, `SERVICE` (o nome do serviço em `azure.yaml`), `SMOKE_CASES`, e as versões fixadas. |
| `paths:` filtros | Os filtros não podem ler `env`, então altere também os caminhos literais. |
| `PASS_RATE`, `MAX_ROWS` | O limite do gate e o limite de tamanho do conjunto de dados em `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` e seu próprio conjunto de dados. |

Todas as ações nos modelos estão fixadas a um SHA de commit completo, com a versão em um comentário ao final. Verifique você mesmo qualquer fixação. O comando imprime o commit para o qual a tag aponta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para `actions/checkout` em `v7.0.1` ele imprime `3d3c42e5aac5ba805825da76410c181273ba90b1`, o valor nos modelos.

## Como funciona o workflow de implantação

`deploy-hosted-agent.yml` é executado quando há um push para `main` que altera o agente, os casos de teste rápido ou o workflow, e sob demanda. Os campos `permissions` de nível superior estão vazios. Cada job solicita apenas o que precisa, e somente os dois jobs de implantação recebem `id-token: write`.

### Compilar e testar

`build-test` não tem acesso ao Azure. Ele instala as dependências do agente, executa os testes unitários (e falha quando não há nenhum, pois um pipeline sem testes não controla nada), valida `smoke-cases.json` com `jq`e então executa `azd ai agent doctor --local-only` com valores de espaço reservado.

### Implantar em staging

`deploy-staging` é executado no ambiente de `staging` , um de cada vez (`cancel-in-progress: false`, então uma execução mais recente aguarda em vez de interromper uma implantação pela metade). Ele entra usando OIDC e, em seguida:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` é executado em um executor novo, então o workflow define todos os valores de que o `azure.yaml` do agente precisa: o locatário, o endpoint e o ID do projeto, a implantação do modelo e o armazenamento vetorial. O workflow grava a saída de `show` em um arquivo em `$RUNNER_TEMP` e imprime apenas a versão e o status. O status precisa ser `active`. Em seguida, os casos de teste rápido são executados exatamente nessa versão.

Antes da implantação, o workflow garante que `azure.yaml` esteja listado no `.agentignore`do agente. O azd empacota `azure.yaml` junto com o código, a menos que você o exclua, e o job de produção edita `azure.yaml` no espaço de trabalho do executor. Sem a exclusão, uma alteração de roteamento mudaria o pacote e criaria uma nova versão.

### Promover para produção

`promote-production` aguarda um revisor. Um revisor pode aprovar horas depois do push, então o job começa com uma verificação: se `main` tiver um commit mais recente do que aquele compilado por esta execução, ele para. Aprove a execução mais recente. Depois:

1. **Encontrar a versão que a produção atende agora.** Um executor novo não tem estado do azd para o agente, então o job consulta a API REST do Foundry para descobrir qual versão o endpoint atende. Um erro 404 significa que esta é a primeira versão.
2. **Fixar a produção nessa versão.** O endpoint segue a versão mais recente, a menos que um seletor de versão indique o contrário, e `azd deploy` aplica o seletor em `azure.yaml`. Portanto, o job grava uma regra de 100% para a versão atual em `azure.yaml`, depois executa `azd ai agent endpoint update "$SERVICE" --force --no-prompt` e verifica o resultado com `azd ai agent endpoint show "$SERVICE" -o json`. Nenhuma versão nova é criada.
3. **Implantar a versão candidata.** `azd deploy --no-prompt` cria a nova versão. A produção continua atendendo à versão fixada.
4. **Testar a versão candidata** por meio de uma sessão fixada a uma versão. Uma sessão fixada permanece na versão candidata enquanto sua computação é executada. Após o tempo limite de inatividade (15 minutos por padrão) ela retoma na versão do endpoint.
5. **Promover.** Grave uma regra de 100% para a versão candidata e execute `endpoint update` novamente.
6. **Verificar.** Uma nova solicitação sem sessão deve ser atendida pela versão promovida. A resposta informa a versão em `agent_reference.version`.
7. **Testar novamente como os clientes veem**, sem uma versão.
8. **Reverter em caso de falha.** Se qualquer etapa após a promoção falhar, o job fixa novamente a versão anterior. Ele nunca exclui a versão candidata. Consulte [rollback.md](rollback.md).

Três detalhes são importantes, e a repetição desta lição observou cada um deles:

- O seletor é literal. O azd não expande `${VAR}` dentro de `agentEndpoint`, então o job edita o arquivo no espaço de trabalho do executor. A edição nunca é commitada.
- O seletor aceita uma regra a 100%. Uma divisão em duas regras foi rejeitada com HTTP 400, então os modelos direcionam todo o tráfego para uma única versão.
- A primeira versão não pode ser protegida por um gate. Não há nada para fixar, e o seletor padrão atende à versão mais recente. A aprovação e o teste rápido em staging ainda a protegem.

## Etapa 6: proteger as solicitações de pull com uma avaliação

`evaluate-agent.yml` tem dois jobs.

**`offline-checks`** é executado em todas as solicitações de pull, inclusive as de forks. Ele executa os testes do agente, valida os casos de teste rápido, verifica se a definição da avaliação tem um destino de agente e pelo menos um avaliador, e falha se o conjunto de dados estiver vazio, tiver uma linha sem `query`ou tiver mais de `MAX_ROWS` linhas. Ele não consome tokens.

**`live-eval`** é executado somente quando todas estas condições são verdadeiras: a variável do repositório `AGENT_EVAL_ENABLED` está `true`, a solicitação de pull vem do mesmo repositório, não é um rascunho e o autor não é o Dependabot. Solicitações de pull de forks e do Dependabot não recebem segredos nem um token OIDC, então nunca chegam a esse job. O job:

1. Implanta o código da solicitação de pull como um **agente temporário** chamado `<agent>-pr<number>-<run id>`, atribuindo ao serviço um novo nome na cópia de `azure.yaml`do executor. Cada solicitação de pull testa seu próprio código e nunca toca no agente real.
2. Executa testes rápidos no agente temporário. Cinco solicitações simples comprovam que a implantação funciona antes de a avaliação consumir tokens do avaliador.
3. Registra a avaliação com um nome exclusivo para a execução, inicia-a e aguarda:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Cria um artefato de **evidências** com `evals/evidence.jq`, grava uma tabela de resumo no job e falha na verificação quando o gate falha.
5. Sempre, mesmo em caso de falha ou cancelamento, exclui a avaliação e o agente temporário:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Como funciona a taxa de aprovação

`--fail-on "pass-rate=0.8"` divide as linhas aprovadas pelo total de linhas. Linhas com falha, erro ou ignoradas contam contra a execução, então uma linha com erro pesa tanto quanto uma resposta errada.

A definição em `evals/azure.eval.yaml` usa o avaliador `builtin.relevance` integrado, que atribui a cada resposta uma pontuação de 1 a 5. Uma linha é aprovada quando sua pontuação atinge o limite do avaliador, que é 3, a menos que você defina `initializationParameters.threshold`. A repetição confirmou que um limite por avaliador é respeitado. O modelo de avaliação vem de `MODEL_DEPLOYMENT`, então a execução não precisa de outra implantação.

Dois detalhes consumiram tempo na repetição:

- **Mapeie a resposta para `{{sample.output_text}}`.** O mapeamento padrão envia `sample.output_items`, o que gera erro nas linhas em que o agente chamou a ferramenta MCP hospedada. Linhas com erro contam contra a taxa de aprovação.
- **Use o nome da avaliação, não o ID, na primeira execução.** `azd ai eval run start` precisa de `--eval <name>` e `--path`. O `create` de um executor novo sempre cria um grupo de avaliação, por isso cada execução recebe seu próprio nome e o exclui.

### Códigos de saída

O Learn diz que o comando sai com o código 1 em caso de violação de qualidade e de falha operacional. Na repetição, o azd 1.40.2 com `azure.ai.evaluations` 1.0.0-beta.2 saiu com o código **2** em caso de violação de qualidade e **1** em caso de erro operacional. O workflow trata qualquer código de saída diferente de zero como falha, então não depende dessa diferença. Seus próprios scripts devem fazer o mesmo.

### O que as evidências contêm

A exportação bruta contém todas as respostas do agente, um link para o relatório e um nome de usuário, portanto o fluxo de trabalho nunca a carrega. `evals/evidence.jq` copia apenas uma lista de permissões: as configurações do gate, o status e as contagens da execução, o uso de tokens e, para cada linha, a consulta, a versão do agente, o avaliador, a pontuação, o limite, o rótulo e um motivo do juiz limitado a 300 caracteres. O motivo pode citar algumas palavras da resposta, portanto trate o artefato como confidencial. Ele é mantido por 14 dias. Os arquivos brutos são excluídos na etapa de limpeza.

### Execute o gate por conta própria

Antes de confiar na CI, execute o gate no agente implantado. `evals/azure.eval.yaml` tem como alvo `dev-onboarding`.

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

Use `<run-id>` da saída. Passe o código de saída do gate para `run start` a saída. Passe o código de saída do gate para `--arg gate_exit`. `export.json` contém todas as respostas e um link para o relatório, portanto está no gitignore. Exclua-o quando terminar. No PowerShell, substitua `"$FOUNDRY_PROJECT_ENDPOINT"` por `$env:FOUNDRY_PROJECT_ENDPOINT` e use `cd lesson-13-agent-cicd\evals`.

### Alternativas (Beta)

O Learn também descreve a `microsoft/ai-agent-evals` ação do GitHub (`v3-beta`), que recebe IDs de agente como `name:version`. Ela está em **Beta**, é uma tag mutável, e esta lição não a executou. Se você adotá-la, fixe-a em um commit revisado, como qualquer outra ação aqui.

### Observação sobre a API Evals

O SDK do Python da OpenAI exibe um aviso de que a API Evals da plataforma OpenAI está obsoleta, com data de encerramento em 30 de novembro de 2026. As execuções de avaliação desta lição ainda foram concluídas com sucesso em 10 de dezembro de 2026, e as páginas do Learn sobre `azd ai eval` e a ação do GitHub, verificadas naquele dia, não mencionam a descontinuação. Esta lição usa `azd ai eval`, o caminho que o Learn documenta para pipelines. Consulte novamente as páginas do Learn em [Fontes](#sources) antes de usá-lo como base, e fique atento a mudanças.

## Proteção de branches

Proteja `main` em **Configurações** > **Branches** (ou um conjunto de regras):

- Exija uma solicitação de pull antes da mesclagem e exija a aprovação dos Code Owners. Adicione uma `CODEOWNERS` entrada para `.github/workflows/` para que as alterações no fluxo de trabalho precisem da revisão dos responsáveis pelo pipeline.
- Exija as verificações de status **Verificações offline** e **Avaliar o agente da solicitação de pull**.
- Exija que os branches estejam atualizados antes da mesclagem.
- Bloqueie envios forçados e exclusões.

Um trabalho obrigatório que é **ignorado** é informado como `Success` e não bloqueia a mesclagem. É assim que solicitações de pull de forks, solicitações de pull em rascunho e aquelas sem um `AGENT_EVAL_ENABLED` passam pelo gate ao vivo. Para contribuições de forks, revise a alteração e depois envie o branch ao seu repositório, para que a solicitação de pull venha do mesmo repositório e execute o gate. Trate a ausência de um `AGENT_EVAL_ENABLED` como um gate desativado, não como aprovado.

## Controle de custos

| Medida | Como os modelos a utilizam |
| --- | --- |
| Filtros de caminho | Ambos os fluxos de trabalho são executados apenas quando o agente, a avaliação, os casos de smoke test ou o arquivo de fluxo de trabalho são alterados. |
| Concorrência | A avaliação cancela uma execução anterior da mesma solicitação de pull. Os trabalhos de implantação entram na fila, para que uma implantação nunca seja interrompida no meio. |
| Regras para ignorar | Solicitações de pull em rascunho, de forks e do Dependabot nunca iniciam o trabalho ao vivo. |
| Uma opção | O trabalho ao vivo permanece desativado até que `AGENT_EVAL_ENABLED` esteja `true`. |
| Um limite de linhas | `MAX_ROWS` (25) faz o trabalho offline falhar antes que qualquer token seja gasto. |
| Conjuntos de dados pequenos | Uma avaliação com cinco linhas usou cerca de 10 a 12 mil tokens do juiz e levou de 50 a 75 segundos. |

As chamadas ao juiz contam para a cota de tokens por minuto da implantação, portanto duas solicitações de pull avaliadas ao mesmo tempo podem receber HTTP 429 em uma implantação pequena. Se isso acontecer, use uma implantação separada para a CI. Se um executor morrer antes da etapa de limpeza, o agente temporário e a avaliação permanecem. Remova periodicamente os itens restantes: os agentes são nomeados `<agent>-pr<number>-<run id>`, e as avaliações `pr<number>-<run id>-<attempt>`. Excluir uma avaliação não exclui o conjunto de dados que ela leu: depois que os comandos desta lição foram executados novamente, conjuntos de dados chamados `eval-data-<timestamp>` que correspondiam a `evals/dataset.jsonl` ainda estavam no projeto; portanto, remova-os também (consulte [Limpeza](#clean-up)). Não execute novamente os gates de solicitações de pull em uma agenda. A avaliação contínua da produção é [Lição 12](../lesson-12-production-monitoring/README.md).

## Reverter

`rollback.md` é o procedimento operacional. Em resumo: uma reversão é uma alteração de roteamento, não uma nova implantação. Fixe o endpoint na última versão válida com `azd ai agent endpoint update`e verifique qual versão responde. Não exclua às pressas a versão com problemas. O Learn deixa claro que excluir não é reverter.

## Reforce o pipeline

| Prática | Motivo |
| --- | --- |
| Fixe cada ação em um SHA de commit completo, com a versão em um comentário no final | As tags mudam. Uma tag comprometida é executada no seu pipeline com as suas permissões. |
| Permita que o Dependabot atualize as referências fixadas | Veja o trecho abaixo. Ele atualiza o SHA e o comentário juntos. |
| Ative a política do repositório que exige SHAs de commit completos para as ações | Assim, a plataforma rejeita uma ação não fixada em vez de depender da revisão. |
| `permissions: {}` no início e, em seguida, por trabalho | Um trabalho não recebe nada que não tenha solicitado. `id-token: write` aparece apenas nos trabalhos que entram no Azure. |
| `persist-credentials: false` no checkout | O token do trabalho não fica no repositório cujo checkout foi feito. |
| Nunca use `pull_request_target` com código da solicitação de pull | Ele é executado com segredos. Estes modelos usam `pull_request`. |
| Nunca coloque `${{ github.event.* }}` texto em `run:` | Títulos e nomes de branch não confiáveis se tornam código de shell. Passe-os por `env:`. |
| Não imprima `azd env get-values` nem a saída bruta de `azd ai agent show` saída | Eles incluem IDs e endpoints. Imprima os dois campos de que você precisa. |
| Mantenha os IDs fora dos blocos `env:` de etapa que você não pode ocultar | O GitHub imprime os valores de `env:` de uma etapa no início do respectivo log; por isso, os modelos passam os IDs de execução por arquivos em `$RUNNER_TEMP`. |
| Revise as alterações em `.github/workflows/` por meio dos Code Owners | Uma solicitação de pull do mesmo repositório pode editar o fluxo de trabalho que recebe acesso ao Azure. A aprovação do `evaluation` ambiente é o segundo controle. |

O Dependabot só lê fluxos de trabalho em `.github/workflows/`, portanto copie os modelos primeiro. Salve isto como `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Solução de problemas

| Sintoma | Causa | Solução |
| --- | --- | --- |
| `azure/login` falha com `AADSTS70021`, sem registro de identidade federada correspondente | O assunto OIDC do trabalho não tem uma credencial federada. Trabalhos com `environment:` usam um assunto de ambiente, e `azd pipeline config` não os cria. | Adicione uma credencial para `repo:<owner>/<repo>:environment:<name>` ([etapa 3](#add-the-environment-credentials)). |
| `azure/login` não consegue obter um token de ID | O trabalho não tem `id-token: write`. | Adicione a permissão somente a esse trabalho. |
| `azd deploy` ou `azd ai agent delete` falha com um erro de autorização (normalmente HTTP 403) | A identidade não tem a função Foundry User ou Contributor no projeto. | Atribua ambas as funções no escopo do projeto. |
| `azd ai agent show` falha em um ambiente azd recém-criado | `show` lê valores que `azd deploy` grava no ambiente azd, e um executor novo ainda não tem nenhum deles. | Execute `show` após `azd deploy` no mesmo trabalho. `azd ai agent endpoint show` funciona em um ambiente recém-criado. |
| `azd ai agent doctor` (sem `--local-only`) falha em **Os agentes hospedados estão ativos** | O agente ainda não foi implantado nesse projeto. | Execute `azd deploy`. O pipeline só usa `--local-only` antes da implantação. |
| “Interromper se um commit mais recente tiver sido enviado” | Você aprovou ou executou novamente uma execução mais antiga. | Aprove a execução mais recente. Uma reversão é uma nova fixação, não uma nova execução ([rollback.md](rollback.md)). |
| Um caso de smoke test falha em `contains_any` | Pode ser uma regressão real ou o texto esperado pode ter mudado. | Leia a resposta no log do trabalho e execute o mesmo caso no seu computador ([etapa 2](#step-2-replay-the-smoke-cases)), depois corrija as instruções ou amplie os termos aceitos. |
| A avaliação tem `errored` linhas | O mapeamento de resposta padrão gera erros nas linhas de chamadas de ferramentas. | Mapeie `response` para `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` falha | A primeira execução precisa do nome da avaliação e `--path`. | Passe o nome, como o fluxo de trabalho faz. |
| A etapa do gate termina com o código 2 | Uma violação de qualidade (consulte [Códigos de saída](#exit-codes)). | Leia a tabela de resumo do trabalho e corrija o agente ou o limite. |
| `azd ai eval` avisa que não foi possível ler o estado da extensão | `delete` foi executado fora de um projeto azd. O aviso não causa problemas. | Ignore-o. Verifique se a avaliação foi excluída. |
| A avaliação recebe HTTP 429 | A cota da implantação do juiz foi esgotada. | Aguarde e execute novamente, aumente a cota ou use uma implantação separada para a CI. |
| Erro “No tests/test_*.py” | O agente não tem testes unitários. | Adicione testes. Um pipeline sem testes não valida nada. |
| Agentes restantes com nomes `<agent>-pr<number>-<run id>` | A etapa de limpeza não foi executada. | Exclua-os no portal do Foundry. |

## Limpeza

Se você criou um pipeline real para praticar, remova o que criou:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

O primeiro comando exclui o agente que o `dev-onboarding` serviço em `azure.yaml` descreve, com todas as suas versões. Execute-o na pasta do agente: o azd procura o nome do serviço em `azure.yaml`, portanto um nome de agente diferente do nome do serviço é rejeitado. Adicione `--version <number>` para excluir uma versão. `azd ai eval delete` remove a avaliação e as respectivas execuções, não o conjunto de dados que ela leu. Conjuntos de dados chamados `eval-data-<timestamp>` cujas linhas correspondem ao seu `evals/dataset.jsonl` permanecem no projeto; liste-os e exclua-os também. Os comandos de conjunto de dados vêm da extensão Beta separada `azure.ai.dataset` , e [a Lição 9](../lesson-9-agent-optimizer/README.md#clean-up) mostra como instalá-la, os comandos e por que é preciso verificar as linhas de um conjunto de dados antes de excluí-lo pelo prefixo. Depois, exclua os ambientes em **Configurações** > **Ambientes** e a variável `AGENT_EVAL_ENABLED` , e remova os fluxos de trabalho copiados. Excluir o registro do aplicativo remove as credenciais federadas.

## O que foi validado

Verificado em 10 de dezembro de 2026 com azd 1.40.2, `azure.ai.agents` 1.3.1 e `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Execução ao vivo** em um projeto descartável do Microsoft Foundry, executando manualmente, com uma identidade de desenvolvedor, os comandos que os fluxos de trabalho executam:

- Adotar o `azure.yaml` da Lição 4 em uma pasta temporária com `azd ai agent init --template`, e depois `azd deploy --no-prompt`.
- Os cinco casos de smoke test (5 de 5 aprovados), tanto pelo script de execução em [Etapa 2](#step-2-replay-the-smoke-cases) quanto pela solicitação simples em [`rollback.md`](rollback.md), no bash e no PowerShell.
- Fixar o endpoint em uma versão, implantar uma nova versão, promovê-la, verificar a versão atendida por meio de `agent_reference.version`, revertê-la e `azd ai agent delete --version`.
- A `.agentignore` alteração: o próprio `.agentignore`, `azd package` da Lição 4 coloca `azure.yaml` no pacote de código. Com `azure.yaml` excluído, alterar o seletor de versão e executar `azd deploy --no-prompt` novamente não criou uma nova versão.
- O gate de avaliação: `create`, `run start`, `run show --wait --fail-on`, `run output export`, e `delete`, incluindo o filtro de evidências, um limite por avaliador e os códigos de saída.
- O fluxo que usa um agente temporário por solicitação de pull, com limpeza.
- `azd ai agent doctor --local-only` (7 aprovados, 0 reprovados, 8 ignorados).

**Verificado offline:** `tests/test_agent_cicd.py` analisa os dois fluxos de trabalho e verifica as versões fixadas, as permissões, os gatilhos, os casos de teste smoke, os arquivos de avaliação, o filtro de evidências e os comandos e opções neste README. `actionlint` A versão 1.7.12 do ShellCheck não apontou nada em nenhum dos modelos.

**Não executado:**

- Uma execução de fluxo de trabalho hospedada pelo GitHub, portanto as aprovações de ambiente, a autenticação OIDC em um executor, o comportamento de simultaneidade enquanto um trabalho aguarda aprovação e o upload de artefatos não foram testados.
- `azd pipeline config` e `az ad app federated-credential create`. As descrições deles vêm do texto de ajuda e do código-fonte do azd.
- A `microsoft/ai-agent-evals` ação.
- O conjunto mínimo de funções do Azure. A reprodução usou uma identidade de desenvolvedor.
- Se a exclusão de um agente também remove sua identidade de agente do Entra.
- Projetos separados de preparo e produção. A reprodução usou um projeto para as duas etapas.

## Fontes

- [Configurar CI/CD para agentes hospedados com o Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (versão prévia)
- [Configurar CI/CD para um agente hospedado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Como executar uma avaliação em uma GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (versão prévia)
- [Executar avaliações de agentes com a CLI do azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (versão prévia)
- [Visão geral da extensão de avaliações do Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promover agentes hospedados para produção com o Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gerenciar agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo de vida de desenvolvimento de agentes no Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agentes hospedados no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autenticar no Azure a partir do GitHub Actions usando OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorar o suporte do Azure Developer CLI para pipelines de CI/CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notas de versão do azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Sobre o reforço da segurança com OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gerenciar ambientes para implantação](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referência de uso seguro](https://docs.github.com/en/actions/reference/security/secure-use)
- [Manter suas actions atualizadas com o Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Usar condições para controlar a execução de trabalhos](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) e [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Próximas etapas

- Monitore o agente após o lançamento: [Lição 12: monitoramento em produção](../lesson-12-production-monitoring/README.md).
- Aprimore o agente com base nos rastros antes do próximo lançamento: [Lição 9: Otimizador de agentes](../lesson-9-agent-optimizer/README.md).
- Execute tarefas agendadas no seu agente: [Lição 10: rotinas](../lesson-10-routines/README.md).
- Dê memória e habilidades ao agente: [Lição 14: memória e habilidades](../lesson-14-memory-and-skills/README.md).
- Revise a implantação em si: [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->