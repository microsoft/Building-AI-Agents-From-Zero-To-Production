# Lição 13: Entregar agentes com CI/CD

Nas Lições 4 e 5, você implantou manualmente o agente de integração de desenvolvedores usando `azd deploy`. Isso funciona para uma primeira versão. Não funciona na décima: ninguém se lembra de qual versão está ativa, ninguém executa novamente as verificações e uma alteração incorreta no prompt chega aos usuários antes que alguém a leia.

Nesta lição, você cria um pipeline para o mesmo agente. Cada pull request é avaliado. Cada merge é compilado, testado, implantado em staging, submetido a testes de fumaça e promovido para produção somente após a aprovação de uma pessoa. Você terá dois workflows do GitHub Actions prontos para copiar, um arquivo de teste de fumaça que pode ser executado novamente no seu laptop, uma pequena avaliação e um guia de procedimentos para reversão.

> **Status:** verificado em 10 de dezembro de 2026. O `azd ai eval` comando (da extensão `azure.ai.evaluations` 1.0.0-beta.2) e a `microsoft/ai-agent-evals` ação do GitHub estão em **beta**, e partes das orientações do Learn sobre CI/CD para agentes hospedados estão marcadas como **(versão prévia)**. Os comandos e a saída podem mudar. As páginas do Learn estão listadas em [Fontes](#sources).

> **O que foi validado:** os testes offline em `tests/test_agent_cicd.py` e `actionlint` verificam os dois modelos de workflow. Os comandos executados pelos workflows foram reproduzidos manualmente em um projeto descartável do Microsoft Foundry com azd 1.40.2 e `azure.ai.agents` 1.3.1. **Nenhuma execução de workflow hospedado pelo GitHub foi feita, e `azd pipeline config` não foi executado.** A lista completa está em [O que foi validado](#what-is-validated).

## Objetivos de aprendizagem

Ao final desta lição, você poderá:

- Explicar como a entrega de um agente difere da entrega de um aplicativo comum.
- Configurar a autenticação sem senha entre o GitHub e o Azure (OIDC)e saber exatamente o que `azd pipeline config` cria.
- Impedir a aprovação de pull requests quando a taxa de aprovação da avaliação não atingir o limite usando `azd ai eval`.
- Implantar em staging, executar testes de fumaça e promover para produção após uma aprovação, sem direcionar o tráfego para uma versão não testada.
- Fazer a reversão apontando o endpoint para uma versão comprovadamente estável.
- Manter o pipeline econômico, seguro para pull requests de forks e protegido contra ataques à cadeia de suprimentos.

## Pré-requisitos

| Você precisa de | Por quê |
| --- | --- |
| O agente hospedado da Lição 4, implantado pelo menos uma vez | O pipeline implanta `lesson-4-agentdeployment/hosted-agent`. |
| [Lição 3](../lesson-3-agent-evals/README.md) (avaliações) | O gate reutiliza a ideia de avaliadores pontuados por um juiz. |
| Um repositório do GitHub que você possa administrar, com ambientes | Os ambientes contêm as aprovações e as variáveis por estágio. No plano GitHub Free, os ambientes estão disponíveis somente para repositórios públicos. |
| Azure Developer CLI (`azd`) 1.40.2 ou posterior | Os modelos fixam a versão 1.40.2. |
| A `azure.ai.agents` extensão (1.3.1) | Instale-a com `azd extension install azure.ai.agents --version 1.3.1`. |
| A `azure.ai.evaluations` extensão (**beta**, 1.0.0-beta.2) | Instale-a com `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. O pacote da `microsoft.foundry` extensão não inclui esse componente, então instale-o explicitamente. |
| Python 3.13 | Os testes do agente da Lição 4 são executados com a versão 3.13 na CI. |
| GitHub CLI (`gh`) | Define variáveis e verifica os pins das ações. |
| `jq` e `yq` (opcional) | Reproduza as etapas do workflow na sua máquina. Os modelos usam as cópias já disponíveis nos executores hospedados pelo GitHub. |
| Permissão para criar um registro de aplicativo do Microsoft Entra e atribuir funções no projeto do Foundry | O OIDC precisa de uma identidade para o pipeline. Peça ajuda a um administrador se não puder criá-la. |

Os modelos leem o nome da implantação do modelo da variável `MODEL_DEPLOYMENT` e o curso usa `gpt-5.1` para chat e para o juiz da avaliação. Os modelos são desativados de acordo com um cronograma publicado, então consulte o [cronograma de desativação dos modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de escolher uma implantação para um pipeline que será executado por meses.

## Como a entrega de agentes difere da entrega de aplicativos

Um pipeline de agente tem os mesmos estágios de qualquer outro: compilação, teste, implantação e lançamento. O que muda é o que cada estágio pode garantir.

| Aspecto | Pipeline de aplicativo comum | Pipeline de agente |
| --- | --- | --- |
| O que significa um teste aprovado | Mesma entrada, mesma saída. Você verifica a igualdade. | O mesmo prompt gera uma formulação diferente a cada vez. **Os casos de fumaça** verificam substrings flexíveis, sem diferenciar maiúsculas de minúsculas, para confirmar que o agente está ativo e dentro do escopo. Uma **avaliação** mede a qualidade: um modelo juiz avalia as respostas em um conjunto de dados, e o gate verifica a taxa de aprovação, não se "tudo está verde". |
| O que muda sem um commit | Quase nada: as dependências estão bloqueadas. | As versões de implantação do modelo são desativadas, as cotas mudam (e os endpoints de ferramentas e o conteúdo do armazenamento vetorial também mudam), então o mesmo commit pode se comportar de forma diferente na semana seguinte. Por isso, execute também verificações em um cronograma ([Lição 12](../lesson-12-production-monitoring/README.md)). |
| Implantação versus lançamento | A implantação é o lançamento. | `azd deploy` cria uma nova versão imutável do agente **versão**. O endpoint do agente atende à versão mais recente, a menos que você fixe uma versão. Lançar é uma alteração de roteamento, então primeiro fixe a versão de produção. |
| Reversão | Implante novamente a compilação antiga. | Aponte o endpoint para uma versão anterior. As versões permanecem até serem excluídas, e os números de versão nunca são reutilizados. |
| Identidades | Uma identidade de implantação. | A identidade do pipeline faz a implantação. A identidade própria de cada agente chama modelos e ferramentas em tempo de execução. Conceda a cada uma somente as funções necessárias. |
| Ambientes | Geralmente, um aplicativo com vários slots. | O Learn recomenda um projeto do Foundry por ambiente. |
| Custo de uma execução de teste | Minutos de CPU. | Também há tokens de modelo. Uma avaliação com cinco linhas usou cerca de 10 a 12 mil tokens do juiz e levou aproximadamente um minuto na reprodução desta lição. |

## O que esta lição contém

| Caminho | O que é |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push para `main`: compilar e testar, implantar em staging, executar testes de fumaça e, em seguida, promover para produção após uma aprovação. |
| `workflows/evaluate-agent.yml` | Gate de pull request: verificações offline para todos e uma avaliação ativa para pull requests do mesmo repositório. |
| `smoke-cases.json` | Cinco casos de fumaça reproduzíveis no formato usado pelo workflow de testes de fumaça do curso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | A definição da avaliação e seu conjunto de dados de cinco linhas. |
| `evals/evidence.jq` | Cria o artefato de evidências a partir de uma lista de permissões, para que as respostas do agente nunca saiam da execução. |
| `rollback.md` | O guia de procedimentos para reversão. |

Os workflows ficam nesta pasta, não em `.github/workflows/`, por isso nunca são executados no repositório do curso. Copie-os para o seu próprio repositório para usá-los ([etapa 5](#step-5-copy-and-adapt-the-templates)).

## Visão geral do pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Onde | O que interrompe o pipeline |
| --- | --- | --- |
| Testes unitários | `build-test`, `offline-checks` | Qualquer teste do agente falha ou o agente não tem testes. |
| `azd ai agent doctor --local-only` | `build-test` | A definição do projeto ou os arquivos de empacotamento estão com problemas. Não é necessário entrar no Azure. |
| Casos de fumaça | `deploy-staging`, `promote-production` | Uma versão implantada não responde ou sai do escopo. |
| Taxa de aprovação da avaliação | `live-eval` | Menos de 80% das linhas são aprovadas. |
| Aprovação do ambiente | `evaluation`, `production` | Um revisor obrigatório ainda não aprovou. |
| Verificação da versão atendida | `promote-production` | O endpoint não atende à versão que você acabou de promover. |

## Etapa 1: Executar as verificações na sua máquina

Execute o que o trabalho `build-test` executa, para que um pipeline com falha nunca pegue você de surpresa.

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

Em seguida, execute a verificação offline do projeto. Ela não exige autenticação: valores substitutos representam o projeto do Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

O comando retorna 0 quando pelo menos uma verificação é aprovada e nenhuma falha, 1 quando qualquer verificação falha e 2 quando todas são ignoradas. `azd env new` define o novo ambiente como padrão. Portanto, ao terminar, exclua a pasta `.azure/offline` e execute `azd env select <your-environment>` para voltar ao seu próprio ambiente.

## Etapa 2: Reproduzir os casos de fumaça

`smoke-cases.json` tem o mesmo formato do arquivo usado pelo workflow de testes de fumaça do curso. Cada caso envia um prompt ao endpoint Responses do agente e verifica a resposta:

| Verificação | Significado |
| --- | --- |
| `status` | O status HTTP deve corresponder. |
| `contains_any` | Pelo menos uma das palavras deve aparecer. |
| `contains_all` | Todas as palavras devem aparecer. |
| `contains_none` | Nenhuma das palavras pode aparecer. |

A correspondência não diferencia maiúsculas de minúsculas, então tolera que o agente formule a resposta de outra maneira. `save_response_id_as` e `use_previous_response_id` encadeiam dois turnos, que é como `threading-turn-2` verifica se o agente se lembra do que você disse.

Mantenha os casos de fumaça poucos e baratos. Eles comprovam que o agente está ativo e dentro do escopo. A avaliação julga a qualidade.

O pipeline executa esses casos com a `JFolberth/ai-smoketest` ação. Você pode executar o mesmo script de execução, fixado no mesmo commit, no seu laptop. Primeiro, implante o agente e leia a versão que ele criou:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

A `show` saída inclui IDs, então leia somente os campos necessários: `name`, `version` e `status`.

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

Substitua `--agent-version 1` pela versão `show` informada. Omita a flag para testar a versão atendida pelo endpoint. Defina `FOUNDRY_PROJECT_ENDPOINT` como `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Exclua `smoke-tests.py` quando terminar. É uma cópia baixada, não faz parte da lição.

## Etapa 3: Permitir que o GitHub entre no Azure sem um segredo

O OpenID Connect (OIDC) permite que um workflow troque um token de curta duração do GitHub por um token do Azure. Você não armazena nenhuma senha. O Azure confia em uma **credencial federada** que especifica: tokens deste repositório, com este subject, podem atuar como este aplicativo. A `azure/login` ação faz a troca. `azd config set auth.useAzCliAuth true` Em seguida, faz o azd reutilizar essa sessão da CLI do Azure.

Há duas maneiras de criar a identidade:

| | `azd pipeline config` | Manual (portal ou `az`) |
| --- | --- | --- |
| Esforço | Um comando interativo. | Mais etapas. |
| Funções | Concede Contributor e User Access Administrator por padrão. `--principal-role` altera as funções. | Você concede as funções indicadas pelo Learn: **Foundry User** e **Contributor** no projeto do Foundry. |
| Credenciais federadas | Somente subjects de branch e pull request. | Uma para cada subject usado, inclusive ambientes. |
| Variáveis | Grava variáveis do repositório. | Você as grava. |
| Ideal para | Aprender em uma assinatura de sandbox. | Assinaturas compartilhadas e de produção. |

### O que `azd pipeline config` faz

`azd pipeline config` é interativo. Não pode ser executado com `--no-prompt`, mesmo quando o azd ativa sozinho o modo sem prompts na CI. Como ele altera seu locatário, esta lição não **o** executou. A descrição abaixo vem da ajuda do comando e do código-fonte do azd 1.40.2.

```bash
azd pipeline config
```

O comando:

1. Cria ou reutiliza (`--principal-id`, `--principal-name`), um registro de aplicativo do Microsoft Entra e uma entidade de serviço.
2. Atribui funções a ele. Por padrão, concede Contributor e User Access Administrator na sua assinatura, muito mais do que um pipeline de implantação precisa.
3. Adiciona credenciais federadas com o emissor `https://token.actions.githubusercontent.com` e o público `api://AzureADTokenExchange`. Os subjects são `repo:<owner>/<repo>:pull_request`, sua branch atual e `main`.
4. Define as **variáveis**, do repositório, não secrets: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` e `AZURE_CLIENT_ID`. Esses IDs não são credenciais. Os secrets vêm somente de `pipeline.secrets` em `azure.yaml`.
5. Adiciona um `.github/workflows/azure-dev.yml` inicial quando o repositório não tem nenhum. Ele não tem pin e possui uma `id-token: write`no nível superior, então use os modelos desta lição.

Isso **não** cria credenciais federadas para ambientes do GitHub. Se você usou uma versão mais antiga do azd e seus parâmetros de Bicep ou Terraform contêm aspas, barras invertidas ou quebras de linha, execute novamente após atualizar para o azd 1.40.2, pois essa versão mudou a forma como esses valores são armazenados (consulte as notas da versão em [Sources](#sources)).

Não use `--auth-type client-credentials` neste pipeline. Ele cria um segredo de longa duração, justamente o que o OIDC evita.

### Adicione as credenciais do ambiente

Um job que declara `environment:` obtém o subject OIDC `repo:<owner>/<repo>:environment:<name>`. Cada um dos três ambientes nos modelos precisa da própria credencial federada:

| Job | Ambiente | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salve como `credential-production.json`, depois repita para os outros dois, usando o nome e o subject correspondentes. Esta etapa não foi executada na lição:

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

Em seguida, conceda à identidade as funções que o Learn lista para a implantação do código: **Foundry User** e **Contributor**, no projeto de Foundry de destino. Defina o escopo da atribuição como o projeto, não como a assinatura. Implantações de contêineres precisam de funções adicionais do Azure Container Registry. Use um projeto de Foundry separado e, de preferência, também uma identidade separada para produção.

## Etapa 4: criar os ambientes e as variáveis

Crie os ambientes em **Configurações** > **Ambientes**:

| Ambiente | Usado por | Proteção |
| --- | --- | --- |
| `evaluation` | A avaliação ativa da solicitação de pull | Revisores obrigatórios. Uma solicitação de pull do mesmo repositório pode editar o arquivo de workflow, então essa aprovação é o controle que impede que código não revisado acesse o Azure. |
| `staging` | Implantar no staging | Branches de implantação: `main` somente. |
| `production` | Promover para produção | Revisores obrigatórios (até seis), **Impedir autoavaliação**, branches de implantação: `main` somente. |

O `environment:` de um job determina de qual ambiente ele lê variáveis e segredos, e os segredos do ambiente só chegam ao job depois que as aprovações são concluídas. Por isso, os modelos leem os valores de Foundry de cada ambiente. A única exceção é `AGENT_EVAL_ENABLED`: o `live-eval` do job `if:` é avaliado antes que o ambiente seja conhecido, então essa opção precisa ser uma variável do **repositório** .

Adicione estas variáveis a **cada** ambiente, usando os valores próprios daquele ambiente. Use `gh variable set` ou a página de configurações:

| Nome | Valor |
| --- | --- |
| `AZURE_CLIENT_ID` | O (cliente) da aplicação do registro de aplicativo. |
| `AZURE_TENANT_ID` | O ID do seu locatário do Entra. |
| `AZURE_SUBSCRIPTION_ID` | A assinatura que contém o projeto de Foundry. |
| `AZURE_LOCATION` | A região do projeto, por exemplo `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | O ID de recurso do Azure do projeto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | O nome da implantação do modelo nesse projeto, por exemplo `gpt-5.1`. |
| `VECTOR_STORE_ID` | O armazenamento vetorial que o agente da Lição 4 pesquisa. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Em seguida, ative a avaliação ativa. Ela fica desativada até que você defina esta variável do repositório:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Segredos ou variáveis?

| Valor | Armazene como | Motivo |
| --- | --- | --- |
| IDs de cliente, locatário e assinatura | Variável (ou um segredo de ambiente, se sua organização preferir) | Eles identificam a identidade. Não são credenciais: o subject da credencial federada determina quem pode entrar. Os modelos leem `secrets.X || vars.X`, então qualquer uma das opções funciona. |
| Endpoint do Foundry, ID do projeto, nome do modelo | Variável | Configuração. |
| Senhas, chaves, segredos de cliente | Em lugar nenhum. | O OIDC elimina a necessidade deles. Se adicionar um, armazene-o como segredo de ambiente e nunca o imprima. |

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

Altere estes itens antes de enviar suas alterações:

| Onde | O quê |
| --- | --- |
| `env:` no início de cada arquivo | `AGENT_DIR`, `SERVICE` (o nome do serviço em `azure.yaml`), `SMOKE_CASES`, e as versões fixadas. |
| `paths:` filtros | Os filtros não podem ler `env`, então altere também os caminhos literais. |
| `PASS_RATE`, `MAX_ROWS` | O limite do gate e o limite de tamanho do conjunto de dados em `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` e seu próprio conjunto de dados. |

Cada ação nos modelos é fixada a um SHA de commit completo, com a versão em um comentário no final. Confira cada fixação por conta própria. O comando imprime o commit para o qual a tag aponta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para `actions/checkout` em `v7.0.1` ele imprime `3d3c42e5aac5ba805825da76410c181273ba90b1`, o valor nos modelos.

## Como funciona o workflow de implantação

`deploy-hosted-agent.yml` é executado quando há um push para `main` que altera o agente, os casos de smoke test ou o workflow, e também sob demanda. Os `permissions` de nível superior estão vazios. Cada job solicita apenas o que precisa, e somente os dois jobs de implantação recebem `id-token: write`.

### Compilar e testar

`build-test` não tem acesso ao Azure. Ele instala as dependências do agente, executa os testes de unidade (e falha quando não há nenhum, pois um pipeline sem testes não bloqueia nada), valida `smoke-cases.json` com `jq`e, em seguida, executa `azd ai agent doctor --local-only` com valores de espaço reservado.

### Implantar no staging

`deploy-staging` é executado no ambiente de `staging` , um de cada vez (`cancel-in-progress: false`, então uma execução mais recente aguarda em vez de interromper uma implantação pela metade). Ele entra com OIDC e, em seguida:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` é executado em um runner novo, então o workflow define todos os valores de que o `azure.yaml` do agente precisa: o locatário, o endpoint e o ID do projeto, a implantação do modelo e o armazenamento vetorial. O workflow grava a saída de `show` em um arquivo dentro de `$RUNNER_TEMP` e imprime somente a versão e o status. O status precisa ser `active`. Em seguida, os casos de smoke test são executados exatamente nessa versão.

Antes de implantar, o workflow verifica se `azure.yaml` está listado no `.agentignore`do agente. O azd empacota `azure.yaml` junto com o código, a menos que você o exclua, e o job de produção edita `azure.yaml` no workspace do runner. Sem a exclusão, uma alteração de roteamento mudaria o pacote e criaria uma nova versão.

### Promover para produção

`promote-production` aguarda um revisor. Um revisor pode aprovar horas depois do push, então o job começa com uma proteção: se `main` tiver um commit mais recente do que aquele compilado por esta execução, ela será interrompida. Aprove a execução mais recente. Em seguida:

1. **Encontre a versão que a produção está servindo no momento.** Um runner novo não tem estado do azd para o agente, então o job consulta a API REST do Foundry para saber qual versão o endpoint está servindo. Um 404 significa que esta é a primeira versão.
2. **Fixe a versão de produção nessa versão.** O endpoint segue a versão mais recente, a menos que um seletor de versão indique o contrário, e `azd deploy` aplica o seletor em `azure.yaml`. Portanto, o job grava em `azure.yaml`uma regra de 100% para a versão atual e, em seguida, executa `azd ai agent endpoint update "$SERVICE" --force --no-prompt` e verifica o resultado com `azd ai agent endpoint show "$SERVICE" -o json`. Nenhuma versão nova é criada.
3. **Implante a versão candidata.** `azd deploy --no-prompt` cria a nova versão. A produção continua servindo a versão fixada.
4. **Faça o smoke test da versão candidata** por meio de uma sessão fixada a uma versão. Uma sessão fixada permanece na versão candidata enquanto a computação é executada. Após o tempo limite de inatividade (15 minutos por padrão) ela retoma na versão do endpoint.
5. **Promova.** Grave uma regra de 100% para a versão candidata e execute `endpoint update` novamente.
6. **Verifique.** Uma nova solicitação sem sessão precisa retornar da versão promovida. A resposta informa a versão em `agent_reference.version`.
7. **Faça outro smoke test como os clientes a veem**, sem uma versão.
8. **Reverta em caso de falha.** Se qualquer etapa após a promoção falhar, o job fixa novamente a versão anterior. Ele nunca exclui a versão candidata. Consulte [rollback.md](rollback.md).

Três detalhes são importantes, e a reprodução desta lição confirmou cada um deles:

- O seletor é literal. O azd não expande `${VAR}` dentro de `agentEndpoint`, então o job edita o arquivo no workspace do runner. A edição nunca é confirmada em um commit.
- O seletor aceita uma regra a 100%. Uma divisão em duas regras foi rejeitada com HTTP 400, então os modelos direcionam todo o tráfego para uma única versão.
- A primeira versão não pode ser protegida por um gate. Não há nada para fixar, e o seletor padrão serve a versão mais recente. Mesmo assim, a aprovação e o smoke test no staging continuam protegendo-a.

## Etapa 6: proteger as solicitações de pull com uma avaliação

`evaluate-agent.yml` tem dois jobs.

**`offline-checks`** é executado para cada solicitação de pull, inclusive as de forks. Ele executa os testes do agente, valida os casos de smoke test, verifica se a definição da avaliação tem um destino de agente e pelo menos um avaliador e falha se o conjunto de dados estiver vazio, tiver uma linha sem `query`ou tiver mais de `MAX_ROWS` linhas. Ele não consome tokens.

**`live-eval`** só é executado quando todas estas condições são verdadeiras: a variável do repositório `AGENT_EVAL_ENABLED` está `true`, a solicitação de pull vem do mesmo repositório, não é um rascunho e o autor não é o Dependabot. Solicitações de pull de forks e do Dependabot não recebem segredos nem um token OIDC, então nunca chegam a esse job. O job:

1. Implanta o código da solicitação de pull como um **agente temporário** chamado `<agent>-pr<number>-<run id>`, atribuindo ao serviço um novo nome na cópia de `azure.yaml`do runner. Cada solicitação de pull testa seu próprio código e nunca altera o agente real.
2. Executa smoke tests no agente temporário. Cinco solicitações de baixo custo comprovam que a implantação funciona antes de a avaliação consumir tokens de juiz.
3. Registra a avaliação com um nome exclusivo para a execução, inicia-a e aguarda:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Cria um artefato de **evidências** com `evals/evidence.jq`, grava uma tabela de resumo no job e falha na verificação se o gate falhar.
5. Sempre, mesmo em caso de falha ou cancelamento, exclui a avaliação e o agente temporário:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Como funciona a taxa de aprovação

`--fail-on "pass-rate=0.8"` divide o número de linhas aprovadas pelo total de linhas. Linhas com falha, erro ou ignoradas contam contra a execução, então uma linha com erro prejudica tanto quanto uma resposta incorreta.

A definição em `evals/azure.eval.yaml` usa o avaliador integrado `builtin.relevance` , que atribui a cada resposta uma pontuação de 1 a 5. Uma linha é aprovada quando sua pontuação atinge o limite do avaliador, que é 3, a menos que você defina `initializationParameters.threshold`. A reprodução confirmou que um limite por avaliador é respeitado. O modelo de juiz vem de `MODEL_DEPLOYMENT`, então a execução não precisa de outra implantação.

Dois detalhes consumiram tempo na reprodução:

- **Mapeie a resposta para `{{sample.output_text}}`.** O mapeamento padrão envia `sample.output_items`, o que gera erro nas linhas em que o agente chamou a ferramenta MCP hospedada. Linhas com erro contam contra a taxa de aprovação.
- **Use o nome da avaliação, não o ID, na primeira execução.** `azd ai eval run start` precisa de `--eval <name>` e `--path`. O `create` de um runner novo sempre cria um novo grupo de avaliação, por isso cada execução recebe seu próprio nome e o exclui.

### Códigos de saída

O Learn diz que o comando sai com o código 1 tanto para uma violação de qualidade quanto para uma falha operacional. Na reprodução, o azd 1.40.2 com `azure.ai.evaluations` 1.0.0-beta.2 saiu com o código **2** para uma violação de qualidade e **1** para um erro operacional. O workflow trata qualquer código de saída diferente de zero como falha, então não depende dessa diferença. Seus próprios scripts devem fazer o mesmo.

### O que as evidências contêm

A exportação bruta contém as respostas completas do agente, um link para o relatório e um nome de usuário, por isso o fluxo de trabalho nunca a carrega. `evals/evidence.jq` copia apenas uma lista de permissões: as configurações do gate, o status e as contagens da execução, o uso de tokens e, para cada linha, a consulta, a versão do agente, o avaliador, a pontuação, o limite, o rótulo e o motivo do juiz, limitado a 300 caracteres. O motivo pode citar algumas palavras da resposta, então trate o artefato como confidencial. Ele é mantido por 14 dias. Os arquivos brutos são excluídos na etapa de limpeza.

### Execute o gate por conta própria

Antes de confiar na CI, execute o gate nos `evals/azure.eval.yaml` destinos `dev-onboarding`.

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

Pegue `<run-id>` da saída. Passe o código de saída do gate para `run start` A exportação contém respostas completas e um link para o relatório, por isso é ignorada pelo Git. Exclua-a quando terminar. No PowerShell, substitua `--arg gate_exit`. `export.json` por `"$FOUNDRY_PROJECT_ENDPOINT"` e use `$env:FOUNDRY_PROJECT_ENDPOINT` Alternativas `cd lesson-13-agent-cicd\evals`.

### Beta (O Learn também descreve a)

Ação do GitHub `microsoft/ai-agent-evals` , que recebe IDs de agentes como (`v3-beta`). Ela está em `name:version`Beta **e usa uma tag que pode mudar; esta lição não a executou. Se adotá-la, fixe-a em um commit revisado, como qualquer outra ação usada aqui.**, Uma observação sobre a API Evals

### O SDK do OpenAI para Python exibe um aviso de que a API Evals da plataforma OpenAI está obsoleta, com encerramento previsto para 30 de novembro de 2026. As execuções de avaliação desta lição ainda foram concluídas com sucesso em 10 de dezembro de 2026, e as páginas do Learn para

e para a Ação do GitHub, verificadas naquele dia, não mencionam a descontinuação. Esta lição usa `azd ai eval` , o caminho documentado pelo Learn para pipelines. Consulte novamente as páginas do Learn em `azd ai eval`Fontes [antes de usá-lo como base e fique atento a mudanças.](#sources) Proteção de branches

## Proteja

em `main` Configurações **Branches** > **ou em um conjunto de regras** (Exija uma solicitação de pull antes da mesclagem e exija aprovação dos Code Owners. Adicione uma entrada):

- para `CODEOWNERS` para que as alterações no fluxo de trabalho sejam revisadas pelas pessoas responsáveis pelo pipeline. `.github/workflows/` Exija as verificações de status
- Verificações offline **e** Avaliar o agente da solicitação de pull **Exija que as branches estejam atualizadas antes da mesclagem.**.
- Bloqueie pushes forçados e exclusões.
- Uma tarefa obrigatória que é

ignorada **é reportada como** e não bloqueia a mesclagem. É assim que solicitações de pull de forks, solicitações de pull em rascunho e uma variável `Success` não definida `AGENT_EVAL_ENABLED` passam pelo gate ativo. Para contribuições de forks, revise a alteração e, em seguida, envie a branch para seu repositório para que a solicitação de pull venha do mesmo repositório e execute o gate. Trate a ausência de `AGENT_EVAL_ENABLED` como um gate desativado, não como aprovado.

## Controle de custos

| Medida | Como os modelos a utilizam |
| --- | --- |
| Filtros de caminho | Os dois fluxos de trabalho só são executados quando o agente, a avaliação, os casos de teste rápido ou o arquivo do fluxo de trabalho são alterados. |
| Concorrência | A avaliação cancela uma execução anterior da mesma solicitação de pull. As tarefas de implantação entram na fila, para que uma implantação nunca seja interrompida no meio. |
| Regras para ignorar | Solicitações de pull em rascunho, de forks e do Dependabot nunca iniciam a tarefa ativa. |
| Um seletor | A tarefa ativa permanece desativada até que `AGENT_EVAL_ENABLED` seja `true`. |
| Um limite de linhas | `MAX_ROWS` (25) faz a tarefa offline falhar antes que qualquer token seja gasto. |
| Conjuntos de dados pequenos | Uma avaliação com cinco linhas usou cerca de 10 a 12 mil tokens do juiz e levou de 50 a 75 segundos. |

As chamadas ao juiz contam para a cota de tokens por minuto da implantação, então duas solicitações de pull avaliadas simultaneamente podem receber HTTP 429 em uma implantação pequena. Se isso acontecer, use uma implantação separada para a CI. Se um executor morrer antes da etapa de limpeza, o agente temporário e a avaliação permanecem. Faça uma limpeza periódica dos itens restantes: os agentes são nomeados `<agent>-pr<number>-<run id>`, e as avaliações `pr<number>-<run id>-<attempt>`. Excluir uma avaliação não exclui o conjunto de dados que ela leu: depois que os comandos desta lição foram executados novamente, os conjuntos de dados chamados `eval-data-<timestamp>` que correspondiam a `evals/dataset.jsonl` ainda estavam no projeto, então remova esses também (consulte [Limpeza](#clean-up)). Não reexecute gates de solicitações de pull em uma agenda. A avaliação contínua da produção é a [Lição 12](../lesson-12-production-monitoring/README.md).

## Reverter

`rollback.md` é o procedimento operacional. Em resumo: uma reversão é uma alteração de roteamento, não uma nova implantação. Fixe o endpoint na última versão funcional com `azd ai agent endpoint update`e, em seguida, verifique qual versão responde. Não exclua às pressas a versão com problemas. O Learn deixa claro que excluir não é reverter.

## Reforce o pipeline

| Prática | Motivo |
| --- | --- |
| Fixe cada ação em um SHA de commit completo, com a versão em um comentário no final | As tags mudam. Uma tag comprometida é executada no pipeline com suas permissões. |
| Permita que o Dependabot atualize as referências fixadas | Veja o trecho abaixo. Ele atualiza o SHA e o comentário juntos. |
| Ative a política do repositório que exige SHAs de commit completos para as ações | Assim, a plataforma rejeita uma ação não fixada, em vez de depender da revisão. |
| `permissions: {}` no início e, depois, em cada tarefa | Uma tarefa não recebe nada que não tenha solicitado. `id-token: write` aparece apenas nas tarefas que iniciam sessão no Azure. |
| `persist-credentials: false` no checkout | O token da tarefa não fica no repositório baixado. |
| Nunca use `pull_request_target` com código da solicitação de pull | Isso é executado com segredos. Estes modelos usam `pull_request`. |
| Nunca coloque texto `${{ github.event.* }}` dentro de `run:` | Títulos e nomes de branch não confiáveis podem se tornar código de shell. Passe-os por `env:`. |
| Não imprima `azd env get-values` nem a saída bruta de `azd ai agent show` Eles incluem IDs e endpoints. Imprima os dois campos necessários. | Mantenha os IDs fora dos blocos |
| de etapas que não podem ser ocultados `env:` O GitHub imprime os valores de | de uma etapa no início do log, então os modelos passam os IDs de execução por arquivos em `env:` Revise as alterações em `$RUNNER_TEMP`. |
| por meio dos Code Owners `.github/workflows/` Uma solicitação de pull do mesmo repositório pode editar o fluxo de trabalho que recebe acesso ao Azure. A aprovação do ambiente é o segundo controle. | O Dependabot só lê fluxos de trabalho em `evaluation` , então copie primeiro os modelos. Salve isto como |

Solução de problemas `.github/workflows/`Sintoma `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Causa

| Correção | falha com | , nenhum registro de identidade federada correspondente |
| --- | --- | --- |
| `azure/login` O assunto OIDC da tarefa não tem uma credencial federada. Tarefas com `AADSTS70021`usam um assunto de ambiente, e | não cria essas credenciais. `environment:` Adicione uma credencial para `azd pipeline config` etapa 3 | não consegue obter um token de ID `repo:<owner>/<repo>:environment:<name>` ([A tarefa não tem](#add-the-environment-credentials)). |
| `azure/login` Adicione a permissão somente a essa tarefa. | ou `id-token: write`. | falha com um erro de autorização |
| `azd deploy` normalmente HTTP 403 `azd ai agent delete` A identidade não tem a função Foundry User ou Contributor no projeto. (Atribua ambas as funções no escopo do projeto.) | falha em um ambiente azd recém-criado | lê valores que |
| `azd ai agent show` grava no ambiente azd, e um executor recém-criado ainda não tem nenhum valor. | `show` Execute `azd deploy` depois de | na mesma tarefa. `show` funciona em um ambiente recém-criado. `azd deploy` sem `azd ai agent endpoint show` falha em |
| `azd ai agent doctor` (Os agentes hospedados estão ativos `--local-only`) O agente ainda não foi implantado nesse projeto. **Execute** | . O pipeline só usa | antes da implantação. `azd deploy`“Interromper se um commit mais recente tiver sido enviado” `--local-only` Você aprovou ou reexecutou uma execução antiga. |
| Aprove a execução mais recente. Uma reversão é uma nova fixação, não uma reexecução | rollback.md | Um caso de teste rápido falha em ([Pode ser uma regressão real ou uma mudança na redação.](rollback.md)). |
| Leia a resposta no log da tarefa, execute o mesmo caso no seu computador `contains_any` | etapa 2 | e, em seguida, corrija as instruções ou amplie os termos. ([A avaliação tem](#step-2-replay-the-smoke-cases))linhas |
| O mapeamento de respostas padrão gera erros em linhas de chamadas de ferramentas. `errored` Mapeie | para | falha `response` A primeira execução precisa do nome da avaliação e `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` Passe o nome, como faz o fluxo de trabalho. | A etapa do gate termina com o código 2 `--path`. | Uma violação de qualidade |
| consulte | Códigos de saída (Leia a tabela de resumo da tarefa e, em seguida, corrija o agente ou o limite. [avisa que não foi possível ler o estado da extensão](#exit-codes)). | foi executado fora de um projeto azd. O aviso não causa problemas. |
| `azd ai eval` Ignore-o. Verifique se a avaliação foi excluída. | `delete` A avaliação recebe HTTP 429 | A cota da implantação do juiz se esgotou. |
| Aguarde e execute novamente, aumente a cota ou use uma implantação separada para a CI. | Erro “No tests test py” | O agente não tem testes unitários. |
| Adicione testes. Um pipeline sem testes não verifica nada./Agentes restantes com o nome_*.A etapa de limpeza não foi executada. | Exclua-os no portal do Foundry. | Limpeza |
| Se você criou um pipeline real para praticar, remova o que criou: `<agent>-pr<number>-<run id>` | O primeiro comando exclui o agente que o serviço | em |

## descreve, incluindo todas as suas versões. Execute-o na pasta do agente: o azd procura o nome do serviço em

, então um nome de agente diferente do nome do serviço é rejeitado. Adicione

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

para excluir uma versão. `dev-onboarding` remove a avaliação e suas execuções, mas não o conjunto de dados lido. Os conjuntos de dados chamados `azure.yaml` cujas linhas correspondem ao seu `azure.yaml`permanecem no projeto, então liste-os e exclua-os também. Os comandos para conjuntos de dados vêm da extensão Beta separada, e `--version <number>` A Lição 9 `azd ai eval delete` mostra como instalá-la, quais são os comandos e por que verificar as linhas de um conjunto de dados antes de excluí-lo pelo prefixo. Em seguida, exclua os ambientes em `eval-data-<timestamp>` Configurações `evals/dataset.jsonl` Ambientes `azure.ai.dataset` e a variável [e remova os fluxos de trabalho copiados. Excluir o registro do aplicativo remove suas credenciais federadas.](../lesson-9-agent-optimizer/README.md#clean-up) O que foi validado **Verificado em 10 de dezembro de 2026 com azd 1.40.2,** > **1.3.1 e** 1.0.0-beta.2 `AGENT_EVAL_ENABLED` Beta

## Executar ao vivo

em um projeto Microsoft Foundry descartável, executando manualmente, com uma identidade de desenvolvedor, os comandos usados pelos fluxos de trabalho: `azure.ai.agents` A adoção da `azure.ai.evaluations` Lição 4 (**em uma pasta temporária com**).

**e, em seguida,** Os cinco casos de teste rápido

- 5 de 5 aprovados `azure.yaml` , tanto pelo script executor em `azd ai agent init --template`Etapa 2 `azd deploy --no-prompt`.
- quanto pela solicitação simples em (, no bash e no PowerShell.)Fixar o endpoint em uma versão, implantar uma nova versão, promovê-la, verificar a versão servida por meio de [, reverter e](#step-2-replay-the-smoke-cases) A [`rollback.md`](rollback.md)alteração: o próprio
- da Lição 4 coloca `agent_reference.version`no pacote de código. Com `azd ai agent delete --version`.
- excluído, alterar o seletor de versão e executar `.agentignore` novamente não criou uma nova versão. `.agentignore`, `azd package` O gate de avaliação: `azure.yaml` e `azure.yaml` , incluindo o filtro de evidências, um limite por avaliador e os códigos de saída. `azd deploy --no-prompt` O fluxo que cria um agente temporário por solicitação de pull, com limpeza.
- 7 aprovados, 0 reprovados, 8 ignorados `create`, `run start`, `run show --wait --fail-on`, `run output export`7 aprovados, 0 reprovados, 8 ignorados `delete`7 aprovados, 0 reprovados, 8 ignorados
- 7 aprovados, 0 reprovados, 8 ignorados
- `azd ai agent doctor --local-only` (7 aprovados, 0 reprovados, 8 ignorados).

**Verificado offline:** `tests/test_agent_cicd.py` analisa ambos os fluxos de trabalho e verifica os pins, as permissões, os gatilhos, os casos de teste rápido, os arquivos de avaliação, o filtro de evidências e os comandos e sinalizadores neste README. `actionlint` A versão 1.7.12 não relatou nenhum problema no ShellCheck para nenhum dos modelos.

**Não executado:**

- Uma execução de fluxo de trabalho hospedada pelo GitHub, portanto, não foram testados as aprovações de ambiente, o login OIDC a partir de um executor, o comportamento da concorrência enquanto um trabalho aguarda aprovação nem o envio de artefatos.
- `azd pipeline config` e `az ad app federated-credential create`. As descrições vêm do texto de ajuda e do código-fonte do azd.
- A `microsoft/ai-agent-evals` ação.
- O conjunto mínimo de funções do Azure. A reprodução usou uma identidade de desenvolvedor.
- Se a exclusão de um agente também remove sua identidade de agente do Entra.
- Projetos separados de preparação e produção. A reprodução usou um único projeto para ambas as etapas.

## Fontes

- [Configurar CI/CD para agentes hospedados com a CLI do Azure Developer](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (versão prévia)
- [Configurar CI/CD para um agente hospedado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Como executar uma avaliação em uma GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (versão prévia)
- [Executar avaliações de agentes com a CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (versão prévia)
- [Visão geral da extensão de avaliações do Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promover agentes hospedados para produção com a CLI do Azure Developer](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gerenciar agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo de vida de desenvolvimento de agentes no Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agentes hospedados no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autenticar no Azure a partir do GitHub Actions usando OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorar o suporte da CLI do Azure Developer para pipelines de CI/e CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notas de versão do azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Sobre o fortalecimento da segurança com OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gerenciar ambientes para implantação](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referência de uso seguro](https://docs.github.com/en/actions/reference/security/secure-use)
- [Manter suas ações atualizadas com o Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Usar condições para controlar a execução de trabalhos](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) e [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Próximas etapas

- Monitore o agente após o lançamento: [Lição 12: monitoramento em produção](../lesson-12-production-monitoring/README.md).
- Aprimore o agente com base nos rastreamentos dele antes do próximo lançamento: [Lição 9: Otimizador de agentes](../lesson-9-agent-optimizer/README.md).
- Execute trabalhos agendados no seu agente: [Lição 10: rotinas](../lesson-10-routines/README.md).
- Dê memória e habilidades ao agente: [Lição 14: memória e habilidades](../lesson-14-memory-and-skills/README.md).
- Revise a própria implantação: [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->