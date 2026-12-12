# Lição 8: Agentes alojados no seu próprio cluster AKS (Pré-visualização)

Na [Lição 4](../lesson-4-agentdeployment/README.md) implementou um agente alojado e o Microsoft
Foundry executou-o por si. Na [Lição 5](../lesson-5-hosted-agents-production/README.md) aprendeu
a geri-lo. Para muitas equipas, esse é o ponto certo para parar.

Algumas organizações têm mais um requisito: **as cargas de trabalho dos agentes têm de ser executadas dentro do limite do
Kubernetes que já operam**, com a sua própria rede, políticas, monitorização e
planeamento da capacidade. A funcionalidade do Foundry **agente alojado no seu próprio cluster AKS** também designada por
**bring your own AKS (BYO AKS)**, foi concebida para esse caso. O seu agente é executado num cluster do Azure
Kubernetes Service (AKS) que lhe pertence, e o **Foundry Agent Service continua a ser o local onde
o implementa, cria versões e invoca**.

> **Pré-visualização.** O agente alojado no seu próprio cluster AKS está em **pré-visualização pública**. Aplicam-se os
> [Termos de Utilização Suplementares das Pré-visualizações do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a funcionalidade pode mudar e o próprio exemplo da Microsoft é descrito como *não* um modelo
> pronto para produção. Também precisa de uma subscrição e de uma região com acesso à
> pré-visualização. Os nós do AKS, a implementação do modelo, o registo de contentores, o armazenamento e a telemetria implicam
> **custos do Azure**.

> **O que é validado neste repositório.** A ferramenta de verificação prévia, o agente de exemplo, o
> manifesto e os testes desta lição são abrangidos por verificações de CI offline, sem conta do Azure.
> A imagem do contentor foi criada localmente: `/readiness` devolveu HTTP 200 e a verificação do estado de funcionamento do Docker
> foi aprovada. O fluxo de trabalho alojado no GitHub ainda não foi executado. As etapas de
> aprovisionamento, implementação e verificação do cluster seguem o Microsoft Learn e o
> exemplo oficial, mas este curso ainda **não as executou de ponta a ponta**: precisam de uma
> subscrição com acesso à pré-visualização e de nós do AKS sujeitos a custos. Em particular, a `gpt-5.1` implementação com
> `FoundryChatClient` é a opção deste curso; o exemplo oficial utiliza `gpt-oss-120b`. Consulte o
> [artigo sobre disponibilidade da funcionalidade](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para verificar o estado atual antes de planear com base numa funcionalidade.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Decidir quando alojar um agente no **seu próprio cluster AKS** em vez de utilizar o alojamento gerido pelo Foundry.
- Explicar **quem opera o quê** (Foundry, si e Azure) e que **identidades** estão envolvidas.
- Enumerar as **limitações da pré-visualização** que afetam a conceção antes de começar a construir.
- **Verificar um cluster AKS** face aos requisitos documentados, utilizando uma ferramenta de verificação prévia executável.
- Ler um `azure.yaml` que liga um projeto do Foundry a um cluster e implementa um **contentor**
  com um agente alojado.
- Implementar, invocar e monitorizar o agente, e saber que partes tem de monitorizar por si.

---

## Pré-requisitos

1. Concluiu a [Lição 4](../lesson-4-agentdeployment/README.md) (e sabe o que é um agente alojado)
   e leu a [Lição 5](../lesson-5-hosted-agents-production/README.md).
2. Uma subscrição e uma região do Azure **com acesso à pré-visualização BYO AKS**. Para permitir que o Foundry crie
   as identidades de suporte e as atribuições de funções, a sua conta precisa da função **Owner**, ou
   **Contributor** e também da função **Role Based Access Control Administrator**, na subscrição.
   Um administrador pode aprovisioná-las previamente; consulte
   [preparar recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota para uma implementação `gpt-5.1` Global Standard e para o conjunto de nós do agente AKS.
4. Ferramentas locais: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ou posterior**, Python 3.13,
   `kubectl` e Azure `kubelogin`.
5. As extensões utilizadas pela pré-visualização:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para as partes offline desta lição (a ferramenta de verificação prévia e os testes) só precisa das
dependências do curso a partir da raiz do repositório (`python -m pip install -r requirements.txt`).

---

## 1. Porquê alojar agentes no seu próprio cluster AKS?

Pense nisto como uma escolha sobre **onde é executado o processamento**. O código do agente, o protocolo Responses e
a forma como invoca o agente permanecem iguais. Só muda quem é responsável pelas máquinas subjacentes.

| Escolha... | Quando |
|---|---|
| **Alojamento gerido pelo Foundry** (Lições 4 e 5) | Pretende o mínimo de trabalho operacional. A Microsoft executa a infraestrutura de alojamento. Esta é a opção predefinida e tem mais funcionalidades. |
| **O seu próprio cluster AKS** (esta lição) | As políticas exigem que as cargas de trabalho sejam executadas dentro do seu limite Kubernetes; já tem práticas de governação do AKS, rede, monitorização e capacidade; ou precisa de rede, identidades, armazenamento e registo geridos pelo cliente para o processamento do agente. |

A responsabilidade é **partilhada**:

| A Microsoft gere | O utilizador gere |
|---|---|
| O Foundry Agent Service e as respetivas APIs | O cluster AKS, os conjuntos de nós, as versões do Kubernetes e as imagens dos nós |
| A implementação e atualização dos componentes do Foundry instalados no seu cluster | As redes virtuais, o DNS, as rotas, as firewalls e os pontos finais privados |
| A orquestração de agentes e o encaminhamento autenticado de invocações | As identidades geridas, as atribuições de funções, o armazenamento e o Azure Container Registry |
| O estado de funcionamento do serviço Foundry | O código do agente, as imagens de contentores, a capacidade do cluster e a sua própria monitorização |

> **Ponto-chave:** O BYO AKS transfere as **operações** para si. Se ninguém na sua equipa quiser aplicar correções às imagens dos
> nós e dimensionar os conjuntos de nós, mantenha o alojamento gerido pelo Foundry.

---

## 2. Como funciona

O Foundry continua a ser o **ponto de entrada do serviço**. O agente é executado como uma carga de trabalho Kubernetes num
conjunto de nós dedicado e isolado no seu cluster. Os componentes instalados pelo Foundry (uma extensão do AKS)
convertem as implementações de agentes em recursos Kubernetes e encaminham os pedidos para esses recursos.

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

Cinco identidades mantêm separadas as responsabilidades. Saber qual é qual poupa horas de
depuração:

| Identidade | Finalidade |
|---|---|
| **O utilizador (o operador)** | Cria a configuração de alojamento e implementa agentes. Não é utilizada pelo agente em execução. |
| **Identidade gerida do alojamento** | O Foundry utiliza-a para instalar e gerir os componentes do Foundry no seu cluster. |
| **Identidade gerida da carga de trabalho** | Utilizada pelas cargas de trabalho dos agentes para aceder ao armazenamento de instantâneos de sessão. |
| **Identidade kubelet do AKS** | Autentica o nó quando este obtém a imagem do agente do Azure Container Registry. O contentor do agente não obtém a sua própria imagem. |
| **Identidade da instância do agente** | A identidade do próprio agente implementado. Precisa de acesso ao seu **modelo**. |

As sessões dos agentes são suspensas e retomadas através do arquivo do diretório pessoal de cada sessão num
conta de armazenamento **que lhe pertence**. A Microsoft gere o respetivo conteúdo, que pode ser alterado ou eliminado
sem aviso prévio. Trate-o como estado da plataforma, não como um local para os seus próprios dados.

Leia o artigo completo sobre a [arquitetura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para obter informações sobre os fluxos de rede, o TLS interno e a gestão de certificados.

---

## 3. Verifique os limites antes de começar

Muitas funcionalidades dos agentes alojados funcionam da mesma forma nas duas opções de alojamento, mas nem todas. Tenha em conta
estas diferenças (com o estado da pré-visualização em dezembro de 2026; volte sempre a consultar o
[artigo sobre disponibilidade da funcionalidade](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Não suportado na pré-visualização:**

- **Implementar a partir do código-fonte.** A funcionalidade da Lição 4 `azure.yaml` utiliza `codeConfiguration`. No AKS,
  tem de fornecer uma **imagem de contentor** em vez disso, motivo pelo qual esta lição tem o seu próprio
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publicação direta no Microsoft 365 Copilot e no Teams.
- Comandos de computação de sessão e portas de sessão expostas.
- Governação do Azure Policy para saída de rede, instantâneos de memória no arranque e catálogo de competências privado.
- O **Microsoft Copilot harness**. é um ambiente de execução para agentes de prompt (consulte a
  [Lição 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  pelo que não se aplica aqui.

**Disponível, com diferenças:**

- As sessões simultâneas dependem da **capacidade do seu conjunto de nós**, e não de um limite fixo da plataforma.
- A política de saída de rede está disponível, exceto para cabeçalhos suportados por segredos.
- O Terraform funciona como **Terraform autónomo** mas não através do `azd`.
- Os registos de terceiros (JFrog, Harbor) funcionam através de um fornecedor de credenciais Kubernetes que
  instala nos nós.

**Problema conhecido:** nas regiões Japan West, Poland Central, Switzerland West, UK West e West Central US,
o tráfego do Foundry para o seu cluster utiliza a **rede** pública, mesmo com uma rede virtual personalizada
.

---

## 4. Passo 1: Verifique o seu cluster

Um cluster que esteja quase correto falha tarde e lentamente. A pré-visualização exige definições específicas, por isso
verifique-as primeiro. Esta lição inclui [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), uma pequena ferramenta que
lê o resultado de `az aks show` e comunica cada requisito documentado como **APROVADO**, **REPROVADO**
ou **AVISO**.

| Área | Requisito |
|---|---|
| Cluster | AKS **Standard** (e não Automatic), Kubernetes **1.31 ou posterior**, identidade gerida (e não um principal de serviço) |
| Rede | **Azure CNI Overlay** ou **Azure CNI Pod Subnet**, com **política de rede** ativada (kubenet e Azure CNI Node Subnet não são suportados) |
| Identidade | **emissor OIDC** e **Workload Identity** ativados |
| Conjunto de agentes | Um conjunto **User** dedicado, com **Azure Linux** e **`KataVmIsolation`**, pelo menos um nó, imagem do nó `AKSAzureLinux-V3katagen2-202608.14.0` ou posterior, e o rótulo `agents.ai.azure.com/sandbox-node=true` |
| Estado | Tanto o cluster **como** o conjunto de agentes indicam `Succeeded` |
| Região | O cluster está na **mesma região** que a conta do Foundry e na mesma subscrição |

Execute-a no seu cluster (em modo só de leitura; só chama `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Ou execute-a com resultados guardados, sem qualquer acesso ao Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Eis o aspeto de um cluster com alguns erros (este é um exemplo sintético):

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

O código de saída é `0` quando não existem falhas, `1` quando um requisito falha e `2` quando não é possível
ler o cluster, para que a possa utilizar num pipeline. Nunca apresenta IDs de subscrição ou de recursos.

> **Um resultado aprovado é necessário, mas não suficiente.** A ferramenta não verifica a rede nem as
> regras de firewall, as permissões, a quota ou a ativação da pré-visualização.

Não tem um cluster compatível? O repositório de exemplos oficial,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
inclui um `provision_aks` script que cria um (Azure CNI Overlay, OIDC, Workload Identity
e um conjunto de nós isolado com Kata). Execute-o uma vez sem `-Apply` para rever primeiro o plano e, em seguida, execute
a verificação prévia no resultado.

---

## 5. Passo 2: Planeie a rede e as permissões

O Foundry tem de conseguir aceder ao seu cluster e os agentes têm de conseguir aceder às respetivas dependências. Analise as
[regras de rede e firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**antes** de aprovisionar. Os aspetos mais importantes são, muitas vezes:

- **Entrada.** O Foundry acede ao `foundry-router` serviço no cluster. Com uma rede
  privada, permita TCP 443 a partir da sub-rede delegada do Foundry (com `/27` a dimensão indicada ou superior
  delegada `Microsoft.App/environments`) ao balanceador de carga interno. Se a sua
  conta do Foundry não utilizar a injeção de rede virtual privada (e nas regiões com problemas conhecidos abaixo),
  o Foundry utiliza um balanceador de carga **público** em vez disso: permita TCP 443 para o respetivo IP a partir da
  `AzureMachineLearning` etiqueta de serviço (`AzureCloud` em East US 2 e Sweden Central), e não
  coloque à sua frente um proxy ou uma firewall de aplicações Web que termine o TLS.
- **Saída.** Permita o acesso à extensão do AKS, ao Microsoft Container Registry, ao Microsoft Entra ID,
  ao seu registo, ao armazenamento de instantâneos de sessão, à telemetria e aos pontos finais do Foundry. Não aplique
  inspeção TLS ao plano de controlo do AKS, ao Microsoft Container Registry nem ao início de sessão do Entra.
- **O bloqueio destes pontos finais pode causar tempos limite durante o aprovisionamento ou as atualizações da extensão**, por isso, um
  bloqueio `azd provision` é muitas vezes um problema de firewall.

---

## 6. Passo 3: Leia o agente e o manifesto

O exemplo é deliberadamente pequeno para que o **alojamento** seja o tema da lição, e não o agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** é um agente normal do Microsoft Agent Framework, servido por
`ResponsesHostServer`, exatamente como na Lição 4. A única adição é uma ferramenta,
`describe_runtime`, que comunica factos sobre o processo que responde: (nome do anfitrião, versão do Python
e se estão presentes variáveis de serviço do Kubernetes). As instruções dizem ao modelo para comunicar
apenas o que a ferramenta devolve, por isso o agente nunca *afirma* que é executado no AKS sem provas.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** compila a imagem. Uma imagem de agente alojado tem de escutar
na porta **8088** e responder `/readiness`, tal como acontece na Lição 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** é onde surge o BYO AKS. Há três partes importantes:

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
  portal do Azure e selecionar **Cluster AKS ligado**, o portal cria a ligação e pode
  remover este bloco.)
- `docker` com `remoteBuild: true` implementa um **contentor**. Não existe `codeConfiguration`,
  porque a implementação a partir do código-fonte não é suportada no AKS.
- A implementação do modelo é `gpt-5.1`, o padrão do curso. O exemplo oficial da Microsoft usa
  `gpt-oss-120b` e muda as bibliotecas cliente para esse fim; este exemplo mantém o mesmo
  `FoundryChatClient` que o resto do curso.

> **Nota.** A conta Foundry e o cluster AKS têm de estar na **mesma região** e na mesma
> subscrição. Defina `AZURE_LOCATION` para a região do cluster.

---

## 7. Passo 4: Aprovisionar e implementar

Execute estes comandos a partir de `lesson-8-hosted-agents-on-aks`. Estes criam recursos faturáveis. Substitua os
marcadores de posição pelos seus próprios valores e **nunca os confirme no repositório**; `azd` armazena valores de ambiente em
uma pasta ignorada pelo git `.azure/` pasta.

**1. Ative a pré-visualização na shell que executa `azd provision`:**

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

**3. Aprovisione o Foundry (conta, projeto, modelo e ligação AKS), e depois implemente o agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continue quando o JSON contiver `instance_identity.principal_id`. Essa é a **instância do agente
identidade** do Passo 2.

**4. Conceda ao agente acesso ao modelo.** A extensão não atribui esta função por si. Utilize
a **instância do agente** principal, não a identidade de alojamento ou da carga de trabalho, e delimite o âmbito à
conta Foundry que aloja a implementação do modelo:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Verifique a prontidão e interaja com o agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

A segunda resposta deve incluir `ORCHID`, o que mostra que a sessão Foundry manteve a
conversa. `azd ai agent doctor` não testa chamadas ao modelo, pelo que a invocação é o teste real.
As atribuições de funções podem demorar alguns minutos a propagar-se; se a primeira chamada falhar com um
erro de autorização, aguarde e tente novamente.

---

## 8. Passo 5: Verificar e operar

Utilize **comandos só de leitura** para ver como o Foundry colocou o seu agente. O Foundry gere estes
recursos, por isso observe, mas não os altere.

As três ferramentas do Kubernetes (`az aks get-credentials`, `kubelogin` e `kubectl`) têm todas de utilizar
o **mesmo ficheiro kubeconfig**. Esta lição utiliza um ficheiro dedicado para que os comandos não possam alterar os contextos dos
outros clusters e define `KUBECONFIG` para que todas as ferramentas o encontrem. Uma variável de ambiente
só dura na shell atual, por isso execute todos estes comandos na mesma sessão.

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

Na lista de espaços de nomes, procure `foundry-system` e o espaço de nomes do seu projeto. O
`foundry-router` serviço deve ter um IP de balanceador de carga (não `<pending>`) e o respetivo pod deve
estar `Ready`. A `.azure/` pasta é ignorada pelo git, por isso o kubeconfig nunca fica incluído num commit.

Leia os próprios registos do agente através do Foundry, utilizando o ID da sessão apresentado por `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

No AKS, a observabilidade tem duas camadas. O Foundry regista **rastreamentos de invocação do lado do serviço** no recurso
Application Insights ligado ao seu projeto. **É** responsável pelo estado dos nós,
do Kubernetes, da rede, do registo e do armazenamento, bem como por qualquer coletor OpenTelemetry que execute.

**Resolução de problemas**

| Sintoma | Verificar |
|---|---|
| `azd provision` ou a instalação da extensão excede o tempo limite | Regras de saída para a extensão AKS e os pontos finais do Microsoft Container Registry |
| `azd provision` falha com um erro de permissões | Precisa da função Owner ou de Contributor mais Role Based Access Control Administrator. Caso contrário, peça a um administrador para [preparar os recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| A invocação falha com um erro de autorização do modelo | A função está atribuída ao **principal da** instância do agente **e tem âmbito limitado à conta que aloja o modelo**; aguarde pela propagação |
| Ainda não há `instance_identity.principal_id` nenhum | A implementação ainda não terminou. Aguarde e execute novamente `azd ai agent show --output json` e `azd ai agent doctor` |
| O Foundry não consegue alcançar o cluster | `foundry-router` tem um IP de balanceador de carga, a regra de entrada corresponde-lhe e a região não consta da lista de problemas conhecidos |
| A definição do AKS não é reconhecida por `azd` | Definiu `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` na **shell** e a sua `microsoft.foundry` extensão suporta BYO AKS (a nota do exemplo oficial indica que o pacote padrão poderá ainda não incluir uma capacidade de pré-visualização) |
| `kubectl` mostra o cluster errado ou pede que inicie sessão | `KUBECONFIG` aponta para o ficheiro da lição **nesta shell**. Execute `kubectl config current-context`, depois execute `kubelogin convert-kubeconfig -l azurecli` novamente |

Consulte o
[guia oficial de resolução de problemas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para diagnósticos mais aprofundados.

Para gates de avaliação em pedidos de pull, testes smoke e promoção faseada de versões de agentes, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

Para gates de avaliação em pedidos de pull, testes smoke e promoção faseada de versões de agentes, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 9. Limpar

Os nós do AKS, o registo, o armazenamento e a implementação do modelo continuam a gerar custos até serem eliminados
Quando terminar, siga o processo aprovado pela sua organização, por exemplo, eliminando o
grupo de recursos que contém os recursos Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Elimine separadamente o cluster AKS se o tiver criado para esta lição e remova o ficheiro local
kubeconfig para não deixar credenciais de cluster. Não elimine recursos que não lhe pertençam.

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

Os testes verificam todos os requisitos de pré-validação (e que cada um deles pode falhar), tanto as grafias das propriedades da CLI do Azure como as da
API REST do ARM, que o relatório nunca imprime IDs de recursos, os invariantes do manifesto
(liga o AKS, implementa um contentor, sem `codeConfiguration`), e que o agente inicia e responde
`/readiness` em processo. O CI também executa `azd ai agent doctor --local-only` no manifesto.

---

## Exercícios práticos

1. **Identifique o erro.** Guarde o resultado de `az aks show` para um cluster de teste e execute a pré-validação.
   Corrija cada verificação que falhe ou explique por que motivo não a pode alterar num cluster existente.
2. **Escolha um anfitrião.** Para (a) uma demonstração numa hackathon, (b) um banco cujo regulamento exige que toda a computação seja executada no
   Kubernetes da própria subscrição, e (c) uma equipa sem conhecimentos de Kubernetes, decida entre
   alojamento gerido pelo Foundry e o seu próprio cluster AKS, e justifique a escolha.
3. **Leia o manifesto.** Em `azure.yaml`, encontre a linha que determina onde o agente é executado. O que
   acontece ao mesmo `azure.yaml` se o eliminar?
4. **Mapeie as identidades.** Para cada passo (obtenção da imagem, instantâneo da sessão, chamada ao modelo, instalação da extensão
   Foundry), indique a identidade que o executa.
5. **Converta um agente da Lição 4.** O que tem de alterar no `azure.yaml` da Lição 4 para implementar
   o respetivo agente no AKS e que funcionalidades da Lição 4 perderia?

---

## Recursos

- [Agente alojado no seu próprio cluster AKS (pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Início rápido: Implementar um agente alojado no AKS (pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Pré-requisitos e requisitos do AKS (pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arquitetura e recursos (pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilidade e limitações das funcionalidades (pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurar as regras de rede e de firewall para BYO-AKS (pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Preparar manualmente os recursos para agentes alojados no seu cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Resolver problemas de agentes alojados no seu próprio cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Exemplo oficial: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agentes alojados no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentação do Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->