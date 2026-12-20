# Lição 8: Agentes alojados no seu próprio cluster AKS (Pré-visualização)

Na [Lição 4](../lesson-4-agentdeployment/README.md) implementou um agente alojado e a Microsoft
Foundry executou-o por si. Na [Lição 5](../lesson-5-hosted-agents-production/README.md) aprendeu
a governá-lo. Para muitas equipas, esse é o ponto certo para parar.

Algumas organizações têm mais um requisito: **as cargas de trabalho dos agentes têm de ser executadas dentro do
limite de Kubernetes que já operam**, com a sua própria rede, políticas, monitorização e
planeamento de capacidade. A funcionalidade do Foundry **agente alojado no seu próprio cluster AKS** também denominada
**traga o seu próprio AKS (BYO AKS)**, foi concebida para esse caso. O seu agente é executado num cluster do Azure
Kubernetes Service (AKS) que lhe pertence, e o **Foundry Agent Service continua a ser o local onde
o implementa, cria versões e invoca-o**.

> **Pré-visualização.** O agente alojado no seu próprio cluster AKS está em **pré-visualização pública**. Aplicam-se os
> [Termos de Utilização Suplementares para Pré-visualizações do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , o conjunto de funcionalidades pode mudar e o próprio exemplo da Microsoft é descrito como *não* um
> modelo pronto para produção. Também requer uma subscrição e uma região ativadas para a
> pré-visualização. Os nós do AKS, a implementação do modelo, o registo de contentores, o armazenamento e a telemetria implicam todos
> **custos do Azure**.

> **O que é validado neste repositório.** A ferramenta de verificação prévia, o agente de exemplo, o
> manifesto e os testes nesta lição são abrangidos por verificações de CI offline, sem uma conta do Azure.
> A imagem do contentor foi criada localmente: `/readiness` devolveu HTTP 200 e a verificação de estado do Docker
> foi aprovada. O fluxo de trabalho alojado no GitHub ainda não foi executado. As etapas de
> aprovisionamento, implementação e verificação do cluster seguem o Microsoft Learn e o
> exemplo oficial, mas este curso não **as executou de ponta a ponta**: requerem uma
> subscrição ativada para a pré-visualização e nós AKS faturáveis. Em particular, a `gpt-5.1` implementação com
> `FoundryChatClient` é a opção deste curso; o exemplo oficial usa `gpt-oss-120b`. Consulte o
> [artigo sobre disponibilidade da funcionalidade](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para verificar o estado atual antes de planear com base numa funcionalidade.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Decidir quando alojar um agente no **seu próprio cluster AKS** em vez de recorrer ao alojamento gerido pelo Foundry.
- Explicar **quem opera o quê** (Foundry, você e Azure) e quais as **identidades** envolvidas.
- Enumerar as **limitações** da pré-visualização que afetam a conceção antes de começar a construir.
- **Verificar um cluster AKS** face aos requisitos documentados com uma ferramenta de verificação prévia executável.
- Ler um `azure.yaml` que liga um projeto Foundry a um cluster e implementa um **contentor**
  agente alojado.
- Implementar, invocar e monitorizar o agente, e saber que partes tem de monitorizar por si.

---

## Pré-requisitos

1. Concluiu a [Lição 4](../lesson-4-agentdeployment/README.md) (, sabe o que é um agente alojado)
   e leu a [Lição 5](../lesson-5-hosted-agents-production/README.md).
2. Uma subscrição e região do Azure **ativadas para a pré-visualização BYO AKS**. Para permitir que o Foundry crie
   as identidades de suporte e as atribuições de funções, a sua conta precisa da função **Proprietário**, ou
   **Contribuidor** , além de **Administrador do Controlo de Acesso Baseado em Funções**, na subscrição.
   Um administrador pode aprovisioná-las previamente; consulte
   [preparação manual dos recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota para uma implementação `gpt-5.1` Global Standard e para o conjunto de nós do agente AKS.
4. Ferramentas locais: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ou posterior**, Python 3.13,
   `kubectl` e Azure `kubelogin`.
5. As extensões utilizadas pela pré-visualização:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para as partes offline desta lição, (a ferramenta de verificação prévia e os testes,) só precisa das
dependências do curso a partir da raiz do repositório (`python -m pip install -r requirements.txt`).

---

## 1. Porquê alojar agentes no seu próprio cluster AKS?

Pense nisto como escolher **onde reside o processamento**. O código do agente, o protocolo Responses e
a forma como chama o agente permanecem iguais. Só muda quem é proprietário das máquinas subjacentes.

| Escolha... | Quando |
|---|---|
| **alojamento gerido pelo Foundry** (Lições 4 e 5) | Pretende o mínimo de trabalho operacional. A Microsoft gere a infraestrutura de alojamento. Esta é a predefinição e tem mais funcionalidades. |
| **O seu próprio cluster AKS** (esta lição) | As políticas exigem que as cargas de trabalho sejam executadas no seu limite de Kubernetes; já dispõe de práticas de governação do AKS, rede, monitorização e capacidade; ou precisa de rede, identidades, armazenamento e registo geridos pelo cliente para o processamento do agente. |

A responsabilidade é **partilhada**:

| A Microsoft gere | Você gere |
|---|---|
| O Foundry Agent Service e as respetivas APIs | O cluster AKS, os conjuntos de nós, as versões do Kubernetes e as imagens dos nós |
| A implementação e atualização dos componentes do Foundry instalados no seu cluster | Redes virtuais, DNS, rotas, firewalls e pontos finais privados |
| A orquestração dos agentes e o encaminhamento autenticado das invocações | Identidades geridas, atribuições de funções, armazenamento e Azure Container Registry |
| O estado de funcionamento do serviço Foundry | O código do agente, as imagens dos contentores, a capacidade do cluster e a sua própria monitorização |

> **Ponto-chave:** O BYO AKS transfere as **operações** para si. Se ninguém na sua equipa quiser aplicar patches às imagens dos
> nós e dimensionar os conjuntos de nós, continue a utilizar o alojamento gerido pelo Foundry.

---

## 2. Como funciona

O Foundry continua a ser o **ponto de entrada do serviço**. O agente é executado como uma carga de trabalho do Kubernetes num
conjunto de nós dedicado e isolado no seu cluster. Os componentes instalados pelo Foundry (uma extensão do AKS)
traduzem as implementações dos agentes em recursos do Kubernetes e encaminham os pedidos para estes.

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
| **Você (o operador)** | Cria a configuração de alojamento e implementa agentes. Não é utilizada pelo agente em execução. |
| **Identidade gerida de alojamento** | O Foundry utiliza-a para instalar e gerir os componentes do Foundry no seu cluster. |
| **Identidade gerida da carga de trabalho** | Utilizada pelas cargas de trabalho dos agentes para aceder ao armazenamento de instantâneos de sessão. |
| **Identidade kubelet do AKS** | Autentica o nó quando este obtém a imagem do agente do Azure Container Registry. O contentor do agente não obtém a sua própria imagem. |
| **Identidade da instância do agente** | A identidade do próprio agente implementado. Precisa de acesso ao seu **modelo**. |

As sessões dos agentes são suspensas e retomadas arquivando o diretório pessoal de cada sessão numa
conta de armazenamento **que lhe pertence**. A Microsoft gere o respetivo conteúdo, que pode ser alterado ou eliminado
sem aviso prévio. Trate-o como estado da plataforma, não como local para os seus próprios dados.

Leia o artigo completo sobre [arquitetura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para conhecer os fluxos de rede, o TLS interno e o processamento de certificados.

---

## 3. Verifique os limites antes de começar a construir

Muitas funcionalidades dos agentes alojados funcionam da mesma forma em ambas as opções de alojamento, mas nem todas. Planeie
tendo em conta estas diferenças (estado à data da pré-visualização de dezembro de 2026; volte sempre a consultar o
[artigo sobre disponibilidade da funcionalidade](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Não suportado na pré-visualização:**

- **Implementar a partir do código-fonte.** A `azure.yaml` utiliza `codeConfiguration`. No AKS,
  tem de fornecer uma **imagem de contentor** em vez disso, motivo pelo qual esta lição tem a sua própria
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publicação direta no Microsoft 365 Copilot e no Teams.
- Comandos de computação de sessão e portas de sessão expostas.
- Governação do Azure Policy para saída de rede, instantâneos de memória no arranque e catálogo privado de competências.
- O **Microsoft Copilot harness**. é um runtime para agentes de prompts (consulte
  [Lição 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  , pelo que não se aplica aqui.

**Disponível, com diferenças:**

- As sessões simultâneas dependem da **capacidade do seu conjunto de nós**, , não de um limite fixo da plataforma.
- A política de saída de rede está disponível, exceto no caso de cabeçalhos suportados por segredos.
- O Terraform funciona como **Terraform autónomo** , mas não através do `azd`.
- Os registos de terceiros (JFrog, Harbor) funcionam através de um fornecedor de credenciais do Kubernetes que
  instala nos nós.

**Problema conhecido:** nas regiões Japão Oeste, Polónia Central, Suíça Oeste, Reino Unido Oeste e EUA Centro-Oeste,
o tráfego do Foundry para o seu cluster utiliza a **rede** pública
, mesmo com uma rede virtual personalizada.

---

## 4. Passo 1: Verifique o seu cluster

Um cluster quase correto falha tarde e lentamente. A pré-visualização requer definições específicas, por isso
verifique-as primeiro. Esta lição inclui [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), uma pequena ferramenta que
lê o resultado de `az aks show` e comunica cada requisito documentado como **APROVADO**, **REPROVADO**
ou **AVISO**.

| Área | Requisito |
|---|---|
| Cluster | AKS **Standard** (e não Automatic), Kubernetes **1.31 ou posterior**, identidade gerida (e não um principal de serviço) |
| Rede | **Azure CNI Overlay** ou **Azure CNI Pod Subnet**, com **política de rede** ativada (kubenet e Azure CNI Node Subnet não são compatíveis) |
| Identidade | **emissor OIDC** e **Workload Identity** ativados |
| Conjunto de agentes | Um conjunto **User** dedicado em **Azure Linux** com **`KataVmIsolation`**, pelo menos um nó, imagem de nó `AKSAzureLinux-V3katagen2-202608.14.0` ou posterior, e o rótulo `agents.ai.azure.com/sandbox-node=true` |
| Estado | O cluster **e** o conjunto de agentes indicam ambos `Succeeded` |
| Região | O cluster está na **mesma região** que a conta Foundry, na mesma subscrição |

Execute-a no seu cluster (em modo só de leitura; apenas chama `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Ou execute-a com resultados guardados, sem qualquer acesso ao Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Eis o aspeto de um cluster com alguns erros ((este é um exemplo sintético)):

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

O código de saída é `0` quando não há falhas, `1` quando um requisito falha e `2` quando não é possível
ler o cluster, pelo que pode utilizá-la num pipeline. Nunca imprime IDs de subscrição ou de recursos.

> **Um resultado aprovado é necessário, mas não suficiente.** A ferramenta não verifica a rede nem as
> regras de firewall, permissões, quota ou ativação da pré-visualização.

Não tem um cluster compatível? O repositório oficial de exemplos,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
inclui um `provision_aks` script que cria um (Azure CNI Overlay, OIDC, Workload Identity
e um conjunto de nós sandbox Kata). Execute-o uma vez sem `-Apply` para rever primeiro o plano e, em seguida, execute
a verificação prévia no resultado.

---

## 5. Passo 2: Planeie a rede e as permissões

O Foundry tem de conseguir aceder ao seu cluster e os seus agentes têm de conseguir aceder às respetivas dependências. Analise as
[regras de rede e de firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**antes de** aprovisionar. Os aspetos que mais frequentemente são importantes:

- **Entrada.** O Foundry acede ao `foundry-router` serviço no cluster. Com rede
  privada, permita TCP 443 a partir da sub-rede delegada do Foundry (de `/27` ou superior
  delegada a `Microsoft.App/environments`) o respetivo balanceador de carga interno. Se a sua conta Foundry
  não utilizar a injeção de rede virtual privada (e nas regiões com problemas conhecidos indicadas abaixo,),
  o Foundry utiliza um balanceador de carga **público** em vez disso: permita TCP 443 para o respetivo IP a partir da
  `AzureMachineLearning` etiqueta de serviço (`AzureCloud` em E.U.A. Leste 2 e Suécia Central), e não
  coloque um proxy ou uma firewall de aplicações Web que termine TLS à sua frente.
- **Saída.** Permita a extensão do AKS, Microsoft Container Registry, Microsoft Entra ID,
  o seu registo, o armazenamento de instantâneos de sessão, a telemetria e os seus pontos finais do Foundry. Não aplique
  inspeção TLS ao plano de controlo do AKS, ao Microsoft Container Registry ou ao início de sessão do Entra.
- **O bloqueio destes pontos finais pode fazer com que o aprovisionamento ou as atualizações da extensão excedam o tempo limite,**, pelo que um
  processo `azd provision` bloqueado é muitas vezes um problema de firewall.

---

## 6. Passo 3: Leia o agente e o manifesto

O exemplo é deliberadamente pequeno para que o **alojamento** seja a lição, não o agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** é um agente normal do Microsoft Agent Framework servido por
`ResponsesHostServer`, exatamente como na Lição 4. A única adição é uma ferramenta,
`describe_runtime`, que comunica factos sobre o processo que responde (nome do anfitrião, versão do Python
e se estão presentes variáveis de serviço do Kubernetes). As instruções dizem ao modelo para comunicar
apenas o que a ferramenta devolve, por isso o agente nunca *afirma* que é executado no AKS sem provas.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** cria a imagem. Uma imagem de agente alojado tem de escutar
na porta **8088** e responder a `/readiness`, como acontece na Lição 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** é onde surge o BYO AKS. Há três elementos importantes:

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

- `agentHosting.clusterResourceId` indica `azd` a que cluster ligar o projeto Foundry.
  Sem isso, `azd` não cria essa ligação. (Se criar o recurso Foundry no
  portal do Azure e selecionar **Connected AKS cluster**, o portal estabelece a ligação e pode
  remover este bloco.)
- `docker` com `remoteBuild: true` implementa um **contentor**. Não existe `codeConfiguration`,
  porque a implementação a partir do código-fonte não é suportada no AKS.
- A implementação do modelo é `gpt-5.1`, o padrão do curso. A amostra oficial da Microsoft usa
  `gpt-oss-120b` e muda as bibliotecas cliente para o efeito; esta amostra mantém o mesmo
  `FoundryChatClient` que o resto do curso.

> **Nota.** A conta Foundry e o cluster AKS têm de estar na **mesma região** e na mesma
> subscrição. Defina `AZURE_LOCATION` com a região do cluster.

---

## 7. Passo 4: aprovisionar e implementar

Execute estes comandos a partir de `lesson-8-hosted-agents-on-aks`. Criam recursos faturáveis. Substitua os
marcadores de posição pelos seus próprios valores e **nunca os inclua em commits**; `azd` guarda os valores de ambiente numa
pasta `.azure/` ignorada pelo git.

**1. Ative a versão de pré-visualização na shell onde é executado `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Crie um ambiente e associe-o ao cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Aprovisione o Foundry (conta, projeto, modelo e ligação ao AKS), e depois implemente o agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continue quando o JSON contiver `instance_identity.principal_id`. Essa é a **instância do agente
identidade** do Passo 2.

**4. Conceda ao agente acesso ao modelo.** A extensão não lhe atribui esta função. Utilize
a **entidade de serviço da instância do agente** e não a identidade de alojamento ou de carga de trabalho, e defina o âmbito como a
conta Foundry que aloja a implementação do modelo:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Verifique a disponibilidade e comunique com o agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

A segunda resposta deve incluir `ORCHID`, o que mostra que a sessão Foundry manteve a
conversa. `azd ai agent doctor` não testa as chamadas ao modelo, por isso a invocação é o verdadeiro teste.
As atribuições de funções podem demorar alguns minutos a propagar-se; se a primeira chamada falhar com um erro de
autorização, aguarde e tente novamente.

---

## 8. Passo 5: verificar e operar

Utilize **comandos só de leitura** para ver como o Foundry colocou o seu agente. O Foundry gere estes
recursos, por isso observe-os, mas não os altere.

As três ferramentas do Kubernetes (`az aks get-credentials`, `kubelogin` e `kubectl`) têm de utilizar todas
o **mesmo ficheiro kubeconfig**. Esta lição utiliza um ficheiro dedicado para impedir que os comandos alterem os contextos do
outro cluster e define `KUBECONFIG` para que todas as ferramentas o encontrem. Uma variável de ambiente
só se mantém durante a shell atual, por isso execute todos estes comandos na mesma sessão.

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

Na lista de espaços de nomes, procure `foundry-system` e o espaço de nomes do seu projeto. O serviço
`foundry-router` deve ter um endereço IP de balanceador de carga (e não `<pending>`) e o respetivo pod deve estar
em `Ready`. A pasta `.azure/` é ignorada pelo git, por isso o kubeconfig nunca será incluído num commit.

Leia os registos do próprio agente através do Foundry, utilizando o ID da sessão apresentado por `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

No AKS, a observabilidade tem duas camadas. O Foundry regista **os rastreios das invocações no lado do serviço** no recurso
Application Insights associado ao seu projeto. **É** responsável pelo estado dos nós, do
Kubernetes, da rede, do registo e do armazenamento, bem como de qualquer coletor OpenTelemetry que execute.

**Resolução de problemas**

| Sintoma | Verificação |
|---|---|
| `azd provision` ou a instalação da extensão excede o tempo limite | Regras de saída para a extensão AKS e os pontos finais do Microsoft Container Registry |
| `azd provision` falha devido a um erro de permissões | Precisa da função Owner ou das funções Contributor e Role Based Access Control Administrator. Caso contrário, peça a um administrador que [prepare os recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| A invocação falha com um erro de autorização do modelo | A função está atribuída à **entidade de serviço da instância do agente** e o âmbito é a **conta que aloja o modelo**; aguarde pela propagação |
| Ainda não há `instance_identity.principal_id` qualquer | A implementação ainda não terminou. Aguarde e volte a executar `azd ai agent show --output json` e `azd ai agent doctor` |
| O Foundry não consegue aceder ao cluster | `foundry-router` tem um endereço IP de balanceador de carga, a regra de entrada corresponde a esse endereço e a região não consta da lista de problemas conhecidos |
| A definição do AKS não é reconhecida por `azd` | Definiu `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` em **essa** shell e a sua extensão `microsoft.foundry` suporta BYO AKS (a amostra oficial refere que o pacote padrão poderá ainda não incluir uma funcionalidade de pré-visualização) |
| `kubectl` apresenta o cluster errado ou pede-lhe que inicie sessão | `KUBECONFIG` aponta para o ficheiro da lição **nesta shell**. Execute `kubectl config current-context`, e depois execute `kubelogin convert-kubeconfig -l azurecli` novamente |

Consulte o
[guia oficial de resolução de problemas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para diagnósticos mais aprofundados.

Para conhecer as portas de avaliação de pedidos de integração, os testes rápidos e a promoção faseada de versões de agentes, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

Para conhecer as portas de avaliação de pedidos de integração, os testes rápidos e a promoção faseada de versões de agentes, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 9. Limpeza

Os nós do AKS, o registo, o armazenamento e a implementação do modelo continuam a gerar custos até os
eliminar. Quando terminar, siga o processo aprovado pela sua organização, por exemplo, eliminando o
grupo de recursos que contém os recursos Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Elimine separadamente o cluster AKS se o tiver criado para esta lição e remova o ficheiro
kubeconfig local para não deixar credenciais de cluster. Não elimine recursos que não lhe pertençam.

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

A partir da raiz do repositório:

```bash
python -m unittest -v tests.test_aks_hosting
```

Os testes verificam todos os requisitos de pré-verificação (e que cada um deles pode falhar), tanto os nomes das propriedades da CLI do Azure como os das propriedades REST do ARM, que o relatório nunca apresenta IDs de recursos, as invariantes do manifesto
liga o AKS, implementa um contentor, sem
(, e que o agente é iniciado e responde `codeConfiguration`)em processo. A CI também executa
`/readiness` no manifesto. `azd ai agent doctor --local-only` Exercícios práticos

---

## Identifique o erro

1. **Guarde o resultado de.** para um cluster de teste e execute a pré-verificação. `az aks show` Corrija cada verificação que falhar ou explique por que motivo não a pode alterar num cluster existente.
   Escolha um anfitrião
2. **Para.** a (uma demonstração num hackathon,) b (um banco cuja política exige que toda a computação decorra no Kubernetes da) sua própria subscrição, e
   c (uma equipa sem conhecimentos de Kubernetes, decida entre) o alojamento gerido pelo Foundry e o seu próprio cluster AKS, e justifique a escolha.
   Leia o manifesto
3. **Em.** , encontre a linha que determina onde o agente é executado. O que `azure.yaml`acontece ao mesmo
   se a eliminar? `azure.yaml` Mapeie as identidades
4. **Para cada passo.** obtenção da imagem, instantâneo da sessão, chamada ao modelo, instalação da extensão (Foundry
   , indique a identidade que o executa.)Converta um agente da Lição 4
5. **O que tem de alterar no.** da Lição 4 para implementar `azure.yaml` o respetivo agente no AKS e que funcionalidades da Lição 4 perderia?
   Recursos

---

## Agente alojado no seu próprio cluster AKS

- [pré-visualização (Início rápido: implementar um agente alojado no AKS)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [pré-visualização (Pré-requisitos e requisitos do AKS)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [pré-visualização (Arquitetura e recursos)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [pré-visualização (Disponibilidade e limitações das funcionalidades)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [pré-visualização (Configurar as regras de rede e de firewall para BYO-AKS)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [pré-visualização (Preparar manualmente os recursos para agentes alojados no seu cluster AKS)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Resolver problemas de agentes alojados no seu próprio cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Amostra oficial: foundry-hosted-agents-on-your-aks](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Agentes alojados no Foundry Agent Service](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Documentação do Azure Kubernetes Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Referências](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->