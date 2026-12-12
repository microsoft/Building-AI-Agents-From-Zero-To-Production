# Lekce 8: Hostovaní agenti ve vlastním clusteru AKS (Náhled)

V [Lekci 4](../lesson-4-agentdeployment/README.md) jste nasadili hostovaného agenta a Microsoft
Foundry ho spustilo za vás. V [Lekci 5](../lesson-5-hosted-agents-production/README.md) jste se
naučili, jak ho spravovat. Pro mnoho týmů je to správný bod, kde skončit.

Některé organizace mají ještě jeden požadavek: **úlohy agentů musí běžet v rámci
hranice Kubernetes, kterou již spravují**, s vlastními sítěmi, zásadami, monitorováním a
plánováním kapacity. Funkce Foundry **hostovaný agent ve vlastním clusteru AKS** nazývaná také
**přineste si vlastní AKS (BYO AKS)**, je určena právě pro tento případ. Agent běží v clusteru
Azure Kubernetes Service (AKS) který vlastníte, a **Foundry Agent Service zůstává místem, kde
agenta nasazujete, verzujete a vyvoláváte**.

> **Náhled.** Hostovaný agent ve vlastním clusteru AKS je ve fázi **veřejného náhledu**. Platí
> [Doplňující podmínky použití pro náhledy Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> sada funkcí se může změnit a vlastní ukázka Microsoftu je označena jako *nikoli* šablona
> připravená pro produkční prostředí. Potřebujete také předplatné a oblast, ve kterých je povolen
> náhled. Uzly AKS, nasazení modelu, registr kontejnerů, úložiště a telemetrie jsou zpoplatněny
> **podle sazeb Azure**.

> **Co je v tomto úložišti ověřeno.** Nástroj předběžné kontroly, ukázkový agent,
> manifest a testy v této lekci jsou pokryty offline kontrolami CI, které nevyžadují účet Azure.
> byl sestaven lokálně: `/readiness` vrátil stav HTTP 200 a kontrola stavu Dockeru
> prošla. Pracovní postup hostovaný na GitHubu zatím neběžel. Kroky
> zřizování, nasazení a ověřování clusteru vycházejí z Microsoft Learn a
> oficiální ukázky, ale tento kurz je **neprovedl od začátku do konce**: vyžadují předplatné s povoleným náhledem a
> zpoplatněné uzly AKS. Konkrétně, `gpt-5.1` nasazení pomocí
> `FoundryChatClient` je volbou tohoto kurzu; oficiální ukázka používá `gpt-oss-120b`. Před plánováním funkcí si ověřte
> [článek o dostupnosti funkcí](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> a zjistěte aktuální stav.

## Cíle výuky

Na konci této lekce budete umět:

- Rozhodnout, kdy hostovat agenta ve **vlastním clusteru AKS** namísto hostování spravovaného službou Foundry.
- Vysvětlit, **kdo co spravuje** (Foundry, vy a Azure) a které **identity** jsou zapojeny.
- Vyjmenovat omezení **náhledu** která ovlivňují návrh ještě před jeho sestavením.
- **Ověřit cluster AKS** podle zdokumentovaných požadavků pomocí spustitelného nástroje předběžné kontroly.
- Prostudovat `azure.yaml` který propojí projekt Foundry s clusterem a nasadí **kontejnerového**
  hostovaného agenta.
- Nasadit, vyvolat a monitorovat agenta a vědět, které části musíte monitorovat sami.

---

## Požadavky

1. Absolvovali jste [Lekci 4](../lesson-4-agentdeployment/README.md) (a víte, co je hostovaný agent)
   a přečetli jste si [Lekci 5](../lesson-5-hosted-agents-production/README.md).
2. Předplatné a oblast Azure **s povoleným náhledem BYO AKS**. Aby mohla služba Foundry vytvořit
   podpůrné identity a přiřazení rolí, váš účet potřebuje oprávnění **Owner**, nebo
   **Contributor** a také **Role Based Access Control Administrator**, pro předplatné.
   Správce je může předem zřídit ručně; viz
   [ruční příprava prostředků](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvóta pro nasazení `gpt-5.1` Global Standard a pro fond uzlů agenta AKS.
4. Místní nástroje: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 nebo novější**, Python 3.13,
   `kubectl` a Azure `kubelogin`.
5. Rozšíření používaná v náhledu:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Pro offline části této lekce (nástroj předběžné kontroly a testy) potřebujete pouze
závislosti kurzu z kořenového adresáře úložiště (`python -m pip install -r requirements.txt`).

---

## 1. Proč hostovat agenty ve vlastním clusteru AKS?

Představte si, že vybíráte, **kde bude výpočet probíhat**. Kód agenta, protokol Responses a
způsob volání agenta zůstávají stejné. Mění se pouze vlastník počítačů, na kterých běží.

| Zvolte... | Kdy |
|---|---|
| **Hostování spravované službou Foundry** (Lekce 4 a 5) | Chcete co nejméně provozní práce. Microsoft provozuje hostitelskou infrastrukturu. Toto je výchozí možnost a nabízí nejvíce funkcí. |
| **Vlastní cluster AKS** (tato lekce) | Zásady vyžadují, aby úlohy běžely v rámci vaší hranice Kubernetes; již máte zavedenou správu AKS, sítě, monitorování a plánování kapacity; nebo potřebujete pro výpočetní prostředky agenta síť, identity, úložiště a registr spravované zákazníkem. |

Odpovědnost je **sdílená**:

| Spravuje Microsoft | Spravujete vy |
|---|---|
| Foundry Agent Service a její rozhraní API | Cluster AKS, fondy uzlů, verze Kubernetes a obrazy uzlů |
| Nasazování a aktualizace komponent Foundry instalovaných ve vašem clusteru | Virtuální sítě, DNS, trasy, brány firewall a privátní koncové body |
| Orchestrace agentů a směrování ověřených volání | Spravované identity, přiřazení rolí, úložiště a Azure Container Registry |
| Stav služby Foundry | Kód agenta, obrazy kontejnerů, kapacita clusteru a vlastní monitorování |

> **Klíčový bod:** BYO AKS přesouvá **provozní správu** na vás. Pokud nikdo ve vašem týmu nechce aktualizovat obrazy
> uzlů a upravovat velikost fondů uzlů, zůstaňte u hostování spravovaného službou Foundry.

---

## 2. Jak to funguje

Foundry zůstává **vstupním bodem služby**. Agent běží jako úloha Kubernetes v
vyhrazeném izolovaném fondu uzlů ve vašem clusteru. Komponenty instalované službou Foundry (rozšíření AKS)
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

Pět identit odděluje jednotlivé odpovědnosti. Když víte, která je která, ušetří vám to hodiny
ladění:

| Identita | Účel |
|---|---|
| **Vy (provozovatel)** | Vytváří konfiguraci hostování a nasazuje agenty. Běžící agent ji nepoužívá. |
| **Spravovaná identita hostování** | Foundry ji používá k instalaci a správě komponent Foundry ve vašem clusteru. |
| **Spravovaná identita úlohy** | Úlohy agentů ji používají pro přístup k úložišti snímků relací. |
| **Identita kubeletu AKS** | Ověřuje uzel při stahování obrazu agenta z Azure Container Registry. Kontejner agenta si vlastní obraz nestahuje. |
| **Identita instance agenta** | Identita samotného nasazeného agenta. Potřebuje přístup k vašemu **modelu**. |

Relace agentů se pozastavují a obnovují archivováním domovského adresáře každé relace do
účtu úložiště **který vlastníte**. Microsoft spravuje jeho obsah, který může být změněn nebo odstraněn
bez předchozího upozornění. Považujte jej za stav platformy, nikoli za místo pro vlastní data.

Přečtěte si celý [článek o architektuře](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
s popisem síťových toků, interního TLS a správy certifikátů.

---

## 3. Než začnete, ověřte omezení

Mnoho funkcí hostovaných agentů funguje u obou možností hostování stejně, ale ne všechny. Plánujte
s ohledem na tyto rozdíly (stav k náhledu z prosince 2026; vždy znovu ověřte
[článek o dostupnosti funkcí](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**V náhledu nejsou podporovány:**

- **Nasazování ze zdrojového kódu.** používá se v Lekci 4 `azure.yaml` a `codeConfiguration`. V AKS
  musíte zadat **obraz kontejneru** místo toho, proto má tato lekce vlastní
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Přímé publikování do Microsoft 365 Copilot a Teams.
- Příkazy výpočetních relací a zpřístupněné porty relací.
- Správa pomocí Azure Policy pro odchozí provoz, snímky paměti při spuštění a privátní katalog dovedností.
- Rozhraní **Microsoft Copilot**. Je to běhové prostředí pro agenty s výzvami (viz
  [Lekce 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  takže se ho tato lekce netýká.

**K dispozici, ale s rozdíly:**

- Počet souběžných relací závisí na **kapacitě vašeho fondu uzlů**, nikoli na pevném limitu platformy.
- Zásady odchozího síťového provozu jsou k dispozici, s výjimkou hlaviček založených na tajných kódech.
- Terraform funguje jako **samostatný** Terraform, nikoli však prostřednictvím `azd`.
- Registrů třetích stran (JFrog, Harbor) fungují prostřednictvím poskytovatele přihlašovacích údajů Kubernetes, kterého
  nainstalujete na uzly.

**Známý problém:** V oblastech Japan West, Poland Central, Switzerland West, UK West a West Central US
provoz ze služby Foundry do vašeho clusteru používá **veřejnou** síť, a to i s vlastní virtuální
sítí.

---

## 4. Krok 1: Ověřte cluster

Cluster, který je téměř správně nakonfigurovaný, selže až pozdě a jeho oprava trvá dlouho. Náhled vyžaduje konkrétní nastavení, proto je
nejprve ověřte. Tato lekce obsahuje [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), malý nástroj, který
čte výstup příkazu `az aks show` a hlásí stav každého zdokumentovaného požadavku jako **PASS**, **FAIL**
nebo **WARN**.

| Oblast | Požadavek |
|---|---|
| Cluster | AKS **Standard** (nikoli Automatic), Kubernetes **1.31 nebo novější**, spravovaná identita (nikoli instanční objekt) |
| Sítě | **Azure CNI Overlay** nebo **Azure CNI Pod Subnet**, se zapnutými **zásadami sítě** kubenet a Azure CNI Node Subnet nevyhovují (kubenet a Azure CNI Node Subnet nevyhovují) |
| Identita | **vystavovatel OIDC** a **Workload Identity** zapnuté |
| Fond agentů | Vyhrazený fond **User** systémů v **Azure Linux** s **`KataVmIsolation`**, alespoň jedním uzlem, obrazem uzlu `AKSAzureLinux-V3katagen2-202608.14.0` nebo novějším a štítkem `agents.ai.azure.com/sandbox-node=true` |
| Stav | Cluster **i** fond agentů uvádějí `Succeeded` |
| Oblast | Cluster se nachází ve **stejné oblasti** jako účet Foundry, ve stejném předplatném |

Spusťte nástroj pro svůj cluster (pouze pro čtení, volá pouze `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Nebo jej spusťte nad uloženým výstupem, zcela bez přístupu k Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Takto vypadá cluster s několika chybami (jde o syntetický příklad):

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

Návratový kód je `0` když žádná kontrola neselže, `1` když některý požadavek selže, a `2` když cluster
nelze přečíst, takže nástroj můžete použít v kanálu. Nikdy nevypisuje ID předplatných ani prostředků.

> **Úspěšný výsledek je nutný, ale nestačí.** Nástroj nekontroluje sítě ani
> pravidla brány firewall, oprávnění, kvóty ani povolení náhledu.

Nemáte kompatibilní cluster? Oficiální ukázkové úložiště
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
obsahuje `provision_aks` skript, který jeden vytvoří (Azure CNI Overlay, OIDC, Workload Identity
a fond sandboxu Kata). Spusťte jej jednou bez `-Apply` a nejprve zkontrolujte plán, potom spusťte
předběžnou kontrolu vytvořeného clusteru.

---

## 5. Krok 2: Naplánujte sítě a oprávnění

Foundry musí mít přístup ke clusteru a vaši agenti musí mít přístup ke svým závislostem. Projděte si
[pravidla sítě a brány firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ještě před** zřizováním. Nejčastěji důležité body:

- **Příchozí provoz.** Foundry se připojuje ke `foundry-router` službě v clusteru. Při použití privátního
  síťového připojení povolte TCP 443 z delegované podsítě Foundry (s `/27` velikostí alespoň
  delegované na `Microsoft.App/environments`) její interní nástroj pro vyrovnávání zatížení. Pokud váš účet Foundry
  nepoužívá vkládání do privátní virtuální sítě (a nachází se v níže uvedených oblastech se známým problémem,),
  Foundry místo toho používá **veřejný** nástroj pro vyrovnávání zatížení: povolte TCP 443 k jeho IP adrese ze
  `AzureMachineLearning` značky služby (`AzureCloud` v oblastech East US 2 a Sweden Central)a před něj
  neumísťujte proxy ani bránu firewall webových aplikací, která ukončuje TLS.
- **Odchozí provoz.** Povolte rozšíření AKS, Microsoft Container Registry, Microsoft Entra ID,
  váš registr, úložiště snímků relací, telemetrii a koncové body Foundry. Neprovádějte
  kontrolu TLS u řídicí roviny AKS, Microsoft Container Registry ani přihlašování Entra.
- **Blokování těchto koncových bodů může způsobit vypršení časového limitu při zřizování nebo aktualizaci rozšíření,**, takže
  uváznutý `azd provision` proces často signalizuje problém s bránou firewall.

---

## 6. Krok 3: Prohlédněte si agenta a manifest

Ukázka je záměrně malá, aby **hostování** bylo tématem lekce, nikoli samotný agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je běžný agent Microsoft Agent Framework, kterého obsluhuje
`ResponsesHostServer`, přesně jako v Lekci 4. Jediným doplňkem je jeden nástroj,
`describe_runtime`, který poskytuje informace o procesu odpovídajícím na (název hostitele, verzi Pythonu
a o tom, zda jsou k dispozici proměnné služby Kubernetes). Pokyny modelu říkají, aby tyto informace oznámil
pouze to, co nástroj vrátí, takže agent nikdy *netvrdí* že běží v AKS bez důkazů.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** sestaví image. Image hostovaného agenta musí naslouchat
na portu **8088** a odpovídat na `/readiness`, stejně jako v lekci 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** zde přichází na řadu BYO AKS. Důležité jsou tři části:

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
  Bez něj `azd` toto připojení nevytvoří. (Pokud prostředek Foundry vytvoříte na
  portálu Azure a zvolíte **Connected AKS cluster**, portál vytvoří připojení a vy
  tento blok odeberete.)
- `docker` s `remoteBuild: true` nasadí **kontejner**. Neexistuje `codeConfiguration`,
  protože nasazení ze zdrojového kódu není v AKS podporováno.
- Nasazení modelu je `gpt-5.1`, což je standard kurzu. Oficiální ukázka Microsoftu používá
  `gpt-oss-120b` a kvůli tomu přepíná klientské knihovny; tato ukázka zachovává stejné
  `FoundryChatClient` jako ve zbytku kurzu.

> **Poznámka.** Účet Foundry a cluster AKS musí být ve **stejném regionu** a stejném
> předplatném. Nastavte `AZURE_LOCATION` na region clusteru.

---

## 7. Krok 4: Zřízení a nasazení

Spusťte tyto příkazy z `lesson-8-hosted-agents-on-aks`. Vytvářejí zpoplatněné prostředky. Nahraďte
zástupné hodnoty vlastními hodnotami a **nikdy je neukládejte do commitu**; `azd` ukládá hodnoty prostředí do
složky ignorované Gitem `.azure/` .

**1. Povolte preview v shellu, ve kterém běží `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Vytvořte prostředí a nasměrujte ho na svůj cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Zřiďte Foundry (účet, projekt, model a připojení AKS), poté nasaďte agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Pokračujte, až JSON bude obsahovat `instance_identity.principal_id`. To je **instance agenta
identity** z kroku 2.

**4. Udělte agentovi přístup k modelu.** Rozšíření vám tuto roli nepřiřadí. Použijte
hlavní účet **instance agenta** a nikoli identitu hostitele nebo úlohy, a nastavte rozsah na
účet Foundry, který hostí nasazení modelu:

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
konverzaci. `azd ai agent doctor` netestuje volání modelu, takže skutečným testem je invoke.
Přiřazení rolí se může šířit několik minut; pokud první volání selže s chybou
autorizace, počkejte a zkuste to znovu.

---

## 8. Krok 5: Ověření a provoz

Používejte **jen pro čtení** příkazy, abyste zjistili, jak Foundry umístil agenta. Tyto
prostředky spravuje Foundry, proto se dívejte, ale nic neměňte.

Tři nástroje Kubernetes (`az aks get-credentials`, `kubelogin` a `kubectl`) musí všechny používat
stejný **soubor kubeconfig**. Tato lekce používá vyhrazený soubor, aby příkazy nemohly měnit
kontexty ostatních clusterů, a nastavuje `KUBECONFIG` tak, aby ho každý nástroj našel. Proměnná prostředí
platí pouze pro aktuální shell, proto všechny tyto příkazy spusťte v jedné relaci.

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

V seznamu jmenných prostorů hledejte `foundry-system` a jmenný prostor vašeho projektu. Služba
`foundry-router` by měla mít IP adresu nástroje pro vyrovnávání zatížení (nikoli `<pending>`) a její pod by měl
být `Ready`. Složka `.azure/` je ignorována Gitem, takže kubeconfig neskončí v commitu.

Protokoly samotného agenta čtěte přes Foundry pomocí ID relace vypsaného příkazem `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

V AKS má observabilita dvě vrstvy. Foundry zaznamenává **trasování volání na straně služby** do prostředku
Application Insights připojeného k vašemu projektu. **Vy** odpovídáte za uzly,
Kubernetes, síť, registr a úložiště a také za každý kolektor OpenTelemetry, který spustíte.

**Řešení problémů**

| Příznak | Kontrola |
|---|---|
| `azd provision` nebo instalace rozšíření vyprší časový limit | Odchozí pravidla pro rozšíření AKS a koncové body Microsoft Container Registry |
| `azd provision` selže s chybou oprávnění | Je potřeba role Owner nebo Contributor spolu s rolí Role Based Access Control Administrator. Jinak požádejte správce, aby [připravil prostředky ručně](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Volání selže s chybou autorizace modelu | Role je přiřazena **hlavnímu účtu instance agenta** a její rozsah je nastaven na **účet hostující model**; počkejte na propagaci |
| Zatím není `instance_identity.principal_id` k dispozici | Nasazení ještě nebylo dokončeno. Počkejte a znovu spusťte `azd ai agent show --output json` a `azd ai agent doctor` |
| Foundry se nemůže připojit ke clusteru | `foundry-router` má IP adresu nástroje pro vyrovnávání zatížení, příchozí pravidlo jí odpovídá a region není na seznamu známých problémů |
| Nastavení AKS nerozpoznává `azd` | Nastavili jste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` v **tomto** shellu a vaše `microsoft.foundry` rozšíření podporuje BYO AKS ((oficiální ukázka uvádí, že standardní balíček zatím nemusí obsahovat možnost preview)) |
| `kubectl` zobrazuje nesprávný cluster nebo vás žádá o přihlášení | `KUBECONFIG` ukazuje na soubor této lekce **v tomto shellu**. Spusťte `kubectl config current-context`, poté spusťte `kubelogin convert-kubeconfig -l azurecli` znovu |

Viz oficiální
[průvodce řešením problémů](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
pro podrobnější diagnostiku.

Informace o branách hodnocení pull requestů, smoke testech a postupném povyšování verzí agentů najdete v
[Lekce 13: CI/CD pro agenty](../lesson-13-agent-cicd/README.md).

Informace o branách hodnocení pull requestů, smoke testech a postupném povyšování verzí agentů najdete v
[Lekce 13: CI/CD pro agenty](../lesson-13-agent-cicd/README.md).

---

## 9. Vyčištění

Uzly AKS, registr, úložiště a nasazení modelu budou nadále generovat náklady, dokud je
nesmažete. Až skončíte, postupujte podle schváleného procesu vaší organizace, například smažte
skupinu prostředků, která obsahuje prostředky Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Cluster AKS smažte samostatně, pokud jste ho vytvořili pro tuto lekci, a odeberte místní
kubeconfig, aby nezůstaly žádné přihlašovací údaje ke clusteru. Nemažte prostředky, které nevlastníte.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testování offline částí

Z kořenového adresáře úložiště:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testy ověřují všechny požadavky předběžné kontroly (a že každá z nich může selhat), zápisy vlastností Azure CLI i
ARM REST, že sestava nikdy nevypisuje ID prostředků, invarianty manifestu
(připojí AKS, nasadí kontejner, žádné `codeConfiguration`)a že se agent spustí a odpoví
`/readiness` v procesu. CI také spouští `azd ai agent doctor --local-only` nad manifestem.

---

## Praktická cvičení

1. **Najděte chybu.** Uložte výstup příkazu `az aks show` pro testovací cluster a spusťte předběžnou kontrolu.
   Opravte každou neúspěšnou kontrolu nebo vysvětlete, proč ji na existujícím clusteru nemůžete změnit.
2. **Vyberte hostitele.** Pro (a) například při ukázce na hackathonu, (b) banku, jejíž zásady vyžadují, aby veškeré výpočty probíhaly uvnitř
   vlastního předplatného Kubernetes, a (c) tým bez odborných znalostí Kubernetes, rozhodněte mezi
   hostováním spravovaným Foundry a vlastním clusterem AKS a své rozhodnutí zdůvodněte.
3. **Prozkoumejte manifest.** V `azure.yaml`, najděte řádek, který určuje, kde agent běží. Co
   se stane se stejným `azure.yaml` pokud ho odstraníte?
4. **Zmapujte identity.** Pro každý krok (stažení image, snímek relace, volání modelu, instalace rozšíření
   Foundry)určete identitu, která ho provádí.
5. **Převeďte agenta z lekce 4.** Co musíte změnit v souboru `azure.yaml` lekce 4, abyste nasadili
   jeho agenta v AKS a o které funkce lekce 4 byste přišli?

---

## Zdroje

- [Hostovaný agent ve vlastním clusteru AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Rychlý start: Nasazení hostovaného agenta do AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Požadavky a předpoklady AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektura a prostředky (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostupnost funkcí a omezení (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurace síťových a firewallových pravidel pro BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ruční příprava prostředků pro hostované agenty ve vlastním clusteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Řešení problémů s hostovanými agenty ve vlastním clusteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficiální ukázka: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostovaní agenti ve Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentace služby Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->