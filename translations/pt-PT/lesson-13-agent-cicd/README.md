# Aula 13: Publicar agentes com CI/CD

Nas Aulas 4 e 5, implementou manualmente o agente Developer Onboarding com `azd deploy`. Isso funciona para uma primeira versão. Não funciona para a décima: ninguém se lembra de que versão está ativa, ninguém volta a executar as verificações e uma alteração incorreta ao prompt chega aos utilizadores antes de alguém a ler.

Nesta aula, vai criar um pipeline para o mesmo agente. Cada pull request é avaliado. Cada merge é compilado, testado, implementado em staging, sujeito a testes de fumo e promovido para produção apenas após aprovação de uma pessoa. Vai obter dois workflows do GitHub Actions prontos a copiar, um ficheiro de testes de fumo que pode voltar a executar no seu portátil, uma pequena avaliação e um manual de procedimentos para reversão.

> **Estado:** verificado em 10 de dezembro de 2026. O `azd ai eval` comando (da extensão `azure.ai.evaluations` 1.0.0-beta.2) e a `microsoft/ai-agent-evals` GitHub Action estão em **beta**, e algumas partes das orientações Learn sobre CI/CD para agentes alojados estão marcadas como **(pré-visualização)**. Os comandos e os resultados podem mudar. As páginas Learn estão listadas em [Fontes](#sources).

> **O que foi validado:** os testes offline em `tests/test_agent_cicd.py` e `actionlint` verificam ambos os modelos de workflow. Os comandos executados pelos workflows foram reproduzidos manualmente num projeto Microsoft Foundry descartável, com azd 1.40.2 e `azure.ai.agents` 1.3.1. **Não foi executado nenhum workflow alojado no GitHub e `azd pipeline config` não foi executado.** A lista completa está em [O que foi validado](#what-is-validated).

## Objetivos de aprendizagem

No final desta aula, será capaz de:

- Explicar em que difere a entrega de um agente da entrega de uma aplicação comum.
- Configurar a autenticação sem palavra-passe entre o GitHub e o Azure (OIDC), e saber exatamente o que `azd pipeline config` cria.
- Condicionar a aprovação de pull requests a uma taxa de aprovação da avaliação com `azd ai eval`.
- Implementar em staging, executar testes de fumo e promover para produção mediante aprovação, sem enviar tráfego para uma versão não testada.
- Reverter apontando o endpoint para uma versão que se sabe estar correta.
- Manter o pipeline económico, seguro para pull requests de forks e protegido contra ataques à cadeia de fornecimento.

## Pré-requisitos

| Precisa de | Motivo |
| --- | --- |
| O agente alojado da Aula 4, implementado pelo menos uma vez | O pipeline implementa `lesson-4-agentdeployment/hosted-agent`. |
| [Aula 3](../lesson-3-agent-evals/README.md) (avaliações) | A condição reutiliza a ideia de avaliadores pontuados por um juiz. |
| Um repositório do GitHub que possa administrar, com ambientes | Os ambientes contêm as aprovações e as variáveis por fase. No plano GitHub Free, os ambientes só estão disponíveis para repositórios públicos. |
| Azure Developer CLI (`azd`) 1.40.2 ou posterior | Os modelos fixam a versão 1.40.2. |
| A `azure.ai.agents` extensão (1.3.1) | Instale-a com `azd extension install azure.ai.agents --version 1.3.1`. |
| A `azure.ai.evaluations` extensão (**beta**, 1.0.0-beta.2) | Instale-a com `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. O pacote da `microsoft.foundry` extensão não a inclui, por isso instale-a explicitamente. |
| Python 3.13 | Os testes do agente da Aula 4 são executados em CI com a versão 3.13. |
| GitHub CLI (`gh`) | Define variáveis e verifica as versões fixas das actions. |
| `jq` e `yq` (opcional) | Reproduzir os passos do workflow na sua máquina. Os modelos usam as cópias já disponíveis nos executores alojados no GitHub. |
| Permissão para criar um registo de aplicações Microsoft Entra e atribuir funções no projeto Foundry | O OIDC precisa de uma identidade para o pipeline. Peça ajuda a um administrador se não puder fazê-lo. |

Os modelos leem o nome da implementação do modelo da variável `MODEL_DEPLOYMENT` , e o curso utiliza `gpt-5.1` para chat e para o juiz da avaliação. Os modelos são retirados de serviço de acordo com um calendário publicado, por isso consulte o [calendário de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de escolher uma implementação para um pipeline que será executado durante meses.

## Em que difere a entrega de agentes da entrega de aplicações

Um pipeline de agentes tem as mesmas fases que qualquer outro: compilar, testar, implementar e lançar. O que muda é aquilo que cada fase pode garantir.

| Aspeto | Pipeline de aplicação comum | Pipeline de agentes |
| --- | --- | --- |
| O que significa um teste aprovado | A mesma entrada produz a mesma saída. Verifica-se a igualdade. | O mesmo prompt é formulado de maneira diferente de cada vez. **Os casos de fumo** utilizam correspondências parciais flexíveis e sem distinção entre maiúsculas e minúsculas para provar que o agente está ativo e dentro do âmbito. Uma **avaliação** pontua a qualidade: um modelo juiz classifica as respostas num conjunto de dados, e o critério é uma taxa de aprovação, não «tudo verde». |
| O que muda sem um commit | Quase nada: as dependências estão bloqueadas. | As versões da implementação do modelo (são retiradas de serviço, as quotas mudam), assim como os endpoints das ferramentas e o conteúdo do arquivo vetorial. O mesmo commit pode comportar-se de forma diferente na semana seguinte, por isso execute também verificações com regularidade ([Aula 12](../lesson-12-production-monitoring/README.md)). |
| Implementação versus lançamento | A implementação é o lançamento. | `azd deploy` cria uma nova versão imutável do agente **versão**. O endpoint do agente disponibiliza a versão mais recente, a menos que fixe uma versão específica. O lançamento é uma alteração de encaminhamento, por isso fixe primeiro a versão de produção. |
| Reversão | Voltar a implementar a compilação antiga. | Apontar o endpoint para uma versão mais antiga. As versões permanecem até serem eliminadas e os números de versão nunca são reutilizados. |
| Identidades | Uma identidade de implementação. | A identidade do pipeline implementa. A identidade própria de cada agente chama modelos e ferramentas durante a execução. Conceda a cada uma apenas as funções de que necessita. |
| Ambientes | Muitas vezes, uma aplicação com vários slots. | A Learn recomenda um projeto Foundry por ambiente. |
| Custo de uma execução de teste | Minutos de CPU. | Também tokens de modelo. Uma avaliação de cinco linhas utilizou cerca de 10 a 12 mil tokens do juiz e demorou aproximadamente um minuto na reprodução desta aula. |

## O que inclui esta aula

| Percurso | Descrição |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push para `main`: compilar e testar, implementar em staging, executar testes de fumo e, depois, promover para produção após uma aprovação. |
| `workflows/evaluate-agent.yml` | Condição para pull requests: verificações offline para todos e uma avaliação em tempo real para pull requests do mesmo repositório. |
| `smoke-cases.json` | Cinco casos de fumo reproduzíveis, no formato utilizado pelo workflow de testes de fumo do curso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | A definição da avaliação e o respetivo conjunto de dados de cinco linhas. |
| `evals/evidence.jq` | Cria o artefacto de evidências a partir de uma lista de permissões, para que as respostas do agente nunca saiam da execução. |
| `rollback.md` | O manual de procedimentos para reversão. |

Os workflows estão nesta pasta, não em `.github/workflows/`, por isso nunca são executados no repositório do curso. Copie-os para o seu próprio repositório para os utilizar ([passo 5](#step-5-copy-and-adapt-the-templates)).

## Visão geral do pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Condição | Onde | O pipeline é interrompido quando |
| --- | --- | --- |
| Testes unitários | `build-test`, `offline-checks` | Algum teste do agente falha ou o agente não tem testes. |
| `azd ai agent doctor --local-only` | `build-test` | A definição do projeto ou os ficheiros de empacotamento estão incorretos. Não é necessário iniciar sessão no Azure. |
| Casos de fumo | `deploy-staging`, `promote-production` | Uma versão implementada não responde ou sai do âmbito da sua função. |
| Taxa de aprovação da avaliação | `live-eval` | Menos de 80% das linhas são aprovadas. |
| Aprovação do ambiente | `evaluation`, `production` | Um revisor obrigatório ainda não aprovou. |
| Verificação da versão disponibilizada | `promote-production` | O endpoint não disponibiliza a versão que acabou de promover. |

## Passo 1: Executar as verificações na sua máquina

Execute o que o `build-test` job executa, para que um pipeline com falhas nunca o apanhe de surpresa.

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

Em seguida, execute a verificação offline do projeto. Não precisa de iniciar sessão: são utilizados valores de marcador de posição em vez do projeto Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

O comando termina com o código 0 quando pelo menos uma verificação é aprovada e nenhuma falha, com o código 1 quando alguma verificação falha e com o código 2 quando todas as verificações são ignoradas. `azd env new` define o novo ambiente como predefinido, por isso, quando terminar, elimine a pasta `.azure/offline` e execute `azd env select <your-environment>` para voltar ao seu.

## Passo 2: Reproduzir os casos de fumo

`smoke-cases.json` tem o mesmo formato do ficheiro utilizado pelo workflow de testes de fumo do curso. Cada caso envia um prompt para o endpoint Responses do agente e verifica a resposta:

| Verificação | Significado |
| --- | --- |
| `status` | O estado HTTP tem de corresponder. |
| `contains_any` | Pelo menos uma das palavras tem de aparecer. |
| `contains_all` | Todas as palavras têm de aparecer. |
| `contains_none` | Nenhuma das palavras pode aparecer. |

A correspondência não distingue maiúsculas de minúsculas, pelo que tolera reformulações da resposta pelo agente. `save_response_id_as` e `use_previous_response_id` encadeiam duas interações, que é a forma como `threading-turn-2` verifica se o agente se lembra do que lhe disse.

Mantenha os casos de fumo poucos e económicos. Provam que o agente está ativo e dentro do âmbito. A avaliação avalia a qualidade.

O pipeline executa estes casos com a action `JFolberth/ai-smoketest` . Pode executar o mesmo script de execução, fixado no mesmo commit, no seu portátil. Primeiro, implemente o agente e leia a versão que criou:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

O `show` resultado inclui IDs, por isso leia apenas os campos de que precisa: `name`, `version` e `status`.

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

Substitua `--agent-version 1` pela versão `show` indicada. Omita a opção para testar a versão disponibilizada pelo endpoint. Defina `FOUNDRY_PROJECT_ENDPOINT` como `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Elimine `smoke-tests.py` quando terminar. É uma cópia transferida, não faz parte da aula.

## Passo 3: Permitir que o GitHub inicie sessão no Azure sem um segredo

O OpenID Connect (OIDC) permite que um workflow troque um token do GitHub de curta duração por um token do Azure. Não armazena qualquer palavra-passe. O Azure confia numa **credencial federada** que especifica que os tokens deste repositório, com este assunto, podem atuar como esta aplicação. A action `azure/login` faz a troca. `azd config set auth.useAzCliAuth true` Depois, configura o azd para reutilizar essa sessão do Azure CLI.

Há duas formas de criar a identidade:

| | `azd pipeline config` | Manual (portal ou `az`) |
| --- | --- | --- |
| Esforço | Um único comando interativo. | Mais passos. |
| Funções | Atribui Contributor e User Access Administrator por predefinição. `--principal-role` altera as funções. | Atribui as funções indicadas pela Learn: **Foundry User** e **Contributor** no projeto Foundry. |
| Credenciais federadas | Apenas assuntos de branches e pull requests. | Uma por cada assunto utilizado, incluindo ambientes. |
| Variáveis | Escreve variáveis do repositório. | O utilizador escreve-as. |
| Adequado para | Aprendizagem numa subscrição sandbox. | Subscrições partilhadas e de produção. |

### O que `azd pipeline config` faz

`azd pipeline config` é interativo. Não pode ser executado com `--no-prompt`, mesmo quando o azd ativa automaticamente o modo sem pedidos de confirmação em CI. Como altera o seu inquilino, esta aula não o **executou** . A descrição abaixo baseia-se na ajuda do comando e no código-fonte do azd 1.40.2.

```bash
azd pipeline config
```

O comando:

1. Cria ou reutiliza (`--principal-id`, `--principal-name`)um registo de aplicações Microsoft Entra e um principal de serviço.
2. Atribui-lhe funções. Por predefinição, atribui Contributor e User Access Administrator à sua subscrição, o que excede largamente as necessidades de um pipeline de implementação.
3. Adiciona credenciais federadas com o emissor `https://token.actions.githubusercontent.com` e a audiência `api://AzureADTokenExchange`. Os assuntos são `repo:<owner>/<repo>:pull_request`, a sua branch atual e `main`.
4. Define as **variáveis**, do repositório, não os segredos: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` e `AZURE_CLIENT_ID`. Estes IDs não são credenciais. Os segredos só vêm de `pipeline.secrets` em `azure.yaml`.
5. Adiciona um ficheiro de arranque `.github/workflows/azure-dev.yml` quando o seu repositório não tem nenhum. Não tem a versão fixada e inclui um `id-token: write`ao nível superior, por isso utilize os modelos desta aula.

Não **cria** credenciais federadas para ambientes do GitHub. Se utilizou uma versão mais antiga do azd e os parâmetros de Bicep ou Terraform contiverem aspas, barras invertidas ou quebras de linha, execute-o novamente após atualizar para azd 1.40.2, porque essa versão alterou a forma como esses valores são armazenados (consulte as notas de lançamento em [Fontes](#sources)).

Não utilize `--auth-type client-credentials` neste pipeline. Cria um segredo de longa duração, precisamente aquilo que o OIDC evita.

### Adicionar as credenciais do ambiente

Um trabalho que declara `environment:` obtém o assunto OIDC `repo:<owner>/<repo>:environment:<name>`. Cada um dos três ambientes nos modelos precisa da sua própria credencial federada:

| Trabalho | Ambiente | Assunto |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Guarde isto como `credential-production.json`, depois repita para os outros dois, usando o respetivo nome e assunto. Este passo não foi executado para a lição:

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

Em seguida, atribua à identidade as funções que o Learn indica para a implementação de código, **Foundry User** e **Contributor**, no projeto do Foundry de destino. Limite a atribuição ao projeto, não à subscrição. As implementações de contentores precisam de funções adicionais do Azure Container Registry. Utilize um projeto do Foundry separado e, idealmente, uma identidade separada para produção.

## Passo 4: Criar os ambientes e as variáveis

Crie os ambientes em **Definições** > **Ambientes**:

| Ambiente | Utilizado por | Proteção |
| --- | --- | --- |
| `evaluation` | A avaliação ativa do pedido de pull | Revisores obrigatórios. Um pedido de pull do mesmo repositório pode editar o ficheiro do fluxo de trabalho, pelo que esta aprovação é o controlo que impede que código não revisto aceda ao Azure. |
| `staging` | Implementar em staging | Ramos de implementação: `main` apenas. |
| `production` | Promover para produção | Revisores obrigatórios (até seis), **Impedir a auto-revisão**, ramos de implementação: `main` apenas. |

O valor `environment:` de um trabalho determina as variáveis e os segredos do ambiente que lê, e os segredos do ambiente só ficam disponíveis para um trabalho depois de aprovadas as respetivas autorizações. Por isso, os modelos leem os valores do Foundry de cada ambiente. A única exceção é `AGENT_EVAL_ENABLED`: o `live-eval` do trabalho `if:` é avaliado antes de se conhecer o ambiente, pelo que essa opção tem de ser uma variável do **repositório** .

Adicione estas variáveis a **cada** ambiente, com os valores próprios desse ambiente. Utilize `gh variable set` ou a página de definições:

| Nome | Valor |
| --- | --- |
| `AZURE_CLIENT_ID` | O identificador da aplicação do registo de aplicações (do cliente) . |
| `AZURE_TENANT_ID` | O ID do seu inquilino do Entra. |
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

Em seguida, ative a avaliação ativa. Esta está desativada até definir esta variável do repositório:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Segredos ou variáveis?

| Valor | Armazenar como | Motivo |
| --- | --- | --- |
| IDs do cliente, do inquilino e da subscrição | Variável (ou um segredo do ambiente, se a sua organização preferir) | Identificam a identidade. Não são credenciais: é o assunto da credencial federada que determina quem pode iniciar sessão. Os modelos leem `secrets.X || vars.X`, pelo que qualquer uma das opções funciona. |
| Ponto final do Foundry, ID do projeto, nome do modelo | Variável | Configuração. |
| Palavras-passe, chaves, segredos do cliente | Em lado nenhum. | O OIDC elimina-os. Se adicionar algum, guarde-o como segredo do ambiente e nunca o apresente. |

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

Altere estes valores antes de efetuar o push:

| Local | O quê |
| --- | --- |
| `env:` no início de cada ficheiro | `AGENT_DIR`, `SERVICE` (o nome do serviço em `azure.yaml`), `SMOKE_CASES`, e as versões fixadas. |
| `paths:` Os filtros | Os filtros não conseguem ler `env`, pelo que deve também alterar os caminhos literais. |
| `PASS_RATE`, `MAX_ROWS` | O limite da condição e o limite do tamanho do conjunto de dados em `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` e o seu próprio conjunto de dados. |

Todas as ações nos modelos estão fixadas a um SHA de confirmação completo, com a versão num comentário no fim. Verifique você mesmo qualquer versão fixada. O comando apresenta a confirmação para a qual a etiqueta aponta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para `actions/checkout` em `v7.0.1` apresenta `3d3c42e5aac5ba805825da76410c181273ba90b1`, o valor nos modelos.

## Como funciona o fluxo de trabalho de implementação

`deploy-hosted-agent.yml` é executado quando há um push para `main` que altere o agente, os casos de teste rápido ou o fluxo de trabalho, e quando é acionado a pedido. Os `permissions` de nível superior estão vazios. Cada trabalho pede apenas o que necessita, e apenas os dois trabalhos de implementação obtêm `id-token: write`.

### Compilar e testar

`build-test` não tem acesso ao Azure. Instala as dependências do agente, executa os respetivos testes unitários (e falha quando não há testes, porque um pipeline sem testes não protege nada), valida `smoke-cases.json` com `jq`e, em seguida, executa `azd ai agent doctor --local-only` com valores de marcador de posição.

### Implementar em staging

`deploy-staging` é executado no ambiente de `staging` , um de cada vez (`cancel-in-progress: false`, pelo que uma execução mais recente aguarda em vez de interromper uma implementação a meio). Inicia sessão com OIDC e, em seguida:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` é executado num executor novo, pelo que o fluxo de trabalho define todos os valores de que o `azure.yaml` do agente necessita: o inquilino, o ponto final e o ID do projeto, a implementação do modelo e o arquivo vetorial. O fluxo de trabalho escreve o resultado de `show` num ficheiro em `$RUNNER_TEMP` e apresenta apenas a versão e o estado. O estado tem de ser `active`. Em seguida, os casos de teste rápido são executados exatamente nessa versão.

Antes de implementar, o fluxo de trabalho certifica-se de que `azure.yaml` está indicado no `.agentignore`do agente. O azd empacota `azure.yaml` juntamente com o código, a menos que o exclua, e o trabalho de produção edita `azure.yaml` no espaço de trabalho do executor. Sem a exclusão, uma alteração de encaminhamento alteraria o pacote e criaria uma nova versão.

### Promover para produção

`promote-production` aguarda por um revisor. Um revisor pode aprovar horas depois do push, pelo que o trabalho começa com uma salvaguarda: se `main` tiver uma confirmação mais recente do que aquela compilada por esta execução, o trabalho é interrompido. Aprove a execução mais recente. Em seguida:

1. **Encontrar a versão que a produção serve atualmente.** Um executor novo não tem estado do azd para o agente, pelo que o trabalho consulta a API REST do Foundry para saber que versão o ponto final serve. Um erro 404 significa que esta é a primeira versão.
2. **Fixar a produção nessa versão.** O ponto final segue a versão mais recente, a menos que um seletor de versão indique o contrário, e `azd deploy` aplica o seletor em `azure.yaml`. Por isso, o trabalho escreve uma regra de 100 por cento para a versão atual em `azure.yaml`, executa `azd ai agent endpoint update "$SERVICE" --force --no-prompt` e verifica o resultado com `azd ai agent endpoint show "$SERVICE" -o json`. Não é criada nenhuma versão nova.
3. **Implementar a versão candidata.** `azd deploy --no-prompt` cria a nova versão. A produção continua a servir a versão fixada.
4. **Testar a versão candidata** através de uma sessão fixada a uma versão. Uma sessão fixada mantém-se na versão candidata enquanto o respetivo cálculo é executado. Após o tempo limite de inatividade (15 minutos por predefinição) retoma na versão do ponto final.
5. **Promover.** Escreva uma regra de 100 por cento para a versão candidata e execute `endpoint update` novamente.
6. **Verificar.** Um novo pedido sem sessão tem de obter resposta da versão promovida. A resposta indica-a em `agent_reference.version`.
7. **Voltar a testar como os clientes a veem**, sem uma versão.
8. **Reverter em caso de falha.** Se algum passo falhar após a promoção, o trabalho volta a fixar a versão anterior. Nunca elimina a versão candidata. Consulte [rollback.md](rollback.md).

Há três aspetos importantes, e a repetição desta lição confirmou cada um deles:

- O seletor é literal. O azd não expande `${VAR}` dentro de `agentEndpoint`, pelo que o trabalho edita o ficheiro no espaço de trabalho do executor. A edição nunca é confirmada.
- O seletor aceita uma regra a 100 por cento. Uma divisão em duas regras foi rejeitada com HTTP 400, por isso os modelos encaminham todo o tráfego para uma única versão.
- A primeira versão não pode ser sujeita a uma condição. Não há nada a fixar, e o seletor predefinido serve a versão mais recente. A aprovação e o teste rápido em staging continuam a protegê-la.

## Passo 6: Condicionar os pedidos de pull a uma avaliação

`evaluate-agent.yml` tem dois trabalhos.

**`offline-checks`** é executado em todos os pedidos de pull, incluindo os provenientes de forks. Executa os testes do agente, valida os casos de teste rápido, verifica se a definição da avaliação tem um destino de agente e pelo menos um avaliador, e falha se o conjunto de dados estiver vazio, contiver uma linha sem `query`ou tiver mais de `MAX_ROWS` linhas. Não consome tokens.

**`live-eval`** só é executado quando se verificam todas estas condições: a variável do repositório `AGENT_EVAL_ENABLED` está `true`, o pedido de pull é do mesmo repositório, não é um rascunho e o autor não é o Dependabot. Os pedidos de pull de forks e do Dependabot não recebem segredos nem um token OIDC, pelo que nunca chegam a este trabalho. O trabalho:

1. Implementa o código do pedido de pull como um **agente temporário** com o nome `<agent>-pr<number>-<run id>`, atribuindo ao serviço um nome novo na cópia de `azure.yaml`do executor. Cada pedido de pull testa o seu próprio código e nunca altera o agente real.
2. Executa testes rápidos no agente temporário. Cinco pedidos simples comprovam que a implementação funciona antes de a avaliação consumir tokens do avaliador.
3. Regista a avaliação com um nome exclusivo da execução, inicia-a e aguarda:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Cria um artefacto de **evidências** com `evals/evidence.jq`, escreve uma tabela de resumo no trabalho e falha a verificação se a condição da avaliação falhar.
5. Sempre, mesmo em caso de falha ou cancelamento, elimina a avaliação e o agente temporário:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Como funciona a taxa de aprovação

`--fail-on "pass-rate=0.8"` divide o número de linhas aprovadas pelo total de linhas. As linhas com falhas, erros ou ignoradas contam todas contra a execução, pelo que uma linha com erro penaliza tanto como uma resposta errada.

A definição em `evals/azure.eval.yaml` utiliza o avaliador integrado `builtin.relevance` , que atribui uma pontuação de 1 a 5 a cada resposta. Uma linha é aprovada quando a pontuação atinge o limiar do avaliador, que é 3, salvo se definir `initializationParameters.threshold`. A repetição confirmou que é respeitado um limiar por avaliador. O modelo avaliador é obtido de `MODEL_DEPLOYMENT`, pelo que a execução não precisa de outra implementação.

Dois aspetos consumiram tempo na repetição:

- **Mapear a resposta para `{{sample.output_text}}`.** O mapeamento predefinido envia `sample.output_items`, o que gera um erro nas linhas em que o agente chamou a ferramenta MCP alojada. As linhas com erro contam contra a taxa de aprovação.
- **Utilizar o nome da avaliação, não o respetivo ID, na primeira execução.** `azd ai eval run start` precisa de `--eval <name>` e `--path`. O `create` de um executor novo cria sempre um grupo de avaliações, razão pela qual cada execução tem o seu próprio nome e o elimina.

### Códigos de saída

O Learn indica que o comando termina com o código 1 tanto em caso de violação da qualidade como de falha operacional. Na repetição, o azd 1.40.2 com `azure.ai.evaluations` 1.0.0-beta.2 terminou com **2** em caso de violação da qualidade e com **1** em caso de erro operacional. O fluxo de trabalho considera qualquer código de saída diferente de zero uma falha, pelo que não depende desta distinção. Os seus próprios scripts devem fazer o mesmo.

### O que contém o artefacto de evidências

A exportação em bruto contém as respostas completas do agente, uma ligação para um relatório e um nome de utilizador, pelo que o fluxo de trabalho nunca a carrega. `evals/evidence.jq` copia apenas uma lista de permissões: as definições do gate, o estado e as contagens da execução, a utilização de tokens e, para cada linha, a consulta, a versão do agente, o avaliador, a pontuação, o limiar, a etiqueta e uma justificação do juiz limitada a 300 caracteres. A justificação pode citar algumas palavras da resposta, por isso trate o artefacto como sensível. É conservado durante 14 dias. Os ficheiros em bruto são eliminados na etapa de limpeza.

### Execute o gate por si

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

Obtenha `<run-id>` a partir do `run start` resultado. Passe o código de saída do gate a `--arg gate_exit`. `export.json` contém as respostas completas e uma ligação para um relatório, por isso é ignorado pelo Git. Elimine-o quando terminar. No PowerShell, substitua `"$FOUNDRY_PROJECT_ENDPOINT"` por `$env:FOUNDRY_PROJECT_ENDPOINT` e utilize `cd lesson-13-agent-cicd\evals`.

### Alternativas (Beta)

O Learn também descreve a `microsoft/ai-agent-evals` ação do GitHub (`v3-beta`), que recebe IDs de agentes como `name:version`. Está em **Beta**, é uma etiqueta que pode mudar, e esta lição não a executou. Se a adotar, fixe-a numa confirmação revista, como qualquer outra ação aqui.

### Nota sobre a API Evals

O SDK do Python da OpenAI apresenta um aviso de que a API Evals da plataforma OpenAI está obsoleta, com data de encerramento a 30 de novembro de 2026. As execuções de avaliação desta lição ainda foram bem-sucedidas a 10 de dezembro de 2026, e as páginas do Learn para `azd ai eval` e para a ação do GitHub, consultadas nesse dia, não mencionam a obsolescência. Esta lição utiliza `azd ai eval`, o caminho que o Learn documenta para pipelines. Volte a ler as páginas do Learn em [Fontes](#sources) antes de se basear nele, e esteja atento a alterações.

## Proteção de branches

Proteja `main` em **Definições** > **Branches** (ou num conjunto de regras):

- Exija um pedido de pull request antes da integração e aprovação dos Code Owners. Adicione uma entrada `CODEOWNERS` para `.github/workflows/` para que as alterações ao fluxo de trabalho precisem de ser revistas pelas pessoas responsáveis pelo pipeline.
- Exija as verificações de estado **Verificações offline** e **Avaliar o agente do pedido de pull request**.
- Exija que as branches estejam atualizadas antes da integração.
- Impeça os envios forçados e as eliminações.

Uma tarefa obrigatória que é **ignorada** é comunicada como `Success` e não impede a integração. É assim que os pedidos de pull request de forks, os pedidos de pull request em rascunho e um `AGENT_EVAL_ENABLED` não definido passam pelo gate ativo. Para contribuições de forks, reveja a alteração e, em seguida, envie a branch para o seu repositório, para que o pedido de pull request tenha origem no mesmo repositório e execute o gate. Trate a ausência de um `AGENT_EVAL_ENABLED` como um gate desativado, não como um gate aprovado.

## Controlo de custos

| Medida | Como os modelos a utilizam |
| --- | --- |
| Filtros de caminho | Ambos os fluxos de trabalho só são executados quando o agente, a avaliação, os casos de teste de fumo ou o ficheiro do fluxo de trabalho são alterados. |
| Concorrência | A avaliação cancela uma execução anterior do mesmo pedido de pull request. As tarefas de implementação são colocadas em fila, para que uma implementação nunca seja interrompida a meio. |
| Regras de exclusão | Os pedidos de pull request em rascunho, os pedidos de pull request de forks e os pedidos de pull request do Dependabot nunca iniciam a tarefa ativa. |
| Um interruptor | A tarefa ativa permanece desativada até `AGENT_EVAL_ENABLED` estar `true`. |
| Um limite de linhas | `MAX_ROWS` (25) faz falhar a tarefa offline antes de gastar quaisquer tokens. |
| Conjuntos de dados pequenos | Uma avaliação de cinco linhas utilizou cerca de 10 a 12 mil tokens do juiz e demorou 50 a 75 segundos. |

As chamadas ao juiz contam para a quota de tokens por minuto da implementação, pelo que dois pedidos de pull request avaliados em simultâneo podem receber o erro HTTP 429 numa implementação pequena. Se isso acontecer, utilize uma implementação separada para a CI. Se um executor terminar antes da etapa de limpeza, o agente e a avaliação temporários permanecem. De vez em quando, procure os elementos restantes: os agentes têm o nome `<agent>-pr<number>-<run id>`, as avaliações `pr<number>-<run id>-<attempt>`. A eliminação de uma avaliação não elimina o conjunto de dados que leu: depois de os comandos desta lição terem sido repetidos, os conjuntos de dados com o nome `eval-data-<timestamp>` cujas linhas correspondiam a `evals/dataset.jsonl` continuavam no projeto, por isso procure também esses elementos (consulte [Limpeza](#clean-up)). Não volte a executar os gates dos pedidos de pull request segundo uma agenda. A avaliação contínua da produção é [Lição 12](../lesson-12-production-monitoring/README.md).

## Reverter

`rollback.md` é o manual de operações. Em resumo: uma reversão é uma alteração de encaminhamento, não uma nova implementação. Fixe o ponto final na última versão válida com `azd ai agent endpoint update`e, em seguida, verifique qual é a versão que responde. Não elimine precipitadamente a versão com problemas. O Learn é explícito: eliminar não é reverter.

## Reforce o pipeline

| Prática | Motivo |
| --- | --- |
| Fixe cada ação numa SHA de confirmação completa, com a versão num comentário no final | As etiquetas podem mudar. Uma etiqueta comprometida é executada no seu pipeline com as suas permissões. |
| Permita que o Dependabot atualize as fixações | Consulte o excerto abaixo. Atualiza a SHA e o comentário em conjunto. |
| Ative a política do repositório que exige SHAs de confirmação completas para as ações | A plataforma rejeita então uma ação não fixada, em vez de depender da revisão. |
| `permissions: {}` no início e, em seguida, por tarefa | Uma tarefa não recebe nada que não tenha pedido. `id-token: write` só aparece nas tarefas que iniciam sessão no Azure. |
| `persist-credentials: false` na ação de checkout | O token da tarefa não fica no repositório obtido através do checkout. |
| Nunca utilize `pull_request_target` com código do pedido de pull request | É executado com segredos. Estes modelos utilizam `pull_request`. |
| Nunca coloque `${{ github.event.* }}` texto dentro de `run:` | Os títulos e nomes de branches não fiáveis tornam-se código de shell. Passe-os através de `env:`. |
| Não imprima `azd env get-values` nem `azd ai agent show` resultado bruto | Incluem IDs e pontos finais. Imprima os dois campos de que precisa. |
| Mantenha os IDs fora dos blocos `env:` de passos que não pode ocultar | O GitHub apresenta no início do registo os `env:` valores de um passo, por isso os modelos passam os IDs de execução através de ficheiros em `$RUNNER_TEMP`. |
| Reveja as alterações a `.github/workflows/` através dos Code Owners | Um pedido de pull request do mesmo repositório pode alterar o fluxo de trabalho que obtém acesso ao Azure. A aprovação do `evaluation` ambiente é o segundo controlo. |

O Dependabot só lê fluxos de trabalho em `.github/workflows/`, por isso copie primeiro os modelos. Guarde isto como `.github/dependabot.yml`:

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
| `azure/login` falha com `AADSTS70021`, sem registo de identidade federada correspondente | O assunto OIDC da tarefa não tem uma credencial federada. As tarefas que utilizam `environment:` usam um assunto de ambiente, e `azd pipeline config` não cria esses assuntos. | Adicione uma credencial para `repo:<owner>/<repo>:environment:<name>` ([etapa 3](#add-the-environment-credentials)). |
| `azure/login` não consegue obter um token de ID | A tarefa não tem `id-token: write`. | Adicione a permissão apenas a essa tarefa. |
| `azd deploy` ou `azd ai agent delete` falha com um erro de autorização (normalmente HTTP 403) | A identidade não tem a função Foundry User ou Contributor no projeto. | Atribua ambas as funções ao âmbito do projeto. |
| `azd ai agent show` falha num ambiente azd novo | `show` lê valores que `azd deploy` grava no ambiente azd, e um executor novo ainda não tem esses valores. | Execute `show` depois de `azd deploy` na mesma tarefa. `azd ai agent endpoint show` funciona num ambiente novo. |
| `azd ai agent doctor` (sem `--local-only`) falha em **Os agentes alojados estão ativos** | O agente ainda não foi implementado nesse projeto. | Execute `azd deploy`. O pipeline só utiliza `--local-only` antes da implementação. |
| «Parar se tiver sido enviada uma confirmação mais recente» | Aprovou ou voltou a executar uma execução mais antiga. | Aprove a execução mais recente. Uma reversão é uma nova fixação, não uma nova execução ([rollback.md](rollback.md)). |
| Um caso de teste de fumo falha em `contains_any` | Ou existe uma regressão real ou o texto mudou. | Leia a resposta no registo da tarefa, execute o mesmo caso no seu computador ([etapa 2](#step-2-replay-the-smoke-cases)), e depois corrija as instruções ou alargue os termos. |
| A avaliação tem `errored` linhas | O mapeamento de respostas predefinido gera erros nas linhas de chamadas de ferramentas. | Mapeie `response` para `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` falha | A primeira execução precisa do nome da avaliação e de `--path`. | Passe o nome, como faz o fluxo de trabalho. |
| A etapa do gate termina com o código 2 | Uma violação da qualidade (consulte [Códigos de saída](#exit-codes)). | Leia a tabela de resumo da tarefa e, em seguida, corrija o agente ou o limiar. |
| `azd ai eval` avisa que não foi possível ler o estado da extensão | `delete` foi executado fora de um projeto azd. O aviso não representa um problema. | Ignore-o. Confirme que a avaliação foi eliminada. |
| A avaliação atinge o erro HTTP 429 | A quota da implementação do juiz esgotou-se. | Aguarde e volte a executar, aumente a quota ou utilize uma implementação separada para a CI. |
| Erro «Nenhum teste/de teste_*.py» | O agente não tem testes unitários. | Adicione testes. Um pipeline sem testes não valida nada. |
| Agentes restantes com o nome `<agent>-pr<number>-<run id>` | A etapa de limpeza não foi executada. | Elimine-os no portal Foundry. |

## Limpeza

Se criou um pipeline real para praticar, remova o que criou:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

O primeiro comando elimina o agente que o serviço `dev-onboarding` em `azure.yaml` descreve, com todas as respetivas versões. Execute-o na pasta do agente: o azd procura o nome do serviço em `azure.yaml`, pelo que é rejeitado um nome de agente diferente do nome do serviço. Adicione `--version <number>` para eliminar uma versão. `azd ai eval delete` remove a avaliação e as respetivas execuções, mas não o conjunto de dados que leu. Os conjuntos de dados com o nome `eval-data-<timestamp>` cujas linhas correspondem ao seu `evals/dataset.jsonl` permanecem no projeto, por isso enumere-os e elimine-os também. Os comandos dos conjuntos de dados vêm da extensão Beta separada `azure.ai.dataset` e [Lição 9](../lesson-9-agent-optimizer/README.md#clean-up) mostra como a instalar, quais são os comandos e por que razão deve verificar as linhas de um conjunto de dados antes de o eliminar pelo respetivo prefixo. Em seguida, elimine os ambientes em **Definições** > **Ambientes** e a variável `AGENT_EVAL_ENABLED` , e remova os fluxos de trabalho copiados. A eliminação do registo da aplicação remove as respetivas credenciais federadas.

## O que foi validado

Verificado a 10 de dezembro de 2026 com azd 1.40.2, `azure.ai.agents` 1.3.1 e `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Executar em ambiente ativo** num projeto Microsoft Foundry descartável, executando manualmente, com uma identidade de programador, os comandos executados pelos fluxos de trabalho:

- Adotar a `azure.yaml` da Lição 4 numa pasta temporária com `azd ai agent init --template`e, em seguida, `azd deploy --no-prompt`.
- Os cinco casos de teste de fumo (5 de 5 aprovados), tanto através do script executor em [Etapa 2](#step-2-replay-the-smoke-cases) como através do pedido simples em [`rollback.md`](rollback.md), no bash e no PowerShell.
- Fixar o ponto final numa versão, implementar uma nova versão, promovê-la, verificar a versão servida através de `agent_reference.version`, reverter e `azd ai agent delete --version`.
- A `.agentignore` alteração: o próprio `.agentignore`, `azd package` da Lição 4 coloca `azure.yaml` no pacote de código. Com `azure.yaml` excluído, alterar o seletor de versão e executar `azd deploy --no-prompt` novamente não criou nenhuma versão nova.
- O gate de avaliação: `create`, `run start`, `run show --wait --fail-on`, `run output export`e `delete`, incluindo o filtro de evidências, um limiar por avaliador e os códigos de saída.
- O fluxo de trabalho com um agente temporário por pedido de pull request, incluindo a limpeza.
- `azd ai agent doctor --local-only` (7 aprovados, 0 falhados, 8 ignorados).

**Verificado offline:** `tests/test_agent_cicd.py` analisa ambos os fluxos de trabalho e verifica os pins, as permissões, os acionadores, os casos de teste rápido, os ficheiros de avaliação, o filtro de evidências e os comandos e sinalizadores neste README. `actionlint` A versão 1.7.12, com o ShellCheck, não detetou problemas em nenhum dos modelos.

**Não executado:**

- Uma execução de um fluxo de trabalho alojado no GitHub, pelo que não foram testadas as aprovações do ambiente, a autenticação OIDC a partir de um executor, o comportamento da concorrência enquanto uma tarefa aguarda aprovação nem o carregamento de artefactos.
- `azd pipeline config` e `az ad app federated-credential create`. As respetivas descrições provêm do texto de ajuda e do código-fonte do azd.
- A `microsoft/ai-agent-evals` ação.
- O conjunto mínimo de funções do Azure. A reprodução utilizou uma identidade de programador.
- Se a eliminação de um agente também remove a respetiva identidade de agente do Entra.
- Projetos de preparação e produção separados. A reprodução utilizou um único projeto para ambas as fases.

## Fontes

- [Configurar CI/CD para agentes alojados com a Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pré-visualização)
- [Configurar CI/CD para um agente alojado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Como executar uma avaliação numa GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pré-visualização)
- [Executar avaliações de agentes com a CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pré-visualização)
- [Visão geral da extensão de avaliações do Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promover agentes alojados para produção com a Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gerir agentes alojados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo de vida do desenvolvimento de agentes no Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agentes alojados no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autenticar no Azure a partir do GitHub Actions através do OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorar o suporte da Azure Developer CLI para pipelines de CI/CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notas de lançamento do azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Acerca do reforço da segurança com o OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gerir ambientes para implementação](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referência de utilização segura](https://docs.github.com/en/actions/reference/security/secure-use)
- [Manter as suas ações atualizadas com o Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Utilizar condições para controlar a execução de tarefas](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) e [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Passos seguintes

- Monitorize o agente após o lançamento: [Lição 12: monitorização em produção](../lesson-12-production-monitoring/README.md).
- Melhore o agente com base nos respetivos rastos antes do próximo lançamento: [Lição 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Execute tarefas agendadas no agente: [Lição 10: rotinas](../lesson-10-routines/README.md).
- Dê memória e competências ao agente: [Lição 14: memória e competências](../lesson-14-memory-and-skills/README.md).
- Reveja a própria implementação: [Lição 4](../lesson-4-agentdeployment/README.md) e [Lição 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->