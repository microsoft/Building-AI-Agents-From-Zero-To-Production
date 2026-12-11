# Lekcia 8: Hosťovaní agenti vo vlastnom klastri AKS (Ukážka)

V [Lekcii 4](../lesson-4-agentdeployment/README.md) ste nasadili hosťovaného agenta a Microsoft
Foundry ho spustilo za vás. V [Lekcii 5](../lesson-5-hosted-agents-production/README.md) ste sa
naučili, ako ho spravovať. Pre mnohé tímy je správne skončiť práve tu.

Niektoré organizácie majú ešte jednu požiadavku: **pracovné zaťaženia agentov musia bežať v rámci
hraníc Kubernetes, ktoré už prevádzkujú,**, s vlastnou sieťou, zásadami, monitorovaním a
plánovaním kapacity. Funkcia Foundry **hosťovaný agent vo vlastnom klastri AKS,** nazývaná aj
**použite vlastný AKS, (BYO AKS,)**, je určená práve pre tento prípad. Váš agent beží v klastri služby Azure
Kubernetes Service ( (AKS),) ktorý vlastníte, a **Foundry Agent Service zostáva miestom, kde
ho nasadzujete, vytvárate jeho verzie a vyvolávate ho**.

> **Ukážka.** Hosťovaný agent vo vlastnom klastri AKS je vo **verejnej ukážke.**. Platia
> [Doplnkové podmienky používania pre ukážky služby Microsoft Azure,](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> množina funkcií sa môže meniť a vlastná ukážka spoločnosti Microsoft je opísaná ako *nie* je
> produkčne pripravená šablóna. Potrebujete tiež predplatné a oblasť, v ktorých je táto
> ukážka povolená. Uzly AKS, nasadenie modelu, register kontajnerov, úložisko a telemetria sú spoplatnené v Azure; všetky
> **generujú poplatky za Azure**.

> **Čo je v tomto úložisku overené.** Nástroj predbežnej kontroly, ukážkový agent,
> manifest a testy v tejto lekcii sú pokryté offline kontrolami CI bez účtu Azure.
> Obraz kontajnera bol zostavený lokálne: `/readiness` vrátil stav HTTP 200 a kontrola stavu Docker
> prešla. Pracovný postup hostovaný na GitHube ešte nebol spustený. Kroky
> prípravy, nasadenia a overenia klastra vychádzajú z Microsoft Learn a
> oficiálnej ukážky, ale tento kurz ich **nevykonal od začiatku do konca**: potrebujú predplatné s povolenou ukážkou
> a spoplatnené uzly AKS. Konkrétne, `gpt-5.1` nasadenie s
> `FoundryChatClient` je voľbou tohto kurzu; oficiálna ukážka používa `gpt-oss-120b`. Pred plánovaním podľa tejto funkcie si pozrite
> [článok o dostupnosti funkcií](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> a overte si jej aktuálny stav.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- rozhodnúť, kedy hostiť agenta vo **vlastnom klastri AKS** namiesto hostingu spravovaného službou Foundry.
- Vysvetliť, **kto čo prevádzkuje:** (Foundry, vy a Azure,) a ktoré **identity** sú zapojené.
- Vymenovať obmedzenia **ukážkovej verzie,** ktoré ovplyvňujú návrh ešte pred jeho vytvorením.
- **Skontrolovať klaster AKS** podľa zdokumentovaných požiadaviek pomocou spustiteľného nástroja predbežnej kontroly.
- Prečítať `azure.yaml` ktorý prepája projekt Foundry s klastrom a nasadzuje **kontajner**
  hosťovaného agenta.
- Nasadiť, vyvolať a monitorovať agenta a vedieť, ktoré časti musíte monitorovať sami.

---

## Predpoklady

1. Dokončili ste [Lekciu 4,](../lesson-4-agentdeployment/README.md) (viete, čo je hosťovaný agent,)
   a prečítali ste si [Lekciu 5.](../lesson-5-hosted-agents-production/README.md).
2. Predplatné Azure a oblasť **s povolenou ukážkou BYO AKS.**. Ak má Foundry vytvárať
   podporné identity a priradenia rolí, váš účet potrebuje rolu **Owner**, alebo
   **Contributor** a tiež rolu **Role Based Access Control Administrator**, v rámci predplatného.
   Správca ich môže vopred zriadiť; pozrite si časť
   [ručná príprava prostriedkov.](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvóta pre nasadenie `gpt-5.1` Global Standard a pre fond uzlov agenta AKS.
4. Lokálne nástroje: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 alebo novšie,**, Python 3.13,
   `kubectl` a rozšírenia Azure. `kubelogin`.
5. Rozšírenia používané ukážkovou verziou:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Pre offline časti tejto lekcie, (nástroj predbežnej kontroly a testy,) potrebujete iba
závislosti kurzu z koreňového adresára úložiska (`python -m pip install -r requirements.txt`).

---

## 1. Prečo hostiť agentov vo vlastnom klastri AKS?

Predstavte si to ako výber miesta, **kde sa nachádza výpočtová kapacita.**. Kód agenta, protokol Responses a
spôsob volania agenta zostávajú rovnaké. Menia sa iba počítače, ktoré sú pod nimi, a ich vlastník.

| Vyberte… | Kedy |
|---|---|
| **hosting spravovaný službou Foundry** (Lekcie 4 a 5) | Chcete čo najmenej prevádzkových úloh. Hostiteľskú infraštruktúru prevádzkuje Microsoft. Toto je predvolené nastavenie a ponúka najviac funkcií. |
| **Vlastný klaster AKS** (táto lekcia) | Zásady vyžadujú, aby pracovné zaťaženia bežali v rámci vašich hraníc Kubernetes; už máte postupy správy AKS, siete, monitorovania a kapacity; alebo potrebujete pre výpočtové prostredie agenta sieť, identity, úložisko a register spravované zákazníkom. |

Zodpovednosť je **zdieľaná**:

| Microsoft spravuje | Vy spravujete |
|---|---|
| Foundry Agent Service a jeho rozhrania API | Klaster AKS, fondy uzlov, verzie Kubernetes a obrazy uzlov |
| Nasadzovanie a aktualizácia komponentov Foundry nainštalovaných vo vašom klastri | Virtuálne siete, DNS, trasy, brány firewall a súkromné koncové body |
| Orchestráciu agentov a smerovanie overených volaní | Spravované identity, priradenia rolí, úložisko a Azure Container Registry |
| Stav služby Foundry | Kód agenta, obrazy kontajnerov, kapacitu klastra a vlastné monitorovanie |

> **Kľúčový bod:** BYO AKS presúva **prevádzku** na vás. Ak nikto vo vašom tíme nechce aktualizovať obrazy
> uzlov a upravovať veľkosť fondov uzlov, zostaňte pri hostingu spravovanom službou Foundry.

---

## 2. Ako to funguje

Foundry zostáva **vstupným bodom služby.**. Agent beží ako pracovné zaťaženie Kubernetes vo
vyhradenom, izolovanom fonde uzlov vo vašom klastri. Komponenty nainštalované službou Foundry (rozšírenie AKS)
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

Zodpovednosti sú oddelené pomocou piatich identít. Keď viete, ktorá je ktorá, ušetríte si hodiny
ladenia:

| Identita | Účel |
|---|---|
| **Vy (prevádzkovateľ)** | Vytvárate konfiguráciu hostingu a nasadzujete agentov. Spustený agent ju nepoužíva. |
| **Spravovaná identita hostingu** | Foundry ju používa na inštaláciu a správu komponentov Foundry vo vašom klastri. |
| **Spravovaná identita pracovného zaťaženia** | Pracovné zaťaženia agentov ju používajú na prístup k úložisku snímok relácií. |
| **Identita kubeletu AKS** | Overuje uzol pri sťahovaní obrazu agenta z Azure Container Registry. Kontajner agenta si nesťahuje vlastný obraz. |
| **Identita inštancie agenta** | Identita samotného nasadeného agenta. Potrebuje prístup k vášmu **modelu**. |

Relácie agentov sa pozastavujú a obnovujú archivovaním domovského adresára každej relácie do
účtu úložiska, **ktorý vlastníte.**. Microsoft spravuje jeho obsah, ktorý sa môže zmeniť alebo odstrániť
bez upozornenia. Považujte ho za stav platformy, nie za miesto na ukladanie vlastných údajov.

Prečítajte si celý článok o [architektúre](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
a zistite viac o sieťových tokoch, internom TLS a spracovaní certifikátov.

---

## 3. Pred zostavením si overte obmedzenia

Mnohé funkcie hosťovaných agentov fungujú rovnako pri oboch možnostiach hostingu, no nie všetky. Plánujte
s ohľadom na tieto rozdiely: (stav ukážkovej verzie k decembru 2026; vždy si znova overte
[článok o dostupnosti funkcií.](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**V ukážkovej verzii nie je podporované:**

- **Nasadenie zo zdrojového kódu.** Lekcia 4 používa `azure.yaml` to, čo používa `codeConfiguration`. V AKS musíte
  dodať **obraz kontajnera** namiesto toho, preto má táto lekcia vlastný
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Priame publikovanie do Microsoft 365 Copilot a Teams.
- Príkazy na výpočty relácií a sprístupnené porty relácií.
- Správa pomocou Azure Policy pre odchádzajúcu prevádzku, snímky pamäte pri spustení a súkromný katalóg zručností.
- Modul **Microsoft Copilot**. je prostredie na vykonávanie agentov založených na výzvach; (pozrite si
  [Lekciu 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  — tu sa teda neuplatňuje.

**Dostupné, ale s rozdielmi:**

- Počet súbežných relácií závisí od **kapacity vášho fondu uzlov,**, nie od pevného limitu platformy.
- Zásady odchádzajúcej sieťovej prevádzky sú dostupné, okrem hlavičiek založených na tajných údajoch.
- Terraform funguje ako **samostatný** Terraform, nie však prostredníctvom `azd`.
- Registrov tretích strán (JFrog, Harbor) — fungujú prostredníctvom poskytovateľa poverení Kubernetes, ktorého
  nainštalujete na uzly.

**Známy problém:** V oblastiach Japan West, Poland Central, Switzerland West, UK West a West Central US
prevádzka zo služby Foundry do vášho klastra používa **verejnú** sieť, a to aj pri vlastnej virtuálnej
sieti.

---

## 4. Krok 1: Skontrolujte svoj klaster

Klaster, ktorý je takmer správne nakonfigurovaný, zlyhá neskoro a pomaly. Ukážková verzia vyžaduje konkrétne nastavenia, preto
ich najprv skontrolujte. Táto lekcia obsahuje [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), malý nástroj, ktorý
číta výstup príkazu `az aks show` a hlási každý zdokumentovaný predpoklad ako **PASS**, **FAIL**
alebo **WARN**.

| Oblasť | Požiadavka |
|---|---|
| Klaster | AKS **Standard,** (nie Automatic,)Kubernetes **1.31 alebo novšie,**, spravovaná identita, (nie hlavný názov služby) |
| Sieť | **Azure CNI Overlay** alebo **Azure CNI Pod Subnet**, s povolenými **zásadami siete;** musia byť povolené (kubenet a Azure CNI Node Subnet nevyhovujú) |
| Identita | **Vydavateľ OIDC** a **Workload Identity** musia byť povolené |
| Fond agentov | Vyhradený **používateľský** fond na **Azure Linux** s **`KataVmIsolation`**, aspoň jedným uzlom, obrazom uzla `AKSAzureLinux-V3katagen2-202608.14.0` alebo novším a označením `agents.ai.azure.com/sandbox-node=true` |
| Stav | Klaster **aj** fond agentov hlásia `Succeeded` |
| Oblasť | Klaster sa nachádza v **rovnakej oblasti** ako účet Foundry a v rovnakom predplatnom |

Spustite nástroj voči svojmu klastru (v režime iba na čítanie; vykonáva len volania `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Alebo ho spustite s uloženým výstupom bez akéhokoľvek prístupu k Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Takto môže vyzerať klaster s niekoľkými chybami (ide o syntetický príklad):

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

Kód ukončenia je `0` keď nič nezlyhá, `1` keď zlyhá niektorá požiadavka a `2` keď klaster
nemožno prečítať, takže nástroj môžete použiť v kanáli. Nikdy nevypisuje identifikátory predplatného ani prostriedkov.

> **Úspešný výsledok je nevyhnutný, nie však postačujúci.** Nástroj nekontroluje sieťové nastavenia ani
> pravidlá brány firewall, povolenia, kvótu či povolenie ukážkovej verzie.

Nemáte kompatibilný klaster? Oficiálne ukážkové úložisko
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
obsahuje `provision_aks` skript na jeho vytvorenie (Azure CNI Overlay, OIDC, Workload Identity
a fond izolovaného prostredia Kata.)Spustite ho raz bez `-Apply` a najprv si prezrite plán, potom spustite
predbežnú kontrolu vytvoreného klastra.

---

## 5. Krok 2: Naplánujte sieť a povolenia

Foundry musí mať prístup ku klastru a vaši agenti musia mať prístup k svojim závislostiam. Prejdite si
[pravidlá siete a brány firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ešte pred** zriaďovaním. Najčastejšie dôležité body:

- **Prichádzajúca prevádzka.** Foundry sa pripája k `foundry-router` službe v klastri. Pri súkromnej
  sieti povoľte TCP 443 z delegovanej podsiete Foundry (s `/27` touto alebo väčšou podsieťou
  delegovanou `Microsoft.App/environments`) k internému nástroju na vyrovnávanie zaťaženia. Ak váš účet Foundry
  nepoužíva vloženie do súkromnej virtuálnej siete (a nachádza sa v niektorej z nižšie uvedených oblastí so známym problémom,),
  Foundry používa **verejný** nástroj na vyrovnávanie zaťaženia: povoľte TCP 443 na jeho IP adresu z
  `AzureMachineLearning` značky služby (`AzureCloud` v oblastiach East US 2 a Sweden Central)a neumiestňujte
  predň proxy server ani bránu firewall webových aplikácií, ktorá ukončuje TLS.
- **Odchádzajúca prevádzka.** Povoľte rozšírenie AKS, Microsoft Container Registry, Microsoft Entra ID,
  váš register, úložisko snímok relácií, telemetriu a koncové body Foundry. Nepoužívajte
  kontrolu TLS v riadiacej rovine AKS, Microsoft Container Registry ani pri prihlasovaní do Entra.
- **Blokovanie týchto koncových bodov môže spôsobiť vypršanie časového limitu pri zriaďovaní alebo aktualizácii rozšírenia,**, preto problém
  zaseknutého `azd provision` procesu často súvisí s bránou firewall.

---

## 6. Krok 3: Prečítajte si agenta a manifest

Ukážka je zámerne malá, aby **hosting** bol témou lekcie, nie samotný agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je bežný agent Microsoft Agent Framework obsluhovaný cez
`ResponsesHostServer`, presne ako v Lekcii 4. Jediným doplnením je jeden nástroj,
`describe_runtime`, ktorý hlási informácie o procese odpovedajúcom na (názov hostiteľa, verziu Pythonu
a informáciu o prítomnosti premenných služby Kubernetes). Pokyny žiadajú model, aby tieto informácie oznámil
iba to, čo nástroj vráti, takže agent nikdy *netvrdí* že beží v AKS bez dôkazov.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** vytvorí obraz. Obraz hostovaného agenta musí počúvať
port **8088** a odpovedať `/readiness`, ako je to v lekcii 4.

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

- `agentHosting.clusterResourceId` určuje `azd` ku ktorému klastru sa má projekt Foundry pripojiť.
  Bez neho `azd` sa toto pripojenie nevytvorí. (Ak vytvoríte prostriedok Foundry na
  portáli Azure a vyberiete možnosť **Pripojený klaster AKS**, portál vytvorí pripojenie a vy
  tento blok odstránite.)
- `docker` pomocou `remoteBuild: true` nasadí **kontajner**. Neexistuje `codeConfiguration`,
  pretože nasadzovanie zo zdrojového kódu nie je v AKS podporované.
- Nasadenie modelu je `gpt-5.1`, čo je štandard kurzu. Oficiálna ukážka od Microsoftu používa
  `gpt-oss-120b` a prepína naň klientske knižnice; táto ukážka zachováva rovnaký
  `FoundryChatClient` ako zvyšok kurzu.

> **Poznámka.** Účet Foundry a klaster AKS musia byť v **rovnakom regióne** a v rovnakom
> predplatnom. Nastavte `AZURE_LOCATION` na región klastra.

---

## 7. krok 4: Zriadenie a nasadenie

Tieto príkazy spustite z adresára `lesson-8-hosted-agents-on-aks`. Vytvárajú spoplatnené prostriedky. Nahraďte
zástupné symboly vlastnými hodnotami a **nikdy ich neukladajte do potvrdených zmien**; `azd` ukladá hodnoty prostredia do
adresára vylúčeného z Gitu `.azure/` .

**1. Povoľte ukážkovú funkciu v prostredí shellu, v ktorom spúšťate `azd provision`:**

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

**3. Zriaďte Foundry (účet, projekt, model a pripojenie k AKS), potom nasaďte agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Pokračujte, keď JSON bude obsahovať `instance_identity.principal_id`. Ide o **inštanciu agenta
identitu** z kroku 2.

**4. Udeľte agentovi prístup k modelu.** Rozšírenie vám túto rolu nepriradí. Použite
hlavný názov **inštancie agenta** , nie identitu hostovania ani úlohy, a obmedzte rozsah na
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

Druhá odpoveď by mala obsahovať `ORCHID`, čo potvrdzuje, že relácia Foundry zachovala
konverzáciu. `azd ai agent doctor` netestuje volania modelu, takže skutočným testom je jeho vyvolanie.
Šírenie priradení rolí môže trvať niekoľko minút; ak prvé volanie zlyhá s chybou
autorizácie, počkajte a skúste to znova.

---

## 8. krok 5: Overenie a prevádzka

Použite **príkazy iba na čítanie** a zistite, ako Foundry nasadil vášho agenta. Foundry spravuje tieto
prostriedky, preto si ich iba prezrite a nemeňte ich.

Tri nástroje Kubernetes (`az aks get-credentials`, `kubelogin` a `kubectl`) musia všetky používať
ten istý **súbor kubeconfig**. Táto lekcia používa vyhradený súbor, aby príkazy nemohli zmeniť kontexty vašich
ostatných klastrov, a nastavuje `KUBECONFIG` tak, aby ho našli všetky nástroje. Premenná prostredia
platí iba pre aktuálny shell, preto všetky tieto príkazy spustite v jednej relácii.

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
`foundry-router` by mala mať IP adresu nástroja na vyrovnávanie zaťaženia (namiesto `<pending>`) a jej pod by mal byť
v stave `Ready`. Adresár `.azure/` je vylúčený z Gitu, takže súbor kubeconfig sa nikdy nedostane do potvrdených zmien.

Prostredníctvom Foundry si pozrite vlastné protokoly agenta; použite ID relácie vypísané príkazom `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

V AKS má pozorovateľnosť dve vrstvy. Foundry zaznamenáva **trasovania volaní na strane služby** do prostriedku
Application Insights pripojeného k vášmu projektu. **Vy** zodpovedáte za stav uzlov,
Kubernetesu, siete, registra a úložiska, ako aj za každý kolektor OpenTelemetry, ktorý spustíte.

**Riešenie problémov**

| Príznak | Kontrola |
|---|---|
| `azd provision` alebo inštalácia rozšírenia vyprší | Pravidlá odchádzajúcej komunikácie pre rozšírenie AKS a koncové body Microsoft Container Registry |
| `azd provision` zlyhá s chybou povolení | Potrebujete rolu Owner alebo rolu Contributor spolu s rolou Role Based Access Control Administrator. V opačnom prípade požiadajte správcu, aby [pripravil prostriedky manuálne](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Vyvolanie zlyhá s chybou autorizácie modelu | Rola je priradená k **hlavnému názvu** inštancie agenta a jej rozsah je obmedzený na **účet, v ktorom je model hostovaný**; počkajte, kým sa zmena prejaví |
| Zatiaľ sa nezobrazuje `instance_identity.principal_id` žiadna | Nasadenie ešte nie je dokončené. Počkajte a potom znova spustite `azd ai agent show --output json` a `azd ai agent doctor` |
| Foundry sa nedokáže pripojiť ku klastru | `foundry-router` má IP adresu nástroja na vyrovnávanie zaťaženia, prichádzajúce pravidlo jej zodpovedá a región nie je v zozname známych problémov |
| Nastavenie AKS nerozpoznáva `azd` | Nastavili ste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` v **tomto** shelli a vaše `microsoft.foundry` rozšírenie podporuje BYO AKS (oficiálna ukážka upozorňuje, že štandardný balík zatiaľ nemusí obsahovať ukážkovú funkciu) |
| `kubectl` zobrazuje nesprávny klaster alebo žiada o prihlásenie | `KUBECONFIG` odkazuje na súbor tejto lekcie **v tomto shelli**. Spustite `kubectl config current-context`, potom znova spustite `kubelogin convert-kubeconfig -l azurecli` znova |

Podrobnejšiu diagnostiku nájdete v oficiálnej
[príručke na riešenie problémov](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Informácie o kontrolných bránach vyhodnocovania žiadostí o začlenenie zmien, testoch typu smoke test a postupnom nasadzovaní verzií agentov nájdete v
[lekcii 13: CI/CD pre agentov](../lesson-13-agent-cicd/README.md).

Informácie o kontrolných bránach vyhodnocovania žiadostí o začlenenie zmien, testoch typu smoke test a postupnom nasadzovaní verzií agentov nájdete v
[lekcii 13: CI/CD pre agentov](../lesson-13-agent-cicd/README.md).

---

## 9. Odstránenie prostriedkov

Uzly AKS, register, úložisko a nasadenie modelu budú naďalej generovať náklady, kým ich neodstránite
. Po dokončení postupujte podľa schváleného procesu vo vašej organizácii, napríklad odstránením
skupiny prostriedkov, v ktorej sa nachádzajú prostriedky Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Ak ste klaster AKS vytvorili pre túto lekciu, odstráňte ho samostatne a odstráňte aj miestny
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

## Testovanie častí v režime offline

V koreňovom adresári úložiska spustite:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testy kontrolujú každú požiadavku pred nasadením (a overujú, že každá z nich môže zlyhať), správne zápisy vlastností Azure CLI aj
ARM REST, to, že sa v zostave nikdy nevypisujú ID prostriedkov, nemenné vlastnosti manifestu
(pripojenie k AKS, nasadenie kontajnera, žiadne `codeConfiguration`), ako aj to, že sa agent spustí a odpovedá
`/readiness` v rámci procesu. CI tiež spúšťa `azd ai agent doctor --local-only` nad manifestom.

---

## Praktické cvičenia

1. **Nájdite chybu.** Uložte výstup príkazu `az aks show` pre testovací klaster a spustite kontrolu pred nasadením.
   Opravte každú neúspešnú kontrolu alebo vysvetlite, prečo ju nemožno zmeniť v existujúcom klastri.
2. **Vyberte hostiteľa.** Pri výbere medzi (a) ukážkou na hackathone, (b) bankou, ktorej zásady vyžadujú, aby sa všetky výpočty vykonávali v rámci
   vlastného predplatného Kubernetes, a (c) tímom bez odborných znalostí Kubernetes, rozhodnite, či zvoliť hostovanie spravované službou Foundry alebo vlastný klaster AKS, a svoje rozhodnutie zdôvodnite.
   a svoje rozhodnutie zdôvodnite.
3. **Prečítajte si manifest.** V súbore `azure.yaml`nájdite riadok, ktorý určuje, kde sa agent spúšťa. Čo
   sa stane s tým istým `azure.yaml` ak ho odstránite?
4. **Zmapujte identity.** Pri každom kroku (načítanie obrazu, snímka relácie, volanie modelu, inštalácia rozšírenia
   Foundry)uveďte, ktorá identita ho vykonáva.
5. **Preveďte agenta z lekcie 4.** Čo treba zmeniť v súbore `azure.yaml` lekcie 4, aby sa agent nasadil
   v AKS, a ktoré funkcie z lekcie 4 by ste tým stratili?

---

## Zdroje

- [Hostovaný agent vo vlastnom klastri AKS (ukážka)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Rýchly štart: Nasadenie hostovaného agenta do AKS (ukážka)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Požiadavky a požiadavky na AKS (ukážka)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektúra a prostriedky (ukážka)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostupnosť a obmedzenia funkcií (ukážka)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurácia pravidiel siete a brány firewall pre BYO-AKS (ukážka)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Manuálna príprava prostriedkov na hostovaných agentov vo vlastnom klastri AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Riešenie problémov s hostovanými agentmi vo vlastnom klastri AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficiálna ukážka: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostovaní agenti v službe Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentácia služby Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->