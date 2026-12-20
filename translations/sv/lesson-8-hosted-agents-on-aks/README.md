# Lektion 8: Värdbaserade agenter på ditt eget AKS-kluster (Förhandsversion)

I [Lektion 4](../lesson-4-agentdeployment/README.md) distribuerade du en värdbaserad agent och Microsoft
Foundry körde den åt dig. I [Lektion 5](../lesson-5-hosted-agents-production/README.md) fick du
lära dig hur du styr den. För många team är det rätt ställe att stanna på.

Vissa organisationer har ytterligare ett krav: **agentarbetsbelastningar måste köras inom den
Kubernetes-gräns de redan driver**, med sitt eget nätverk, sina policyer, sin övervakning och sin
kapacitetsplanering. Foundrys funktion **värdbaserad agent på ditt eget AKS-kluster** även kallad
**ta med ditt eget AKS (BYO AKS)**, är avsedd för det här scenariot. Din agent körs på ett Azure
Kubernetes Service- (AKS-) kluster som du äger, och **Foundry Agent Service förblir platsen där
du distribuerar, versionshanterar och anropar den**.

> **Förhandsversion.** Värdbaserad agent på ditt eget AKS-kluster är i **offentlig förhandsversion**. De
> [kompletterande användningsvillkoren för förhandsversioner av Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gäller, funktionsuppsättningen kan ändras och Microsofts eget exempel beskrivs som *inte* en
> produktionsklar mall. Det kräver också en prenumeration och en region som är aktiverade för
> förhandsversionen. AKS-noder, modelldistributionen, containerregistret, lagringen och telemetrin medför alla
> **Azure-kostnader**.

> **Vad som har validerats i det här kodarkivet.** Preflight-verktyget, agentexemplet,
> manifestet och testerna i den här lektionen täcks av offline-CI-kontroller utan Azure-konto.
> Containeravbildningen byggdes lokalt: `/readiness` returnerade HTTP 200 och Dockers hälsokontroll
> godkändes. Det GitHub-värdbaserade arbetsflödet har ännu inte körts. Stegen för
> etablering, distribution och klusterverifiering följer Microsoft Learn och det
> officiella exemplet, men den här kursen har **inte kört dem från början till slut**: de kräver en prenumeration med aktiverad förhandsversion och
> debiterbara AKS-noder. I synnerhet är `gpt-5.1` distributionen med
> `FoundryChatClient` kursens val; det officiella exemplet använder `gpt-oss-120b`. Kontrollera
> [artikeln om funktionstillgänglighet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> för aktuell status innan du planerar utifrån en funktion.

## Lärandemål

När du har slutfört den här lektionen kan du:

- Avgöra när en agent bör köras på **ditt eget AKS-kluster** i stället för på Foundry-hanterad värdtjänst.
- Förklara **vem som sköter vad** (Foundry, du och Azure) och vilka **identiteter** som är inblandade.
- Lista begränsningarna i **förhandsversionen** som påverkar din utformning innan du börjar bygga.
- **Kontrollera ett AKS-kluster** mot de dokumenterade kraven med ett körbart preflight-verktyg.
- Läsa ett `azure.yaml` som ansluter ett Foundry-projekt till ett kluster och distribuerar en **container**
  med en värdbaserad agent.
- Distribuera, anropa och övervaka agenten samt veta vilka delar du själv måste övervaka.

---

## Förutsättningar

1. Slutförd [Lektion 4](../lesson-4-agentdeployment/README.md) (du vet vad en värdbaserad agent är)
   och har läst [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. En Azure-prenumeration och region **som är aktiverade för BYO AKS-förhandsversionen**. För att låta Foundry skapa
   de stödjande identiteterna och rolltilldelningarna behöver ditt konto **Ägare**, eller
   **Deltagare** samt **Administratör för rollbaserad åtkomstkontroll**, på prenumerationen.
   En administratör kan förbereda dessa i förväg. Se
   [förbereda resurser manuellt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvot för en `gpt-5.1` Global Standard-distribution och för AKS-agentnodpoolen.
4. Lokala verktyg: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 eller senare**, Python 3.13,
   `kubectl` och Azure `kubelogin`.
5. De tillägg som används i förhandsversionen:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

För offline-delarna av den här lektionen (preflight-verktyget och testerna) behöver du bara kursens
beroenden från kodarkivets rotkatalog (`python -m pip install -r requirements.txt`).

---

## 1. Varför köra agenter på ditt eget AKS-kluster?

Se det som ett val av **var beräkningsresurserna finns**. Agentkoden, Responses-protokollet och
sättet du anropar agenten på förblir desamma. Det är bara de underliggande maskinerna som byter ägare.

| Välj … | När |
|---|---|
| **Foundry-hanterad värdtjänst** (lektion 4 och 5) | Du vill ha så lite driftarbete som möjligt. Microsoft kör värdinfrastrukturen. Det här är standardalternativet och har flest funktioner. |
| **Ditt eget AKS-kluster** (den här lektionen) | Policy kräver att arbetsbelastningar körs inom din Kubernetes-gräns; du har redan styrning, nätverk, övervakning och kapacitetshantering för AKS; eller så behöver du kundhanterat nätverk, identiteter, lagring och register för agentens beräkningsresurser. |

Ansvaret är **delat**:

| Microsoft hanterar | Du hanterar |
|---|---|
| Foundry Agent Service och dess API:er | AKS-klustret, nodpoolerna, Kubernetes-versionerna och nodavbildningarna |
| Distribution och uppdatering av Foundry-komponenterna som installeras i klustret | Virtuella nätverk, DNS, vägar, brandväggar och privata slutpunkter |
| Agentorkestrering och autentiserad anropsroutning | Hanterade identiteter, rolltilldelningar, lagring och Azure Container Registry |
| Foundry-tjänstens hälsa | Agentkod, containeravbildningar, klusterkapacitet och din egen övervakning |

> **Viktigt:** Med BYO AKS flyttas **driftsansvaret** till dig. Om ingen i teamet vill korrigera nodavbildningar
> och dimensionera nodpooler bör du fortsätta använda Foundry-hanterad värdtjänst.

---

## 2. Så fungerar det

Foundry förblir **tjänstens ingångspunkt**. Agenten körs som en Kubernetes-arbetsbelastning i en
dedikerad nodpool med sandlåda i klustret. Komponenter som installeras av Foundry (ett AKS-tillägg)
översätter agentdistributioner till Kubernetes-resurser och dirigerar förfrågningar till dem.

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

Fem identiteter håller ansvarsområdena åtskilda. Om du vet vilken som är vilken sparar det många timmar av
felsökning:

| Identitet | Syfte |
|---|---|
| **Du (operatören)** | Skapar värdkonfigurationen och distribuerar agenter. Används inte av den körande agenten. |
| **Hanterad värdidentitet** | Foundry använder den för att installera och hantera Foundry-komponenterna i klustret. |
| **Hanterad arbetsbelastningsidentitet** | Används av agentarbetsbelastningar för att komma åt lagringen för sessionsögonblicksbilder. |
| **AKS-kubeletidentitet** | Autentiserar noden när den hämtar agentavbildningen från Azure Container Registry. Agentcontainern hämtar inte sin egen avbildning. |
| **Agentinstansidentitet** | Identiteten för den distribuerade agenten. Den behöver åtkomst till din **modell**. |

Agentsessioner pausas och återupptas genom att varje sessions hemkatalog arkiveras till ett
lagringskonto **som du äger**. Microsoft hanterar dess innehåll, som kan ändras eller tas bort
utan förvarning. Behandla det som plattformstillstånd, inte som en plats för egna data.

Läs hela [arkitekturartikeln](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
om nätverksflöden, intern TLS och certifikathantering.

---

## 3. Kontrollera begränsningarna innan du börjar bygga

Många funktioner för värdbaserade agenter fungerar likadant med båda värdalternativen, men inte alla. Planera
utifrån dessa skillnader (status per förhandsversionen i december 2026; kontrollera alltid
[artikeln om funktionstillgänglighet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Stöds inte i förhandsversionen:**

- **Distribuera från källkod.** I lektion 4 använder `azure.yaml` sig av `codeConfiguration`. På AKS
  måste du ange en **containeravbildning** i stället, vilket är anledningen till att den här lektionen har en egen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direkt publicering till Microsoft 365 Copilot och Teams.
- Beräkningskommandon för sessioner och exponerade sessionsportar.
- Azure Policy-styrning för utgående trafik, minnesögonblicksbilder vid start och den privata färdighetskatalogen.
- Microsofts **Copilot-harness**. Det är en körmiljö för promptagenter (se
  [lektion 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  så den är inte aktuell här.

**Tillgängligt, med skillnader:**

- Samtidiga sessioner beror på **kapaciteten i din nodpool**, inte en fast plattformsgräns.
- Policy för utgående nätverkstrafik är tillgänglig, med undantag för rubriker som bygger på hemligheter.
- Terraform fungerar som **fristående** Terraform, men inte via `azd`.
- Tredjepartsregister (JFrog, Harbor) fungerar via en autentiseringsuppgiftsprovider för Kubernetes som du
  installerar på noderna.

**Känt problem:** i Japan West, Poland Central, Switzerland West, UK West och West Central US går
trafik från Foundry till klustret via det **offentliga** nätverket, även med ett anpassat virtuellt
nätverk.

---

## 4. Steg 1: Kontrollera klustret

Ett kluster som nästan uppfyller kraven leder till sena och utdragna fel. Förhandsversionen kräver specifika inställningar, så
kontrollera dem först. I den här lektionen ingår [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ett litet verktyg som
läser utdata från `az aks show` och rapporterar varje dokumenterat krav som **GODKÄNT**, **UNDERKÄNT**
eller **VARNING**.

| Område | Krav |
|---|---|
| Kluster | AKS **Standard** (inte Automatic), Kubernetes **1.31 eller senare**, hanterad identitet (inte ett tjänstehuvudnamn) |
| Nätverk | **Azure CNI Overlay** eller **Azure CNI Pod Subnet**, med **nätverkspolicy** aktiverad (kubenet och Azure CNI Node Subnet uppfyller inte kraven) |
| Identitet | **OIDC-utfärdare** och **Workload Identity** aktiverade |
| Agentpool | En dedikerad **User-** pool på **Azure Linux** med **`KataVmIsolation`**, minst en nod, nodavbildningsversion `AKSAzureLinux-V3katagen2-202608.14.0` eller senare samt etiketten `agents.ai.azure.com/sandbox-node=true` |
| Tillstånd | Klustret **och** agentpoolen rapporterar båda `Succeeded` |
| Region | Klustret finns i **samma region** som Foundry-kontot, i samma prenumeration |

Kör det mot klustret (i skrivskyddat läge; det gör endast anrop `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Du kan också köra det mot sparade utdata, helt utan Azure-åtkomst:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Så här kan ett kluster med några fel se ut (det här är ett syntetiskt exempel):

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

Avslutningskoden är `0` när inget misslyckas, `1` när ett krav inte uppfylls och `2` när klustret
inte kan läsas, så du kan använda det i en pipeline. Det skriver aldrig ut prenumerations- eller resurs-ID:n.

> **Ett godkänt resultat är nödvändigt, men inte tillräckligt.** Verktyget kontrollerar inte nätverks- och
> brandväggsregler, behörigheter, kvoter eller aktivering av förhandsversionen.

Har du inget kompatibelt kluster? Det officiella exempelkodarkivet
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
innehåller ett `provision_aks` skript som skapar ett (Azure CNI Overlay, OIDC, Workload Identity
och en Kata-sandlådapool). Kör det en gång utan `-Apply` för att granska planen först och kör sedan
preflight-kontrollen på resultatet.

---

## 5. Steg 2: Planera nätverk och behörigheter

Foundry måste nå klustret och agenterna måste nå sina beroenden. Gå igenom
[nätverks- och brandväggsreglerna](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**innan** du etablerar resurserna. Det här är punkterna som oftast spelar roll:

- **Inkommande trafik.** Foundry når `foundry-router` tjänsten i klustret. Med privat
  nätverk tillåter du TCP 443 från Foundry-delegerade undernätet (ett `/27` eller större undernät
  delegerat till `Microsoft.App/environments`) dess interna lastbalanserare. Om ditt Foundry-
  konto inte använder injektion av privat virtuellt nätverk (och i de kända problemregionerna nedan),
  använder Foundry en **offentlig** lastbalanserare i stället: tillåt TCP 443 till dess IP-adress från
  `AzureMachineLearning` tjänsttaggen (`AzureCloud` i East US 2 och Sweden Central), och placera inte
  en proxy eller webbapplikationsbrandvägg som avslutar TLS framför den.
- **Utgående trafik.** Tillåt AKS-tillägget, Microsoft Container Registry, Microsoft Entra ID,
  ditt register, lagringen för sessionsögonblicksbilder, telemetri och dina Foundry-slutpunkter. Använd inte
  TLS-inspektion för AKS-kontrollplanet, Microsoft Container Registry eller Entra-inloggning.
- **Om dessa slutpunkter blockeras kan etablering eller uppdateringar av tillägget få tidsgränsfel**, så ett
  stoppat `azd provision` beror ofta på ett brandväggsproblem.

---

## 6. Steg 3: Läs agenten och manifestet

Exemplet är avsiktligt litet så att **värdtjänsten** är lektionen, inte agenten.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** är en vanlig agent byggd med Microsoft Agent Framework, som hanteras av
`ResponsesHostServer`, precis som i lektion 4. Det enda tillägget är ett verktyg,
`describe_runtime`, som rapporterar fakta om processen som besvarar (värdnamn, Python-version
och om Kubernetes-tjänstvariabler finns). Instruktionerna säger åt modellen att rapportera
endast det som verktyget returnerar, så agenten aldrig *påstår* att den körs på AKS utan belägg.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bygger avbildningen. En avbildning för en hostad agent måste lyssna
på port **8088** och svara `/readiness`, vilket Lesson 4 gör.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** är där BYO AKS kommer in. Tre delar är viktiga:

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

- `agentHosting.clusterResourceId` anger `azd` vilket kluster Foundry-projektet ska ansluta till.
  Utan den `azd` skapar inte anslutningen. (Om du skapar Foundry-resursen i
  Azure-portalen och väljer **Anslutet AKS-kluster**, skapar portalen anslutningen, och du
  tar bort det här blocket.)
- `docker` med `remoteBuild: true` distribuerar en **container**. Det finns ingen `codeConfiguration`,
  eftersom källdistribution inte stöds på AKS.
- Modelldistributionen är `gpt-5.1`, kursens standard. Det officiella Microsoft-exemplet använder
  `gpt-oss-120b` och byter klientbibliotek för det; det här exemplet behåller samma
  `FoundryChatClient` som resten av kursen.

> **Obs.** Foundry-kontot och AKS-klustret måste finnas i **samma region** och samma
> prenumeration. Ange `AZURE_LOCATION` klustrets region.

---

## 7. Steg 4: Etablera och distribuera

Kör dessa från `lesson-8-hosted-agents-on-aks`. De skapar resurser som medför kostnader. Ersätt
platshållarna med dina egna värden och **checka aldrig in dem**; `azd` lagrar miljövärden i en
Git-ignorerad `.azure/` mapp.

**1. Aktivera förhandsversionen i det skal där `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Skapa en miljö och koppla den till klustret:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Etablera Foundry (konto, projekt, modell och AKS-anslutning), och distribuera sedan agenten:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Fortsätt när JSON-objektet innehåller `instance_identity.principal_id`. Det är **agentinstansens
identitet** från steg 2.

**4. Ge agenten åtkomst till modellen.** Tillägget tilldelar inte den här rollen åt dig. Använd
agentinstansens **huvudnamn** , inte värd- eller arbetsbelastningsidentiteten, och begränsa omfattningen till
Foundry-kontot som är värd för modelldistributionen:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kontrollera att agenten är redo och prata med den:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Det andra svaret ska innehålla `ORCHID`, vilket visar att Foundry-sessionen bevarade
konversationen. `azd ai agent doctor` testar inte modellanrop, så anropet är det verkliga testet.
Det kan ta några minuter innan rolltilldelningar börjar gälla. Om det första anropet misslyckas med ett
auktoriseringsfel väntar du och försöker igen.

---

## 8. Steg 5: Verifiera och driftsätt

Använd **skrivskyddade** kommandon för att se hur Foundry placerade agenten. Foundry hanterar de här
resurserna, så inspektera dem men ändra dem inte.

De tre Kubernetes-verktygen (`az aks get-credentials`, `kubelogin` och `kubectl`) måste alla använda
samma **kubeconfig-fil**. . I den här lektionen används en särskild fil så att kommandona inte kan ändra dina
andra klustersammanhang, och `KUBECONFIG` anges så att alla verktyg hittar den. En miljövariabel
gäller bara för det aktuella skalet, så kör alla de här kommandona i samma session.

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

Leta efter `foundry-system` och projektets namnrymd i listan över namnrymder. Tjänsten
`foundry-router` ska ha en IP-adress för lastbalanseraren (inte `<pending>`) och dess pod ska
vara `Ready`. `.azure/` Mappen är Git-ignorerad, så kubeconfig-filen hamnar aldrig i en incheckning.

Läs agentens egna loggar via Foundry med hjälp av det sessions-ID som `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

På AKS har observerbarheten två lager. Foundry registrerar **anropsspårningar på tjänstesidan** i den
Application Insights-resurs som är ansluten till projektet. **Du** ansvarar för nodernas,
Kubernetes, nätverkets, registrets och lagringens hälsa, samt för eventuella OpenTelemetry-insamlare som du kör.

**Felsökning**

| Symptom | Kontrollera |
|---|---|
| `azd provision` eller så tar installationen av tillägget slut i tidsgräns | Utgående regler för AKS-tillägget och Microsoft Container Registry-slutpunkterna |
| `azd provision` misslyckas med ett behörighetsfel | Du behöver rollen Owner, eller Contributor plus Role Based Access Control Administrator. Annars kan du be en administratör att [förbereda resurserna manuellt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Anropet misslyckas med ett modellauktoriseringsfel | Rollen är tilldelad **agentinstansens** huvudnamn och har omfattningen **kontot som är värd för modellen**; vänta tills ändringen har börjat gälla |
| Ingen `instance_identity.principal_id` ännu | Distributionen har inte slutförts. Vänta och kör sedan `azd ai agent show --output json` och `azd ai agent doctor` |
| Foundry kan inte nå klustret | `foundry-router` har en IP-adress för lastbalanseraren, den inkommande regeln matchar den och regionen finns inte med på listan över kända problem |
| AKS-inställningen känns inte igen av `azd` | Du har angett `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` i **det** skalet, och ditt `microsoft.foundry` tillägg har stöd för BYO AKS (det officiella exemplet noterar att standardpaketet kanske ännu inte innehåller en förhandsversionsfunktion) |
| `kubectl` visar fel kluster eller ber dig logga in | `KUBECONFIG` pekar på lektionens fil **i det här skalet**. Kör `kubectl config current-context`, kör sedan `kubelogin convert-kubeconfig -l azurecli` igen |

Se den officiella
[felsökningsguiden](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
för mer ingående diagnostik.

Mer information om utvärderingsgrindar för pull-begäranden, röktester och stegvis driftsättning av agentversioner finns i
[Lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

Mer information om utvärderingsgrindar för pull-begäranden, röktester och stegvis driftsättning av agentversioner finns i
[Lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

---

## 9. Rensa upp

AKS-noder, registret, lagringen och modelldistributionen fortsätter att kosta pengar tills du tar bort
dem. När du är klar följer du organisationens godkända process, till exempel genom att ta bort
resursgruppen som innehåller Foundry-resurserna:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Ta bort AKS-klustret separat om du skapade det för den här lektionen, och ta bort den lokala
kubeconfig-filen så att inga klusterautentiseringsuppgifter blir kvar. Ta inte bort resurser som du inte äger.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testa delarna som fungerar offline

Från lagringsplatsens rotkatalog:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testerna kontrollerar alla krav före körning (och att vart och ett kan misslyckas), både Azure CLI- och
ARM REST-egenskapsnamn, att rapporten aldrig skriver ut resurs-ID:n, manifestets invarianta villkor
(ansluter AKS, distribuerar en container, ingen `codeConfiguration`), samt att agenten startar och svarar
`/readiness` i processen. CI kör också `azd ai agent doctor --local-only` mot manifestet.

---

## Praktiska övningar

1. **Hitta misstaget.** Spara utdata från `az aks show` för ett testkluster och kör kontrollen före körning.
   Åtgärda varje kontroll som misslyckas, eller förklara varför du inte kan ändra den i ett befintligt kluster.
2. **Välj en värd.** För (a)) en hackathondemonstration, (b)) en bank vars policy kräver att all beräkning sker inom
   Kubernetes i den egna prenumerationen, och (c)) ett team utan Kubernetes-kompetens: välj mellan
   Foundry-hanterad värd och ett eget AKS-kluster, och motivera valet.
3. **Läs manifestet.** I `azure.yaml`, hitta raden som avgör var agenten körs. Vad
   händer med samma `azure.yaml` om du tar bort den?
4. **Kartlägg identiteterna.** För varje steg (hämtning av avbildning, ögonblicksbild av session, modellanrop, installation av
   Foundry-tillägget), ange vilken identitet som utför det.
5. **Konvertera en Lesson 4-agent.** Vad behöver du ändra i Lesson 4:s `azure.yaml` för att distribuera
   agenten på AKS, och vilka funktioner från Lesson 4 skulle du förlora?

---

## Resurser

- [Hostad agent i ditt eget AKS-kluster (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Snabbstart: Distribuera en hostad agent till AKS (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Förutsättningar och AKS-krav (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektur och resurser (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funktionstillgänglighet och begränsningar (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurera nätverks- och brandväggsregler för BYO-AKS (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Förbered resurser manuellt för hostade agenter i ditt AKS-kluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Felsök hostade agenter i ditt eget AKS-kluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Officiellt exempel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostade agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentation om Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->