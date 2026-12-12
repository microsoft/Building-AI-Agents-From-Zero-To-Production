# Les 8: Gehoste agents op je eigen AKS-cluster (Preview)

In [Les 4](../lesson-4-agentdeployment/README.md) heb je een gehoste agent geïmplementeerd en heeft Microsoft
Foundry deze voor je uitgevoerd. In [Les 5](../lesson-5-hosted-agents-production/README.md) heb je
geleerd hoe je deze beheert. Voor veel teams is dat een goed punt om te stoppen.

Sommige organisaties hebben nog een aanvullende vereiste: **agentworkloads moeten draaien binnen de
Kubernetes-grens die ze al beheren**, met hun eigen netwerken, beleid, monitoring en
capaciteitsplanning. De functie **gehoste agent op je eigen AKS-cluster** ook wel
**je eigen AKS gebruiken (BYO AKS)**, genoemd, is daarvoor bedoeld. Je agent draait op een
Azure Kubernetes Service (AKS) -cluster dat je zelf beheert, en **Foundry Agent Service blijft de plek waar
je de agent implementeert, versieert en aanroept**.

> **Preview.** Gehoste agents op je eigen AKS-cluster zijn beschikbaar als **openbare preview**. De
> [Aanvullende gebruiksvoorwaarden voor Microsoft Azure-previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> zijn van toepassing, de functieset kan veranderen en het eigen voorbeeld van Microsoft wordt omschreven als *geen* een
> productieklaar sjabloon. Hiervoor is ook een abonnement en regio nodig waarvoor de
> preview is ingeschakeld. Voor AKS-knooppunten, de modelimplementatie, de containerregistry, opslag en telemetrie worden allemaal Azure-kosten
> **in rekening gebracht**.

> **Wat in deze repository is gevalideerd.** De preflighttool, de voorbeeldagent, het
> manifest en de tests in deze les worden gedekt door offline CI-controles waarvoor geen Azure-account nodig is.
> De containerimage is lokaal gebouwd: `/readiness` heeft HTTP 200 geretourneerd en de Docker-health
> check is geslaagd. De workflow op GitHub-hosted runners is nog niet uitgevoerd. De
> stappen voor inrichting, implementatie en clusterverificatie volgen Microsoft Learn en het
> officiële voorbeeld, maar in deze cursus zijn ze **niet van begin tot eind uitgevoerd**: hiervoor zijn een preview-geactiveerd
> abonnement en AKS-knooppunten waarvoor kosten in rekening worden gebracht nodig. Met name de `gpt-5.1` implementatie met
> `FoundryChatClient` is de keuze voor deze cursus; in het officiële voorbeeld wordt `gpt-oss-120b`gebruikt. Bekijk het artikel over
> [beschikbaarheid van functies](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> voor de actuele status voordat je bij je planning van een functie uitgaat.

## Leerdoelen

Na afloop van deze les kun je:

- Beslissen wanneer je een agent host op **je eigen AKS-cluster** in plaats van op door Foundry beheerde hosting.
- Uitleggen **wie wat beheert** (Foundry, jij en Azure) en welke **identiteiten** een rol spelen.
- De preview **beperkingen** opsommen die van invloed zijn op je ontwerp voordat je aan de slag gaat.
- **Een AKS-cluster** toetsen aan de gedocumenteerde vereisten met een uitvoerbare preflighttool.
- Een `azure.yaml` lezen die een Foundry-project verbindt met een cluster en een **container**
  gehoste agent implementeert.
- De agent implementeren, aanroepen en monitoren, en weten welke onderdelen je zelf moet monitoren.

---

## Vereisten

1. Voltooi [Les 4](../lesson-4-agentdeployment/README.md) (om te weten wat een gehoste agent is)
   en lees [Les 5](../lesson-5-hosted-agents-production/README.md).
2. Een Azure-abonnement en regio **waarvoor de BYO AKS-preview is ingeschakeld**. Om Foundry de ondersteunende
   identiteiten en roltoewijzingen te laten aanmaken, heeft je account **Eigenaar**, of
   **Inzender** plus **Beheerder van op rollen gebaseerd toegangsbeheer**, nodig voor het abonnement.
   Een beheerder kan deze vooraf inrichten; zie
   [resources handmatig voorbereiden](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota voor een `gpt-5.1` Global Standard-implementatie en voor de AKS-agentknooppuntgroep.
4. Lokale hulpprogramma's: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 of hoger**, Python 3.13,
   `kubectl` en Azure `kubelogin`.
5. De extensies die door de preview worden gebruikt:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Voor de offline onderdelen van deze les (de preflighttool en de tests) heb je alleen de cursus
afhankelijkheden vanuit de hoofdmap van de repository nodig (`python -m pip install -r requirements.txt`).

---

## 1. Waarom agents hosten op je eigen AKS-cluster?

Zie het als een keuze voor **waar de rekenkracht zich bevindt**. De agentcode, het Responses-protocol en
de manier waarop je de agent aanroept, blijven hetzelfde. Alleen de eigenaar van de onderliggende machines verandert.

| Kies... | Wanneer |
|---|---|
| **Door Foundry beheerde hosting** (Lessen 4 en 5) | Je wilt zo min mogelijk operationeel werk. Microsoft beheert de hostinginfrastructuur. Dit is de standaard en biedt de meeste functies. |
| **Je eigen AKS-cluster** (deze les) | Beleid vereist dat workloads binnen je Kubernetes-grens draaien; je hebt al AKS-beheer, netwerk-, monitoring- en capaciteitsprocedures; of je hebt door de klant beheerde netwerken, identiteiten, opslag en een registry nodig voor de rekenomgeving van de agent. |

De verantwoordelijkheid is **gedeeld**:

| Microsoft beheert | Jij beheert |
|---|---|
| Foundry Agent Service en de bijbehorende API's | Het AKS-cluster, de knooppuntgroepen, Kubernetes-versies en knooppuntimages |
| De Foundry-componenten implementeren en bijwerken die in je cluster zijn geïnstalleerd | Virtuele netwerken, DNS, routes, firewalls en privé-eindpunten |
| Agentorkestratie en geverifieerde routering van aanroepen | Beheerde identiteiten, roltoewijzingen, opslag en Azure Container Registry |
| De status van de Foundry-service | Agentcode, containerimages, clustercapaciteit en je eigen monitoring |

> **Belangrijk punt:** Met BYO AKS verschuiven de **beheertaken** naar jou. Als niemand in je team de knooppunt
> images wil bijwerken en de knooppuntgroepen wil dimensioneren, blijf dan bij door Foundry beheerde hosting.

---

## 2. Hoe het werkt

Foundry blijft het **toegangspunt van de service**. De agent draait als een Kubernetes-workload in een
speciaal, geïsoleerd knooppuntgroep in je cluster. Door Foundry geïnstalleerde componenten (een AKS-extensie)
zetten agentimplementaties om in Kubernetes-resources en leiden aanvragen ernaartoe.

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

Vijf identiteiten houden de verantwoordelijkheden gescheiden. Als je weet welke welke is, bespaar je uren
aan foutopsporing:

| Identiteit | Doel |
|---|---|
| **Jij (de beheerder)** | Maakt de hostingconfiguratie aan en implementeert agents. Wordt niet gebruikt door de agent tijdens uitvoering. |
| **Beheerde hostingidentiteit** | Foundry gebruikt deze om de Foundry-componenten in je cluster te installeren en te beheren. |
| **Beheerde workloadidentiteit** | Wordt door agentworkloads gebruikt om toegang te krijgen tot de sessieopslag voor momentopnamen. |
| **AKS-kubeletidentiteit** | Verifieert de knooppuntidentiteit wanneer deze je agentimage ophaalt uit Azure Container Registry. De agentcontainer haalt zijn eigen image niet op. |
| **Agentinstantie-identiteit** | De identiteit van de geïmplementeerde agent zelf. Deze heeft toegang nodig tot je **model**. |

Agentsessies worden onderbroken en hervat door de basismap van elke sessie te archiveren in een
opslagaccount **dat je zelf beheert**. Microsoft beheert de inhoud ervan, die kan worden gewijzigd of verwijderd
zonder voorafgaande kennisgeving. Behandel deze als platformstatus, niet als opslagplaats voor je eigen gegevens.

Lees het volledige [architectuurartikel](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
voor netwerkverkeer, interne TLS en certificaatbeheer.

---

## 3. Controleer de beperkingen voordat je begint

Veel functies van gehoste agents werken hetzelfde voor beide hostingopties, maar niet alle. Houd
rekening met deze verschillen (status per de preview van december 2026; controleer altijd opnieuw het artikel over
[beschikbaarheid van functies](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Niet ondersteund in de preview:**

- **Implementeren vanuit broncode.** In les 4 `azure.yaml` wordt `codeConfiguration`gebruikt. Op AKS
  moet je in plaats daarvan een **containerimage** aanleveren; daarom heeft deze les een eigen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direct publiceren naar Microsoft 365 Copilot en Teams.
- Computingopdrachten voor sessies en beschikbaar gemaakte sessiepoorten.
- Azure Policy-beheer voor uitgaand verkeer, momentopnamen van geheugen bij het opstarten en de privécatalogus met vaardigheden.
- De **Microsoft Copilot-harnas**. Dit is een runtime voor promptagents (zie
  [Les 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  dus dit is hier niet van toepassing.

**Beschikbaar, met verschillen:**

- Het aantal gelijktijdige sessies hangt af van **de capaciteit van je knooppuntgroep**, en niet van een vaste platformlimiet.
- Beleid voor uitgaand netwerkverkeer is beschikbaar, behalve voor headers die door geheimen worden ingevuld.
- Terraform werkt als **zelfstandige** Terraform, maar niet via `azd`.
- Registers van derden (JFrog, Harbor) werken via een Kubernetes-referentieprovider die je
  op de knooppunten installeert.

**Bekend probleem:** in Japan West, Poland Central, Switzerland West, UK West en West Central US gebruikt
verkeer van Foundry naar je cluster het **openbare** netwerk, zelfs met een aangepast virtueel
netwerk.

---

## 4. Stap 1: Controleer je cluster

Een cluster dat bijna goed is, leidt laat en langzaam tot fouten. Voor de preview zijn specifieke instellingen vereist, dus
controleer deze eerst. Deze les bevat [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), een klein hulpprogramma dat
de uitvoer van `az aks show` leest en elke gedocumenteerde vereiste rapporteert als **GESLAAGD**, **MISLUKT**
of **WAARSCHUWING**.

| Gebied | Vereiste |
|---|---|
| Cluster | AKS **Standard** (niet Automatic), Kubernetes **1.31 of hoger**, beheerde identiteit (geen service-principal) |
| Netwerken | **Azure CNI Overlay** of **Azure CNI Pod Subnet**, met **netwerkbeleid** ingeschakeld (kubenet en Azure CNI Node Subnet voldoen niet) |
| Identiteit | **OIDC-issuer** en **Workload Identity** ingeschakeld |
| Agentknooppuntgroep | Een speciale **User** knooppuntgroep op **Azure Linux** met **`KataVmIsolation`**, minstens één knooppunt, knooppuntimage `AKSAzureLinux-V3katagen2-202608.14.0` of hoger, en het label `agents.ai.azure.com/sandbox-node=true` |
| Status | Het cluster **en** de agentknooppuntgroep geven beide `Succeeded` |
| Regio | Het cluster bevindt zich in dezelfde **regio** als het Foundry-account, binnen hetzelfde abonnement |

Voer dit uit voor je cluster (alleen-lezen; het voert alleen aanroepen uit naar `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Of voer het uit op opgeslagen uitvoer, zonder enige toegang tot Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Zo ziet een cluster met enkele fouten eruit (dit is een synthetisch voorbeeld):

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

De afsluitcode is `0` als er niets mislukt, `1` als een vereiste niet wordt gehaald en `2` als het cluster
niet kan worden gelezen. Zo kun je het in een pipeline gebruiken. Het geeft nooit abonnements- of resource-ID's weer.

> **Een geslaagd resultaat is noodzakelijk, maar niet voldoende.** Het hulpprogramma controleert geen netwerk- en
> firewallregels, machtigingen, quota of preview-activering.

Heb je geen compatibel cluster? De officiële voorbeeldrepository
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
bevat een `provision_aks` script waarmee je er een maakt (Azure CNI Overlay, OIDC, Workload Identity
en een Kata-sandboxknooppuntgroep). Voer het één keer uit zonder `-Apply` om eerst het plan te bekijken en voer daarna
de preflightcontrole uit op het resultaat.

---

## 5. Stap 2: Plan netwerken en machtigingen

Foundry moet je cluster kunnen bereiken en je agents moeten hun afhankelijkheden kunnen bereiken. Werk de
[netwerk- en firewallregels](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**door voordat** je de omgeving inricht. De punten die het vaakst van belang zijn:

- **Inkomend.** Foundry maakt verbinding met de `foundry-router` service in het cluster. Sta bij privénetwerken TCP 443 toe vanaf het door Foundry gedelegeerde subnet
  een (subnet van die grootte of groter `/27` dat is gedelegeerd aan
  om verbinding te maken met de interne load balancer. Als je Foundry `Microsoft.App/environments`) account geen injectie van een privévirtueel netwerk gebruikt
  en in de hieronder genoemde regio's met bekende problemen (gebruikt Foundry een),
  openbare **load balancer: sta TCP 443 naar het IP-adres ervan toe vanaf de** servicetag
  `AzureMachineLearning` in East US 2 en Sweden Central (`AzureCloud` , en plaats geen)proxy of webapplicatiefirewall die TLS beëindigt vóór deze load balancer.
  Uitgaand
- **Sta de AKS-extensie, Microsoft Container Registry, Microsoft Entra ID,.** je registry, de opslag voor sessiemomentopnamen, telemetrie en je Foundry-eindpunten toe. Pas geen
  TLS-inspectie toe op het AKS-besturingsvlak, Microsoft Container Registry of Entra-aanmelding.
  Als je deze eindpunten blokkeert, kunnen de inrichting of extensie-updates een time-out krijgen
- **waardoor een**, vastgelopen
  vaak op een firewallprobleem wijst. `azd provision` 6. Stap 3: Lees de agent en het manifest

---

## Het voorbeeld is bewust klein gehouden, zodat

hosting **het onderwerp van de les is, niet de agent.** is een gewone Microsoft Agent Framework-agent die wordt aangeboden via

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** , net als in les 4. De enige toevoeging is één hulpprogramma,
`ResponsesHostServer`, dat feiten rapporteert over het proces dat
`describe_runtime`hostnaam, Python-versie (en of Kubernetes-servicevariabelen aanwezig zijn
. De instructies vertellen het model dat het deze moet rapporteren).
alleen wat het hulpprogramma retourneert, zodat de agent nooit *beweert* zonder bewijs op AKS te draaien.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bouwt de image. Een image van een gehoste agent moet luisteren
op poort **8088** en antwoorden `/readiness`, zoals die van les 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** is waar BYO AKS in beeld komt. Drie onderdelen zijn belangrijk:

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

- `agentHosting.clusterResourceId` geeft aan `azd` met welk cluster het Foundry-project moet worden verbonden.
  Zonder dit `azd` wordt die verbinding niet gemaakt. (Als u de Foundry-resource maakt in de
  Azure-portal en kiest voor **Connected AKS cluster**, maakt de portal de verbinding en kunt u
  dit blok verwijderen.)
- `docker` met `remoteBuild: true` implementeert een **container**. Er is geen `codeConfiguration`,
  omdat implementatie vanuit broncode niet wordt ondersteund op AKS.
- De modelimplementatie is `gpt-5.1`, de standaard in deze cursus. Het officiële Microsoft-voorbeeld gebruikt
  `gpt-oss-120b` en wisselt daarvoor van clientbibliotheken; dit voorbeeld behoudt dezelfde
  `FoundryChatClient` als de rest van de cursus.

> **Opmerking.** Het Foundry-account en het AKS-cluster moeten zich in dezelfde **regio bevinden** en hetzelfde
> abonnement. Stel `AZURE_LOCATION` in op de regio van het cluster.

---

## 7. Stap 4: Inrichten en implementeren

Voer deze opdrachten uit vanuit `lesson-8-hosted-agents-on-aks`. Ze maken factureerbare resources. Vervang de
tijdelijke aanduidingen door uw eigen waarden en **commit ze nooit**; `azd` slaat omgevingswaarden op in een
map die door git wordt genegeerd `.azure/` .

**1. Schakel de preview in de shell in waarin `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Maak een omgeving en koppel die aan uw cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Richt Foundry in (account, project, model en AKS-verbinding), en implementeer vervolgens de agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Ga verder wanneer de JSON `instance_identity.principal_id`bevat. Dat is de **agentinstantie
identiteit** uit stap 2.

**4. Geef de agent toegang tot het model.** De extensie wijst deze rol niet voor u toe. Gebruik
de **agentinstantie** principal, niet de hosting- of workloadidentiteit, en stel het bereik in op het
Foundry-account waarin de modelimplementatie wordt gehost:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Controleer of de agent gereed is en praat ermee:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Het tweede antwoord moet `ORCHID`bevatten, wat aangeeft dat de Foundry-sessie het
gesprek heeft behouden. `azd ai agent doctor` test geen modelaanroepen, dus de aanroep is de echte test.
Het kan enkele minuten duren voordat roltoewijzingen zijn doorgevoerd; als de eerste aanroep mislukt met een
autorisatiefout, wacht dan en probeer het opnieuw.

---

## 8. Stap 5: Verifiëren en beheren

Gebruik **alleen-lezen** opdrachten om te zien hoe Foundry uw agent heeft geplaatst. Foundry beheert deze
resources, dus bekijk ze maar wijzig ze niet.

De drie Kubernetes-hulpprogramma's (`az aks get-credentials`, `kubelogin` en `kubectl`) moeten allemaal gebruikmaken van
hetzelfde **kubeconfig-bestand**. Deze les gebruikt een speciaal bestand, zodat de opdrachten de contexten van uw
andere clusters niet kunnen wijzigen, en stelt `KUBECONFIG` in zodat elk hulpprogramma het kan vinden. Een omgevingsvariabele
geldt alleen voor de huidige shell, dus voer al deze opdrachten in één sessie uit.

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

Zoek in de lijst met namespaces naar `foundry-system` en de namespace van uw project. De
`foundry-router` service moet een IP-adres van een load balancer hebben (en niet `<pending>`) en de pod moet
de status `Ready`hebben. De `.azure/` map wordt door git genegeerd, zodat het kubeconfig-bestand nooit in een commit terechtkomt.

Lees de eigen logboeken van de agent via Foundry, met de sessie-ID die wordt afgedrukt door `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Op AKS heeft waarneembaarheid twee lagen. Foundry registreert **aanroeptraces aan de servicezijde** in de
Application Insights-resource die aan uw project is gekoppeld. **U** bent verantwoordelijk voor de gezondheid van nodes,
Kubernetes, netwerk, register en opslag, en voor elke OpenTelemetry-collector die u uitvoert.

**Problemen oplossen**

| Symptoom | Controle |
|---|---|
| `azd provision` of het installeren van de extensie loopt vast | Uitgaande regels voor de AKS-extensie en Microsoft Container Registry-eindpunten |
| `azd provision` mislukt met een machtigingsfout | U hebt Owner nodig, of Contributor plus Role Based Access Control Administrator. Laat anders een beheerder [de resources handmatig voorbereiden](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Aanroep mislukt met een modelautorisatiefout | De rol is toegewezen aan de **agentinstantie** principal en heeft als bereik het **account waarin het model wordt gehost**; wacht tot de wijziging is doorgevoerd |
| Geen `instance_identity.principal_id` beschikbaar | De implementatie is nog niet voltooid. Wacht en voer vervolgens opnieuw uit `azd ai agent show --output json` en `azd ai agent doctor` |
| Foundry kan het cluster niet bereiken | `foundry-router` heeft een IP-adres van een load balancer, de inkomende regel komt ermee overeen en de regio staat niet op de lijst met bekende problemen |
| De AKS-instelling wordt niet herkend door `azd` | U hebt `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ingesteld in **die** shell, en uw `microsoft.foundry` extensie ondersteunt BYO AKS (in het officiële voorbeeld staat dat de standaardbundel mogelijk nog geen preview-mogelijkheid bevat) |
| `kubectl` toont het verkeerde cluster of vraagt u zich aan te melden | `KUBECONFIG` verwijst in deze shell naar het bestand van de les **in deze shell**. Voer `kubectl config current-context`uit en voer vervolgens `kubelogin convert-kubeconfig -l azurecli` opnieuw uit |

Zie de officiële
[gids voor probleemoplossing](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
voor diepgaandere diagnostiek.

Zie voor evaluatiepoorten voor pull-aanvragen, rooktests en gefaseerde promotie van agentversies
[Les 13: CI/CD voor agents](../lesson-13-agent-cicd/README.md).

Zie voor evaluatiepoorten voor pull-aanvragen, rooktests en gefaseerde promotie van agentversies
[Les 13: CI/CD voor agents](../lesson-13-agent-cicd/README.md).

---

## 9. Opruimen

AKS-nodes, het register, de opslag en de modelimplementatie blijven geld kosten totdat u
ze verwijdert. Volg wanneer u klaar bent het goedgekeurde proces van uw organisatie, bijvoorbeeld door de
resourcegroep met de Foundry-resources te verwijderen:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Verwijder het AKS-cluster afzonderlijk als u het voor deze les hebt gemaakt, en verwijder het lokale
kubeconfig-bestand zodat er geen clusterreferenties achterblijven. Verwijder geen resources waarvan u niet de eigenaar bent.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## De offline onderdelen testen

Vanuit de hoofdmap van de repository:

```bash
python -m unittest -v tests.test_aks_hosting
```

De tests controleren alle vereisten voor de preflight (en of elke controle kan mislukken), zowel de Azure CLI- als de
ARM REST-eigenschapsnamen, dat het rapport nooit resource-ID's afdrukt, en de manifestinvarianten
(verbinding met AKS, containerimplementatie, geen `codeConfiguration`), en dat de agent start en antwoordt
`/readiness` in-process. CI voert ook `azd ai agent doctor --local-only` uit op het manifest.

---

## Praktische oefeningen

1. **Vind de fout.** Sla de uitvoer van `az aks show` voor een testcluster op en voer de preflight uit.
   Los elke mislukte controle op, of leg uit waarom u die niet kunt wijzigen in een bestaand cluster.
2. **Kies een hostingomgeving.** Voor (een) hackathondemo, (een) bank waarvan het beleid vereist dat alle rekenkracht zich binnen
   de Kubernetes-omgeving van het eigen abonnement bevindt, en (een) team zonder Kubernetes-expertise, kies tussen
   door Foundry beheerde hosting en uw eigen AKS-cluster en onderbouw uw keuze.
3. **Lees het manifest.** In `azure.yaml`zoek de regel die bepaalt waar de agent wordt uitgevoerd. Wat
   gebeurt er met dezelfde `azure.yaml` als u die verwijdert?
4. **Breng de identiteiten in kaart.** Benoem voor elke stap (het ophalen van de image, de momentopname van de sessie, de modelaanroep en het installeren van de
   Foundry-extensie)welke identiteit deze uitvoert.
5. **Een agent uit les 4 converteren.** Wat moet u wijzigen in de `azure.yaml` van les 4 om
   de agent op AKS te implementeren, en welke functies van les 4 zou u verliezen?

---

## Bronnen

- [Gehoste agent op uw eigen AKS-cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Snelstart: Een gehoste agent implementeren op AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Vereisten en AKS-vereisten (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architectuur en resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Beschikbaarheid van functies en beperkingen (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Netwerk- en firewallregels configureren voor BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Resources handmatig voorbereiden voor gehoste agents op uw AKS-cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Problemen met gehoste agents op uw eigen AKS-cluster oplossen](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Officieel voorbeeld: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Gehoste agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentatie over Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->