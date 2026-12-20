# Lição 8: agentes hospedados em seu próprio cluster AKS (Prévia)

Na [Lição 4](../lesson-4-agentdeployment/README.md) você implantou um agente hospedado, e o Microsoft
Foundry o executou para você. Na [Lição 5](../lesson-5-hosted-agents-production/README.md) você
aprendeu a governá-lo. Para muitas equipes, esse é o ponto certo para parar.

Algumas organizações têm mais um requisito: **as cargas de trabalho dos agentes devem ser executadas dentro do
limite do Kubernetes que elas já operam**, com sua própria rede, políticas, monitoramento e
planejamento de capacidade. O recurso do Foundry de **agente hospedado em seu próprio cluster AKS** também chamado de
**traga seu próprio AKS (BYO AKS)**, foi criado para esse caso. Seu agente é executado em um cluster do Azure
Kubernetes Service (AKS) que pertence a você, e o **Foundry Agent Service continua sendo o local onde
você o implanta, cria versões e invoca**.

> **Prévia.** O agente hospedado em seu próprio cluster AKS está em **versão prévia pública**. Os
> [Termos de Uso Suplementares para Versões Prévias do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> se aplicam, o conjunto de recursos pode mudar e o próprio exemplo da Microsoft é descrito como *não* um
> modelo pronto para produção. Também é necessário ter uma assinatura e uma região habilitadas para a
> versão prévia. Os nós do AKS, a implantação do modelo, o registro de contêineres, o armazenamento e a telemetria geram
> **custos do Azure**.

> **O que é validado neste repositório.** A ferramenta de pré-verificação, o agente de exemplo, o
> manifesto e os testes desta lição são cobertos por verificações de CI offline, sem uma conta do Azure.
> A imagem do contêiner foi compilada localmente: `/readiness` retornou HTTP 200 e a verificação de integridade do Docker
> foi aprovada. O fluxo de trabalho hospedado no GitHub ainda não foi executado. As etapas de
> provisionamento, implantação e verificação do cluster seguem o Microsoft Learn e o
> exemplo oficial, mas este curso ainda **não as executou de ponta a ponta**: elas exigem uma
> assinatura habilitada para a versão prévia e nós do AKS faturáveis. Em particular, a `gpt-5.1` implantação com
> `FoundryChatClient` é a opção escolhida neste curso; o exemplo oficial usa `gpt-oss-120b`. Consulte o
> [artigo sobre disponibilidade do recurso](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para saber o status atual antes de planejar com base em um recurso.

## Objetivos de aprendizagem

Ao final desta lição, você será capaz de:

- Decidir quando hospedar um agente em **seu próprio cluster AKS** em vez de usar a hospedagem gerenciada pelo Foundry.
- Explicar **quem opera o quê** (Foundry, você e Azure) e quais **identidades** estão envolvidas.
- Listar as **limitações da versão prévia** que afetam seu projeto antes de começar a implementação.
- **Verificar um cluster AKS** em relação aos requisitos documentados usando uma ferramenta de pré-verificação executável.
- Ler um `azure.yaml` que conecta um projeto do Foundry a um cluster e implanta um **contêiner**
  agente hospedado.
- Implantar, invocar e monitorar o agente, e saber quais partes você precisa monitorar por conta própria.

---

## Pré-requisitos

1. Concluiu a [Lição 4](../lesson-4-agentdeployment/README.md) (e sabe o que é um agente hospedado)
   e leu a [Lição 5](../lesson-5-hosted-agents-production/README.md).
2. Uma assinatura e uma região do Azure **habilitadas para a versão prévia do BYO AKS**. Para permitir que o Foundry crie
   as identidades de suporte e as atribuições de função, sua conta precisa da função **Owner**, ou
   **Contributor** além de **Role Based Access Control Administrator**, na assinatura.
   Um administrador pode provisioná-las previamente; consulte
   [preparação manual dos recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Cota para uma implantação `gpt-5.1` Global Standard e para o pool de nós do agente AKS.
4. Ferramentas locais: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ou posterior**, Python 3.13,
   `kubectl` e Azure `kubelogin`.
5. As extensões usadas pela versão prévia:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para as partes offline desta lição (a ferramenta de pré-verificação e os testes) você só precisa das
dependências do curso na raiz do repositório (`python -m pip install -r requirements.txt`).

---

## 1. Por que hospedar agentes em seu próprio cluster AKS?

Pense nisso como uma escolha de **onde a computação é executada**. O código do agente, o protocolo Responses e
a forma como você chama o agente continuam iguais. Só muda quem é responsável pelas máquinas subjacentes.

| Escolha... | Quando |
|---|---|
| **Hospedagem gerenciada pelo Foundry** (Lições 4 e 5) | Você quer o mínimo de trabalho operacional. A Microsoft executa a infraestrutura de hospedagem. Essa é a opção padrão e oferece o maior número de recursos. |
| **Seu próprio cluster AKS** (esta lição) | A política exige que as cargas de trabalho sejam executadas dentro do seu limite do Kubernetes; você já tem práticas de governança, rede, monitoramento e capacidade para AKS; ou precisa de rede, identidades, armazenamento e registro gerenciados pelo cliente para a computação do agente. |

A responsabilidade é **compartilhada**:

| A Microsoft gerencia | Você gerencia |
|---|---|
| o Foundry Agent Service e suas APIs | o cluster AKS, os pools de nós, as versões do Kubernetes e as imagens dos nós |
| a implantação e atualização dos componentes do Foundry instalados no seu cluster | as redes virtuais, o DNS, as rotas, os firewalls e os pontos de extremidade privados |
| a orquestração do agente e o roteamento autenticado das invocações | as identidades gerenciadas, as atribuições de função, o armazenamento e o Azure Container Registry |
| a integridade do serviço Foundry | o código do agente, as imagens de contêiner, a capacidade do cluster e seu próprio monitoramento |

> **Ponto principal:** O BYO AKS transfere as **operações** para você. Se ninguém na sua equipe quiser aplicar patches às imagens dos
> nós e dimensionar os pools de nós, continue usando a hospedagem gerenciada pelo Foundry.

---

## 2. Como funciona

O Foundry continua sendo o **ponto de entrada do serviço**. O agente é executado como uma carga de trabalho do Kubernetes em um
pool de nós dedicado e isolado no seu cluster. Os componentes instalados pelo Foundry (uma extensão do AKS)
convertem as implantações de agentes em recursos do Kubernetes e encaminham as solicitações para eles.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Cinco identidades mantêm as responsabilidades separadas. Saber qual é qual poupa horas de
depuração:

| Identidade | Finalidade |
|---|---|
| **Você (o operador)** | Cria a configuração de hospedagem e implanta agentes. Não é usada pelo agente em execução. |
| **Identidade gerenciada de hospedagem** | O Foundry a usa para instalar e gerenciar os componentes do Foundry no seu cluster. |
| **Identidade gerenciada da carga de trabalho** | Usada pelas cargas de trabalho do agente para acessar o armazenamento de instantâneos de sessão. |
| **Identidade do kubelet do AKS** | Autentica o nó quando ele extrai a imagem do agente do Azure Container Registry. O contêiner do agente não extrai sua própria imagem. |
| **Identidade da instância do agente** | A identidade do próprio agente implantado. Ela precisa de acesso ao seu **modelo**. |

As sessões do agente são suspensas e retomadas arquivando o diretório inicial de cada sessão em uma
conta de armazenamento **que pertence a você**. A Microsoft gerencia seu conteúdo, que pode ser alterado ou excluído
sem aviso prévio. Trate-o como estado da plataforma, não como local para seus próprios dados.

Leia o artigo completo sobre [arquitetura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para saber mais sobre fluxos de rede, TLS interno e tratamento de certificados.

---

## 3. Verifique os limites antes de começar

Muitos recursos de agentes hospedados funcionam da mesma forma nas duas opções de hospedagem, mas nem todos. Planeje
considerando estas diferenças (status da versão prévia em dezembro de 2026; sempre confira novamente o
[artigo sobre disponibilidade do recurso](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Não é compatível na versão prévia:**

- **Implantar a partir do código-fonte.** O `azure.yaml` da Lição 4 `codeConfiguration`usa
  . No AKS, você **precisa fornecer uma** imagem de contêiner
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- em vez disso; por isso, esta lição tem seu próprio agente.
- Publicação direta no Microsoft 365 Copilot e no Teams.
- Comandos de computação de sessão e portas de sessão expostas.
- Governança do Azure Policy para saída de rede, instantâneos de memória na inicialização e catálogo privado de habilidades. **O**. Microsoft Copilot harness (É um ambiente de execução para agentes de prompt
  [consulte a](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  Lição 5

**por isso, não se aplica aqui.:**

- Disponível, com diferenças **As sessões simultâneas dependem da**, capacidade do seu pool de nós
- e não de um limite fixo da plataforma.
- A política de saída de rede está disponível, exceto para cabeçalhos respaldados por segredos. **O Terraform funciona como** Terraform independente `azd`.
- mas não por meio de (Registros de terceiros) (JFrog, Harbor) funcionam por meio de um provedor de credenciais do Kubernetes que você
  instala nos nós.

**Problema conhecido:** nas regiões Japan West, Poland Central, Switzerland West, UK West e West Central US,
o tráfego do Foundry para seu cluster usa a **rede** pública, mesmo com uma rede
virtual personalizada.

---

## 4. Etapa 1: Verifique seu cluster

Um cluster que está quase certo falha tarde e lentamente. A versão prévia exige configurações específicas, então
verifique-as primeiro. Esta lição inclui [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), uma pequena ferramenta que
lê a saída de `az aks show` e informa cada requisito documentado como **APROVADO**, **REPROVADO**
ou **AVISO**.

| Área | Requisito |
|---|---|
| Cluster | AKS **Standard** (e não Automatic), Kubernetes **1.31 ou posterior**, identidade gerenciada (e não uma entidade de serviço) |
| Rede | **Azure CNI Overlay** ou **Azure CNI Pod Subnet**, com **política de rede** habilitada (kubenet e Azure CNI Node Subnet não são compatíveis) |
| Identidade | **emissor OIDC** e **Workload Identity** habilitados |
| Pool de agentes | Um pool **User** dedicado, com **Azure Linux** e **`KataVmIsolation`**, pelo menos um nó, imagem do nó `AKSAzureLinux-V3katagen2-202608.14.0` ou posterior e o rótulo `agents.ai.azure.com/sandbox-node=true` |
| Estado | O cluster **e** o pool de agentes informam ambos `Succeeded` |
| Região | O cluster está na **mesma região** que a conta do Foundry, na mesma assinatura |

Execute-a no seu cluster (em modo somente leitura; ela apenas chama `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Ou execute-a com uma saída salva, sem nenhum acesso ao Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Veja como fica um cluster com alguns erros (este é um exemplo sintético):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

O código de saída é `0` quando nada falha, `1` quando um requisito falha e `2` quando não é possível ler o cluster
para que você possa usá-la em um pipeline. Ela nunca imprime IDs de assinatura ou de recursos.

> **Um resultado aprovado é necessário, mas não suficiente.** A ferramenta não verifica a rede nem as
> regras de firewall, permissões, cotas ou habilitação da versão prévia.

Não tem um cluster compatível? O repositório oficial de exemplos,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
inclui um `provision_aks` script que cria um (Azure CNI Overlay, OIDC, Workload Identity
e um pool de sandbox Kata). Execute-o uma vez sem `-Apply` para revisar o plano primeiro e, em seguida, execute
a pré-verificação no resultado.

---

## 5. Etapa 2: Planeje a rede e as permissões

O Foundry precisa acessar seu cluster, e seus agentes precisam acessar as dependências. Analise as
[regras de rede e firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**antes** de provisionar. Os pontos que mais costumam ser importantes:

- **Entrada.** O Foundry acessa o `foundry-router` serviço no cluster. Com rede
  privada, permita TCP 443 da sub-rede delegada do Foundry (uma `/27` sub-rede igual ou maior
  delegada `Microsoft.App/environments`) ao balanceador de carga interno. Se sua conta do Foundry
  não usar injeção em rede virtual privada (e nas regiões com problemas conhecidos listadas abaixo,),
  o Foundry usa um **balanceador de carga** público: permita TCP 443 para o IP dele a partir da
  `AzureMachineLearning` service tag (`AzureCloud` nas regiões East US 2 e Sweden Central)e não
  coloque um proxy ou firewall de aplicativo Web que encerre o TLS na frente dele.
- **Saída.** Permita o acesso à extensão do AKS, ao Microsoft Container Registry, ao Microsoft Entra ID,
  ao seu registro, ao armazenamento de instantâneos de sessão, à telemetria e aos pontos de extremidade do Foundry. Não aplique
  inspeção de TLS ao plano de controle do AKS, ao Microsoft Container Registry ou ao login do Entra.
- **O bloqueio desses pontos de extremidade pode fazer o provisionamento ou as atualizações da extensão expirarem**, portanto, um
  processo `azd provision` paralisado geralmente indica um problema de firewall.

---

## 6. Etapa 3: Leia o agente e o manifesto

O exemplo é intencionalmente pequeno para que a **hospedagem** seja o foco da lição, não o agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** é um agente comum do Microsoft Agent Framework, disponibilizado por meio de
`ResponsesHostServer`, exatamente como na Lição 4. A única adição é uma ferramenta,
`describe_runtime`, que informa fatos sobre o processo que responde (nome do host, versão do Python
e se as variáveis de serviço do Kubernetes estão presentes). As instruções dizem ao modelo para informar
somente o que a ferramenta retorna, então o agente nunca *afirma* que está em execução no AKS sem evidências.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** compila a imagem. Uma imagem de agente hospedado precisa escutar
na porta **8088** e responder `/readiness`, como faz a da Lição 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** é onde aparece o BYO AKS. Três partes são importantes:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` indica `azd` a qual cluster conectar o projeto Foundry.
  Sem isso, `azd` não cria essa conexão. (Se você criar o recurso Foundry no
  portal do Azure e escolher **Cluster AKS conectado**, o portal faz a conexão e você
  remove este bloco.)
- `docker` com `remoteBuild: true` implanta um **contêiner**. Não há `codeConfiguration`,
  porque a implantação do código-fonte não tem suporte no AKS.
- A implantação do modelo é `gpt-5.1`, o padrão do curso. O exemplo oficial da Microsoft usa
  `gpt-oss-120b` e troca as bibliotecas cliente para isso; este exemplo mantém o mesmo
  `FoundryChatClient` que o restante do curso.

> **Observação.** A conta Foundry e o cluster AKS devem estar na **mesma região** e na mesma
> assinatura. Defina `AZURE_LOCATION` como a região do cluster.

---

## 7. Etapa 4: provisionar e implantar

Execute estes comandos em `lesson-8-hosted-agents-on-aks`. Eles criam recursos faturáveis. Substitua os
espaços reservados pelos seus próprios valores e **nunca os confirme no controle de versão**; `azd` armazena valores de ambiente em
uma pasta ignorada pelo git. `.azure/` pasta.

**1. Habilite a visualização prévia no shell que executa `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Crie um ambiente e aponte-o para o seu cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Provisione o Foundry (conta, projeto, modelo e conexão com o AKS), depois implante o agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continue quando o JSON contiver `instance_identity.principal_id`. Essa é a **instância do agente
identidade** da Etapa 2.

**4. Dê ao agente acesso ao modelo.** A extensão não atribui essa função para você. Use
a **entidade de segurança da instância do agente** e não a identidade de hospedagem ou de carga de trabalho, e defina o escopo como a
conta Foundry que hospeda a implantação do modelo:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Verifique a prontidão e converse com o agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

A segunda resposta deve incluir `ORCHID`, o que mostra que a sessão Foundry manteve a
conversa. `azd ai agent doctor` não testa as chamadas ao modelo, então a invocação é o teste real.
As atribuições de função podem levar alguns minutos para serem propagadas; se a primeira chamada falhar com um
erro de autorização, aguarde e tente novamente.

---

## 8. Etapa 5: verificar e operar

Use **comandos somente de leitura** para ver como o Foundry posicionou seu agente. O Foundry gerencia esses
recursos, então apenas consulte-os, sem alterá-los.

As três ferramentas do Kubernetes (`az aks get-credentials`, `kubelogin` e `kubectl`) devem usar todas
o **mesmo arquivo kubeconfig**. Esta lição usa um arquivo dedicado para que os comandos não alterem os contextos dos
outros clusters, e define `KUBECONFIG` para que todas as ferramentas o encontrem. Uma variável de ambiente
dura somente até o shell atual ser encerrado, então execute todos estes comandos na mesma sessão.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Na lista de namespaces, procure por `foundry-system` e pelo namespace do seu projeto. O serviço
`foundry-router` deve ter um IP de balanceador de carga (e não `<pending>`) e o pod dele deve
estar `Ready`. A pasta `.azure/` é ignorada pelo git, então o kubeconfig nunca será incluído em um commit.

Leia os próprios logs do agente pelo Foundry, usando o ID da sessão exibido por `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

No AKS, a observabilidade tem duas camadas. O Foundry registra **rastreamentos de invocação do lado do serviço** no recurso do
Application Insights conectado ao seu projeto. **Você** é
responsável pela integridade dos nós, do Kubernetes, da rede, do registro e do armazenamento, além de qualquer coletor OpenTelemetry que você executar.

**Solução de problemas**

| Sintoma | Verificação |
|---|---|
| `azd provision` ou a instalação da extensão expira | Regras de saída para a extensão AKS e os endpoints do Microsoft Container Registry |
| `azd provision` falha com erro de permissão | Você precisa de Owner ou de Contributor mais Role Based Access Control Administrator. Caso contrário, peça a um administrador para [preparar os recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| A invocação falha com erro de autorização do modelo | A função está atribuída à entidade de segurança da **instância do agente** e tem como escopo a **conta que hospeda o modelo**; aguarde a propagação |
| Ainda não há `instance_identity.principal_id` nenhum | A implantação não terminou. Aguarde e execute novamente `azd ai agent show --output json` e `azd ai agent doctor` |
| O Foundry não consegue acessar o cluster | `foundry-router` tem um IP de balanceador de carga, a regra de entrada corresponde a ele e a região não está na lista de problemas conhecidos |
| A configuração do AKS não é reconhecida por `azd` | Você definiu `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` em **esse** shell, e sua `microsoft.foundry` extensão oferece suporte ao BYO AKS (a observação do exemplo oficial é que o pacote padrão talvez ainda não inclua um recurso de visualização prévia) |
| `kubectl` mostra o cluster errado ou pede que você entre | `KUBECONFIG` aponta para o arquivo da lição **neste shell**. Execute `kubectl config current-context`, depois execute `kubelogin convert-kubeconfig -l azurecli` novamente |

Consulte o
[guia oficial de solução de problemas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para diagnósticos mais detalhados.

Para conhecer os critérios de avaliação de pull requests, os testes básicos e a promoção gradual de versões do agente, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

Para conhecer os critérios de avaliação de pull requests, os testes básicos e a promoção gradual de versões do agente, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 9. Limpeza

Os nós do AKS, o registro, o armazenamento e a implantação do modelo continuam gerando custos até que você os exclua
Quando terminar, siga o processo aprovado pela sua organização, por exemplo, excluindo o
grupo de recursos que contém os recursos do Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Exclua o cluster AKS separadamente se você o criou para esta lição e remova o arquivo kubeconfig local
para que não restem credenciais do cluster. Não exclua recursos que não sejam seus.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testar as partes offline

Na raiz do repositório:

```bash
python -m unittest -v tests.test_aks_hosting
```

Os testes verificam todos os requisitos de pré-verificação (e se cada um deles pode falhar), tanto a CLI do Azure quanto as grafias das propriedades da API REST do
ARM, que o relatório nunca imprime IDs de recursos e as invariantes do manifesto
(conecta o AKS, implanta um contêiner, não usa `codeConfiguration`), e que o agente é iniciado e responde
`/readiness` em processo. A CI também executa `azd ai agent doctor --local-only` no manifesto.

---

## Exercícios práticos

1. **Identifique o erro.** Salve a saída de `az aks show` para um cluster de teste e execute a pré-verificação.
   Corrija cada verificação com falha ou explique por que não é possível alterá-la em um cluster existente.
2. **Escolha um host.** Para (a) uma demonstração em um hackathon, (b) um banco cuja política exige que toda a computação ocorra dentro
   do Kubernetes da própria assinatura, e (c) uma equipe sem experiência com Kubernetes, decida entre
   a hospedagem gerenciada pelo Foundry e seu próprio cluster AKS, e justifique a escolha.
3. **Leia o manifesto.** Em `azure.yaml`, encontre a linha que determina onde o agente é executado. O que
   acontece com o mesmo `azure.yaml` se você a excluir?
4. **Mapeie as identidades.** Para cada etapa (busca da imagem, instantâneo da sessão, chamada ao modelo, instalação da extensão
   Foundry), indique a identidade que a executa.
5. **Converta um agente da Lição 4.** O que você precisa alterar no `azure.yaml` da Lição 4 para implantar
   o agente no AKS, e quais recursos da Lição 4 você perderia?

---

## Recursos

- [Agente hospedado em seu próprio cluster AKS (visualização prévia)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Início rápido: implantar um agente hospedado no AKS (visualização prévia)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Pré-requisitos e requisitos do AKS (visualização prévia)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arquitetura e recursos (visualização prévia)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilidade e limitações de recursos (visualização prévia)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurar regras de rede e firewall para BYO-AKS (visualização prévia)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Preparar manualmente recursos para agentes hospedados em seu cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Solucionar problemas de agentes hospedados em seu próprio cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Exemplo oficial: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agentes hospedados no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentação do Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->