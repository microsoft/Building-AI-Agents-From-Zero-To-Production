# Leksjon 8: Hostede agenter på din egen AKS-klynge (Forhåndsvisning)

I [Leksjon 4](../lesson-4-agentdeployment/README.md) distribuerte du en hostet agent, og Microsoft
Foundry kjørte den for deg. I [Leksjon 5](../lesson-5-hosted-agents-production/README.md) lærte du
hvordan du styrer den. For mange team er det riktig å stoppe der.

Noen organisasjoner har ett krav til: **agentarbeidsbelastninger må kjøre innenfor
Kubernetes-grensen de allerede drifter**, med sitt eget nettverk, sine egne policyer, sin egen overvåking og
kapasitetsplanlegging. Foundrys funksjon for **hostet agent på din egen AKS-klynge** også kalt
**ta med din egen AKS (BYO AKS)**, er laget for dette. Agenten din kjører på en Azure
Kubernetes-tjeneste (AKS) -klynge som du eier, og **Foundry Agent Service forblir stedet der
du distribuerer, versjonerer og kaller den**.

> **Forhåndsvisning.** Hostet agent på din egen AKS-klynge er i **offentlig forhåndsversjon**. De
> [supplerende vilkårene for bruk av forhåndsversjoner av Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gjelder, funksjonssettet kan endres, og Microsofts eget eksempel beskrives som *ikke* en
> produksjonsklar mal. Funksjonen krever også et abonnement og en region som er aktivert for
> forhåndsversjonen. AKS-noder, modelldistribusjonen, containerregisteret, lagring og telemetri medfører alle
> **Azure-kostnader**.

> **Hva som er validert i dette repositoriet.** Forhåndskontrollverktøyet, eksempelagenten,
> manifestet og testene i denne leksjonen dekkes av frakoblede CI-kontroller uten Azure-konto.
> Containeravbildningen ble bygd lokalt: `/readiness` returnerte HTTP 200, og Docker-helsekontrollen
> bestod. Den GitHub-hostede arbeidsflyten er ennå ikke kjørt. Trinnene for
> klargjøring, distribusjon og klyngeverifisering følger Microsoft Learn og det
> offisielle eksempelet, men dette kurset har **ikke kjørt dem fra start til slutt**: de krever et abonnement med aktivert
> forhåndsversjon og fakturerbare AKS-noder. Særlig er `gpt-5.1` distribusjonen med
> `FoundryChatClient` valget i dette kurset; det offisielle eksempelet bruker `gpt-oss-120b`. Sjekk
> [artikkelen om tilgjengelighet for funksjonen](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> for gjeldende status før du planlegger med utgangspunkt i en funksjon.

## Læringsmål

Når du har fullført denne leksjonen, skal du kunne:

- Avgjøre når en agent bør hostes på **din egen AKS-klynge** i stedet for på Foundry-administrert hosting.
- Forklare **hvem som drifter hva** (Foundry, du og Azure) og hvilke **identiteter** som er involvert.
- Oppgi begrensningene i **forhåndsversjonen** som påvirker utformingen før du bygger.
- **Kontrollere en AKS-klynge** mot de dokumenterte kravene med et kjørbart forhåndskontrollverktøy.
- Lese en `azure.yaml` som kobler et Foundry-prosjekt til en klynge og distribuerer en **container**
  hostet agent.
- Distribuere, kalle og overvåke agenten, og vite hvilke deler du må overvåke selv.

---

## Forutsetninger

1. Fullført [Leksjon 4](../lesson-4-agentdeployment/README.md) (vet du hva en hostet agent er)
   og har lest [Leksjon 5](../lesson-5-hosted-agents-production/README.md).
2. Et Azure-abonnement og en region **som er aktivert for BYO AKS-forhåndsversjonen**. For at Foundry skal kunne opprette
   støtteidentitetene og rolletilordningene sine, må kontoen din ha **Eier**, eller
   **Bidragsyter** pluss **administrator for rollebasert tilgangskontroll**, på abonnementet.
   En administrator kan forhåndsklargjøre disse i stedet. Se
   [manuell klargjøring av ressurser](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvoter for en `gpt-5.1` Global Standard-distribusjon og for AKS-agentnodeutvalget.
4. Lokale verktøy: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 eller nyere**, Python 3.13,
   `kubectl` og Azure `kubelogin`.
5. Utvidelsene som forhåndsversjonen bruker:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

For de frakoblede delene av denne leksjonen (forhåndskontrollverktøyet og testene) trenger du bare kurs-
avhengighetene fra roten av repositoriet (`python -m pip install -r requirements.txt`).

---

## 1. Hvorfor hoste agenter på din egen AKS-klynge?

Tenk på det som et valg av **hvor databehandlingen foregår**. Agentkoden, Responses-protokollen og
måten du kaller agenten på forblir den samme. Det er bare eierskapet til maskinene under som endres.

| Velg … | Når |
|---|---|
| **Foundry-administrert hosting** (leksjon 4 og 5) | Du ønsker minst mulig driftsarbeid. Microsoft drifter hostinginfrastrukturen. Dette er standardvalget og har flest funksjoner. |
| **Din egen AKS-klynge** (denne leksjonen) | Policyer krever at arbeidsbelastninger kjører innenfor Kubernetes-grensen din; du har allerede styring, nettverk, overvåking og kapasitetsrutiner for AKS; eller du trenger kundeadministrert nettverk, identiteter, lagring og register for agentens databehandling. |

Ansvaret er **delt**:

| Microsoft administrerer | Du administrerer |
|---|---|
| Foundry Agent Service og API-ene | AKS-klyngen, nodeutvalgene, Kubernetes-versjonene og nodeavbildningene |
| Distribusjon og oppdatering av Foundry-komponentene som er installert i klyngen din | Virtuelle nettverk, DNS, ruting, brannmurer og private endepunkter |
| Agentorkestrering og ruting av autentiserte kall | Administrerte identiteter, rolletilordninger, lagring og Azure Container Registry |
| Tilstanden til Foundry-tjenesten | Agentkode, containeravbildninger, klyngekapasitet og din egen overvåking |

> **Viktig poeng:** BYO AKS flytter **driftsansvaret** over til deg. Hvis ingen på teamet ditt vil oppdatere node-
> avbildninger og dimensjonere nodeutvalg, bør du fortsette med Foundry-administrert hosting.

---

## 2. Slik fungerer det

Foundry forblir **inngangspunktet til tjenesten**. Agenten kjører som en Kubernetes-arbeidsbelastning i et
dedikert nodeutvalg med sandkasse i klyngen din. Komponenter installert av Foundry, (en AKS-utvidelse,)
oversetter agentdistribusjoner til Kubernetes-ressurser og ruter forespørsler til dem.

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

Fem identiteter skiller ansvarsområdene fra hverandre. Hvis du vet hvilken som er hvilken, sparer du timevis med
feilsøking:

| Identitet | Formål |
|---|---|
| **Du (operatøren)** | Oppretter hostingkonfigurasjonen og distribuerer agenter. Brukes ikke av agenten som kjører. |
| **Administrert hostingidentitet** | Foundry bruker den til å installere og administrere Foundry-komponentene i klyngen din. |
| **Administrert arbeidsbelastningsidentitet** | Brukes av agentarbeidsbelastninger for å få tilgang til lagringen for øyeblikksbilder av økter. |
| **AKS-kubelet-identitet** | Autentiserer noden når den henter agentavbildningen din fra Azure Container Registry. Agentcontaineren henter ikke sin egen avbildning. |
| **Agentinstansidentitet** | Identiteten til den distribuerte agenten. Den trenger tilgang til **modellen**. |

Agentøkter settes på pause og gjenopptas ved at hjemmekatalogen til hver økt arkiveres til en
lagringskonto **som du eier**. Microsoft administrerer innholdet, som kan endres eller slettes
uten varsel. Behandle det som plattformtilstand, ikke som et sted for dine egne data.

Les hele [arkitekturartikkelen](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
om nettverksflyt, intern TLS og sertifikathåndtering.

---

## 3. Sjekk begrensningene før du bygger

Mange funksjoner for hostede agenter fungerer likt med begge hostingalternativene, men ikke alle. Planlegg
med utgangspunkt i disse forskjellene (status per forhåndsversjonen fra desember 2026; sjekk alltid
[artikkelen om tilgjengelighet for funksjonen](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Ikke støttet i forhåndsversjonen:**

- **Distribuere fra kildekode.** I leksjon 4 `azure.yaml` brukes `codeConfiguration`. På AKS
  må du selv angi en **containeravbildning** i stedet, og derfor har denne leksjonen sin egen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direkte publisering til Microsoft 365 Copilot og Teams.
- Kommandoer for øktdatabehandling og eksponerte øktporter.
- Styring med Azure Policy for utgående trafikk, minnebilder ved oppstart og den private ferdighetskatalogen.
- Microsoft Copilot- **kjøremiljøet**. Det er et kjøremiljø for promptagenter (se
  [leksjon 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  så det gjelder ikke her.

**Tilgjengelig, med forskjeller:**

- Samtidige økter avhenger av **kapasiteten i nodeutvalget ditt**, ikke en fast plattformgrense.
- Policy for utgående nettverkstrafikk er tilgjengelig, bortsett fra headere som støttes av hemmeligheter.
- Terraform fungerer som **frittstående** Terraform, men ikke via `azd`.
- Tredjepartsregistre (JFrog, Harbor) fungerer via en Kubernetes-legitimasjonsleverandør som du
  installerer på nodene.

**Kjent problem:** i Japan West, Poland Central, Switzerland West, UK West og West Central US
går trafikken fra Foundry til klyngen din over det **offentlige** nettverket, selv med et egendefinert virtuelt
nettverk.

---

## 4. Trinn 1: Kontroller klyngen

En klynge som nesten oppfyller kravene, feiler sent og gradvis. Forhåndsversjonen krever bestemte innstillinger, så
kontroller dem først. Denne leksjonen inneholder [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), et lite verktøy som
leser utdataene fra `az aks show` og rapporterer hvert dokumenterte krav som **BESTÅTT**, **IKKE BESTÅTT**
eller **ADVARSEL**.

| Område | Krav |
|---|---|
| Klynge | AKS **Standard** (ikke Automatic), Kubernetes **1.31 eller nyere**, administrert identitet (ikke en tjenestekontohaver) |
| Nettverk | **Azure CNI Overlay** eller **Azure CNI Pod Subnet**, med **nettverkspolicy** aktivert (kubenet og Azure CNI Node Subnet støttes ikke) |
| Identitet | **OIDC-utfsteder** og **Workload Identity** aktivert |
| Agentnodeutvalg | Et dedikert **User** nodeutvalg på **Azure Linux** med **`KataVmIsolation`**, minst én node, nodeavbildning `AKSAzureLinux-V3katagen2-202608.14.0` eller nyere, og etiketten `agents.ai.azure.com/sandbox-node=true` |
| Tilstand | Klyngen **og** agentnodeutvalget rapporterer begge `Succeeded` |
| Region | Klyngen er i **samme region** som Foundry-kontoen, i samme abonnement |

Kjør det mot klyngen din (skrivebeskyttet, det gjør bare kall til `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Eller kjør det på lagrede data uten tilgang til Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Slik kan en klynge med noen feil se ut (dette er et syntetisk eksempel):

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

Avslutningskoden er `0` når ingenting feiler, `1` når et krav ikke oppfylles, og `2` når klyngen
ikke kan leses, slik at du kan bruke det i en pipeline. Verktøyet skriver aldri ut abonnements- eller ressurs-ID-er.

> **Et bestått resultat er nødvendig, men ikke tilstrekkelig.** Verktøyet kontrollerer ikke nettverks- og
> brannmurregler, tillatelser, kvoter eller om forhåndsversjonen er aktivert.

Har du ikke en kompatibel klynge? Det offisielle eksempelrepositoriet
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
inneholder et `provision_aks` skript som oppretter en (Azure CNI Overlay, OIDC, Workload Identity
og et Kata-sandkassenodeutvalg). Kjør det én gang uten `-Apply` for å se gjennom planen først, og kjør deretter
forhåndskontrollen på resultatet.

---

## 5. Trinn 2: Planlegg nettverk og tillatelser

Foundry må kunne nå klyngen din, og agentene må kunne nå avhengighetene sine. Gå gjennom
[nettverks- og brannmurreglene](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**før** du klargjør. Dette er punktene som oftest er viktige:

- **Innkommende.** Foundry kobler seg til `foundry-router` tjenesten i klyngen. Med privat
  nettverk må du tillate TCP 443 fra det delegerte Foundry-undernettet (et `/27` undernett med dette prefikset eller større
  delegert til `Microsoft.App/environments`) den interne belastningsfordeleren. Hvis Foundry-
  kontoen ikke bruker innsprøyting i et privat virtuelt nettverk (og i områdene med kjente problemer nedenfor),
  bruker Foundry en **offentlig** belastningsfordeler i stedet: tillat TCP 443 til IP-adressen fra
  `AzureMachineLearning` tjenesteetiketten (`AzureCloud` i East US 2 og Sweden Central), og ikke
  plasser en proxy eller en brannmur for webapplikasjoner som avslutter TLS foran den.
- **Utgående.** Tillat AKS-utvidelsen, Microsoft Container Registry, Microsoft Entra ID,
  registeret ditt, lagringen for øktøyeblikksbilder, telemetri og Foundry-endepunktene dine. Ikke bruk
  TLS-inspeksjon på AKS-kontrollplanet, Microsoft Container Registry eller Entra-pålogging.
- **Hvis du blokkerer disse endepunktene, kan klargjøring eller oppdateringer av utvidelsen få tidsavbrudd**, så et
  stoppet `azd provision` er ofte et brannmurproblem.

---

## 6. Trinn 3: Les agenten og manifestet

Eksempelet er bevisst lite, slik at **hostingen** er temaet for leksjonen, ikke agenten.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** er en vanlig Microsoft Agent Framework-agent som betjenes av
`ResponsesHostServer`, akkurat som i leksjon 4. Det eneste tillegget er ett verktøy,
`describe_runtime`, som rapporterer fakta om prosessen som besvarer forespørselen: (vertsnavn, Python-versjon
og om Kubernetes-tjenestevariabler finnes). Instruksjonene ber modellen om å rapportere
bare det verktøyet returnerer, slik at agenten aldri *påstår* at den kjører på AKS uten bevis.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bygger avbildningen. Et vertsbasert agentbilde må lytte
på port **8088** og svare `/readiness`, slik Lesson 4 gjør.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** er stedet der BYO AKS kommer inn. Tre deler er viktige:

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

- `agentHosting.clusterResourceId` angir `azd` hvilken klynge Foundry-prosjektet skal kobles til.
  Uten den `azd` oppretter ikke denne tilkoblingen. (Hvis du oppretter Foundry-ressursen i
  Azure-portalen og velger **Connected AKS cluster**, oppretter portalen tilkoblingen, og du
  fjerner denne blokken.)
- `docker` med `remoteBuild: true` utruller en **container**. Det finnes ingen `codeConfiguration`,
  fordi kildeutrulling ikke støttes på AKS.
- Modellutrullingen er `gpt-5.1`, standarden i kurset. Det offisielle Microsoft-eksemplet bruker
  `gpt-oss-120b` og bytter klientbiblioteker for den; dette eksemplet beholder den samme
  `FoundryChatClient` som resten av kurset.

> **Merk.** Foundry-kontoen og AKS-klyngen må være i **samme region** og samme
> abonnement. Angi `AZURE_LOCATION` som region for klyngen.

---

## 7. Trinn 4: Klargjør og utrull

Kjør disse fra `lesson-8-hosted-agents-on-aks`. De oppretter ressurser som medfører kostnader. Erstatt
plassholderne med dine egne verdier, og **ikke sjekk dem inn**; `azd` lagrer miljøverdier i
en mappe som er ignorert av git `.azure/` .

**1. Aktiver forhåndsversjonen i skallet som kjører `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Opprett et miljø og pek det mot klyngen:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Klargjør Foundry (konto, prosjekt, modell og AKS-tilkobling), og utrull deretter agenten:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Fortsett når JSON-en inneholder `instance_identity.principal_id`. Dette er **agentinstansens
identitet** fra trinn 2.

**4. Gi agenten tilgang til modellen.** Utvidelsen tilordner ikke denne rollen for deg. Bruk
agentinstansens **tjenesteprincipal** , ikke vertsidentiteten eller arbeidsbelastningsidentiteten, og begrens omfanget til
Foundry-kontoen som er vert for modellutrullingen:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kontroller at agenten er klar, og snakk med den:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Det andre svaret skal inneholde `ORCHID`, noe som viser at Foundry-økten beholdt
samtalen. `azd ai agent doctor` tester ikke modellkall, så invoke-kallet er den egentlige testen.
Det kan ta noen minutter før rolletilordninger trer i kraft. Hvis det første kallet mislykkes med en
autorisasjonsfeil, vent og prøv igjen.

---

## 8. Trinn 5: Bekreft og drift

Bruk **skrivebeskyttede** kommandoer for å se hvordan Foundry plasserte agenten. Foundry administrerer disse
ressursene, så se, men ikke endre dem.

De tre Kubernetes-verktøyene (`az aks get-credentials`, `kubelogin` og `kubectl`) må alle bruke
den **samme kubeconfig-filen**. I denne leksjonen brukes en egen fil, slik at kommandoene ikke kan endre kontekstene for
andre klynger, og `KUBECONFIG` angis slik at alle verktøyene finner filen. En miljøvariabel
gjelder bare for det gjeldende skallet, så kjør alle disse kommandoene i én økt.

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

Se etter `foundry-system` og prosjektets navnerom i listen over navnerom. Tjenesten
`foundry-router` skal ha en IP-adresse for lastbalansering (ikke `<pending>`) og poden skal
være `Ready`. Mappen `.azure/` er ignorert av git, slik at kubeconfig-filen aldri blir med i en commit.

Les agentens egne logger via Foundry ved hjelp av økt-ID-en som skrives ut av `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

På AKS har observerbarhet to lag. Foundry registrerer **spor av påkallinger på tjenestesiden** i
Application Insights-ressursen som er koblet til prosjektet. **Du** er selv ansvarlig for helsen til noder,
Kubernetes, nettverk, register og lagring, samt for eventuell OpenTelemetry-innsamler du kjører.

**Feilsøking**

| Symptom | Kontroller |
|---|---|
| `azd provision` eller installasjonen av utvidelsen får tidsavbrudd | Utgående regler for AKS-utvidelsen og endepunktene til Microsoft Container Registry |
| `azd provision` mislykkes med en tillatelsesfeil | Du trenger rollen Owner eller Contributor pluss Role Based Access Control Administrator. Ellers må du be en administrator om å [klargjøre ressursene manuelt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Kallet mislykkes på grunn av en modellautorisasjonsfeil | Rollen er tilordnet **agentinstansens** tjenesteprincipal og omfanget er begrenset til **kontoen som er vert for modellen**; vent til endringen trer i kraft |
| Ingen `instance_identity.principal_id` ennå | Utrullingen er ikke fullført. Vent, og kjør deretter `azd ai agent show --output json` på nytt `azd ai agent doctor` |
| Foundry får ikke kontakt med klyngen | `foundry-router` har en IP-adresse for lastbalansering, at den innkommende regelen samsvarer med den, og at regionen ikke står på listen over kjente problemer |
| AKS-innstillingen gjenkjennes ikke av `azd` | Du har angitt `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` i **det** skallet, og utvidelsen `microsoft.foundry` støtter BYO AKS (det offisielle eksemplet bemerker at standardpakken kanskje ennå ikke inneholder en funksjon i forhåndsversjon) |
| `kubectl` viser feil klynge eller ber deg logge på | `KUBECONFIG` peker på leksjonens fil **i dette skallet**. Kjør `kubectl config current-context`, og kjør deretter `kubelogin convert-kubeconfig -l azurecli` på nytt |

Se den offisielle
[feilsøkingsveiledningen](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
for grundigere diagnostikk.

Hvis du vil ha evalueringsporter for pull requests, røyktester og trinnvis promotering av agentversjoner, kan du se
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

Hvis du vil ha evalueringsporter for pull requests, røyktester og trinnvis promotering av agentversjoner, kan du se
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Rydd opp

AKS-noder, registeret, lagringen og modellutrullingen fortsetter å koste penger helt til du sletter
dem. Når du er ferdig, følger du organisasjonens godkjente prosess, for eksempel ved å slette
ressursgruppen som inneholder Foundry-ressursene:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Slett AKS-klyngen separat hvis du opprettet den for denne leksjonen, og fjern den lokale
kubeconfig-filen slik at ingen klyngelegitimasjon blir liggende igjen. Ikke slett ressurser du ikke eier.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Test delene som fungerer uten nett

Fra roten av repositoriet:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testene kontrollerer alle kravene før kjøring (og at hvert enkelt krav kan føre til feil), både Azure CLI- og
ARM REST-egenskapsnavnene, at rapporten aldri skriver ut ressurs-ID-er, manifestinvariantene
(kobler til AKS, utruller en container, ingen `codeConfiguration`), og at agenten starter og svarer
`/readiness` i prosessen. CI kjører også `azd ai agent doctor --local-only` på manifestet.

---

## Praktiske øvelser

1. **Finn feilen.** Lagre utdataene fra `az aks show` for en testklynge, og kjør forhåndskontrollen.
   Rett opp hver kontroll som feiler, eller forklar hvorfor du ikke kan endre den på en eksisterende klynge.
2. **Velg en vert.** For (a) en hackathondemo, (b) en bank der retningslinjene krever at all databehandling foregår i
   Kubernetes-miljøet i bankens eget abonnement, og (c) et team uten Kubernetes-kompetanse, avgjør om dere bør velge
   Foundry-administrert vertsmiljø eller deres egen AKS-klynge, og begrunn valget.
3. **Les manifestet.** I `azure.yaml`, finn linjen som bestemmer hvor agenten kjører. Hva
   skjer med den samme `azure.yaml` hvis du sletter den?
4. **Kartlegg identitetene.** For hvert trinn (henting av avbildning, øktøyeblikksbilde, modellkall, installasjon av
   Foundry-utvidelsen), angi hvilken identitet som utfører det.
5. **Konverter en Lesson 4-agent.** Hva må du endre i `azure.yaml` for å utrulle
   agenten på AKS, og hvilke funksjoner fra Lesson 4 mister du?

---

## Ressurser

- [Vertsbasert agent i din egen AKS-klynge (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hurtigstart: Utrull en vertsbasert agent til AKS (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Forutsetninger og AKS-krav (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektur og ressurser (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funksjonstilgjengelighet og begrensninger (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurer nettverks- og brannmurregler for BYO-AKS (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Klargjør ressurser manuelt for vertsbaserte agenter i din egen AKS-klynge](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Feilsøk vertsbaserte agenter i din egen AKS-klynge](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Offisielt eksempel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Vertsbaserte agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentasjon for Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->