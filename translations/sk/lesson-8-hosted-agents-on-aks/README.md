# Lekcia 8: Hostovaní agenti vo vlastnom klastri AKS (Ukážka)

V [Lekcii 4](../lesson-4-agentdeployment/README.md) ste nasadili hostovaného agenta a Microsoft
Foundry ho spustilo za vás. V [Lekcii 5](../lesson-5-hosted-agents-production/README.md) ste sa
naučili, ako ho spravovať. Pre mnohé tímy je správne skončiť práve tu.

Niektoré organizácie majú ešte jednu požiadavku: **úlohy agentov musia bežať v rámci
hraníc Kubernetes, ktoré už prevádzkujú**, s vlastnými sieťovými nastaveniami, politikami, monitorovaním a
plánovaním kapacity. Funkcia Foundry **hostovaný agent vo vlastnom klastri AKS** nazývaná aj
**použite vlastný AKS (BYO AKS)**, je určená práve pre takýto prípad. Agent beží v klastri služby Azure
Kubernetes Service (AKS) ktorý vlastníte, a **Foundry Agent Service zostáva miestom, kde
ho nasadzujete, verzujete a spúšťate**.

> **Ukážka.** Hostovaný agent vo vlastnom klastri AKS je vo **verejnej ukážke**. Platia
> [doplnkové podmienky používania ukážok služby Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> množina funkcií sa môže meniť a vlastná ukážka spoločnosti Microsoft je označená ako *nie* ako
> šablóna pripravená na produkčné nasadenie. Potrebuje tiež predplatné a oblasť, v ktorých je povolená
> ukážka. Uzly AKS, nasadenie modelu, register kontajnerov, úložisko a telemetria sú spoplatnené v Azure.
> **vznikajú poplatky za Azure**.

> **Čo je v tomto repozitári overené.** Nástroj predbežnej kontroly, ukážkový agent,
> manifest a testy v tejto lekcii sú pokryté offline kontrolami CI, ktoré nevyžadujú účet Azure.
> Obraz kontajnera bol zostavený lokálne: `/readiness` vrátil stav HTTP 200 a kontrola stavu Docker
> prešla úspešne. Pracovný postup hostovaný na GitHub ešte nebol spustený. Kroky
> zriaďovania, nasadenia a overovania klastra vychádzajú z Microsoft Learn a
> oficiálnej ukážky, ale v tomto kurze sa **nevykonali od začiatku do konca**: vyžadujú predplatné s povolenou ukážkou
> a spoplatnené uzly AKS. Konkrétne, `gpt-5.1` nasadenie pomocou
> `FoundryChatClient` je voľbou tohto kurzu; oficiálna ukážka používa `gpt-oss-120b`. Pred plánovaním použitia funkcie si overte
> [článok o dostupnosti funkcií](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> a skontrolujte aktuálny stav.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Rozhodnúť, kedy hostovať agenta vo **vlastnom klastri AKS** namiesto hostovania spravovaného službou Foundry.
- Vysvetliť, **kto čo prevádzkuje** (Foundry, vy a Azure) a ktoré **identity** sú zapojené.
- Vymenovať obmedzenia **ukážkovej verzie** ktoré ovplyvňujú návrh pred jeho vytvorením.
- **Skontrolovať klaster AKS** podľa zdokumentovaných požiadaviek pomocou spustiteľného nástroja predbežnej kontroly.
- Prečítať `azure.yaml` ktorý prepája projekt Foundry s klastrom a nasadzuje **kontajnerového**
  hostovaného agenta.
- Nasadiť, spustiť a monitorovať agenta a vedieť, ktoré časti musíte monitorovať sami.

---

## Požiadavky

1. Absolvovali ste [Lekciu 4](../lesson-4-agentdeployment/README.md) (a viete, čo je hostovaný agent)
   a prečítali ste si [Lekciu 5](../lesson-5-hosted-agents-production/README.md).
2. Predplatné a oblasť Azure **s povolenou ukážkou BYO AKS**. Aby Foundry mohlo vytvoriť
   podporné identity a priradenia rolí, váš účet musí mať rolu **Owner**, alebo
   **Contributor** a tiež **Role Based Access Control Administrator**, v rámci predplatného.
   Správca ich môže vopred zriadiť ručne; pozrite si
   [prípravu prostriedkov manuálne](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvóta pre nasadenie `gpt-5.1` Global Standard a fond uzlov agenta AKS.
4. Lokálne nástroje: Azure CLI, **Azure Developer CLI (`azd`) vo verzii 1.27.1 alebo novšej**, Python 3.13,
   `kubectl` a Azure `kubelogin`.
5. Rozšírenia používané ukážkovou verziou:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Pre offline časti tejto lekcie (nástroj predbežnej kontroly a testy) potrebujete iba kurzové
závislosti z koreňového priečinka repozitára (`python -m pip install -r requirements.txt`).

---

## 1. Prečo hostovať agentov vo vlastnom klastri AKS?

Predstavte si to ako výber miesta, **kde bude výpočtový výkon**. Kód agenta, protokol Responses a
spôsob volania agenta zostávajú rovnaké. Mení sa iba vlastník základných počítačov.

| Vyberte... | Kedy |
|---|---|
| **Hostovanie spravované službou Foundry** (Lekcie 4 a 5) | Chcete čo najmenej prevádzkových povinností. Microsoft prevádzkuje infraštruktúru hostovania. Toto je predvolená možnosť s najväčším počtom funkcií. |
| **Vlastný klaster AKS** (táto lekcia) | Politika vyžaduje, aby úlohy bežali v rámci vašich hraníc Kubernetes; už máte zavedené postupy správy AKS, sietí, monitorovania a kapacity; alebo potrebujete sieť, identity, úložisko a register spravované zákazníkom pre výpočtové zdroje agenta. |

Zodpovednosť je **zdieľaná**:

| Microsoft spravuje | Vy spravujete |
|---|---|
| Foundry Agent Service a jeho rozhrania API | klaster AKS, fondy uzlov, verzie Kubernetes a obrazy uzlov |
| nasadzovanie a aktualizáciu komponentov Foundry nainštalovaných v klastri | virtuálne siete, DNS, trasy, brány firewall a súkromné koncové body |
| orchestráciu agentov a smerovanie overených volaní | spravované identity, priradenia rolí, úložisko a Azure Container Registry |
| stav služby Foundry | kód agenta, obrazy kontajnerov, kapacitu klastra a vlastné monitorovanie |

> **Kľúčové zistenie:** BYO AKS presúva **prevádzkové povinnosti** na vás. Ak nikto vo vašom tíme nechce opravovať obrazy
> uzlov a meniť veľkosť fondov uzlov, zostaňte pri hostovaní spravovanom službou Foundry.

---

## 2. Ako to funguje

Foundry zostáva **vstupným bodom služby**. Agent beží ako úloha Kubernetes v
samostatnom izolovanom fonde uzlov vo vašom klastri. Komponenty nainštalované službou Foundry (rozšírenie AKS)
prevádzajú nasadenia agentov na prostriedky Kubernetes a smerujú k nim požiadavky.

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

Päť identít oddeľuje zodpovednosti. Keď viete, ktorá je ktorá, ušetríte si hodiny
ladenia:

| Identita | Účel |
|---|---|
| **Vy (prevádzkovateľ)** | Vytvárate konfiguráciu hostovania a nasadzujete agentov. Bežiaci agent túto identitu nepoužíva. |
| **Spravovaná identita hostovania** | Foundry ju používa na inštaláciu a správu komponentov Foundry v klastri. |
| **Spravovaná identita úlohy** | Úlohy agentov ju používajú na prístup k úložisku snímok relácií. |
| **Identita kubeletu AKS** | Overuje uzol pri sťahovaní obrazu agenta z Azure Container Registry. Kontajner agenta si nesťahuje vlastný obraz. |
| **Identita inštancie agenta** | Identita samotného nasadeného agenta. Potrebuje prístup k vášmu **modelu**. |

Relácie agentov sa pozastavujú a obnovujú archivovaním domovského adresára každej relácie do
účtu úložiska **ktorý vlastníte**. Microsoft spravuje jeho obsah, ktorý sa môže zmeniť alebo odstrániť
bez upozornenia. Považujte ho za stav platformy, nie za miesto na vlastné údaje.

Prečítajte si celý článok o [architektúre](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
sieťových tokoch, internom TLS a spracovaní certifikátov.

---

## 3. Pred vytvorením skontrolujte obmedzenia

Mnohé funkcie hostovaných agentov fungujú pri oboch možnostiach hostovania rovnako, ale nie všetky. Plánujte
s ohľadom na tieto rozdiely (stav k ukážke z decembra 2026; vždy si znova overte
[článok o dostupnosti funkcií](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**V ukážke nie je podporované:**

- **Nasadenie zo zdrojového kódu.** V lekcii 4 sa používa `azure.yaml` a `codeConfiguration`. V AKS musíte
  dodať **obraz kontajnera** preto má táto lekcia vlastný
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Priame publikovanie do Microsoft 365 Copilot a Teams.
- Príkazy výpočtových prostriedkov relácie a sprístupnené porty relácie.
- Správa pomocou Azure Policy pre odchádzajúcu komunikáciu, snímky pamäte pri spustení a súkromný katalóg zručností.
- Prostredie **Microsoft Copilot**. Je to runtime pre agentov s promptmi (pozrite si
  [Lekciu 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  preto sa tu neuplatňuje.

**Dostupné, s rozdielmi:**

- Počet súbežných relácií závisí od **kapacity vášho fondu uzlov**, nie od pevného limitu platformy.
- Politika odchádzajúcej sieťovej komunikácie je dostupná, okrem hlavičiek založených na tajných údajoch.
- Terraform funguje ako **samostatný** Terraform, nie však cez `azd`.
- Registre tretích strán (JFrog, Harbor) fungujú prostredníctvom poskytovateľa poverení Kubernetes, ktorého
  nainštalujete na uzly.

**Známy problém:** v oblastiach Japan West, Poland Central, Switzerland West, UK West a West Central US
prevádzka zo služby Foundry do klastra používa **verejnú** sieť, aj keď je nakonfigurovaná vlastná virtuálna
sieť.

---

## 4. Krok 1: Skontrolujte klaster

Klaster, ktorý je takmer správne nakonfigurovaný, zlyhá neskoro a jeho oprava trvá dlho. Ukážka vyžaduje konkrétne nastavenia, preto
ich najprv skontrolujte. Táto lekcia obsahuje [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), malý nástroj, ktorý
číta výstup príkazu `az aks show` a každú zdokumentovanú požiadavku označí ako **PASS**, **FAIL**
alebo **WARN**.

| Oblasť | Požiadavka |
|---|---|
| Klaster | AKS **Standard** (nie Automatic), Kubernetes **1.31 alebo novší**, spravovaná identita (nie objekt služby) |
| Sieť | **Azure CNI Overlay** alebo **Azure CNI Pod Subnet**, s povolenou **sieťovou politikou** kubenet a Azure CNI Node Subnet nie sú podporované (Identity) |
| Vydavateľ OIDC | **a** Workload Identity **sú povolené** Fond agentov |
| Vyhradený | fond **User** so systémom **Azure Linux** a **`KataVmIsolation`**, aspoň jedným uzlom, obrazom uzla `AKSAzureLinux-V3katagen2-202608.14.0` alebo novším a označením `agents.ai.azure.com/sandbox-node=true` |
| Stav | klastra **aj fondu agentov je** uvedený ako `Succeeded` |
| Oblasť | Klaster sa nachádza v **rovnakej oblasti** ako účet Foundry, v rovnakom predplatnom |

Spustite ho oproti svojmu klastru (v režime iba na čítanie, volá iba `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Alebo ho spustite nad uloženým výstupom bez prístupu k Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Takto vyzerá klaster s niekoľkými chybami (ide o syntetický príklad):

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

Kód ukončenia je `0` keď sa nič nepokazí, `1` keď požiadavka zlyhá a `2` keď klaster
nemožno načítať, takže nástroj môžete použiť v kanáli. Nikdy nevypisuje identifikátory predplatného ani prostriedkov.

> **Úspešný výsledok je potrebný, ale nestačí.** Nástroj nekontroluje sieťové ani
> pravidlá brány firewall, povolenia, kvótu či povolenie ukážky.

Nemáte kompatibilný klaster? Oficiálny ukážkový repozitár
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
obsahuje `provision_aks` skript, ktorý ho vytvorí (Azure CNI Overlay, OIDC, Workload Identity
a fond izolovaného prostredia Kata). Spustite ho raz bez `-Apply` a najprv skontrolujte plán, potom spustite
predbežnú kontrolu vytvoreného klastra.

---

## 5. Krok 2: Naplánujte sieť a povolenia

Foundry musí mať prístup ku klastru a agenti musia mať prístup k svojim závislostiam. Prejdite si
[sieťové pravidlá a pravidlá brány firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**pred** zriaďovaním. Najčastejšie dôležité body:

- **Prichádzajúca komunikácia.** Foundry sa pripája k `foundry-router` službe v klastri. Pri súkromnej
  sieti povoľte TCP 443 z delegovanej podsiete Foundry (s `/27` podsieťou tejto veľkosti alebo väčšou
  delegovanou na `Microsoft.App/environments`) jej interný nástroj na vyrovnávanie zaťaženia. Ak váš účet Foundry
  nepoužíva vkladanie do súkromnej virtuálnej siete (a v nižšie uvedených oblastiach so známym problémom),
  Foundry namiesto toho používa **verejný** nástroj na vyrovnávanie zaťaženia: povoľte TCP 443 na jeho IP adresu zo značky služby
  `AzureMachineLearning` v oblastiach (`AzureCloud` East US 2 a Sweden Central)a nedávajte predň
  proxy server ani webový aplikačný firewall, ktorý ukončuje TLS.
- **Odchádzajúca komunikácia.** Povoľte rozšírenie AKS, Microsoft Container Registry, Microsoft Entra ID,
  váš register, úložisko snímok relácií, telemetriu a koncové body Foundry. Nepoužívajte
  kontrolu TLS v riadiacej rovine AKS, Microsoft Container Registry ani pri prihlasovaní do Entra.
- **Blokovanie týchto koncových bodov môže spôsobiť vypršanie časového limitu pri zriaďovaní alebo aktualizáciách rozšírenia,**, preto je
  zaseknuté `azd provision` často problémom s bránou firewall.

---

## 6. Krok 3: Prečítajte si agenta a manifest

Ukážka je zámerne jednoduchá, aby **hostovanie** bolo témou lekcie, nie samotný agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je bežný agent Microsoft Agent Framework obsluhovaný prostredníctvom
`ResponsesHostServer`, presne ako v Lekcii 4. Jediným doplnkom je jeden nástroj,
`describe_runtime`, ktorý oznamuje fakty o procese obsluhujúcom (názov hostiteľa, verziu Pythonu
a informáciu o prítomnosti premenných služby Kubernetes). Pokyny žiadajú model, aby ich oznámil
iba to, čo nástroj vráti, takže agent nikdy *netvrdí* že beží v AKS bez dôkazov.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** zostaví obraz. Obraz hostovaného agenta musí počúvať
na porte **8088** a odpovedať `/readiness`, ako je to v lekcii 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** je miesto, kde sa objavuje BYO AKS. Dôležité sú tri časti:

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

- `agentHosting.clusterResourceId` určuje `azd` ku ktorému klastru sa má pripojiť projekt Foundry.
  Bez neho `azd` nevytvorí toto prepojenie. (Ak vytvoríte prostriedok Foundry na
  portáli Azure a vyberiete **Pripojený klaster AKS**, portál vytvorí prepojenie a vy
  tento blok odstráňte.)
- `docker` s `remoteBuild: true` nasadí **kontajner**. Neexistuje `codeConfiguration`,
  pretože nasadenie zo zdrojového kódu nie je v AKS podporované.
- Nasadenie modelu je `gpt-5.1`, štandard kurzu. Oficiálna ukážka Microsoftu používa
  `gpt-oss-120b` a preň prepína klientske knižnice; táto ukážka používa rovnaký
  `FoundryChatClient` ako zvyšok kurzu.

> **Poznámka.** Účet Foundry a klaster AKS musia byť v **rovnakom regióne** a rovnakom
> predplatnom. Nastavte `AZURE_LOCATION` na región klastra.

---

## 7. Krok 4: Zriadenie a nasadenie

Spustite tieto príkazy z `lesson-8-hosted-agents-on-aks`. Vytvárajú spoplatnené prostriedky. Nahraďte
zástupné hodnoty vlastnými a **nikdy ich nezaraďujte do commitu**; `azd` ukladá hodnoty prostredia do
priečinka ignorovaného systémom git `.azure/` .

**1. Povoľte verziu Preview v prostredí shellu, v ktorom sa spúšťa `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Vytvorte prostredie a nasmerujte ho na svoj klaster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Zriaďte Foundry (účet, projekt, model a pripojenie AKS)a potom nasaďte agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Pokračujte, keď JSON obsahuje `instance_identity.principal_id`. Ide o **inštanciu agenta
identitu** z kroku 2.

**4. Udeľte agentovi prístup k modelu.** Rozšírenie vám túto rolu nepriradí. Použite
hlavnú **inštanciu agenta** ako objekt zabezpečenia, nie identitu hostiteľa ani úlohy, a obmedzte rozsah na
účet Foundry, v ktorom je nasadený model:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Skontrolujte pripravenosť a komunikujte s agentom:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Druhá odpoveď by mala obsahovať `ORCHID`, čo ukazuje, že relácia Foundry zachovala
konverzáciu. `azd ai agent doctor` netestuje volania modelu, takže vyvolanie je skutočný test.
Priradenia rolí sa môžu šíriť niekoľko minút; ak prvé volanie zlyhá s
chybou autorizácie, počkajte a skúste to znova.

---

## 8. Krok 5: Overenie a prevádzka

Použite **iba na čítanie** príkazy, aby ste zistili, ako Foundry umiestnil agenta. Foundry spravuje tieto
prostriedky, preto si ich prezrite, ale nemeňte ich.

Tri nástroje Kubernetes (`az aks get-credentials`, `kubelogin` a `kubectl`) musia všetky používať
rovnaký **súbor kubeconfig**. Táto lekcia používa vyhradený súbor, aby príkazy nemohli meniť kontexty
iných klastrov, a nastavuje `KUBECONFIG` tak, aby ho každý nástroj našiel. Premenná prostredia
platí iba v aktuálnom prostredí shellu, preto spustite všetky tieto príkazy v jednej relácii.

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

V zozname menných priestorov vyhľadajte `foundry-system` a menný priestor svojho projektu. Služba
`foundry-router` by mala mať IP adresu nástroja na vyrovnávanie zaťaženia (nie `<pending>`) a jej pod by mal
byť `Ready`. Priečinok `.azure/` je ignorovaný systémom git, takže súbor kubeconfig sa nikdy nedostane do commitu.

Protokoly samotného agenta si prečítajte cez Foundry pomocou ID relácie vypísaného `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

V AKS má observabilita dve vrstvy. Foundry zaznamenáva **stopy volaní na strane služby** do prostriedku
Application Insights pripojeného k vášmu projektu. **Vy** zodpovedáte za stav uzlov,
Kubernetes, siete, registra a úložiska, ako aj za každý kolektor OpenTelemetry, ktorý spustíte.

**Riešenie problémov**

| Príznak | Kontrola |
|---|---|
| `azd provision` alebo inštalácia rozšírenia vyprší | Odchádzajúce pravidlá pre rozšírenie AKS a koncové body Microsoft Container Registry |
| `azd provision` zlyhá s chybou povolení | Potrebujete rolu Owner alebo rolu Contributor spolu s rolou Role Based Access Control Administrator. Inak požiadajte správcu, aby [pripravil prostriedky manuálne](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Volanie zlyhá s chybou autorizácie modelu | Rola je priradená **hlavnému objektu** inštancie agenta a jej rozsah je obmedzený na **účet, na ktorom je model hostovaný**; počkajte na rozšírenie zmien |
| Zatiaľ žiadna `instance_identity.principal_id` IP adresa | Nasadenie sa ešte nedokončilo. Počkajte a potom znova spustite `azd ai agent show --output json` a `azd ai agent doctor` |
| Foundry sa nemôže pripojiť ku klastru | `foundry-router` má IP adresu nástroja na vyrovnávanie zaťaženia, prichádzajúce pravidlo jej zodpovedá a región nie je na zozname známych problémov |
| Nastavenie AKS nerozpoznáva `azd` | Nastavili ste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` v **tomto** prostredí shellu a vaše `microsoft.foundry` rozšírenie podporuje BYO AKS (oficiálna ukážka upozorňuje, že štandardný balík ešte nemusí obsahovať funkciu vo verzii Preview) |
| `kubectl` zobrazuje nesprávny klaster alebo žiada o prihlásenie | `KUBECONFIG` odkazuje na súbor tejto lekcie **v tomto prostredí shellu**. Spustite `kubectl config current-context`, potom znova spustite `kubelogin convert-kubeconfig -l azurecli` znova |

Pozrite si oficiálnu
[príručku na riešenie problémov](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
kde nájdete podrobnejšiu diagnostiku.

Informácie o kontrolných bránach pri vyhodnocovaní žiadostí o stiahnutie, testoch smoke a postupnom nasadzovaní verzií agentov nájdete v
[Lekcii 13: CI//CD pre agentov](../lesson-13-agent-cicd/README.md).

Informácie o kontrolných bránach pri vyhodnocovaní žiadostí o stiahnutie, testoch smoke a postupnom nasadzovaní verzií agentov nájdete v
[Lekcii 13: CI//CD pre agentov](../lesson-13-agent-cicd/README.md).

---

## 9. Odstránenie

Uzly AKS, register, úložisko a nasadenie modelu budú naďalej generovať náklady, kým ich
neodstránite. Po dokončení postupujte podľa schváleného procesu svojej organizácie, napríklad odstránením
skupiny prostriedkov, ktorá obsahuje prostriedky Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Ak ste klaster AKS vytvorili pre túto lekciu, odstráňte ho samostatne a odstráňte miestny
súbor kubeconfig, aby nezostali žiadne poverenia ku klastru. Neodstraňujte prostriedky, ktoré nevlastníte.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testovanie offline častí

Z koreňového adresára úložiska:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testy kontrolujú každú požiadavku predbežnej kontroly (a overujú, že každá z nich môže zlyhať), správne zápisy vlastností Azure CLI aj
ARM REST, že zostava nikdy nevypíše ID prostriedkov, invarianty manifestu
(pripojenie AKS, nasadenie kontajnera, žiadne `codeConfiguration`)a že agent sa spustí a odpovie
`/readiness` v tom istom procese. CI spúšťa aj `azd ai agent doctor --local-only` nad manifestom.

---

## Praktické cvičenia

1. **Nájdite chybu.** Uložte výstup príkazu `az aks show` pre testovací klaster a spustite predbežnú kontrolu.
   Opravte každú neúspešnú kontrolu alebo vysvetlite, prečo ju nemožno zmeniť v existujúcom klastri.
2. **Vyberte hostiteľské prostredie.** Pre (a) ukážku na hackathone, (b) banku, ktorej pravidlá vyžadujú, aby všetky výpočtové zdroje boli v
   Kubernetese v jej vlastnom predplatnom, a (c) tím bez odborných znalostí Kubernetes, rozhodnite sa medzi
   hostovaním spravovaným službou Foundry a vlastným klastrom AKS a svoje rozhodnutie zdôvodnite.
3. **Prečítajte si manifest.** V `azure.yaml`nájdite riadok, ktorý určuje, kde agent beží. Čo
   sa stane s tým istým `azure.yaml` ak ho odstránite?
4. **Zmapujte identity.** Pri každom kroku (stiahnutie obrazu, snímka relácie, volanie modelu, inštalácia rozšírenia
   Foundry), pomenujte identitu, ktorá ho vykonáva.
5. **Konvertujte agenta z lekcie 4.** Čo treba zmeniť v `azure.yaml` lekcii 4, aby sa nasadil
   jej agent v AKS a o ktoré funkcie lekcie 4 by ste prišli?

---

## Zdroje

- [Hostovaný agent vo vlastnom klastri AKS (verzia Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Rýchly úvod: Nasadenie hostovaného agenta do AKS (verzia Preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Predpoklady a požiadavky AKS (verzia Preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektúra a prostriedky (verzia Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostupnosť funkcií a obmedzenia (verzia Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurácia sieťových a firewallových pravidiel pre BYO-AKS (verzia Preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Manuálna príprava prostriedkov pre hostovaných agentov vo vlastnom klastri AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Riešenie problémov s hostovanými agentmi vo vlastnom klastri AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficiálna ukážka: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostovaní agenti v Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentácia služby Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->