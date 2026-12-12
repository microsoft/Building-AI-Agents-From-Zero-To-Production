# Lektion 8: Värdbaserade agenter i ditt eget AKS-kluster (Förhandsversion)

I [Lektion 4](../lesson-4-agentdeployment/README.md) distribuerade du en värdbaserad agent, och Microsoft
Foundry körde den åt dig. I [Lektion 5](../lesson-5-hosted-agents-production/README.md) fick du
lära dig hur du styr den. För många team är det rätt ställe att stanna på.

Vissa organisationer har ytterligare ett krav: **agentarbetsbelastningar måste köras inom den
Kubernetes-gräns som de redan använder**, med egen nätverkshantering, egna principer, egen övervakning och egen
kapacitetsplanering. Foundrys funktion för **värdbaserad agent i eget AKS-kluster** som också kallas
**ta med eget AKS (BYO AKS)**, är avsedd för sådana fall. Agenten körs i ett Azure
Kubernetes Service- (AKS-) kluster som du äger, medan **Foundry Agent Service fortfarande är platsen där du
distribuerar, versionshanterar och anropar den**.

> **Förhandsversion.** Värdbaserad agent i eget AKS-kluster är i **offentlig förhandsversion**. De
> [kompletterande användningsvillkoren för förhandsversioner av Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gäller, funktionsuppsättningen kan ändras och Microsofts eget exempel beskrivs som *inte* en
> produktionsklar mall. Funktionen kräver också en prenumeration och region där
> förhandsversionen är tillgänglig. AKS-noder, modelldistributionen, containerregistret, lagringen och telemetrin medför alla
> **Azure-kostnader**.

> **Vad som har validerats i det här arkivet.** Förhandskontrollverktyget, exempelagenten,
> manifestet och testerna i den här lektionen täcks av offlinekontroller i CI utan något Azure-konto.
> returnerade HTTP 200 och Docker-hälsokontrollen `/readiness` godkändes. Arbetsflödet på GitHub-hostad miljö har inte körts än. Stegen för
> etablering, distribution och klustervalidering följer Microsoft Learn och
> det officiella exemplet, men kursen har
> inte kört dem från början till slut **de kräver en**: prenumeration med förhandsversionen aktiverad
> och avgiftsbelagda AKS-noder. I synnerhet är `gpt-5.1` distributionen med
> `FoundryChatClient` kursens val; det officiella exemplet använder `gpt-oss-120b`. Kontrollera
> [artikeln om funktionstillgänglighet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> för aktuell status innan du planerar utifrån en funktion.

## Lärandemål

När du har slutfört lektionen kan du:

- Avgöra när en agent bör köras i **ditt eget AKS-kluster** i stället för i Foundry-hanterad värdmiljö.
- Förklara **vem som ansvarar för vad** (Foundry, du och Azure) och vilka **identiteter** som ingår.
- Lista förhandsversionens **begränsningar** som påverkar utformningen innan du börjar bygga.
- **Kontrollera ett AKS-kluster** mot de dokumenterade kraven med ett körbart förhandskontrollverktyg.
- Läsa ett `azure.yaml` som ansluter ett Foundry-projekt till ett kluster och distribuerar en **container**
  med en värdbaserad agent.
- Distribuera, anropa och övervaka agenten och veta vilka delar du själv måste övervaka.

---

## Förkunskaper

1. Slutförd [Lektion 4](../lesson-4-agentdeployment/README.md) (du vet vad en värdbaserad agent är)
   och har läst [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. En Azure-prenumeration och region **där BYO AKS-förhandsversionen är aktiverad**. För att låta Foundry skapa
   de stödjande identiteterna och rolltilldelningarna behöver kontot ditt **Ägare**, eller
   **Deltagare** samt **Administratör för rollbaserad åtkomstkontroll**, på prenumerationen.
   En administratör kan etablera dessa i förväg. Se
   [förbereda resurser manuellt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvot för en `gpt-5.1` Global Standard-distribution och för AKS-agentnodpoolen.
4. Lokala verktyg: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 eller senare**, Python 3.13,
   `kubectl` och Azure `kubelogin`.
5. Tilläggen som förhandsversionen använder:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

För de delar av lektionen som körs offline (förhandskontrollverktyget och testerna) behöver du bara kursens
beroenden från arkivets rotkatalog (`python -m pip install -r requirements.txt`).

---

## 1. Varför köra agenter i ett eget AKS-kluster?

Se det som ett val av **var beräkningsresurserna finns**. Agentkoden, Responses-protokollet och
sättet du anropar agenten på förblir detsamma. Det är bara de underliggande datorerna som byter ägare.

| Välj... | När |
|---|---|
| **Foundry-hanterad värdmiljö** (Lektion 4 och 5) | Du vill ha så lite driftarbete som möjligt. Microsoft kör värdinfrastrukturen. Det här är standardalternativet och har flest funktioner. |
| **Ditt eget AKS-kluster** (den här lektionen) | Principer kräver att arbetsbelastningar körs inom din Kubernetes-gräns, du använder redan AKS-styrning, nätverk, övervakning och kapacitetsrutiner, eller så behöver du kundhanterat nätverk, identiteter, lagring och register för agentens beräkningsresurser. |

Ansvaret är **delat**:

| Microsoft hanterar | Du hanterar |
|---|---|
| Foundry Agent Service och dess API:er | AKS-klustret, nodpoolerna, Kubernetes-versionerna och nodavbildningarna |
| Distribution och uppdatering av Foundry-komponenterna som installeras i klustret | Virtuella nätverk, DNS, vägar, brandväggar och privata slutpunkter |
| Agentorkestrering och autentiserad dirigering av anrop | Hanterade identiteter, rolltilldelningar, lagring och Azure Container Registry |
| Foundry-tjänstens hälsa | Agentkod, containeravbildningar, klusterkapacitet och egen övervakning |

> **Viktig poäng:** BYO AKS flyttar **driftansvaret** till dig. Om ingen i teamet vill korrigera nodernas
> avbildningar och dimensionera nodpoolerna bör du fortsätta använda Foundry-hanterad värdmiljö.

---

## 2. Så fungerar det

Foundry förblir **tjänstens ingångspunkt**. Agenten körs som en Kubernetes-arbetsbelastning i en
dedikerad, sandlådeskyddad nodpool i klustret. Komponenter som installerats av Foundry (ett AKS-tillägg)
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

Fem identiteter håller ansvarsområdena åtskilda. Om du vet vilken som är vilken sparar du timmar av
felsökning:

| Identitet | Syfte |
|---|---|
| **Du (operatören)** | Skapar värdkonfigurationen och distribuerar agenter. Används inte av agenten när den körs. |
| **Hanterad värdidentitet** | Foundry använder den för att installera och hantera Foundry-komponenterna i klustret. |
| **Hanterad arbetsbelastningsidentitet** | Används av agentarbetsbelastningar för att nå lagringen för sessionsögonblicksbilder. |
| **AKS-kubeletidentitet** | Autentiserar noden när den hämtar agentavbildningen från Azure Container Registry. Agentcontainern hämtar inte sin egen avbildning. |
| **Agentinstansidentitet** | Identiteten för den distribuerade agenten. Den behöver åtkomst till din **modell**. |

Agentsessioner pausas och återupptas genom att varje sessions hemkatalog arkiveras till ett
lagringskonto **som du äger**. Microsoft hanterar innehållet, som kan ändras eller tas bort
utan föregående meddelande. Behandla det som plattformstillstånd, inte som en plats för dina egna data.

Läs hela [arkitekturartikeln](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
om nätverksflöden, intern TLS och hantering av certifikat.

---

## 3. Kontrollera begränsningarna innan du börjar bygga

Många funktioner för värdbaserade agenter fungerar likadant med båda värdalternativen, men inte alla. Planera
utifrån dessa skillnader (status per förhandsversionen från december 2026; kontrollera alltid
[artikeln om funktionstillgänglighet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**som inte stöds i förhandsversionen:**

- **Distribuera från källkod.** Lektion 4:s `azure.yaml` använder `codeConfiguration`. I AKS måste du
  själv ange en **containeravbildning** i stället, vilket är anledningen till att den här lektionen har en egen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direktpublicering till Microsoft 365 Copilot och Teams.
- Beräkningskommandon för sessioner och exponerade sessionsportar.
- Styrning med Azure Policy för utgående trafik, minnesögonblicksbilder vid start och den privata kompetenskatalogen.
- Microsofts **Copilot-harness**. Det är en körmiljö för promptagenter (se
  [Lektion 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  så den är inte tillämplig här.

**Tillgängligt, med skillnader:**

- Antalet samtidiga sessioner beror på **kapaciteten i nodpoolen**, inte på en fast plattformsgräns.
- Principer för utgående nätverkstrafik är tillgängliga, med undantag för hemlighetsbaserade headers.
- Terraform fungerar som **fristående** Terraform, men inte via `azd`.
- Tredjepartsregister (JFrog, Harbor) fungerar via en Kubernetes-autentiseringsuppgiftsprovider som du
  installerar på noderna.

**Känt problem:** i Japan West, Poland Central, Switzerland West, UK West och West Central US går
trafik från Foundry till klustret över det **offentliga** nätverket, även med ett anpassat virtuellt
nätverk.

---

## 4. Steg 1: Kontrollera klustret

Ett kluster som nästan uppfyller kraven leder till sena och långsamma fel. Förhandsversionen kräver specifika inställningar, så
kontrollera dem först. I den här lektionen ingår [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ett litet verktyg som
läser utdata från `az aks show` och rapporterar varje dokumenterat krav som **GODKÄND**, **UNDERKÄND**
eller **VARNING**.

| Område | Krav |
|---|---|
| Kluster | AKS **Standard** (inte Automatic), Kubernetes **1.31 eller senare**, hanterad identitet (inte ett tjänstehuvudnamn) |
| Nätverk | **Azure CNI Overlay** eller **Azure CNI Pod Subnet**, med **nätverksprincip** aktiverad (kubenet och Azure CNI Node Subnet godkänns inte) |
| Identitet | **OIDC-utfärdare** och **Workload Identity** aktiverat |
| Agentpool | En dedikerad **User** pool med **Azure Linux** med **`KataVmIsolation`**, minst en nod, nodavbildning `AKSAzureLinux-V3katagen2-202608.14.0` eller senare samt etiketten `agents.ai.azure.com/sandbox-node=true` |
| Tillstånd | Klustret **och** agentpoolen rapporterar båda `Succeeded` |
| Region | Klustret finns i **samma region** som Foundry-kontot, i samma prenumeration |

Kör det mot klustret (i skrivskyddat läge; det anropar endast `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Eller kör det på sparade utdata, helt utan Azure-åtkomst:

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
inte kan läsas, så du kan använda verktyget i en pipeline. Det skriver aldrig ut prenumerations- eller resurs-ID:n.

> **Ett godkänt resultat är nödvändigt, men inte tillräckligt.** Verktyget kontrollerar inte nätverk och
> brandväggsregler, behörigheter, kvoter eller om förhandsversionen är aktiverad.

Har du inget kompatibelt kluster? Det officiella exempellagret
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
innehåller ett `provision_aks` skript som skapar ett (Azure CNI Overlay, OIDC, Workload Identity
och en Kata-sandlådenodpool). Kör det en gång utan `-Apply` för att granska planen först, och kör sedan
förhandskontrollen på resultatet.

---

## 5. Steg 2: Planera nätverk och behörigheter

Foundry måste nå klustret och agenterna måste nå sina beroenden. Gå igenom
[nätverks- och brandväggsreglerna](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**innan** du etablerar resurserna. Det här är de punkter som oftast spelar roll:

- **Inkommande.** Foundry når `foundry-router` tjänsten i klustret. Tillåt TCP 443 från Foundrys delegerade undernät vid användning av privat
  nätverk. Tillåt TCP 443 från Foundrys delegerade undernät (ett `/27` undernät eller större
  delegerat till `Microsoft.App/environments`) dess interna lastbalanserare. Om ditt Foundry-
  konto inte använder insättning i ett privat virtuellt nätverk (och i de kända problemregionerna nedan),
  använder Foundry en **offentlig** lastbalanserare i stället: tillåt TCP 443 till dess IP-adress från
  `AzureMachineLearning` tjänsttaggen (`AzureCloud` i East US 2 och Sweden Central), och ställ inte
  en proxy eller webbprogrambrandvägg som avslutar TLS framför den.
- **Utgående.** Tillåt AKS-tillägget, Microsoft Container Registry, Microsoft Entra ID,
  ditt register, lagringen för sessionsögonblicksbilder, telemetri och dina Foundry-slutpunkter. Använd inte
  TLS-inspektion på AKS-kontrollplanet, Microsoft Container Registry eller Entra-inloggningen.
- **Om dessa slutpunkter blockeras kan etablering eller uppdateringar av tillägg ta timeout**, så en
  fastnad `azd provision` distribution beror ofta på ett brandväggsproblem.

---

## 6. Steg 3: Läs agenten och manifestet

Exemplet är avsiktligt litet så att **värdmiljön** är lektionen, inte agenten.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** är en vanlig Microsoft Agent Framework-agent som hanteras av
`ResponsesHostServer`, precis som i Lektion 4. Det enda tillägget är ett verktyg,
`describe_runtime`, som rapporterar fakta om processen som besvarar (värdnamn, Python-version
och om Kubernetes-tjänstvariabler finns). Instruktionerna ber modellen rapportera
endast det som verktyget returnerar, så agenten aldrig *påstår* att den körs på AKS utan belägg.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bygger avbildningen. En avbildning för en värdbaserad agent måste lyssna
på port **8088** och svara `/readiness`, precis som i lektion 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** är platsen där BYO AKS kommer in. Tre delar är viktiga:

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

- `agentHosting.clusterResourceId` anger `azd` vilket kluster Foundry-projektet ska anslutas till.
  Utan den `azd` skapar inte den anslutningen. (Om du skapar Foundry-resursen i
  Azure-portalen och väljer **Connected AKS cluster**, skapar portalen anslutningen och du
  tar bort det här blocket.)
- `docker` med `remoteBuild: true` distribuerar en **container**. Det finns ingen `codeConfiguration`,
  eftersom källdistribution inte stöds på AKS.
- Modelldistributionen är `gpt-5.1`, kursens standard. Det officiella Microsoft-exemplet använder
  `gpt-oss-120b` och byter klientbibliotek för det; det här exemplet använder samma
  `FoundryChatClient` som resten av kursen.

> **Obs.** Foundry-kontot och AKS-klustret måste finnas i **samma region** och samma
> prenumeration. Ange `AZURE_LOCATION` klustrets region.

---

## 7. Steg 4: Etablera och distribuera

Kör dessa kommandon från `lesson-8-hosted-agents-on-aks`. De skapar fakturerbara resurser. Ersätt
platshållarna med dina egna värden och **checka aldrig in dem**; `azd` lagrar miljövärden i en
Git-ignorerad `.azure/` mapp.

**1. Aktivera förhandsversionen i det gränssnitt där du kör `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Skapa en miljö och ange klustret:**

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

Fortsätt när JSON-filen innehåller `instance_identity.principal_id`. Det är **agentinstansens
identitet** från steg 2.

**4. Ge agenten åtkomst till modellen.** Tillägget tilldelar inte den här rollen åt dig. Använd
agentinstansens **huvudnamn** inte värdidentiteten eller arbetsbelastningsidentiteten, och begränsa omfånget till det
Foundry-konto som är värd för modelldistributionen:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kontrollera beredskapen och prata med agenten:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Det andra svaret bör innehålla `ORCHID`, vilket visar att Foundry-sessionen behöll
konversationen. `azd ai agent doctor` testar inte modellanrop, så anropet är det verkliga testet.
Det kan ta några minuter innan rolltilldelningar börjar gälla. Om det första anropet misslyckas med ett
auktoriseringsfel väntar du och försöker igen.

---

## 8. Steg 5: Verifiera och drifta

Använd **skrivskyddade** kommandon för att se hur Foundry placerade agenten. Foundry hanterar dessa
resurser, så titta men ändra dem inte.

De tre Kubernetes-verktygen (`az aks get-credentials`, `kubelogin` och `kubectl`) måste alla använda
samma **kubeconfig-fil**. Den här lektionen använder en särskild fil så att kommandona inte kan ändra dina
andra klusterkontexter, och anger `KUBECONFIG` så att alla verktyg hittar den. En miljövariabel
gäller endast för det aktuella gränssnittet, så kör alla dessa kommandon i samma session.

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

I namnrymdslistan letar du efter `foundry-system` och projektets namnrymd. Tjänsten
`foundry-router` bör ha en IP-adress för lastbalanseraren (inte `<pending>`) och dess pod bör
vara `Ready`. Mappen `.azure/` är Git-ignorerad, så kubeconfig-filen hamnar aldrig i en incheckning.

Läs agentens egna loggar via Foundry med hjälp av det sessions-ID som visas av `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

På AKS har observerbarhet två lager. Foundry registrerar **spårningar av anrop på tjänstesidan** i den
Application Insights-resurs som är ansluten till projektet. **Du** ansvarar för nod-,
Kubernetes-, nätverks-, register- och lagringshälsa samt för alla OpenTelemetry-insamlare du kör.

**Felsökning**

| Symptom | Kontrollera |
|---|---|
| `azd provision` eller installationen av tillägget tar timeout | Utgående regler för AKS-tillägget och Microsoft Container Registry-slutpunkterna |
| `azd provision` misslyckas med ett behörighetsfel | Du behöver rollen Owner eller rollerna Contributor och Role Based Access Control Administrator. Annars ber du en administratör [förbereda resurserna manuellt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Anropet misslyckas med ett modellauktoriseringsfel | Rollen är tilldelad **agentinstansens** huvudnamn och begränsad till **kontot som är värd för modellen**; vänta tills ändringen har börjat gälla |
| Ingen `instance_identity.principal_id` ännu | Distributionen är inte klar. Vänta och kör sedan `azd ai agent show --output json` och `azd ai agent doctor` |
| Foundry kan inte nå klustret | `foundry-router` har en IP-adress för lastbalanseraren, den inkommande regeln matchar den och regionen finns inte på listan över kända problem |
| AKS-inställningen känns inte igen av `azd` | Du angav `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` i **det** gränssnittet och ditt `microsoft.foundry` tillägg stöder BYO AKS (det officiella exemplet noterar att standardpaketet kanske ännu inte innehåller en funktion i förhandsversionen) |
| `kubectl` visar fel kluster eller ber dig logga in | `KUBECONFIG` pekar på lektionens fil **i det här gränssnittet**. Kör `kubectl config current-context`, och kör sedan `kubelogin convert-kubeconfig -l azurecli` igen |

Se den officiella
[felsökningsguiden](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
för mer ingående diagnostik.

Information om utvärderingsgrindar för pull requests, röktester och stegvis befordran av agentversioner finns i
[Lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

Information om utvärderingsgrindar för pull requests, röktester och stegvis befordran av agentversioner finns i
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
kubeconfig-filen så att inga klusterautentiseringsuppgifter blir kvar. Ta inte bort resurser du inte äger.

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

Från lagringsplatsens rot:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testerna kontrollerar alla krav inför körning (och att vart och ett kan ge ett fel), både Azure CLI- och
ARM REST-egenskapsnamn, att rapporten aldrig skriver ut resurs-ID:n, manifestets invarianter
(ansluter AKS, distribuerar en container, ingen `codeConfiguration`), samt att agenten startar och svarar
`/readiness` i processen. CI kör också `azd ai agent doctor --local-only` på manifestet.

---

## Praktiska övningar

1. **Hitta felet.** Spara utdata från `az aks show` för ett testkluster och kör den inledande kontrollen.
   Åtgärda varje kontroll som misslyckas, eller förklara varför du inte kan ändra det i ett befintligt kluster.
2. **Välj en värdmiljö.** För (a) en hackathondemo, (b) en bank vars policy kräver att all beräkning sker i
   Kubernetes-miljön i den egna prenumerationen, och (c) ett team utan Kubernetes-kompetens, välj mellan
   Foundry-hanterad värd och ett eget AKS-kluster och motivera valet.
3. **Läs manifestet.** I `azure.yaml`hittar du raden som avgör var agenten körs. Vad
   händer med samma `azure.yaml` om du tar bort den?
4. **Kartlägg identiteterna.** För varje steg (hämtning av avbildning, ögonblicksbild av session, modellanrop, installation av
   Foundry-tillägget)anger du vilken identitet som utför det.
5. **Konvertera en agent från lektion 4.** Vad behöver du ändra i `azure.yaml` från lektion 4 för att distribuera
   agenten på AKS, och vilka funktioner från lektion 4 skulle du förlora?

---

## Resurser

- [Värdbaserad agent i ditt eget AKS-kluster (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Snabbstart: Distribuera en värdbaserad agent till AKS (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Förutsättningar och AKS-krav (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektur och resurser (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funktionstillgänglighet och begränsningar (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurera nätverks- och brandväggsregler för BYO-AKS (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Förbered resurser manuellt för värdbaserade agenter i ditt AKS-kluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Felsök värdbaserade agenter i ditt eget AKS-kluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Officiellt exempel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Värdbaserade agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentation om Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->