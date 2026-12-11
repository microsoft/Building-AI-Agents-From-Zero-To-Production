# Lektion 8: Hostede agenter i din egen AKS-klynge (Forhåndsvisning)

I [Lektion 4](../lesson-4-agentdeployment/README.md) udrullede du en hostet agent, og Microsoft
Foundry kørte den for dig. I [Lektion 5](../lesson-5-hosted-agents-production/README.md) lærte du
at styre den. For mange teams er det det rigtige sted at stoppe.

Nogle organisationer har endnu et krav: **agentarbejdsbelastninger skal køre inden for den
Kubernetes-grænse, de allerede driver**, med deres eget netværk, politikker, overvågning og
kapacitetsplanlægning. Foundrys funktion **hostet agent i din egen AKS-klynge** også kaldet
**medbring din egen AKS (BYO AKS)**, er udviklet til dette tilfælde. Din agent kører på en Azure
Kubernetes Service (AKS) klynge, som du ejer, og **Foundry Agent Service er fortsat stedet, hvor
du udruller, versionerer og kalder den**.

> **Forhåndsvisning.** Hostet agent i din egen AKS-klynge er i **offentlig forhåndsvisning**. De
> [Supplerende vilkår for brug af Microsoft Azure-forhåndsvisninger](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gælder, funktionssættet kan ændres, og Microsofts eget eksempel beskrives som *ikke* en
> produktionsklar skabelon. Funktionen kræver også et abonnement og en region, der er aktiveret til
> forhåndsvisningen. AKS-noder, modeludrulningen, containerregistret, lagerpladsen og telemetrien medfører alle
> **Azure-gebyrer**.

> **Hvad der er valideret i dette repository.** Forhåndskontrolværktøjet, eksempelagenten,
> manifestet og testene i denne lektion dækkes af offline CI-kontroller uden en Azure-konto.
> Containerafbildningen blev bygget lokalt: `/readiness` returnerede HTTP 200, og Docker-sundhedskontrollen
> bestod. Det GitHub-hostede workflow er endnu ikke kørt. Trinnene til
> klargøring, udrulning og klyngeverificering følger Microsoft Learn og det
> officielle eksempel, men dette kursus har **ikke kørt dem fra start til slut**: de kræver et
> abonnement med forhåndsvisningen aktiveret og fakturerbare AKS-noder. Især er `gpt-5.1` udrulningen med
> `FoundryChatClient` dette kursus' valg; det officielle eksempel bruger `gpt-oss-120b`. Kontrollér
> [artiklen om tilgængelighed af funktioner](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> for den aktuelle status, før du planlægger ud fra en funktion.

## Læringsmål

Når du har gennemført denne lektion, kan du:

- Afgøre, hvornår en agent skal hostes i **din egen AKS-klynge** i stedet for på Foundry-administreret hosting.
- Forklare **hvem der driver hvad** (Foundry, dig og Azure) og hvilke **identiteter** der er involveret.
- Opremse de begrænsninger i forhåndsvisningen **begrænsninger** der påvirker dit design, før du bygger.
- **Kontrollere en AKS-klynge** i forhold til de dokumenterede krav med et kørbart forhåndskontrolværktøj.
- Læse en `azure.yaml` der forbinder et Foundry-projekt med en klynge og udruller en **container**
  hostet agent.
- Udrulle, kalde og overvåge agenten samt vide, hvilke dele du selv skal overvåge.

---

## Forudsætninger

1. Gennemført [Lektion 4](../lesson-4-agentdeployment/README.md) (du ved, hvad en hostet agent er)
   og læst [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Et Azure-abonnement og en region, der er **aktiveret til forhåndsvisningen af BYO AKS**. For at lade Foundry oprette
   de understøttende identiteter og rolletildelinger skal din konto have **Ejer**, eller
   **Bidragyder** samt **Administrator for rollebaseret adgangskontrol**, på abonnementet.
   En administrator kan klargøre disse på forhånd; se
   [manuel klargøring af ressourcer](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvota til en `gpt-5.1` Global Standard-udrulning og til AKS-agentnodepuljen.
4. Lokale værktøjer: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 eller nyere**, Python 3.13,
   `kubectl` og Azure `kubelogin`.
5. De udvidelser, som forhåndsvisningen bruger:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Til offline-delene af denne lektion (forhåndskontrolværktøjet og testene) behøver du kun kursets
afhængigheder fra repository-roden (`python -m pip install -r requirements.txt`).

---

## 1. Hvorfor hoste agenter i din egen AKS-klynge?

Se det som et valg af, **hvor beregningen foregår**. Agentkoden, Responses-protokollen og
måden, du kalder agenten på, forbliver den samme. Det er kun maskinerne nedenunder, der skifter ejer.

| Vælg... | Hvornår |
|---|---|
| **Foundry-administreret hosting** (lektion 4 og 5) | Du ønsker mindst muligt driftsarbejde. Microsoft driver hostinginfrastrukturen. Dette er standardvalget og har flest funktioner. |
| **Din egen AKS-klynge** (denne lektion) | Politikken kræver, at arbejdsbelastninger kører inden for din Kubernetes-grænse; du har allerede praksis for AKS-styring, netværk, overvågning og kapacitet; eller du har brug for kundeadministreret netværk, identiteter, lagerplads og register til agentens beregning. |

Ansvaret er **delt**:

| Microsoft administrerer | Du administrerer |
|---|---|
| Foundry Agent Service og dets API'er | AKS-klyngen, nodepuljerne, Kubernetes-versionerne og nodeafbildningerne |
| Udrulning og opdatering af Foundry-komponenterne, der er installeret i din klynge | Virtuelle netværk, DNS, ruter, firewalls og private slutpunkter |
| Agentorkestrering og godkendt videresendelse af kald | Administrerede identiteter, rolletildelinger, lagerplads og Azure Container Registry |
| Foundry-tjenestens tilstand | Agentkode, containerafbildninger, klyngekapacitet og din egen overvågning |

> **Vigtigt:** BYO AKS flytter **driftsansvaret** over på dig. Hvis ingen på dit team vil opdatere node
> afbildninger og tilpasse nodepuljernes størrelse, så bliv ved Foundry-administreret hosting.

---

## 2. Sådan fungerer det

Foundry forbliver **tjenestens indgangspunkt**. Agenten kører som en Kubernetes-arbejdsbelastning i en
dedikeret, isoleret nodepulje i din klynge. Komponenter installeret af Foundry (en AKS-udvidelse)
oversætter agentudrulninger til Kubernetes-ressourcer og videresender anmodninger til dem.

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

Fem identiteter holder ansvarsområderne adskilt. Hvis du ved, hvilken der er hvilken, sparer du timevis med
fejlfinding:

| Identitet | Formål |
|---|---|
| **Dig (operatøren)** | Opretter hostingkonfigurationen og udruller agenter. Bruges ikke af den kørende agent. |
| **Hostingens administrerede identitet** | Foundry bruger den til at installere og administrere Foundry-komponenterne i din klynge. |
| **Arbejdsbelastningens administrerede identitet** | Bruges af agentarbejdsbelastninger til at få adgang til lagerpladsen for sessionsøjebliksbilleder. |
| **AKS-kubelet-identitet** | Godkender noden, når den henter din agentafbildning fra Azure Container Registry. Agentcontaineren henter ikke selv sin afbildning. |
| **Agentinstansens identitet** | Identiteten for selve den udrullede agent. Den skal have adgang til din **model**. |

Agentsessioner sættes på pause og genoptages ved at arkivere hver sessions hjemmemappe på en
lagerkonto **som du ejer**. Microsoft administrerer dens indhold, som kan ændres eller slettes
uden varsel. Behandl det som platformstilstand, ikke som et sted til dine egne data.

Læs hele [arkitekturartiklen](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
om netværksflows, intern TLS og håndtering af certifikater.

---

## 3. Kontrollér begrænsningerne, før du bygger

Mange funktioner for hostede agenter fungerer ens med begge hostingmuligheder, men ikke alle. Planlæg
ud fra disse forskelle (status pr. forhåndsvisningen i december 2026; kontrollér altid
[artiklen om tilgængelighed af funktioner](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Ikke understøttet i forhåndsvisningen:**

- **Udrulning fra kildekode.** Lektion 4's `azure.yaml` bruger `codeConfiguration`. På AKS
  skal du selv levere et **containerafbildning** i stedet, og derfor har denne lektion sin egen
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direkte publicering til Microsoft 365 Copilot og Teams.
- Sessionsberegningskommandoer og eksponerede sessionsporte.
- Azure Policy-styring af udgående trafik, hukommelsesøjebliksbilleder ved opstart og det private færdighedskatalog.
- Den **Microsoft Copilot-harness**. er et runtime for promptagenter (se
  [Lektion 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  så den er ikke relevant her.

**Tilgængeligt, med forskelle:**

- Samtidige sessioner afhænger af **kapaciteten i din nodepulje**, ikke en fast platformsgrænse.
- Politik for udgående netværkstrafik er tilgængelig, bortset fra headere, der understøttes af hemmeligheder.
- Terraform fungerer som **selvstændig** Terraform, men ikke via `azd`.
- Tredjepartsregistre (JFrog, Harbor) fungerer via en Kubernetes-legitimationsudbyder, som du
  installerer på noderne.

**Kendt problem:** i Japan West, Poland Central, Switzerland West, UK West og West Central US
bruger trafik fra Foundry til din klynge det **offentlige** netværk, selv med et brugerdefineret virtuelt
netværk.

---

## 4. Trin 1: Kontrollér din klynge

En klynge, der næsten er rigtig, fejler sent og langsomt. Forhåndsvisningen kræver bestemte indstillinger, så
kontrollér dem først. Denne lektion indeholder [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), et lille værktøj, der
læser outputtet fra `az aks show` og rapporterer hvert dokumenteret krav som **BESTÅET**, **IKKE BESTÅET**
eller **ADVARSEL**.

| Område | Krav |
|---|---|
| Klynge | AKS **Standard** (ikke Automatic), Kubernetes **1.31 eller nyere**, administreret identitet (ikke et tjenesteprincip) |
| Netværk | **Azure CNI Overlay** eller **Azure CNI Pod Subnet**, med **netværkspolitik** aktiveret (kubenet og Azure CNI Node Subnet består ikke) |
| Identitet | **OIDC-udsteder** og **Workload Identity** aktiveret |
| Agentpulje | En dedikeret **User** pulje på **Azure Linux** med **`KataVmIsolation`**, mindst én node, nodeafbildning `AKSAzureLinux-V3katagen2-202608.14.0` eller nyere samt etiketten `agents.ai.azure.com/sandbox-node=true` |
| Tilstand | Klyngen **og** agentpuljen rapporterer begge `Succeeded` |
| Region | Klyngen er i **samme region** som Foundry-kontoen i samme abonnement |

Kør det mod din klynge (skrivebeskyttet, det kalder kun `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Eller kør det på gemt output uden nogen Azure-adgang:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Sådan ser en klynge med nogle få fejl ud (dette er et syntetisk eksempel):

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

Afslutningskoden er `0` når intet fejler, `1` når et krav ikke opfyldes, og `2` når klyngen
ikke kan læses, så du kan bruge værktøjet i en pipeline. Det udskriver aldrig abonnements- eller ressource-id'er.

> **Et bestået resultat er nødvendigt, men ikke tilstrækkeligt.** Værktøjet kontrollerer ikke netværks- og
> firewallregler, tilladelser, kvoter eller aktivering af forhåndsvisningen.

Har du ikke en kompatibel klynge? Det officielle eksempellager,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
indeholder et `provision_aks` script, der opretter en (Azure CNI Overlay, OIDC, Workload Identity
og en Kata-sandkassepulje). Kør det én gang uden `-Apply` for først at gennemgå planen, og kør derefter
forhåndskontrollen på resultatet.

---

## 5. Trin 2: Planlæg netværk og tilladelser

Foundry skal kunne nå din klynge, og dine agenter skal kunne nå deres afhængigheder. Gennemgå
[netværks- og firewallreglerne](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**før** du klargør. De punkter, der oftest er vigtige:

- **Indgående.** Foundry når `foundry-router` tjenesten i klyngen. Med privat
  netværk skal du tillade TCP 443 fra Foundry-delegeret undernet (et `/27` undernet eller større
  delegeret til `Microsoft.App/environments`) dets interne belastningsfordeler. Hvis din Foundry
  konto ikke bruger privat injektion af virtuelt netværk (og i områderne med det kendte problem nedenfor),
  bruger Foundry i stedet en **offentlig** belastningsfordeler: tillad TCP 443 til dens IP fra
  `AzureMachineLearning` tjenestemærket (`AzureCloud` i East US 2 og Sweden Central), og lad være med at
  placere en proxy eller en webprogramfirewall, der afslutter TLS, foran den.
- **Udgående.** Tillad AKS-udvidelsen, Microsoft Container Registry, Microsoft Entra ID,
  dit register, lagerpladsen til sessionsøjebliksbilleder, telemetri og dine Foundry-slutpunkter. Anvend ikke
  TLS-inspektion på AKS-kontrolplanet, Microsoft Container Registry eller Entra-logon.
- **Blokering af disse slutpunkter kan medføre, at klargøring eller opdateringer af udvidelser får timeout**, så en
  fastlåst `azd provision` skyldes ofte et firewallproblem.

---

## 6. Trin 3: Læs agenten og manifestet

Eksemplet er bevidst lille, så **hosting** er lektionen, ikke agenten.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** er en almindelig Microsoft Agent Framework-agent, der betjenes af
`ResponsesHostServer`, præcis som i lektion 4. Den eneste tilføjelse er ét værktøj,
`describe_runtime`, der rapporterer fakta om den proces, der besvarer (værtsnavn, Python-version
og om Kubernetes-tjenestevariabler er til stede). Instruktionerne beder modellen om at rapportere
kun det, værktøjet returnerer, så agenten aldrig *påstår* at køre på AKS uden dokumentation.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bygger afbildningen. Et image for en hostet agent skal lytte
på port **8088** og svare `/readiness`, sådan som Lesson 4 gør.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** er stedet, hvor BYO AKS vises. Tre dele er vigtige:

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

- `agentHosting.clusterResourceId` fortæller `azd` hvilken klynge Foundry-projektet skal forbindes til.
  Uden den `azd` opretter ikke denne forbindelse. (Hvis du opretter Foundry-ressourcen i
  Azure-portalen og vælger **Connected AKS cluster**, opretter portalen forbindelsen, og du
  fjerner denne blok.)
- `docker` med `remoteBuild: true` implementerer en **container**. Der er ingen `codeConfiguration`,
  fordi kildeimplementering ikke understøttes på AKS.
- Modelimplementeringen er `gpt-5.1`, kursets standard. Det officielle Microsoft-eksempel bruger
  `gpt-oss-120b` og skifter klientbiblioteker til dette; dette eksempel beholder samme
  `FoundryChatClient` som resten af kurset.

> **Bemærk.** Foundry-kontoen og AKS-klyngen skal være i **samme region** og samme
> abonnement. Angiv `AZURE_LOCATION` som klyngens region.

---

## 7. Trin 4: Klargør og implementer

Kør disse kommandoer fra `lesson-8-hosted-agents-on-aks`. De opretter ressourcer, der koster penge. Erstat
pladsholderne med dine egne værdier, og **indsend dem aldrig**; `azd` gemmer miljøværdier i en
mappe, der er udeladt fra git `.azure/` .

**1. Aktivér preview-funktionen i den shell, der kører `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Opret et miljø, og peg det på din klynge:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Klargør Foundry (konto, projekt, model og AKS-forbindelse), og implementer derefter agenten:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Fortsæt, når JSON indeholder `instance_identity.principal_id`. Det er **agentinstansens
identitet** fra trin 2.

**4. Giv agenten adgang til modellen.** Udvidelsen tildeler ikke denne rolle for dig. Brug
agentinstansens **principal** , ikke hosting- eller workload-identiteten, og angiv omfanget til den
Foundry-konto, der er vært for modelimplementeringen:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kontrollér, at agenten er klar, og tal med den:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Det andet svar bør indeholde `ORCHID`, hvilket viser, at Foundry-sessionen bevarede
samtalen. `azd ai agent doctor` tester ikke modelkald, så invoke er den egentlige test.
Det kan tage et par minutter, før rolletildelinger træder i kraft. Hvis det første kald mislykkes med en
autoriseringsfejl, skal du vente og prøve igen.

---

## 8. Trin 5: Kontrollér og administrér

Brug **skrivebeskyttede** kommandoer for at se, hvordan Foundry placerede din agent. Foundry administrerer disse
ressourcer, så kig, men foretag ingen ændringer.

De tre Kubernetes-værktøjer (`az aks get-credentials`, `kubelogin` og `kubectl`) skal alle bruge
den **samme kubeconfig-fil**. . Denne lektion bruger en dedikeret fil, så kommandoerne ikke kan ændre dine
andre klyngekontekster, og angiver `KUBECONFIG` så alle værktøjerne kan finde den. En miljøvariabel
gælder kun for den aktuelle shell, så kør alle disse kommandoer i samme session.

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

Se efter `foundry-system` og dit projekts namespace på listen over namespaces. Tjenesten
`foundry-router` bør have en IP-adresse til en load balancer (ikke `<pending>`) og dens pod bør
være `Ready`. Mappen `.azure/` er udeladt fra git, så kubeconfig-filen ender aldrig i en commit.

Læs agentens egne logfiler gennem Foundry ved hjælp af det sessions-id, der blev vist af `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

På AKS har observerbarhed to lag. Foundry registrerer **spor af kald på tjenestesiden** i den
Application Insights-ressource, der er knyttet til dit projekt. **Du** er selv ansvarlig for tilstanden af noder,
Kubernetes, netværk, register og lager samt for enhver OpenTelemetry-collector, du kører.

**Fejlfinding**

| Symptom | Kontrollér |
|---|---|
| `azd provision` eller installation af udvidelsen får timeout | Udgående regler for AKS-udvidelsen og Microsoft Container Registry-slutpunkterne |
| `azd provision` mislykkes med en tilladelsesfejl | Du skal have rollen Owner eller rollerne Contributor og Role Based Access Control Administrator. Ellers skal du bede en administrator om at [klargøre ressourcerne manuelt](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke mislykkes med en modelautoriseringsfejl | Rollen er tildelt **agentinstansens** principal og har omfanget sat til **kontoen, der er vært for modellen**; vent på, at ændringen træder i kraft |
| Ingen `instance_identity.principal_id` endnu | Implementeringen er ikke færdig. Vent, og kør derefter igen `azd ai agent show --output json` og `azd ai agent doctor` |
| Foundry kan ikke nå klyngen | `foundry-router` har en IP-adresse til en load balancer, den indgående regel matcher den, og regionen ikke er på listen over kendte problemer |
| AKS-indstillingen genkendes ikke af `azd` | Du har angivet `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` i **den** shell, og din `microsoft.foundry` udvidelse understøtter BYO AKS (det officielle eksempel bemærker, at standardpakken muligvis endnu ikke indeholder en preview-funktion) |
| `kubectl` viser den forkerte klynge eller beder dig om at logge på | `KUBECONFIG` peger på lektionens fil **i denne shell**. Kør `kubectl config current-context`, og kør derefter `kubelogin convert-kubeconfig -l azurecli` igen |

Se den officielle
[fejlfindingsvejledning](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
for mere dybdegående diagnosticering.

Se
[Lektion 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

Se
[Lektion 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

## 9. Ryd op

AKS-noder, registeret, lageret og modelimplementeringen fortsætter med at koste penge, indtil du sletter
dem. Når du er færdig, skal du følge organisationens godkendte proces, for eksempel ved at slette
den ressourcegruppe, der indeholder Foundry-ressourcerne:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Slet AKS-klyngen separat, hvis du oprettede den til denne lektion, og fjern den lokale
kubeconfig-fil, så der ikke efterlades legitimationsoplysninger til klyngen. Slet ikke ressourcer, du ikke ejer.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Test de dele, der ikke kræver forbindelse

Fra roden af lageret:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testene kontrollerer alle forudsætninger (og at hver enkelt kan fejle), både Azure CLI- og
ARM REST-egenskabsstavemåder, at rapporten aldrig udskriver ressource-id'er, manifestets invarianter
(forbinder AKS, implementerer en container, ingen `codeConfiguration`)og at agenten starter og svarer
`/readiness` i processen. CI kører også `azd ai agent doctor --local-only` på manifestet.

---

## Praktiske øvelser

1. **Find fejlen.** Gem resultatet af `az aks show` for en testklynge, og kør preflight-kontrollen.
   Ret alle kontroller, der fejler, eller forklar, hvorfor du ikke kan ændre det på en eksisterende klynge.
2. **Vælg en vært.** For (a) en hackathondemonstration, (b) en bank, hvis politik kræver, at al databehandling foregår inden for
   Kubernetes i dens eget abonnement, og (c) et team uden Kubernetes-ekspertise skal du vælge mellem
   Foundry-administreret hosting og din egen AKS-klynge og begrunde valget.
3. **Læs manifestet.** I `azure.yaml`skal du finde den linje, der afgør, hvor agenten kører. Hvad
   sker der med den samme `azure.yaml` hvis du sletter den?
4. **Kortlæg identiteterne.** For hvert trin (hentning af image, øjebliksbillede af sessionen, modelkald, installation af
   Foundry-udvidelsen)skal du angive, hvilken identitet der udfører handlingen.
5. **Konvertér en Lesson 4-agent.** Hvad skal du ændre i Lesson 4's `azure.yaml` for at implementere
   dens agent på AKS, og hvilke funktioner fra Lesson 4 mister du?

---

## Ressourcer

- [Hostet agent på din egen AKS-klynge (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hurtigstart: Implementér en hostet agent på AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Forudsætninger og AKS-krav (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektur og ressourcer (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Tilgængelige funktioner og begrænsninger (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurér netværks- og firewallregler for BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Klargør ressourcer manuelt til hostede agenter på din AKS-klynge](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Fejlfind hostede agenter på din egen AKS-klynge](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Officielt eksempel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostede agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentation til Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->