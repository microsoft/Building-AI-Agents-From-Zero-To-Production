# Lecția 8: Agenți găzduiți pe propriul cluster AKS (Previzualizare)

În [Lecția 4](../lesson-4-agentdeployment/README.md) ați implementat un agent găzduit, iar Microsoft
Foundry l-a rulat pentru dvs. În [Lecția 5](../lesson-5-hosted-agents-production/README.md) ați
învățat cum să îl guvernați. Pentru multe echipe, acesta este punctul potrivit în care să se oprească.

Unele organizații au încă o cerință: **sarcinile agentului trebuie să ruleze în interiorul limitei
Kubernetes pe care o operează deja**, cu propriile rețele, politici, monitorizare și
planificare a capacității. Funcționalitatea Foundry **agent găzduit pe propriul cluster AKS** numită și
**aduceți-vă propriul AKS (BYO AKS)**, este concepută pentru acest caz. Agentul dvs. rulează pe un cluster Azure
Kubernetes Service (AKS) pe care îl dețineți, iar **Foundry Agent Service rămâne locul unde
îl implementați, îi gestionați versiunile și îl invocați**.

> **Previzualizare.** Agentul găzduit pe propriul cluster AKS este în **previzualizare publică**. Se aplică
> [Termenii suplimentari de utilizare pentru previzualizările Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> setul de funcționalități se poate schimba, iar exemplul propriu al Microsoft este descris ca *nefiind* un
> șablon gata pentru producție. De asemenea, este nevoie de un abonament și de o regiune activate pentru
> previzualizare. Nodurile AKS, implementarea modelului, registrul de containere, spațiul de stocare și telemetria implică toate
> **costuri Azure**.

> **Ce este validat în acest depozit.** Instrumentul de verificare preliminară, agentul demonstrativ,
> manifestul și testele din această lecție sunt acoperite de verificări CI offline, fără un cont Azure.
> Imaginea containerului a fost construită local: `/readiness` a returnat HTTP 200, iar verificarea de stare Docker
> a fost trecută. Fluxul de lucru găzduit pe GitHub nu a fost încă rulat. Pașii de
> furnizare, implementare și verificare a clusterului respectă Microsoft Learn și
> exemplul oficial, dar acest curs nu i-a **rulat de la un capăt la altul**: au nevoie de un abonament cu previzualizarea activată și de
> noduri AKS cu plată. În special, `gpt-5.1` implementarea cu
> `FoundryChatClient` este opțiunea aleasă în acest curs; exemplul oficial folosește `gpt-oss-120b`. Verificați
> [articolul privind disponibilitatea funcționalității](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> pentru a afla starea actuală înainte de a vă baza pe o funcționalitate.

## Obiective de învățare

La sfârșitul acestei lecții, veți putea:

- Să decideți când să găzduiți un agent pe **propriul cluster AKS** în loc să folosiți găzduirea gestionată de Foundry.
- Să explicați **cine operează ce** (Foundry, dvs. și Azure) și ce **identități** sunt implicate.
- Să enumerați **limitările previzualizării** care vă influențează proiectarea înainte de a începe construcția.
- **Să verificați un cluster AKS** în raport cu cerințele documentate, folosind un instrument de verificare preliminară executabil.
- Să citiți un `azure.yaml` care conectează un proiect Foundry la un cluster și implementează un **container**
  cu agentul găzduit.
- Să implementați, să invocați și să monitorizați agentul și să știți ce componente trebuie să monitorizați dvs.

---

## Cerințe preliminare

1. Ați parcurs [Lecția 4](../lesson-4-agentdeployment/README.md) (și știți ce este un agent găzduit)
   și ați citit [Lecția 5](../lesson-5-hosted-agents-production/README.md).
2. Un abonament și o regiune Azure **activate pentru previzualizarea BYO AKS**. Pentru a permite Foundry să creeze
   identitățile și atribuțiile de rol aferente, contul dvs. trebuie să aibă rolul **Owner**, sau
   **Contributor** plus rolul **Role Based Access Control Administrator**, la nivelul abonamentului.
   Un administrator le poate furniza în prealabil; consultați
   [pregătirea manuală a resurselor](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Cotă pentru o `gpt-5.1` implementare Global Standard și pentru grupul de noduri ale agentului AKS.
4. Instrumente locale: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 sau o versiune ulterioară**, Python 3.13,
   `kubectl` și Azure `kubelogin`.
5. Extensiile folosite de previzualizare:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Pentru părțile offline ale acestei lecții (instrumentul de verificare preliminară și testele) aveți nevoie doar de
dependențele cursului din rădăcina depozitului (`python -m pip install -r requirements.txt`).

---

## 1. De ce să găzduiți agenți pe propriul cluster AKS?

Gândiți-vă la asta ca la alegerea **locului în care se află resursele de calcul**. Codul agentului, protocolul Responses și
modul în care apelați agentul rămân aceleași. Se schimbă doar cine deține mașinile de dedesubt.

| Alegeți... | Când |
|---|---|
| **găzduire gestionată de Foundry** (Lecțiile 4 și 5) | Doriți cât mai puțină muncă operațională. Microsoft rulează infrastructura de găzduire. Aceasta este opțiunea implicită și oferă cele mai multe funcționalități. |
| **propriul cluster AKS** (această lecție) | Politica impune rularea sarcinilor în limita Kubernetes a organizației; aveți deja practici de guvernanță AKS, rețelistică, monitorizare și capacitate; sau aveți nevoie de rețelistică, identități, spațiu de stocare și registru gestionate de client pentru resursele de calcul ale agentului. |

Responsabilitatea este **partajată**:

| Microsoft gestionează | Dvs. gestionați |
|---|---|
| Foundry Agent Service și API-urile sale | Clusterul AKS, grupurile de noduri, versiunile Kubernetes și imaginile nodurilor |
| Implementarea și actualizarea componentelor Foundry instalate în clusterul dvs. | Rețelele virtuale, DNS-ul, rutele, firewallurile și punctele finale private |
| Orchestrarea agentului și rutarea autentificată a invocărilor | Identitățile gestionate, atribuțiile de rol, spațiul de stocare și Azure Container Registry |
| Starea serviciului Foundry | Codul agentului, imaginile containerelor, capacitatea clusterului și propria monitorizare |

> **Punct esențial:** BYO AKS transferă **operațiunile** în sarcina dvs. Dacă nimeni din echipa dvs. nu dorește să actualizeze imaginile
> nodurilor și să dimensioneze grupurile de noduri, rămâneți la găzduirea gestionată de Foundry.

---

## 2. Cum funcționează

Foundry rămâne **punctul de intrare al serviciului**. Agentul rulează ca sarcină Kubernetes într-un
grup de noduri dedicat și izolat din cluster. Componentele instalate de Foundry (o extensie AKS)
transformă implementările agenților în resurse Kubernetes și le direcționează cererile.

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

Cinci identități mențin responsabilitățile separate. Dacă știți care este care, economisiți ore de
depanare:

| Identitate | Scop |
|---|---|
| **Dvs. (operatorul)** | Creează configurația de găzduire și implementează agenți. Nu este utilizată de agentul aflat în execuție. |
| **Identitatea gestionată pentru găzduire** | Foundry o folosește pentru a instala și gestiona componentele Foundry în clusterul dvs. |
| **Identitatea gestionată pentru sarcina de lucru** | Este utilizată de sarcinile agentului pentru a accesa spațiul de stocare al instantaneelor sesiunilor. |
| **Identitatea kubelet AKS** | Autentifică nodul când acesta preia imaginea agentului dvs. din Azure Container Registry. Containerul agentului nu își preia singur imaginea. |
| **Identitatea instanței agentului** | Identitatea agentului implementat. Are nevoie de acces la **modelul dvs.**. |

Sesiunile agenților sunt suspendate și reluate prin arhivarea directorului principal al fiecărei sesiuni într-un
cont de stocare **pe care îl dețineți**. Microsoft îi gestionează conținutul, care poate fi modificat sau șters
fără notificare. Tratați-l ca stare a platformei, nu ca loc pentru datele dvs.

Citiți articolul complet despre [arhitectură](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
pentru fluxurile de rețea, TLS intern și gestionarea certificatelor.

---

## 3. Verificați limitele înainte de a începe

Multe funcționalități ale agenților găzduiți funcționează la fel în ambele opțiuni de găzduire, dar nu toate. Planificați
ținând cont de aceste diferențe (starea previzualizării din decembrie 2026; verificați din nou întotdeauna
[articolul privind disponibilitatea funcționalității](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Nu sunt acceptate în previzualizare:**

- **Implementarea din codul sursă.** În Lecția 4, `azure.yaml` folosește `codeConfiguration`. Pe AKS
  trebuie să furnizați o **imagine de container** în schimb, motiv pentru care această lecție are propriul
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publicarea directă în Microsoft 365 Copilot și Teams.
- Comenzile de calcul pentru sesiuni și porturile de sesiune expuse.
- Guvernanța Azure Policy pentru traficul de ieșire, instantaneele memoriei la pornire și catalogul privat de competențe.
- Elementul **Microsoft Copilot harness**. este un mediu de execuție pentru agenții bazati pe prompturi (consultați
  [Lecția 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  deci nu se aplică aici.

**Disponibile, cu diferențe:**

- Sesiunile concurente depind de **capacitatea grupului dvs. de noduri**, nu de o limită fixă a platformei.
- Politica pentru traficul de ieșire în rețea este disponibilă, cu excepția antetelor bazate pe secrete.
- Terraform funcționează ca **Terraform autonom** dar nu prin `azd`.
- Registrele terțe (JFrog, Harbor) funcționează printr-un furnizor de acreditări Kubernetes pe care îl
  instalați pe noduri.

**Problemă cunoscută:** în Japan West, Poland Central, Switzerland West, UK West și West Central US,
traficul de la Foundry către clusterul dvs. folosește rețeaua **publică** chiar și cu o rețea virtuală
personalizată.

---

## 4. Pasul 1: Verificați clusterul

Un cluster care este aproape potrivit va eșua târziu și lent. Previzualizarea impune setări specifice, așa că
verificați-le mai întâi. Această lecție include [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), un instrument mic care
citește rezultatul comenzii `az aks show` și raportează fiecare cerință documentată ca **PASS**, **FAIL**
sau **WARN**.

| Domeniu | Cerință |
|---|---|
| Cluster | AKS **Standard** (nu Automatic), Kubernetes **1.31 sau o versiune ulterioară**, identitate gestionată (nu un principal de serviciu) |
| Rețelistică | **Azure CNI Overlay** sau **Azure CNI Pod Subnet**, cu **politică de rețea** activată (kubenet și Azure CNI Node Subnet nu sunt acceptate) |
| Identitate | **Emitentul OIDC** și **Workload Identity** activate |
| Grupul de agenți | Un grup **User** dedicat, pe **Azure Linux** cu **`KataVmIsolation`**, cel puțin un nod, imaginea nodului `AKSAzureLinux-V3katagen2-202608.14.0` sau o versiune ulterioară și eticheta `agents.ai.azure.com/sandbox-node=true` |
| Stare | Atât clusterul, **cât și** grupul de agenți raportează `Succeeded` |
| Regiune | Clusterul se află în **aceeași regiune** ca și contul Foundry, în același abonament |

Rulați-l pentru clusterul dvs. (este doar în citire, apelează numai `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Sau rulați-l pe baza unui rezultat salvat, fără acces la Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Iată cum arată un cluster cu câteva greșeli (acesta este un exemplu sintetic):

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

Codul de ieșire este `0` când nu există erori, `1` când o cerință nu este îndeplinită și `2` când clusterul
nu poate fi citit, astfel încât să îl puteți folosi într-un flux de lucru. Nu afișează niciodată ID-uri de abonamente sau de resurse.

> **Un rezultat fără erori este necesar, dar nu suficient.** Instrumentul nu verifică rețelistica și
> regulile firewallului, permisiunile, cota sau activarea previzualizării.

Nu aveți un cluster compatibil? Depozitul oficial cu exemple
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
include un script `provision_aks` care creează unul (Azure CNI Overlay, OIDC, Workload Identity
și un grup de noduri sandbox Kata). Rulați-l o dată fără `-Apply` pentru a examina mai întâi planul, apoi rulați
verificarea preliminară pentru rezultat.

---

## 5. Pasul 2: Planificați rețeaua și permisiunile

Foundry trebuie să poată ajunge la clusterul dvs., iar agenții dvs. trebuie să poată ajunge la dependențele lor. Analizați
[regulile de rețea și firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**înainte** de a furniza resursele. Cele mai importante aspecte sunt de obicei:

- **Trafic de intrare.** Foundry ajunge la `foundry-router` serviciul din cluster. Pentru rețelistică
  privată, permiteți TCP 443 din subrețeaua delegată Foundry (de `/27` dimensiune egală sau mai mare
  delegată către `Microsoft.App/environments`) balansatorul de încărcare intern. Dacă contul Foundry
  nu utilizează injectarea într-o rețea virtuală privată (și în regiunile cu probleme cunoscute de mai jos,),
  Foundry folosește în schimb un balansator de încărcare **public** : permiteți TCP 443 către IP-ul acestuia din
  `AzureMachineLearning` eticheta de serviciu (`AzureCloud` în East US 2 și Sweden Central)și nu
  plasați în fața sa un proxy sau un paravan de protecție pentru aplicații web care termină TLS.
- **Trafic de ieșire.** Permiteți extensia AKS, Microsoft Container Registry, Microsoft Entra ID,
  registrul dvs., spațiul de stocare al instantaneelor sesiunilor, telemetria și punctele finale Foundry. Nu aplicați
  inspecția TLS planului de control AKS, Microsoft Container Registry sau conectării Entra.
- **Blocarea acestor puncte finale poate face ca furnizarea sau actualizările extensiei să expire**, așadar, o
  operațiune blocată `azd provision` este adesea o problemă de firewall.

---

## 6. Pasul 3: Citiți agentul și manifestul

Exemplul este intenționat simplu, astfel încât **găzduirea** să fie tema lecției, nu agentul.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** este un agent Microsoft Agent Framework obișnuit, furnizat prin
`ResponsesHostServer`, exact ca în Lecția 4. Singura adăugare este un instrument,
`describe_runtime`, care raportează informații despre procesul care răspunde: (numele gazdei, versiunea Python
și dacă variabilele de serviciu Kubernetes sunt prezente). Instrucțiunile îi spun modelului să raporteze
doar ce returnează instrumentul, astfel încât agentul să nu *pretindă* că rulează pe AKS fără dovezi.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** construiește imaginea. O imagine de agent găzduit trebuie să asculte
pe portul **8088** și să răspundă la `/readiness`, așa cum face cea din Lecția 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** este locul în care apare BYO AKS. Sunt importante trei părți:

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

- `agentHosting.clusterResourceId` indică `azd` la ce cluster să conecteze proiectul Foundry.
  Fără acesta, `azd` nu creează conexiunea. (Dacă creezi resursa Foundry în
  portalul Azure și alegi **Cluster AKS conectat**, portalul stabilește conexiunea, iar tu
  elimini acest bloc.)
- `docker` cu `remoteBuild: true` implementează un **container**. Nu există `codeConfiguration`,
  deoarece implementarea din sursă nu este acceptată pe AKS.
- Implementarea modelului este `gpt-5.1`, standardul cursului. Exemplul oficial Microsoft folosește
  `gpt-oss-120b` și schimbă bibliotecile client pentru acesta; acest exemplu păstrează același
  `FoundryChatClient` ca în restul cursului.

> **Notă.** Contul Foundry și clusterul AKS trebuie să fie în aceeași **regiune** și în același
> abonament. Setează `AZURE_LOCATION` la regiunea clusterului.

---

## 7. Pasul 4: Furnizarea resurselor și implementarea

Execută aceste comenzi din `lesson-8-hosted-agents-on-aks`. Acestea creează resurse facturabile. Înlocuiește
substituenții cu valorile tale și **nu le include niciodată în commit-uri**; `azd` stochează valorile de mediu într-un
director ignorat de git `.azure/` .

**1. Activează versiunea preliminară în shell-ul în care rulează `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Creează un mediu și direcționează-l către clusterul tău:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Furnizează resursele Foundry (contul, proiectul, modelul și conexiunea AKS)apoi implementează agentul:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continuă când JSON-ul conține `instance_identity.principal_id`. Acesta este **identitatea instanței
agentului** din Pasul 2.

**4. Acordă agentului acces la model.** Extensia nu atribuie acest rol în locul tău. Folosește
principalul **instanței agentului** nu identitatea de găzduire sau a volumului de lucru, și limitează domeniul la
contul Foundry care găzduiește implementarea modelului:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Verifică disponibilitatea și discută cu agentul:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Al doilea răspuns ar trebui să includă `ORCHID`, ceea ce arată că sesiunea Foundry a păstrat
conversația. `azd ai agent doctor` nu testează apelurile către model, așadar invocarea este testul real.
Atribuirile de roluri pot avea nevoie de câteva minute pentru a se propaga; dacă primul apel eșuează cu o
eroare de autorizare, așteaptă și încearcă din nou.

---

## 8. Pasul 5: Verificare și operare

Folosește comenzi **doar pentru citire** pentru a vedea cum a plasat Foundry agentul. Foundry gestionează aceste
resurse, așadar doar inspectează-le, nu le modifica.

Cele trei instrumente Kubernetes (`az aks get-credentials`, `kubelogin` și `kubectl`) trebuie să folosească toate
același **fișier kubeconfig**. Această lecție folosește un fișier dedicat, astfel încât comenzile să nu poată modifica contextele celorlalte clustere, și setează
astfel încât toate instrumentele să îl găsească. O variabilă de mediu `KUBECONFIG` este setată
doar pentru shell-ul curent, așadar execută toate aceste comenzi în aceeași sesiune.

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

În lista de spații de nume, caută `foundry-system` și spațiul de nume al proiectului. Serviciul
`foundry-router` ar trebui să aibă o adresă IP de echilibrare a încărcării (nu `<pending>`) iar podul său ar trebui să
fie `Ready`. Directorul `.azure/` este ignorat de git, astfel încât fișierul kubeconfig nu ajunge niciodată într-un commit.

Citește jurnalele agentului direct prin Foundry, folosind ID-ul sesiunii afișat de `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Pe AKS, observabilitatea are două niveluri. Foundry înregistrează **urmele invocărilor pe partea serviciului** în resursa
Application Insights conectată la proiectul tău. **Tu** ești responsabil pentru starea nodurilor,
Kubernetes, a rețelei, a registrului și a stocării, precum și pentru orice colector OpenTelemetry pe care îl rulezi.

**Depanare**

| Simptom | Verificare |
|---|---|
| `azd provision` sau instalarea extensiei expiră | Regulile de ieșire pentru extensia AKS și punctele finale Microsoft Container Registry |
| `azd provision` eșuează cu o eroare de permisiune | Ai nevoie de rolul Owner sau de rolurile Contributor și Role Based Access Control Administrator. În caz contrar, solicită unui administrator să [pregătească manual resursele](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invocarea eșuează cu o eroare de autorizare a modelului | Rolul este atribuit **principalului instanței** agentului și este limitat la **contul care găzduiește modelul**; așteaptă propagarea |
| Încă nu există `instance_identity.principal_id` deocamdată | Implementarea nu s-a încheiat. Așteaptă, apoi execută din nou `azd ai agent show --output json` și `azd ai agent doctor` |
| Foundry nu poate ajunge la cluster | `foundry-router` are o adresă IP de echilibrare a încărcării, regula de intrare corespunde acesteia, iar regiunea nu este pe lista problemelor cunoscute |
| Setarea AKS nu este recunoscută de `azd` | Ai setat `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` în **acel** shell, iar extensia ta `microsoft.foundry` acceptă BYO AKS (exemplul oficial menționează că pachetul standard poate să nu includă încă o capacitate în versiune preliminară) |
| `kubectl` afișează clusterul greșit sau îți cere să te autentifici | `KUBECONFIG` indică spre fișierul lecției **în acest shell**. Execută `kubectl config current-context`, apoi execută din nou `kubelogin convert-kubeconfig -l azurecli` din nou |

Consultă ghidul oficial de
[depanare](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
pentru diagnosticare mai aprofundată.

Pentru porți de evaluare la cererile de integrare, teste rapide și promovarea etapizată a versiunilor agentului, consultă
[Lecția 13: CI/CD pentru agenți](../lesson-13-agent-cicd/README.md).

Pentru porți de evaluare la cererile de integrare, teste rapide și promovarea etapizată a versiunilor agentului, consultă
[Lecția 13: CI/CD pentru agenți](../lesson-13-agent-cicd/README.md).

---

## 9. Curățare

Nodurile AKS, registrul, stocarea și implementarea modelului continuă să coste bani până când le ștergi
resursele. Când termini, urmează procesul aprobat de organizația ta, de exemplu ștergând grupul de
resurse care conține resursele Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Șterge separat clusterul AKS dacă l-ai creat pentru această lecție și elimină fișierul local
kubeconfig, astfel încât să nu rămână acreditări de cluster. Nu șterge resurse care nu îți aparțin.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testarea componentelor offline

Din rădăcina depozitului:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testele verifică fiecare condiție preliminară (și faptul că fiecare poate eșua), atât ortografiile proprietăților Azure CLI, cât și cele ale ARM REST, faptul că raportul nu afișează niciodată ID-uri de resurse, invariantele manifestului
conectează AKS, implementează un container, fără
(, precum și faptul că agentul pornește și răspunde `codeConfiguration`)în proces. CI rulează și
`/readiness` pe manifest. `azd ai agent doctor --local-only` Exerciții practice

---

## Identifică greșeala

1. **Salvează rezultatul comenzii.** pentru un cluster de test și rulează verificarea preliminară. `az aks show` Remediază fiecare verificare nereușită sau explică de ce nu o poți modifica într-un cluster existent.
   Alege o gazdă
2. **Pentru.** o (demonstrație la un hackathon,) un (o bancă a cărei politică impune ca toate resursele de calcul să fie în interiorul) clusterului Kubernetes al propriului abonament și
   o (echipă fără experiență în Kubernetes, decide între) găzduirea gestionată de Foundry și propriul cluster AKS și justifică alegerea.
   Citește manifestul
3. **În.** , găsește linia care decide unde rulează agentul. Ce `azure.yaml`se întâmplă cu același
   dacă o ștergi? `azure.yaml` Identifică identitățile
4. **Pentru fiecare pas.** extragerea imaginii, instantaneul sesiunii, apelul modelului, instalarea extensiei (Foundry
   , numește identitatea care îl efectuează.)Convertește un agent din Lecția 4
5. **Ce trebuie să schimbi în fișierul.** din Lecția 4 pentru a implementa `azure.yaml` agentul său pe AKS și ce caracteristici din Lecția 4 ai pierde?
   Resurse

---

## Agent găzduit în propriul cluster AKS

- [versiune preliminară (Pornire rapidă: Implementarea unui agent găzduit pe AKS)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [versiune preliminară (Cerințe preliminare și cerințe AKS)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [versiune preliminară (Arhitectură și resurse)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [versiune preliminară (Disponibilitatea și limitările caracteristicilor)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [versiune preliminară (Configurarea regulilor de rețea și firewall pentru BYO-AKS)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Pregătirea manuală a resurselor pentru agenții găzduiți în propriul cluster AKS (Depanarea agenților găzduiți în propriul cluster AKS)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Exemplul oficial: foundry-hosted-agents-on-your-aks](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Agenți găzduiți în Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Documentația Azure Kubernetes Service](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Documentația Azure Kubernetes Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentația Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->