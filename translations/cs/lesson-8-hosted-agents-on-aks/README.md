# Lekce 8: Hostovaní agenti ve vlastním clusteru AKS (Náhled)

V [Lekci 4](../lesson-4-agentdeployment/README.md) jste nasadili hostovaného agenta a Microsoft
Foundry ho spustilo za vás. V [Lekci 5](../lesson-5-hosted-agents-production/README.md) jste
se naučili, jak ho spravovat. Pro mnoho týmů je to správný okamžik skončit.

Některé organizace mají ještě jeden požadavek: **pracovní zátěže agentů musí běžet uvnitř
hranice Kubernetes, kterou již provozují**, s vlastní sítí, zásadami, monitorováním a
plánováním kapacity. Funkce Foundry **hostovaný agent ve vlastním clusteru AKS** nazývaná také
**přineste si vlastní AKS (BYO AKS)**, je určena právě pro tento případ. Váš agent běží v clusteru Azure
Kubernetes Service (AKS) který vlastníte, a **Foundry Agent Service zůstává místem, kde agenta
nasazujete, verzujete a vyvoláváte**.

> **Náhled.** Hostovaný agent ve vlastním clusteru AKS je ve **veřejném náhledu**. Platí
> [Doplňující podmínky použití pro náhledy Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> funkce se mohou změnit a vlastní ukázka Microsoftu je popsána jako *nikoli* jako
> produkční šablona. Funkce také vyžaduje předplatné a oblast, ve kterých je
> náhled povolený. Uzly AKS, nasazení modelu, registr kontejnerů, úložiště a telemetrie jsou zpoplatněny Azure.
> **vznikají poplatky za Azure**.

> **Co je v tomto úložišti ověřeno.** Nástroj pro předběžné kontroly, ukázkový agent,
> manifest a testy v této lekci jsou pokryty offline kontrolami CI, které nevyžadují účet Azure.
> Obraz kontejneru byl vytvořen lokálně: `/readiness` vrátil stav HTTP 200 a kontrola stavu Dockeru
> prošla. Pracovní postup hostovaný na GitHubu zatím neběžel. Kroky
> zřízení, nasazení a ověření clusteru vycházejí z Microsoft Learn a
> oficiální ukázky, ale tento kurz je **neprovedl od začátku do konce**: vyžadují předplatné s povoleným náhledem
> a zpoplatněné uzly AKS. Konkrétně `gpt-5.1` nasazení pomocí
> `FoundryChatClient` je volbou tohoto kurzu; oficiální ukázka používá `gpt-oss-120b`. Než začnete plánovat s využitím této funkce, ověřte si aktuální stav v článku
> [Dostupnost funkcí](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> .

## Cíle učení

Na konci této lekce budete umět:

- Rozhodnout, kdy hostovat agenta ve **vlastním clusteru AKS** místo hostování spravovaného službou Foundry.
- Vysvětlit, **kdo co spravuje** (Foundry, vy a Azure) a které **identity** se podílejí.
- Vyjmenovat omezení náhledu, **omezení** která ovlivní návrh ještě před zahájením vývoje.
- **Ověřit cluster AKS** podle zdokumentovaných požadavků pomocí spustitelného nástroje pro předběžnou kontrolu.
- Přečíst si `azure.yaml` který propojí projekt Foundry s clusterem a nasadí **kontejner**
  hostovaného agenta.
- Nasadit agenta, vyvolávat ho a monitorovat a vědět, které části musíte sledovat sami.

---

## Požadavky

1. Dokončili jste [Lekci 4](../lesson-4-agentdeployment/README.md) (a víte, co je hostovaný agent)
   a přečetli jste si [Lekci 5](../lesson-5-hosted-agents-production/README.md).
2. Předplatné Azure a oblast **s povoleným náhledem BYO AKS**. Aby služba Foundry mohla vytvořit
   podpůrné identity a přiřazení rolí, váš účet potřebuje roli **Owner**, nebo
   **Contributor** a také roli **Role Based Access Control Administrator**, v rámci předplatného.
   Správce je může předem zřídit ručně; viz
   [ruční příprava prostředků](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvóta pro nasazení `gpt-5.1` Global Standard a pro fond uzlů agenta AKS.
4. Místní nástroje: Azure CLI, **Azure Developer CLI (`azd`) verze 1.27.1 nebo novější**, Python 3.13,
   `kubectl` a Azure `kubelogin`.
5. Rozšíření používaná v náhledu:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

U offline částí této lekce (nástroje pro předběžnou kontrolu a testů) potřebujete jen
závislosti kurzu z kořenového adresáře úložiště (`python -m pip install -r requirements.txt`).

---

## 1. Proč hostovat agenty ve vlastním clusteru AKS?

Představte si to jako volbu, **kde bude umístěn výpočetní výkon**. Kód agenta, protokol Responses i
způsob volání agenta zůstávají stejné. Změní se pouze vlastník strojů, na kterých vše běží.

| Zvolte… | Kdy |
|---|---|
| **Hostování spravované službou Foundry** (Lekce 4 a 5) | Chcete co nejméně provozní práce. Microsoft provozuje infrastrukturu hostování. Jde o výchozí možnost s největším počtem funkcí. |
| **Váš vlastní cluster AKS** (tato lekce) | Zásady vyžadují, aby pracovní zátěže běžely v rámci vaší hranice Kubernetes; již máte zavedenou správu AKS, síť, monitorování a plánování kapacity; nebo potřebujete, aby síť, identity, úložiště a registr pro výpočetní prostředky agenta spravoval zákazník. |

Odpovědnost je **sdílená**:

| Spravuje Microsoft | Spravujete vy |
|---|---|
| Foundry Agent Service a jeho rozhraní API | Cluster AKS, fondy uzlů, verze Kubernetes a obrazy uzlů |
| Nasazení a aktualizace komponent Foundry nainstalovaných ve vašem clusteru | Virtuální sítě, DNS, trasy, brány firewall a privátní koncové body |
| Orchestrace agenta a směrování ověřených volání | Spravované identity, přiřazení rolí, úložiště a Azure Container Registry |
| Stav služby Foundry | Kód agenta, obrazy kontejnerů, kapacita clusteru a vaše vlastní monitorování |

> **Klíčový bod:** BYO AKS přesouvá **provozní správu** na vás. Pokud nikdo z vašeho týmu nechce aktualizovat obrazy
> uzlů a upravovat velikost fondů uzlů, zůstaňte u hostování spravovaného službou Foundry.

---

## 2. Jak to funguje

Foundry zůstává **vstupním bodem služby**. Agent běží jako úloha Kubernetes ve
vyhrazeném izolovaném fondu uzlů ve vašem clusteru. Komponenty nainstalované službou Foundry (rozšíření AKS)
převádějí nasazení agentů na prostředky Kubernetes a směrují k nim požadavky.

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

Odpovědnosti odděluje pět identit. Když víte, která je která, ušetříte si hodiny
ladění:

| Identita | Účel |
|---|---|
| **Vy (provozovatel)** | Vytváří konfiguraci hostování a nasazuje agenty. Běžící agent ji nepoužívá. |
| **Spravovaná identita hostování** | Foundry ji používá k instalaci a správě komponent Foundry ve vašem clusteru. |
| **Spravovaná identita úlohy** | Úlohy agentů ji používají k přístupu k úložišti snímků relací. |
| **Identita kubeletu AKS** | Ověřuje uzel při stahování obrazu agenta z Azure Container Registry. Kontejner agenta nestahuje svůj vlastní obraz. |
| **Identita instance agenta** | Identita samotného nasazeného agenta. Potřebuje přístup k vašemu **modelu**. |

Relace agentů se pozastavují a obnovují archivací domovského adresáře každé relace do
účtu úložiště **který vlastníte**. Jeho obsah spravuje Microsoft a může být změněn nebo odstraněn
bez upozornění. Považujte ho za stav platformy, nikoli za místo pro vlastní data.

Přečtěte si celý článek o [architektuře](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
s informacemi o síťových tocích, interním TLS a správě certifikátů.

---

## 3. Než začnete, ověřte omezení

Mnoho funkcí hostovaných agentů funguje u obou možností hostování stejně, ale ne všechny. Plánujte
s ohledem na tyto rozdíly (stav k prosincovému náhledu 2026; vždy znovu ověřte článek o
[dostupnosti funkcí](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**V náhledu nejsou podporovány:**

- **Nasazení ze zdrojového kódu.** Funkce z Lekce 4 `azure.yaml` používá `codeConfiguration`. V AKS musíte
  místo toho dodat **obraz kontejneru** a proto má tato lekce vlastní
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Přímé publikování do Microsoft 365 Copilot a Teams.
- Příkazy pro výpočetní prostředky relace a zpřístupněné porty relace.
- Správa Azure Policy pro odchozí provoz, snímky paměti při spuštění a privátní katalog dovedností.
- Prostředí **Microsoft Copilot**. je běhové prostředí pro agenty s prompty (viz
  [Lekci 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  proto se zde nepoužívá.

**Dostupné, ale s rozdíly:**

- Počet souběžných relací závisí na **kapacitě vašeho fondu uzlů**, nikoli na pevně stanoveném limitu platformy.
- Zásady odchozího síťového provozu jsou dostupné, s výjimkou hlaviček založených na tajných údajích.
- Terraform funguje jako **samostatný** Terraform, ale ne prostřednictvím `azd`.
- Registrů třetích stran (JFrog, Harbor) fungují prostřednictvím poskytovatele přihlašovacích údajů Kubernetes, kterého
  nainstalujete na uzlech.

**Známý problém:** V oblastech Japan West, Poland Central, Switzerland West, UK West a West Central US
provoz ze služby Foundry do vašeho clusteru používá **veřejnou** síť, a to i s vlastní virtuální
sítí.

---

## 4. Krok 1: Ověření clusteru

Cluster, který je téměř správně nastavený, selže pozdě a proces se protáhne. Náhled vyžaduje konkrétní nastavení, proto
je nejdřív zkontrolujte. Tato lekce obsahuje [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), malý nástroj, který
čte výstup příkazu `az aks show` a hlásí každý zdokumentovaný požadavek jako **PASS**, **FAIL**
nebo **WARN**.

| Oblast | Požadavek |
|---|---|
| Cluster | AKS **Standard** (nikoli Automatic), Kubernetes **1.31 nebo novější**, spravovaná identita (nikoli instanční objekt) |
| Síť | **Azure CNI Overlay** nebo **Azure CNI Pod Subnet**, se zapnutými **zásadami sítě** selžou kubenet a Azure CNI Node Subnet (Identity) |
| Vystavovatel OIDC | **a** Workload Identity **jsou zapnuté** Fond agentů |
| Vyhrazený | fond **User** na **Azure Linux** s alespoň jedním uzlem, obrazem uzlu **`KataVmIsolation`**, nebo novějším a štítkem `AKSAzureLinux-V3katagen2-202608.14.0` Stav `agents.ai.azure.com/sandbox-node=true` |
| Cluster | i fond agentů hlásí **Oblast** Cluster je ve `Succeeded` |
| stejné oblasti | jako účet Foundry, ve stejném předplatném **Spusťte jej proti svému clusteru** v režimu pouze pro čtení; volá pouze |

Nebo jej spusťte nad uloženým výstupem, zcela bez přístupu k Azure: (Takto vypadá cluster s několika chybami `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

toto je syntetický příklad

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Návratový kód je (pokud nedojde k žádnému selhání,):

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

pokud požadavek selže a `0` pokud cluster `1` nelze přečíst; nástroj tak můžete použít v kanálu. Nikdy nevypisuje ID předplatného ani prostředků. `2` Úspěšný výsledek je nutnou, nikoli postačující podmínkou
Nástroj nekontroluje síťová a

> **pravidla brány firewall, oprávnění, kvótu ani povolení náhledu..** Nemáte kompatibilní cluster? Oficiální úložiště ukázek
> obsahuje

skript, který jej vytvoří
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
Azure CNI Overlay, OIDC, Workload Identity `provision_aks` a fond sandboxu Kata (. Spusťte jej jednou bez
a nejprve zkontrolujte plán; poté spusťte)nástroj pro předběžnou kontrolu nad výsledkem. `-Apply` 5. Krok 2: Naplánování sítě a oprávnění
Foundry se musí dostat ke clusteru a vaši agenti ke svým závislostem. Projděte si

---

## pravidla sítě a brány firewall

ještě před
[zřízením. Nejčastěji je důležité následující:](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**Příchozí provoz** Foundry se připojuje ke

- **službě v clusteru. U privátního.** provozu povolte TCP 443 z delegované podsítě Foundry `foundry-router` s podsítí o velikosti
  /27 nebo větší (delegované do `/27` jejího interního nástroje pro vyrovnávání zatížení. Pokud váš účet Foundry
  nepoužívá vložení do privátní virtuální sítě `Microsoft.App/environments`) a v níže uvedených oblastech se známým problémem
  Foundry místo toho používá (veřejný),
  nástroj pro vyrovnávání zatížení: povolte TCP 443 na jeho IP adresu ze **značky služby** v oblastech East US 2 a Sweden Central
  `AzureMachineLearning` a nedávejte (`AzureCloud` před něj proxy server ani firewall webových aplikací, který ukončuje TLS.)Odchozí provoz
  Povolte rozšíření AKS, Microsoft Container Registry, Microsoft Entra ID,
- **váš registr, úložiště snímků relací, telemetrii a koncové body Foundry. Nepoužívejte.** kontrolu TLS u řídicí roviny AKS, Microsoft Container Registry ani přihlášení Entra.
  Blokování těchto koncových bodů může způsobit vypršení časového limitu při zřizování nebo aktualizacích rozšíření
  zaseknuté
- **nasazení**, proto bývá často problém v bráně firewall.
  6. Krok 3: Prohlédnutí agenta a manifestu `azd provision` Ukázka je záměrně malá, aby

---

## hostování

bylo tématem lekce, nikoli samotný agent. **je běžný agent Microsoft Agent Framework obsluhovaný pomocí** , přesně jako v Lekci 4. Jediným doplňkem je jeden nástroj,

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** , který uvádí fakta o procesu obsluhujícím
`ResponsesHostServer`název hostitele, verzi Pythonu
`describe_runtime`a informaci, zda jsou k dispozici proměnné služby Kubernetes (. Pokyny modelu říkají, aby tyto informace uvedl.
a informaci, zda jsou k dispozici proměnné služby Kubernetes).
pouze to, co nástroj vrátí, takže agent nikdy *netvrdí* že běží v AKS, aniž by k tomu měl důkazy.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** sestaví image. Image hostovaného agenta musí naslouchat
na portu **8088** a odpovídat `/readiness`, stejně jako image v lekci 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** se používá BYO AKS. Důležité jsou tři části:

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

- `agentHosting.clusterResourceId` určuje `azd` ke kterému clusteru se má projekt Foundry připojit.
  Bez něj `azd` se toto propojení nevytvoří. (Pokud prostředek Foundry vytvoříte na webu
  Azure Portal a zvolíte **Connected AKS cluster**, portál propojení vytvoří a vy
  tento blok odstraníte.)
- `docker` pomocí `remoteBuild: true` nasadí **kontejner**. Neexistuje zde `codeConfiguration`,
  protože nasazení ze zdrojového kódu není v AKS podporováno.
- Nasazení modelu je `gpt-5.1`, což je standard kurzu. Oficiální ukázka Microsoftu používá
  `gpt-oss-120b` a kvůli tomu přechází na jiné klientské knihovny; tato ukázka používá stejné
  `FoundryChatClient` jako zbytek kurzu.

> **Poznámka.** Účet Foundry a cluster AKS musí být ve **stejné oblasti** a ve stejném
> předplatném. Nastavte `AZURE_LOCATION` na oblast clusteru.

---

## 7. Krok 4: Zřízení a nasazení

Tyto příkazy spusťte z adresáře `lesson-8-hosted-agents-on-aks`. Vytvářejí zpoplatněné prostředky. Nahraďte
zástupné hodnoty vlastními hodnotami a **nikdy je neukládejte do commitu**; `azd` ukládá hodnoty prostředí do
adresáře ignorovaného Gitem `.azure/` .

**1. Povolte verzi Preview v prostředí shellu, ve kterém se spouští `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Vytvořte prostředí a přiřaďte ho ke clusteru:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Zřiďte Foundry (účet, projekt, model a připojení AKS)a potom nasaďte agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Pokračujte, až JSON bude obsahovat `instance_identity.principal_id`. To je **instance agenta
identita** z kroku 2.

**4. Udělte agentovi přístup k modelu.** Rozšíření vám tuto roli nepřiřadí. Použijte
identitu **instance agenta** a nikoli identitu hostitele nebo úlohy; rozsah přiřazení nastavte na
účet Foundry, ve kterém je nasazení modelu umístěno:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Ověřte připravenost a komunikujte s agentem:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Druhá odpověď by měla obsahovat `ORCHID`, což ukazuje, že relace Foundry zachovala
konverzaci. `azd ai agent doctor` neověřuje volání modelu, takže skutečným testem je jeho vyvolání.
Šíření přiřazení rolí může trvat několik minut; pokud první volání selže s chybou
autorizace, chvíli počkejte a zkuste to znovu.

---

## 8. Krok 5: Ověření a provoz

Pomocí **příkazů pouze pro čtení** zjistěte, jak Foundry umístil agenta. Tyto prostředky spravuje Foundry,
proto si je jen prohlížejte a nic v nich neměňte.

Všechny tři nástroje Kubernetes (`az aks get-credentials`, `kubelogin` i `kubectl`) musí používat
stejný **soubor kubeconfig**. . Tato lekce používá vyhrazený soubor, aby příkazy nemohly změnit kontexty
ostatních clusterů, a nastavuje `KUBECONFIG` tak, aby ho všechny nástroje našly. Proměnná prostředí
platí jen pro aktuální shell, proto všechny tyto příkazy spusťte v jedné relaci.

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

V seznamu oborů názvů vyhledejte `foundry-system` a obor názvů svého projektu. Služba
`foundry-router` by měla mít IP adresu nástroje pro vyrovnávání zatížení (nikoli `<pending>`) a její pod by měl být
ve stavu `Ready`. Složka `.azure/` je ignorována Gitem, takže soubor kubeconfig neskončí v commitu.

Protokoly samotného agenta si přečtěte prostřednictvím Foundry pomocí ID relace vypsaného příkazem `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

V AKS má pozorovatelnost dvě vrstvy. Foundry zaznamenává **trasování volání na straně služby** do prostředku
Application Insights připojeného k vašemu projektu. **Za** stav uzlů,
Kubernetes, sítě, registru a úložiště i za případný kolektor OpenTelemetry, který provozujete, odpovídáte vy.

**Řešení problémů**

| Příznak | Kontrola |
|---|---|
| `azd provision` nebo instalace rozšíření vyprší | Pravidla odchozího provozu pro rozšíření AKS a koncové body Microsoft Container Registry |
| `azd provision` selže s chybou oprávnění | Potřebujete roli Owner nebo Contributor společně s rolí Role Based Access Control Administrator. Jinak požádejte správce, aby [připravil prostředky ručně](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Vyvolání selže kvůli chybě autorizace modelu | Role je přiřazena **instanci agenta** a její rozsah je nastaven na **účet hostující model**; Počkejte, než se změna projeví |
| Zatím není k dispozici `instance_identity.principal_id` IP adresa | Nasazení ještě nebylo dokončeno. Počkejte a znovu spusťte `azd ai agent show --output json` a `azd ai agent doctor` |
| Foundry se nemůže připojit ke clusteru | `foundry-router` má IP adresu nástroje pro vyrovnávání zatížení, příchozí pravidlo jí odpovídá a oblast není na seznamu známých problémů |
| Nastavení AKS není rozpoznáno příkazem `azd` | Nastavili jste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` v **tomto** shellu a vaše `microsoft.foundry` rozšíření podporuje BYO AKS (oficiální ukázka upozorňuje, že standardní balíček zatím nemusí obsahovat funkci ve verzi Preview) |
| `kubectl` zobrazuje nesprávný cluster nebo vás vyzývá k přihlášení | `KUBECONFIG` odkazuje na soubor lekce **v tomto shellu**. Spusťte `kubectl config current-context`, potom spusťte `kubelogin convert-kubeconfig -l azurecli` znovu |

Podrobnější diagnostiku najdete v oficiální
[příručce k řešení problémů](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Informace o vyhodnocovacích branách pro žádosti o začlenění změn, testech funkčnosti a postupném nasazování verzí agentů najdete v
[lekci 13: CI//CD pro agenty](../lesson-13-agent-cicd/README.md).

Informace o vyhodnocovacích branách pro žádosti o začlenění změn, testech funkčnosti a postupném nasazování verzí agentů najdete v
[lekci 13: CI//CD pro agenty](../lesson-13-agent-cicd/README.md).

---

## 9. Úklid

Uzly AKS, registr, úložiště a nasazení modelu budou dál generovat náklady, dokud je neodstraníte
. Po dokončení postupujte podle schváleného procesu své organizace, například odstraňte
skupinu prostředků obsahující prostředky Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Pokud jste cluster AKS vytvořili pro tuto lekci, odstraňte ho samostatně a odeberte místní soubor
kubeconfig, aby nezůstaly žádné přihlašovací údaje ke clusteru. Neodstraňujte prostředky, které nevlastníte.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testování částí bez připojení

Z kořenového adresáře úložiště spusťte:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testy ověřují všechny požadavky předběžné kontroly (a také to, že každá z nich může selhat), pravopis vlastností Azure CLI i
ARM REST, že sestava nikdy nevypisuje ID prostředků, invarianty manifestu
(propojení s AKS, nasazení kontejneru, žádné `codeConfiguration`)a spuštění agenta i získání jeho odpovědi
`/readiness` v rámci procesu. CI také spouští `azd ai agent doctor --local-only` nad manifestem.

---

## Praktická cvičení

1. **Najděte chybu.** Uložte výstup příkazu `az aks show` pro testovací cluster a spusťte předběžnou kontrolu.
   Opravte každou neúspěšnou kontrolu, nebo vysvětlete, proč ji nelze změnit v existujícím clusteru.
2. **Vyberte prostředí pro hostování.** Pro (a) ukázku na hackathonu, (b) banku, jejíž zásady vyžadují veškeré výpočetní prostředky v rámci
   Kubernetes v jejím vlastním předplatném, a (c) tým bez odborných znalostí Kubernetes rozhodněte, zda zvolit
   hostování spravované službou Foundry, nebo vlastní cluster AKS, a své rozhodnutí zdůvodněte.
3. **Prozkoumejte manifest.** V souboru `azure.yaml`najděte řádek, který určuje, kde agent poběží. Co se
   stane se stejným `azure.yaml` po jeho odstranění?
4. **Zmapujte identity.** U každého kroku (stažení image, snímek relace, volání modelu, instalace rozšíření
   Foundry)určete, která identita ho provádí.
5. **Převeďte agenta z lekce 4.** Co musíte v lekci 4 změnit, abyste `azure.yaml` nasadili
   jejího agenta v AKS, a o které funkce lekce 4 byste přišli?

---

## Zdroje

- [Hostovaný agent ve vlastním clusteru AKS (verze Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Rychlý start: Nasazení hostovaného agenta do AKS (verze Preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Předpoklady a požadavky na AKS (verze Preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektura a prostředky (verze Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostupnost a omezení funkcí (verze Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurace síťových pravidel a pravidel brány firewall pro BYO-AKS (verze Preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ruční příprava prostředků pro hostované agenty ve vlastním clusteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Řešení problémů s hostovanými agenty ve vlastním clusteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficiální ukázka: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostovaní agenti ve službě Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentace ke službě Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->