# Les 8: Gehoste agents op je eigen AKS-cluster (Preview)

In [Les 4](../lesson-4-agentdeployment/README.md) heb je een gehoste agent geïmplementeerd en heeft Microsoft
Foundry deze voor je uitgevoerd. In [Les 5](../lesson-5-hosted-agents-production/README.md) heb je
geleerd hoe je deze beheert. Voor veel teams is dat het juiste punt om te stoppen.

Sommige organisaties hebben nog een extra vereiste: **agentworkloads moeten binnen de
Kubernetes-grens draaien die ze al beheren**, met hun eigen netwerk, beleid, bewaking en
capaciteitsplanning. Foundry's functie voor **een gehoste agent op je eigen AKS-cluster** ook wel
**bring your own AKS (BYO AKS)**, genoemd, is hiervoor bedoeld. Je agent draait op een Azure
Kubernetes Service (AKS) -cluster dat je zelf beheert, en **Foundry Agent Service blijft de plek waar je
de agent implementeert, van een versie voorziet en aanroept**.

> **Preview.** Gehoste agents op je eigen AKS-cluster zijn in **openbare preview**. De
> [Aanvullende gebruiksvoorwaarden voor Microsoft Azure-previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> zijn van toepassing, de functieset kan veranderen en Microsoft beschrijft zijn eigen voorbeeld als *geen* productieklaar
> sjabloon. Er is ook een abonnement en regio nodig waarvoor de
> preview is ingeschakeld. Voor AKS-knooppunten, de modelimplementatie, de containerregistry, opslag en telemetrie
> **worden Azure-kosten in rekening gebracht**.

> **Wat in deze repository is gevalideerd.** De preflight-tool, de voorbeeldagent, het
> manifest en de tests in deze les worden gecontroleerd door offline CI-controles zonder Azure-account.
> De containerimage is lokaal gebouwd: `/readiness` gaf HTTP 200 terug en de Docker-health
> check is geslaagd. De door GitHub gehoste workflow is nog niet uitgevoerd. De
> stappen voor inrichting, implementatie en clusterverificatie volgen Microsoft Learn en het
> officiële voorbeeld, maar deze cursus heeft ze **niet van begin tot eind uitgevoerd**: hiervoor is een preview-ingeschakeld
> abonnement en betaalde AKS-knooppunten nodig. In het bijzonder is de `gpt-5.1` implementatie met
> `FoundryChatClient` de keuze van deze cursus; het officiële voorbeeld gebruikt `gpt-oss-120b`. Raadpleeg het artikel over
> [beschikbaarheid van functies](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> voor de actuele status voordat je je plannen op een functie baseert.

## Leerdoelen

Na deze les kun je:

- bepalen wanneer je een agent op **je eigen AKS-cluster** host in plaats van op door Foundry beheerde hosting.
- uitleggen **wie wat beheert** (Foundry, jij en Azure) en welke **identiteiten** erbij betrokken zijn.
- de previewbeperkingen **opnoemen** die van invloed zijn op je ontwerp voordat je gaat bouwen.
- **een AKS-cluster** controleren aan de hand van de gedocumenteerde vereisten met een uitvoerbare preflight-tool.
- een `azure.yaml` lezen die een Foundry-project met een cluster verbindt en een **container**
  gehoste agent implementeert.
- De agent implementeren, aanroepen en bewaken, en weten welke onderdelen je zelf moet bewaken.

---

## Vereisten

1. Voltooid [Les 4](../lesson-4-agentdeployment/README.md) (weet je wat een gehoste agent is)
   en heb je [Les 5](../lesson-5-hosted-agents-production/README.md).
2. Een Azure-abonnement en regio **waarvoor de BYO AKS-preview is ingeschakeld**. Om Foundry de ondersteunende
   identiteiten en roltoewijzingen te laten maken, heeft je account **Eigenaar**, of
   **Inzender** plus **Beheerder van op rollen gebaseerd toegangsbeheer**, voor het abonnement nodig.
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

Voor de offline gedeelten van deze les (de preflight-tool en de tests) heb je alleen de cursus
afhankelijkheden nodig vanuit de hoofdmap van de repository (`python -m pip install -r requirements.txt`).

---

## 1. Waarom agents op je eigen AKS-cluster hosten?

Zie het als een keuze voor **waar de rekenkracht draait**. De agentcode, het Responses-protocol en
de manier waarop je de agent aanroept blijven hetzelfde. Alleen de eigenaar van de onderliggende machines verandert.

| Kies... | Wanneer |
|---|---|
| **Door Foundry beheerde hosting** (Lessen 4 en 5) | Je wilt zo min mogelijk operationeel werk. Microsoft beheert de hostinginfrastructuur. Dit is de standaardoptie en biedt de meeste functies. |
| **Je eigen AKS-cluster** (deze les) | Beleid vereist dat workloads binnen je Kubernetes-grens draaien; je hebt al governance, netwerk-, bewakings- en capaciteitspraktijken voor AKS; of je hebt door de klant beheerde netwerken, identiteiten, opslag en een registry nodig voor de rekenkracht van de agent. |

De verantwoordelijkheid is **gedeeld**:

| Microsoft beheert | Jij beheert |
|---|---|
| Foundry Agent Service en de bijbehorende API's | Het AKS-cluster, de knooppuntgroepen, Kubernetes-versies en knooppuntimages |
| De Foundry-onderdelen implementeren en bijwerken die in je cluster zijn geïnstalleerd | Virtuele netwerken, DNS, routes, firewalls en privé-eindpunten |
| Agentorkestratie en routering van geverifieerde aanroepen | Beheerde identiteiten, roltoewijzingen, opslag en Azure Container Registry |
| De status van de Foundry-service | Agentcode, containerimages, clustercapaciteit en je eigen bewaking |

> **Belangrijk punt:** Met BYO AKS verschuiven **operationele taken** naar jou. Als niemand in je team knooppunt
> images wil patchen en knooppuntgroepen wil schalen, blijf dan bij door Foundry beheerde hosting.

---

## 2. Hoe het werkt

Foundry blijft het **toegangspunt tot de service**. De agent draait als een Kubernetes-workload in een
afzonderlijke, geïsoleerde knooppuntgroep in je cluster. Door Foundry geïnstalleerde onderdelen (een AKS-extensie)
zetten agentimplementaties om in Kubernetes-resources en routeren verzoeken ernaartoe.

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

Vijf identiteiten houden verantwoordelijkheden gescheiden. Als je weet welke welke is, bespaar je uren
aan foutopsporing:

| Identiteit | Doel |
|---|---|
| **Jij (de beheerder)** | Maakt de hostingconfiguratie en implementeert agents. Wordt niet door de actieve agent gebruikt. |
| **Beheerde hostingidentiteit** | Foundry gebruikt deze om Foundry-onderdelen in je cluster te installeren en beheren. |
| **Beheerde workloadidentiteit** | Wordt door agentworkloads gebruikt om toegang te krijgen tot de sessieopslag voor momentopnamen. |
| **AKS-kubeletidentiteit** | Verifieert het knooppunt wanneer dit je agentimage uit Azure Container Registry ophaalt. De agentcontainer haalt zijn eigen image niet op. |
| **Agentinstantie-identiteit** | De identiteit van de geïmplementeerde agent zelf. Deze heeft toegang tot je **model**. |

Agentsessies worden onderbroken en hervat door de basismap van elke sessie te archiveren naar een
opslagaccount **dat jij beheert**. Microsoft beheert de inhoud ervan, die kan worden gewijzigd of verwijderd
zonder kennisgeving. Behandel dit als platformstatus, niet als opslagplek voor je eigen gegevens.

Lees het volledige [architectuuroverzicht](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
voor netwerkstromen, interne TLS en certificaatbeheer.

---

## 3. Controleer de beperkingen voordat je gaat bouwen

Veel functies van gehoste agents werken hetzelfde bij beide hostingopties, maar niet allemaal. Houd
rekening met deze verschillen (de status van de preview in december 2026; controleer altijd opnieuw het
[artikel over de beschikbaarheid van functies](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Niet ondersteund in de preview:**

- **Implementeren vanuit broncode.** De functie `azure.yaml` uit Les 4 `codeConfiguration`gebruikt. Op AKS
  moet je zelf een **containerimage** aanleveren. Daarom heeft deze les een eigen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Rechtstreeks publiceren naar Microsoft 365 Copilot en Teams.
- Rekenopdrachten voor sessies en beschikbaar gemaakte sessiepoorten.
- Azure Policy-governance voor uitgaand verkeer, momentopnamen van het geheugen bij het opstarten en de privécatalogus met vaardigheden.
- De **Microsoft Copilot-harnas**. is een runtime voor promptagents (zie
  [Les 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  en is dus hier niet van toepassing.

**Beschikbaar, met verschillen:**

- Gelijktijdige sessies zijn afhankelijk van **de capaciteit van je knooppuntgroep**, en niet van een vaste platformlimiet.
- Beleid voor uitgaand netwerkverkeer is beschikbaar, behalve voor headers die op geheimen zijn gebaseerd.
- Terraform werkt als **zelfstandige** Terraform, maar niet via `azd`.
- Registers van derden (JFrog, Harbor) werken via een Kubernetes-referentieprovider die je
  op de knooppunten installeert.

**Bekend probleem:** in Japan West, Poland Central, Switzerland West, UK West en West Central US verloopt
verkeer van Foundry naar je cluster via het **openbare** netwerk, zelfs met een aangepast virtueel
netwerk.

---

## 4. Stap 1: Controleer je cluster

Een cluster dat bijna goed is, leidt laat en traag tot fouten. De preview vereist specifieke instellingen, dus
controleer ze eerst. Deze les bevat [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), een klein hulpprogramma dat
de uitvoer van `az aks show` leest en elke gedocumenteerde vereiste meldt als **GESLAAGD**, **MISLUKT**
of **WAARSCHUWING**.

| Gebied | Vereiste |
|---|---|
| Cluster | AKS **Standard** (niet Automatic), Kubernetes **1.31 of hoger**, beheerde identiteit (geen service-principal) |
| Netwerken | **Azure CNI Overlay** of **Azure CNI Pod Subnet**, met **netwerkbeleid** ingeschakeld (kubenet en Azure CNI Node Subnet worden niet ondersteund) |
| Identiteit | **OIDC-issuer** en **Workload Identity** ingeschakeld |
| Agentknooppuntgroep | Een speciale **gebruikers** knooppuntgroep op **Azure Linux** met **`KataVmIsolation`**, ten minste één knooppunt, knooppuntimage `AKSAzureLinux-V3katagen2-202608.14.0` of hoger en het label `agents.ai.azure.com/sandbox-node=true` |
| Status | Het cluster **en** de agentknooppuntgroep melden allebei `Succeeded` |
| Regio | Het cluster bevindt zich in **dezelfde regio** als het Foundry-account, in hetzelfde abonnement |

Voer het uit op je cluster (alleen-lezen; het doet uitsluitend aanroepen `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Of voer het uit met opgeslagen uitvoer, zonder enige toegang tot Azure:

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
niet kan worden gelezen, zodat je het in een pipeline kunt gebruiken. Het toont nooit abonnements- of resource-id's.

> **Een geslaagd resultaat is noodzakelijk, maar niet voldoende.** De tool controleert netwerk- en
> firewallregels, machtigingen, quota of of de preview is ingeschakeld niet.

Heb je geen compatibel cluster? De officiële voorbeeldrepository
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
bevat een `provision_aks` script waarmee je er een maakt (Azure CNI Overlay, OIDC, Workload Identity
en een Kata-sandboxknooppuntgroep). Voer dit eerst eenmaal uit zonder `-Apply` om het plan te controleren, en voer daarna
de preflight uit op het resultaat.

---

## 5. Stap 2: Plan netwerk en machtigingen

Foundry moet je cluster kunnen bereiken en je agents moeten hun afhankelijkheden kunnen bereiken. Doorloop de
[netwerk- en firewallregels](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**voordat** je de voorzieningen inricht. De punten die er het vaakst toe doen:

- **Inkomend.** Foundry bereikt de `foundry-router` service in het cluster. Gebruik bij privénetwerken TCP 443 vanaf het gedelegeerde subnet van Foundry
  toe; sta TCP 443 toe vanaf het gedelegeerde subnet van Foundry (een `/27` of groter subnet
  gedelegeerd aan `Microsoft.App/environments`) de interne load balancer. Als je Foundry-
  account geen injectie van een privévirtueel netwerk gebruikt (en in de bekende probleemregio's hieronder),
  gebruikt Foundry in plaats daarvan een **openbare** load balancer: sta TCP 443 naar het IP-adres toe vanaf de
  `AzureMachineLearning` servicetag (`AzureCloud` in East US 2 en Sweden Central)en plaats geen
  proxy of webtoepassingsfirewall die TLS beëindigt ervoor.
- **Uitgaand.** Sta de AKS-extensie, Microsoft Container Registry, Microsoft Entra ID,
  je registry, de opslag voor sessiemomentopnamen, telemetrie en je Foundry-eindpunten toe. Pas geen
  TLS-inspectie toe op het AKS-besturingsvlak, Microsoft Container Registry of Entra-aanmelding.
- **Als deze eindpunten worden geblokkeerd, kan het inrichten of bijwerken van extensies een time-out krijgen**, dus een
  vastgelopen `azd provision` is vaak een firewallprobleem.

---

## 6. Stap 3: Lees de agent en het manifest

Het voorbeeld is bewust klein gehouden, zodat **hosting** de les is, niet de agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** is een gewone Microsoft Agent Framework-agent die wordt aangeboden via
`ResponsesHostServer`, precies zoals in Les 4. De enige toevoeging is één tool,
`describe_runtime`, die feiten rapporteert over het proces dat antwoord geeft: (hostnaam, Python-versie
en of er Kubernetes-servicevariabelen aanwezig zijn). De instructies vragen het model om dit te melden
alleen wat de tool retourneert, zodat de agent nooit *beweert* dat hij op AKS draait zonder bewijs.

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

- `agentHosting.clusterResourceId` geeft aan `azd` met welk cluster het Foundry-project verbonden moet worden.
  Zonder deze instelling `azd` wordt die verbinding niet gemaakt. (Als je de Foundry-resource aanmaakt in de
  Azure-portal en kiest voor **Connected AKS cluster**, maakt de portal de verbinding en kun je
  dit blok verwijderen.)
- `docker` met `remoteBuild: true` implementeert een **container**. Er is geen `codeConfiguration`,
  omdat implementatie vanuit broncode niet wordt ondersteund op AKS.
- De modelimplementatie is `gpt-5.1`, de standaard in deze cursus. Het officiële Microsoft-voorbeeld gebruikt
  `gpt-oss-120b` en wisselt daarvoor van clientbibliotheken; dit voorbeeld behoudt dezelfde
  `FoundryChatClient` als de rest van de cursus.

> **Opmerking.** Het Foundry-account en het AKS-cluster moeten zich in dezelfde **regio** en hetzelfde
> abonnement bevinden. Stel `AZURE_LOCATION` in op de regio van het cluster.

---

## 7. Stap 4: Inrichten en implementeren

Voer deze opdrachten uit vanuit `lesson-8-hosted-agents-on-aks`. Hiermee maak je resources aan waarvoor kosten in rekening worden gebracht. Vervang de
tijdelijke aanduidingen door je eigen waarden en **commit ze nooit**; `azd` slaat omgevingswaarden op in een
door Git genegeerde `.azure/` map.

**1. Schakel de preview in de shell in waarin je `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Maak een omgeving en koppel deze aan je cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Richt Foundry in (account, project, model en AKS-verbinding), en implementeer daarna de agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Ga verder wanneer de JSON `instance_identity.principal_id`bevat. Dat is de **instantie van de agent
identiteit** uit stap 2.

**4. Geef de agent toegang tot het model.** De extensie wijst deze rol niet voor je toe. Gebruik
de **principal van de agentinstantie** identiteit, niet de hosting- of workloadidentiteit, en stel het bereik in op het
Foundry-account waarop de modelimplementatie wordt gehost:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Controleer of alles gereed is en praat met de agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Het tweede antwoord moet `ORCHID`bevatten, wat laat zien dat de Foundry-sessie het
gesprek heeft behouden. `azd ai agent doctor` test geen modelaanroepen, dus de invoke is de echte test.
Het kan enkele minuten duren voordat roltoewijzingen zijn doorgevoerd; als de eerste aanroep mislukt met een
autorisatiefout, wacht dan even en probeer het opnieuw.

---

## 8. Stap 5: Verifiëren en beheren

Gebruik **alleen-lezen** opdrachten om te zien hoe Foundry je agent heeft geplaatst. Foundry beheert deze
resources, dus bekijk ze maar wijzig ze niet.

De drie Kubernetes-tools (`az aks get-credentials`, `kubelogin` en `kubectl`) moeten allemaal hetzelfde
de **kubeconfig-bestand**. Deze les gebruikt een speciaal bestand zodat de opdrachten de contexten van je
andere clusters niet kunnen wijzigen, en stelt `KUBECONFIG` in zodat elke tool het vindt. Een omgevingsvariabele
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

Zoek in de lijst met namespaces naar `foundry-system` en de namespace van je project. De
`foundry-router` service moet een IP-adres van een load balancer hebben (niet `<pending>`) en de pod moet
zijn `Ready`. De `.azure/` map wordt door Git genegeerd, zodat de kubeconfig nooit in een commit terechtkomt.

Lees de eigen logs van de agent via Foundry, met behulp van de sessie-ID die wordt afgedrukt door `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Op AKS bestaat waarneembaarheid uit twee lagen. Foundry registreert **aanroeptraces aan de servicezijde** naar de
Application Insights-resource die aan je project is gekoppeld. **Jij** bent verantwoordelijk voor de status van nodes,
Kubernetes, netwerk, register en opslag, en voor elke OpenTelemetry-collector die je uitvoert.

**Problemen oplossen**

| Symptoom | Controle |
|---|---|
| `azd provision` of de installatie van de extensie loopt vast bij een time-out | Uitgaande regels voor de AKS-extensie en de eindpunten van Microsoft Container Registry |
| `azd provision` mislukt met een machtigingsfout | Je hebt Owner nodig, of Contributor plus Role Based Access Control Administrator. Laat anders een beheerder [de resources handmatig voorbereiden](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke mislukt met een modelautorisatiefout | De rol is toegewezen aan de **principal van de agentinstantie** identiteit en heeft als bereik het **account waarop het model wordt gehost**; wacht tot de wijziging is doorgevoerd |
| Nog geen `instance_identity.principal_id` beschikbaar | De implementatie is nog niet voltooid. Wacht en voer vervolgens opnieuw uit `azd ai agent show --output json` en `azd ai agent doctor` |
| Foundry kan het cluster niet bereiken | `foundry-router` heeft een IP-adres van een load balancer, de inkomende regel komt ermee overeen en de regio staat niet op de lijst met bekende problemen |
| De AKS-instelling wordt niet herkend door `azd` | Je hebt ingesteld `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` in **die** shell, en je `microsoft.foundry` extensie ondersteunt BYO AKS (het officiële voorbeeld vermeldt dat de standaardbundel mogelijk nog geen previewmogelijkheid bevat) |
| `kubectl` toont het verkeerde cluster of vraagt je om je aan te melden | `KUBECONFIG` verwijst naar het bestand van de les **in deze shell**. Voer uit `kubectl config current-context`en voer vervolgens `kubelogin convert-kubeconfig -l azurecli` opnieuw uit |

Raadpleeg de officiële
[handleiding voor probleemoplossing](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
voor uitgebreidere diagnostiek.

Zie voor evaluatiepoorten voor pull requests, rooktests en gefaseerde promotie van agentversies
[Les 13: CI/CD voor Agents](../lesson-13-agent-cicd/README.md).

Zie voor evaluatiepoorten voor pull requests, rooktests en gefaseerde promotie van agentversies
[Les 13: CI/CD voor Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Opruimen

AKS-nodes, het register, opslag en de modelimplementatie blijven geld kosten totdat je
ze verwijdert. Volg wanneer je klaar bent het goedgekeurde proces van je organisatie, bijvoorbeeld door de
resourcegroep met de Foundry-resources te verwijderen:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Verwijder het AKS-cluster afzonderlijk als je het voor deze les hebt aangemaakt, en verwijder ook de lokale
kubeconfig zodat er geen clusterreferenties achterblijven. Verwijder geen resources die niet van jou zijn.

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

Voer dit uit vanuit de hoofdmap van de repository:

```bash
python -m unittest -v tests.test_aks_hosting
```

De tests controleren elke vereiste van de preflight (en of elke vereiste kan falen), zowel de Azure CLI- als
ARM REST-eigenschapsnamen, dat het rapport nooit resource-ID's afdrukt, de manifestinvarianten
(verbindt AKS, implementeert een container, geen `codeConfiguration`), en dat de agent start en antwoordt
`/readiness` in-process. CI voert ook `azd ai agent doctor --local-only` uit op het manifest.

---

## Praktische oefeningen

1. **Zoek de fout.** Sla de uitvoer van `az aks show` voor een testcluster op en voer de preflight uit.
   Los elke mislukte controle op, of leg uit waarom je deze niet kunt wijzigen op een bestaand cluster.
2. **Kies een host.** Voor (een) een hackathondemo, (b) een bank waarvan het beleid vereist dat alle rekenkracht binnen
   de Kubernetes-omgeving van het eigen abonnement blijft, en (c) een team zonder Kubernetes-expertise: kies tussen
   door Foundry beheerde hosting en je eigen AKS-cluster, en onderbouw je keuze.
3. **Lees het manifest.** Zoek in `azure.yaml`de regel die bepaalt waar de agent wordt uitgevoerd. Wat
   gebeurt er met dezelfde `azure.yaml` als je deze verwijdert?
4. **Breng de identiteiten in kaart.** Geef voor elke stap aan (image pull, sessiesnapshot, modelaanroep, installatie van de
   Foundry-extensie), welke identiteit deze uitvoert.
5. **Een agent uit les 4 converteren.** Wat moet je wijzigen in de `azure.yaml` van les 4 om
   de agent op AKS te implementeren, en welke functies uit les 4 raak je kwijt?

---

## Bronnen

- [Gehoste agent op je eigen AKS-cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Snelstart: een gehoste agent implementeren op AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Vereisten en AKS-vereisten (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architectuur en resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Beschikbaarheid van functies en beperkingen (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Netwerk- en firewallregels configureren voor BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Resources handmatig voorbereiden voor gehoste agents op je AKS-cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Problemen oplossen met gehoste agents op je eigen AKS-cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Officieel voorbeeld: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Gehoste agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentatie voor Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->