# Leksjon 8: Hostede agenter på din egen AKS-klynge (Forhåndsvisning)

I [Leksjon 4](../lesson-4-agentdeployment/README.md) distribuerte du en hostet agent, og Microsoft
Foundry kjørte den for deg. I [Leksjon 5](../lesson-5-hosted-agents-production/README.md) lærte du
hvordan du styrer den. For mange team er det riktig å stoppe der.

Noen organisasjoner har ett krav til: **agentarbeidsbelastninger må kjøre innenfor
Kubernetes-grensen de allerede drifter**, med eget nettverk, egne policyer, egen overvåking og
kapasitetsplanlegging. Foundrys funksjon for **hostede agenter på din egen AKS-klynge** også kalt
**ta med din egen AKS (BYO AKS)**, er laget for dette. Agenten kjører på en Azure
Kubernetes Service- ((AKS-)) klynge du eier, og **Foundry Agent Service er fortsatt stedet der
du distribuerer, versjonerer og starter den**.

> **Forhåndsvisning.** Hostede agenter på din egen AKS-klynge er i **offentlig forhåndsvisning**. De
> [supplerende vilkårene for bruk av forhåndsversjoner av Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gjelder, funksjonssettet kan endres, og Microsofts eget eksempel beskrives som *ikke* en
> produksjonsklar mal. Funksjonen krever også et abonnement og en region som er aktivert for
> forhåndsvisningen. AKS-noder, modelldistribusjonen, containerregisteret, lagring og telemetri medfører alle
> **Azure-kostnader**.

> **Hva som er validert i dette repositoriet.** Preflight-verktøyet, eksempelagenten,
> manifestet og testene i denne leksjonen dekkes av frakoblede CI-kontroller uten en Azure-konto.
> Containeravbildningen ble bygget lokalt: `/readiness` returnerte HTTP 200, og Docker-helsekontrollen
> bestod. Den GitHub-hostede arbeidsflyten har ennå ikke kjørt. Trinnene for
> klargjøring, distribusjon og klyngeverifisering følger Microsoft Learn og
> det offisielle eksemplet, men dette kurset har **ikke kjørt dem fra start til slutt**: de krever et abonnement med aktivert forhåndsvisning
> og fakturerbare AKS-noder. Særlig er `gpt-5.1` distribusjon med
> `FoundryChatClient` kursets valg; det offisielle eksemplet bruker `gpt-oss-120b`. Sjekk
> [artikkelen om funksjonstilgjengelighet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> for gjeldende status før du planlegger ut fra en funksjon.

## Læringsmål

Når du er ferdig med denne leksjonen, skal du kunne:

- Avgjøre når du bør hoste en agent på **din egen AKS-klynge** i stedet for på Foundry-administrert hosting.
- Forklare **hvem som drifter hva** (Foundry, du og Azure) og hvilke **identiteter** som er involvert.
- Liste opp begrensningene i **forhåndsvisningen** som påvirker utformingen før du bygger.
- **Kontrollere en AKS-klynge** mot de dokumenterte kravene med et kjørbart preflight-verktøy.
- Lese en `azure.yaml` som kobler et Foundry-prosjekt til en klynge og distribuerer en **container**
  hostet agent.
- Distribuere, starte og overvåke agenten, og vite hvilke deler du selv må overvåke.

---

## Forutsetninger

1. Fullført [Leksjon 4](../lesson-4-agentdeployment/README.md) (du vet hva en hostet agent er)
   og har lest [Leksjon 5](../lesson-5-hosted-agents-production/README.md).
2. Et Azure-abonnement og en region **som er aktivert for BYO AKS-forhåndsvisningen**. For at Foundry skal kunne opprette
   støtteidentitetene og rolletilordningene, må kontoen din ha **Owner**, eller
   **Contributor** samt **Role Based Access Control Administrator**, på abonnementet.
   En administrator kan klargjøre disse ressursene på forhånd; se
   [manuell klargjøring av ressurser](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvotetilgang for en `gpt-5.1` Global Standard-distribusjon og for AKS-agentnodeutvalget.
4. Lokale verktøy: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 eller nyere**, Python 3.13,
   `kubectl` og Azure `kubelogin`.
5. Utvidelsene som brukes av forhåndsvisningen:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

For de frakoblede delene av denne leksjonen (preflight-verktøyet og testene) trenger du bare kursets
avhengigheter fra roten av repositoriet (`python -m pip install -r requirements.txt`).

---

## 1. Hvorfor hoste agenter på din egen AKS-klynge?

Se på det som et valg av **hvor databehandlingen foregår**. Agentkoden, Responses-protokollen og
måten du kaller agenten på forblir den samme. Det er bare maskinene under som får en ny eier.

| Velg … | Når |
|---|---|
| **Foundry-administrert hosting** (leksjon 4 og 5) | Du ønsker minst mulig driftsarbeid. Microsoft drifter hostinginfrastrukturen. Dette er standardvalget og har flest funksjoner. |
| **Din egen AKS-klynge** (denne leksjonen) | Policyen krever at arbeidsbelastninger kjører innenfor din Kubernetes-grense; du har allerede styring, nettverk, overvåking og kapasitetsrutiner for AKS; eller du trenger kundeadministrert nettverk, identiteter, lagring og register for agentens databehandling. |

Ansvaret er **delt**:

| Microsoft administrerer | Du administrerer |
|---|---|
| Foundry Agent Service og API-ene | AKS-klyngen, nodeutvalgene, Kubernetes-versjonene og nodeavbildningene |
| Distribuering og oppdatering av Foundry-komponentene som er installert i klyngen | Virtuelle nettverk, DNS, ruter, brannmurer og private endepunkter |
| Agentorkestrering og autentisert ruting av kall | Administrerte identiteter, rolletilordninger, lagring og Azure Container Registry |
| Tilstanden til Foundry-tjenesten | Agentkode, containeravbildninger, klyngekapasitet og din egen overvåking |

> **Viktig poeng:** BYO AKS flytter **driftsansvaret** over på deg. Hvis ingen i teamet ønsker å oppdatere node-
> avbildninger og dimensjonere nodeutvalg, bør du fortsette med Foundry-administrert hosting.

---

## 2. Slik fungerer det

Foundry forblir **inngangspunktet til tjenesten**. Agenten kjører som en Kubernetes-arbeidsbelastning i et
dedikert, sandkasseisolert nodeutvalg i klyngen. Komponenter installert av Foundry (en AKS-utvidelse)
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

Fem identiteter holder ansvarsområdene adskilt. Hvis du vet hvilken som er hvilken, sparer du timevis med
feilsøking:

| Identitet | Formål |
|---|---|
| **Du (operatøren)** | Oppretter hostingkonfigurasjonen og distribuerer agenter. Brukes ikke av agenten mens den kjører. |
| **Administrert hostingidentitet** | Foundry bruker den til å installere og administrere Foundry-komponentene i klyngen. |
| **Administrert arbeidsbelastningsidentitet** | Brukes av agentarbeidsbelastninger for å få tilgang til øktens øyeblikksbildelagring. |
| **AKS-kubelet-identitet** | Autentiserer noden når den henter agentavbildningen fra Azure Container Registry. Agentcontaineren henter ikke sin egen avbildning. |
| **Agentinstansidentitet** | Identiteten til selve den distribuerte agenten. Den må ha tilgang til din **modell**. |

Agentøkter settes på pause og gjenopptas ved å arkivere hjemmekatalogen til hver økt i en
lagringskonto **som du eier**. Microsoft administrerer innholdet, som kan endres eller slettes
uten varsel. Behandle det som plattformtilstand, ikke som et sted for dine egne data.

Les hele [arkitekturartikkelen](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
for nettverksflyt, intern TLS og sertifikathåndtering.

---

## 3. Sjekk begrensningene før du bygger

Mange funksjoner for hostede agenter fungerer likt med begge hostingalternativene, men ikke alle. Planlegg
ut fra disse forskjellene (status per forhåndsvisningen i desember 2026; sjekk alltid
[artikkelen om funksjonstilgjengelighet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Ikke støttet i forhåndsvisningen:**

- **Distribusjon fra kildekode.** I leksjon 4 brukes `azure.yaml` som bruker `codeConfiguration`. På AKS må du
  oppgi et **containeravbildning** i stedet, derfor har denne leksjonen sin egen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direkte publisering til Microsoft 365 Copilot og Teams.
- Øktens databehandlingskommandoer og eksponerte øktporter.
- Styring med Azure Policy for utgående trafikk, øyeblikksbilder av minne ved oppstart og den private ferdighetskatalogen.
- Microsoft Copilot-harnessen **Microsoft Copilot-harnessen**. er et kjøretidsmiljø for promptagenter (se
  [leksjon 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  så den er ikke relevant her.

**Tilgjengelig, med forskjeller:**

- Samtidige økter avhenger av **kapasiteten i nodeutvalget**, ikke en fast plattformgrense.
- Policy for utgående nettverkstrafikk er tilgjengelig, bortsett fra headere som støttes av hemmeligheter.
- Terraform fungerer som **frittstående** Terraform, men ikke gjennom `azd`.
- Tredjepartsregistre (JFrog, Harbor) fungerer via en Kubernetes-legitimasjonsleverandør som du
  installerer på nodene.

**Kjent problem:** i Japan West, Poland Central, Switzerland West, UK West og West Central US går
trafikken fra Foundry til klyngen din over det **offentlige** nettverket, selv med et tilpasset virtuelt
nettverk.

---

## 4. Trinn 1: Kontroller klyngen

En klynge som nesten er riktig, feiler sent og langsomt. Forhåndsvisningen krever bestemte innstillinger, så
kontroller dem først. Denne leksjonen inneholder [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), et lite verktøy som
leser utdataene fra `az aks show` og rapporterer hvert dokumenterte krav som **BESTÅTT**, **IKKE BESTÅTT**
eller **ADVARSEL**.

| Område | Krav |
|---|---|
| Klynge | AKS **Standard** (ikke Automatic), Kubernetes **1.31 eller nyere**, administrert identitet (ikke en tjenesteprinsipal) |
| Nettverk | **Azure CNI Overlay** eller **Azure CNI Pod Subnet**, med **nettverkspolicy** aktivert (kubenet og Azure CNI Node Subnet oppfyller ikke kravene) |
| Identitet | **OIDC-issuer** og **Workload Identity** aktivert |
| Agentnodeutvalg | Et dedikert **User** nodeutvalg med **Azure Linux** og **`KataVmIsolation`**, minst én node, nodeavbildning `AKSAzureLinux-V3katagen2-202608.14.0` eller nyere, og etiketten `agents.ai.azure.com/sandbox-node=true` |
| Tilstand | Klyngen **og** agentnodeutvalget rapporterer begge `Succeeded` |
| Region | Klyngen er i **samme region** som Foundry-kontoen, i samme abonnement |

Kjør det mot klyngen din (skrivebeskyttet, det foretar bare kall til `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Eller kjør det på lagrede utdata, helt uten Azure-tilgang:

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

Avslutningskoden er `0` når ingenting feiler, `1` når et krav ikke er oppfylt, og `2` når klyngen
ikke kan leses, slik at du kan bruke det i en pipeline. Det skriver aldri ut abonnements- eller ressurs-ID-er.

> **Et bestått resultat er nødvendig, men ikke tilstrekkelig.** Verktøyet kontrollerer ikke nettverks- og
> brannmurregler, tillatelser, kvoter eller om forhåndsvisningen er aktivert.

Har du ikke en kompatibel klynge? Det offisielle eksempelrepositoriet
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
inneholder et `provision_aks` skript som oppretter en (Azure CNI Overlay, OIDC, Workload Identity
og et Kata-sandkassenodeutvalg). Kjør det én gang uten `-Apply` for å gå gjennom planen først, og kjør deretter
preflight-kontrollen på resultatet.

---

## 5. Trinn 2: Planlegg nettverk og tillatelser

Foundry må nå klyngen din, og agentene dine må nå avhengighetene sine. Gå gjennom
[reglene for nettverk og brannmur](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**før** du klargjør. Dette er punktene som oftest er viktige:

- **Innkommende trafikk.** Foundry når `foundry-router` tjenesten i klyngen. Med privat
  nettverk må du tillate TCP 443 fra Foundry-delegerte subnettet (med `/27` eller et større subnett
  delegert til `Microsoft.App/environments`) den interne belastningsfordeleren. Hvis Foundry-
  kontoen ikke bruker innsetting i et privat virtuelt nettverk (og i områdene med kjente problemer nedenfor),
  bruker Foundry en **offentlig** belastningsfordeler i stedet: tillat TCP 443 til IP-adressen fra
  `AzureMachineLearning` tjenestetaggen (`AzureCloud` i East US 2 og Sweden Central), og ikke
  plasser en proxy eller webprogrambrannmur som terminerer TLS foran den.
- **Utgående trafikk.** Tillat AKS-utvidelsen, Microsoft Container Registry, Microsoft Entra ID,
  registeret ditt, øktens øyeblikksbildelagring, telemetri og Foundry-endepunktene dine. Ikke bruk
  TLS-inspeksjon på AKS-kontrollplanet, Microsoft Container Registry eller Entra-pålogging.
- **Blokkering av disse endepunktene kan føre til at klargjøring eller oppdateringer av utvidelsen får tidsavbrudd**, så en
  fastlåst `azd provision` skyldes ofte et brannmurproblem.

---

## 6. Trinn 3: Les agenten og manifestet

Eksemplet er bevisst lite, slik at **hostingen** er selve leksjonen, ikke agenten.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** er en vanlig Microsoft Agent Framework-agent som leveres av
`ResponsesHostServer`, akkurat som i leksjon 4. Det eneste tillegget er ett verktøy,
`describe_runtime`, som rapporterer fakta om prosessen som besvarer (vertsnavn, Python-versjon
og om Kubernetes-tjenestevariabler finnes). Instruksjonene ber modellen rapportere
bare det verktøyet returnerer, slik at agenten aldri *påstår* å kjøre på AKS uten bevis.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bygger avbildningen. En avbildning for en driftet agent må lytte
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
  Uten den `azd` oppretter ikke forbindelsen. (Hvis du oppretter Foundry-ressursen i
  Azure-portalen og velger **Tilkoblet AKS-klynge**, oppretter portalen tilkoblingen, og du
  fjerner denne blokken.)
- `docker` med `remoteBuild: true` distribuerer en **container**. Det finnes ingen `codeConfiguration`,
  fordi kildedistribusjon ikke støttes på AKS.
- Modellimplementeringen er `gpt-5.1`, standarden i kurset. Det offisielle Microsoft-eksempelet bruker
  `gpt-oss-120b` og bytter klientbiblioteker for dette; dette eksempelet bruker samme
  `FoundryChatClient` som resten av kurset.

> **Merk.** Foundry-kontoen og AKS-klyngen må være i **samme region** og samme
> abonnement. Sett `AZURE_LOCATION` til regionen klyngen tilhører.

---

## 7. Trinn 4: Klargjør og distribuer

Kjør disse fra `lesson-8-hosted-agents-on-aks`. De oppretter fakturerbare ressurser. Erstatt
plassholderne med dine egne verdier, og **aldri sjekk dem inn**; `azd` lagrer miljøverdier i
en Git-ignorert `.azure/` mappe.

**1. Aktiver forhåndsversjonen i skallet der `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Opprett et miljø og knytt det til klyngen:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Klargjør Foundry (kontoen, prosjektet, modellen og AKS-tilkoblingen), og distribuer deretter agenten:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Fortsett når JSON inneholder `instance_identity.principal_id`. Dette er **agentforekomsten sin
identitet** fra trinn 2.

**4. Gi agenten tilgang til modellen.** Utvidelsen tilordner ikke denne rollen for deg. Bruk
agentforekomstens **hovedidentitet** ikke verts- eller arbeidslastidentiteten, og begrens omfanget til
Foundry-kontoen som er vert for modellimplementeringen:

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
samtalen. `azd ai agent doctor` tester ikke modellkall, så invoke-kallet er den virkelige testen.
Det kan ta noen minutter før rolletilordninger trer i kraft. Hvis det første kallet mislykkes med en
autorisasjonsfeil, vent og prøv igjen.

---

## 8. Trinn 5: Bekreft og bruk

Bruk **skrivebeskyttede** kommandoer for å se hvordan Foundry plasserte agenten. Foundry administrerer disse
ressursene, så se, men ikke endre dem.

De tre Kubernetes-verktøyene (`az aks get-credentials`, `kubelogin` og `kubectl`) må alle bruke
den **samme kubeconfig-filen**. Denne leksjonen bruker en egen fil, slik at kommandoene ikke kan endre kontekstene for
andre klynger, og angir `KUBECONFIG` slik at hvert verktøy finner den. En miljøvariabel
varer bare så lenge det gjeldende skallet er åpent, så kjør alle disse kommandoene i én økt.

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
`foundry-router` skal ha en IP-adresse for belastningsfordeler (ikke `<pending>`) og poden skal
være `Ready`. Mappen `.azure/` er Git-ignorert, så kubeconfig-filen blir aldri med i en innsjekking.

Les agentens egne logger gjennom Foundry ved å bruke økt-ID-en som skrives ut av `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

På AKS har observerbarhet to lag. Foundry registrerer **sporing av påkallinger på tjenestesiden** i den
Application Insights-ressursen som er koblet til prosjektet ditt. **Du** har ansvaret for helsen til noder,
Kubernetes, nettverk, register og lagring, samt for eventuell OpenTelemetry-innsamler du kjører.

**Feilsøking**

| Symptom | Kontroller |
|---|---|
| `azd provision` eller installasjon av utvidelsen får tidsavbrudd | Utgående regler for AKS-utvidelsen og endepunktene for Microsoft Container Registry |
| `azd provision` mislykkes med en tillatelsesfeil | Du trenger Owner, eller Contributor pluss Role Based Access Control Administrator. Ellers må en administrator [klargjøre ressursene manuelt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke mislykkes med en modellautorisasjonsfeil | Rollen er tilordnet **agentforekomstens** hovedidentitet og begrenset til **kontoen som er vert for modellen**; vent til endringen trer i kraft |
| Ingen `instance_identity.principal_id` ennå | Distribusjonen er ikke ferdig. Vent, og kjør deretter på nytt `azd ai agent show --output json` og `azd ai agent doctor` |
| Foundry får ikke kontakt med klyngen | `foundry-router` har en IP-adresse for belastningsfordeler, at den innkommende regelen samsvarer med den, og at regionen ikke står på listen over kjente problemer |
| AKS-innstillingen gjenkjennes ikke av `azd` | Du har angitt `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` i **dette** skallet, og `microsoft.foundry` utvidelsen støtter BYO AKS (det offisielle eksempelet opplyser at standardpakken kanskje ikke inneholder en forhåndsversjonsfunksjon ennå) |
| `kubectl` viser feil klynge eller ber deg logge på | `KUBECONFIG` viser til leksjonens fil **i dette skallet**. Kjør `kubectl config current-context`, og kjør deretter `kubelogin convert-kubeconfig -l azurecli` på nytt |

Se den offisielle
[feilsøkingsveiledningen](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
for grundigere diagnostikk.

Hvis du vil ha evalueringsporter for pull requests, røyktester og trinnvis oppgradering av agentversjoner, kan du se
[Leksjon 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

Hvis du vil ha evalueringsporter for pull requests, røyktester og trinnvis oppgradering av agentversjoner, kan du se
[Leksjon 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

## 9. Rydd opp

AKS-noder, registeret, lagringen og modellimplementeringen fortsetter å koste penger helt til du sletter
dem. Når du er ferdig, følger du organisasjonens godkjente prosess, for eksempel ved å slette
ressursgruppen som inneholder Foundry-ressursene:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Slett AKS-klyngen separat hvis du opprettet den for denne leksjonen, og fjern den lokale
kubeconfig-filen, slik at ingen klyngelegitimasjon blir liggende igjen. Ikke slett ressurser du ikke eier.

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

Testene kontrollerer alle kravene før kjøring (og at hver enkelt kan føre til feil), både Azure CLI- og
ARM REST-egenskapsnavnene, at rapporten aldri skriver ut ressurs-ID-er, manifestinvariantene
(kobler til AKS, distribuerer en container, ingen `codeConfiguration`), og at agenten starter og svarer
`/readiness` i prosessen. CI kjører også `azd ai agent doctor --local-only` på manifestet.

---

## Praktiske øvelser

1. **Finn feilen.** Lagre utdataene fra `az aks show` for en testklynge, og kjør forhåndskontrollen.
   Rett opp hver kontroll som mislykkes, eller forklar hvorfor du ikke kan endre den i en eksisterende klynge.
2. **Velg en vert.** For (a) en hackathondemonstrasjon, (b) en bank der retningslinjene krever at all databehandling skjer i
   Kubernetes-miljøet i bankens eget abonnement, og (c) et team uten Kubernetes-kompetanse: Velg mellom
   Foundry-administrert vertsmiljø og din egen AKS-klynge, og begrunn valget.
3. **Les manifestet.** I `azure.yaml`finner du linjen som avgjør hvor agenten kjører. Hva
   skjer med den samme `azure.yaml` hvis du sletter den?
4. **Kartlegg identitetene.** For hvert trinn (henting av avbildning, øktøyeblikksbilde, modellkall, installering av
   Foundry-utvidelsen), oppgi hvilken identitet som utfører handlingen.
5. **Konverter en Lesson 4-agent.** Hva må du endre i `azure.yaml` for å distribuere
   agenten på AKS, og hvilke funksjoner fra Lesson 4 mister du?

---

## Ressurser

- [Driftet agent på din egen AKS-klynge (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hurtigstart: Distribuer en driftet agent til AKS (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Forutsetninger og AKS-krav (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektur og ressurser (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Tilgjengelige funksjoner og begrensninger (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurer nettverks- og brannmurregler for BYO-AKS (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Klargjør ressurser manuelt for driftede agenter i din egen AKS-klynge](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Feilsøk driftede agenter i din egen AKS-klynge](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Offisielt eksempel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Driftede agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentasjon for Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->