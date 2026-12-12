# 8. lecke: Hosztolt ügynökök saját AKS-fürtön (Előzetes verzió)

A [4. leckében](../lesson-4-agentdeployment/README.md) hosztolt ügynököt telepítettél, a Microsoft pedig
A Foundry futtatta neked. Az [5. leckében](../lesson-5-hosted-agents-production/README.md) megtanultad
a felügyeletét. Sok csapat számára itt érdemes megállni.

Egyes szervezeteknek van még egy követelményük: **az ügynök-munkaterheléseknek a már általuk üzemeltetett
Kubernetes-környezeten belül kell futniuk**, saját hálózatkezeléssel, szabályzatokkal, monitorozással és
kapacitástervezéssel. A Foundry **hosztolt ügynök saját AKS-fürtön** funkciója, más néven
**saját AKS használata (BYO AKS)**, erre az esetre készült. Az ügynök egy általad birtokolt Azure
Kubernetes Service- (- (AKS-)) fürtön fut, a **Foundry Agent Service pedig továbbra is az a hely, ahol
telepíted, verziózod és meghívod**.

> **Előzetes verzió.** A hosztolt ügynök saját AKS-fürtön funkció **nyilvános előzetes verzióban**. A
> [Microsoft Azure előzetes verzióira vonatkozó kiegészítő használati feltételek](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> érvényesek, a funkciókészlet változhat, és maga a Microsoft is úgy írja le a mintát, mint ami *nem* egy
> éles környezetre kész sablon. A funkció használatához az előzetes verzióhoz engedélyezett előfizetésre és régióra is szükség van. Az AKS-csomópontok, a modelltelepítés, a tárolóregisztrációs adatbázis, a tárhely és a telemetria mind
> Azure-díjakat vonnak maguk után
> **Azure-díjakat von maga után**.

> **Amit ez a tárház ellenőriz.** Az előzetes ellenőrző eszközre, a mintául szolgáló ügynökre, a
> jegyzékfájlra és az ebben a leckében található tesztekre Azure-fiók nélkül, offline CI-ellenőrzések vonatkoznak.
> A tárolólemezkép helyben készült: `/readiness` 200-as HTTP-választ adott, és a Docker állapotellenőrzése
> sikeres volt. A GitHub által hosztolt munkafolyamat még nem futott le. A
> kiépítési, telepítési és fürtellenőrzési lépések a Microsoft Learn és a
> hivatalos minta útmutatását követik, de ez a kurzus **nem futtatta le őket teljes egészében**: ezekhez előzetes verzióra engedélyezett
> előfizetés és díjköteles AKS-csomópontok szükségesek. Különösen a `gpt-5.1` a következővel végzett telepítés
> `FoundryChatClient` a kurzus választása; a hivatalos minta a következőt használja: `gpt-oss-120b`. A funkció köré tervezés előtt ellenőrizd a
> [funkciók elérhetőségéről szóló cikket](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> az aktuális állapotért.

## Tanulási célok

A lecke végére képes leszel a következőkre:

- Eldönteni, mikor érdemes ügynököt hosztolni **a saját AKS-fürtödön** a Foundry által felügyelt hosztolás helyett.
- Elmagyarázni, **ki mit üzemeltet** (a Foundry, te és az Azure közül,) és hogy mely **identitások** érintettek.
- Felsorolni az előzetes verzió **korlátozásait,** amelyekre már az építés előtt tekintettel kell lenned a tervezésnél.
- **Ellenőrizni egy AKS-fürtöt** a dokumentált követelmények alapján, futtatható előzetes ellenőrző eszközzel.
- Elolvasni egy `azure.yaml` fájlt, amely összekapcsol egy Foundry-projektet egy fürttel, és telepít egy **tárolóban futó**
  hosztolt ügynököt.
- Telepíteni, meghívni és monitorozni az ügynököt, és tudni, mely részek monitorozása a te feladatod.

---

## Előfeltételek

1. Elvégezted a [4. leckét](../lesson-4-agentdeployment/README.md) (és tudod, mi az a hosztolt ügynök,)
   valamint elolvastad az [5. leckét](../lesson-5-hosted-agents-production/README.md).
2. Egy Azure-előfizetés és régió, **amelyben engedélyezett a BYO AKS előzetes verziója**. Ahhoz, hogy a Foundry létrehozhassa
   az azt támogató identitásokat és szerepkör-hozzárendeléseket, a fiókodnak legalább a következők egyikével kell rendelkeznie: **Owner**, vagy
   **Contributor** valamint **Role Based Access Control Administrator**, szerepkör az előfizetésen.
   Ezeket egy rendszergazda előre is létrehozhatja; lásd az
   [erőforrások manuális előkészítését](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvóta egy `gpt-5.1` Global Standard üzembe helyezéshez és az AKS-ügynökcsomópont-készlethez.
4. Helyi eszközök: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1-es vagy újabb verziója**, Python 3.13,
   `kubectl` és az Azure `kubelogin`.
5. Az előzetes verzió által használt bővítmények:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

A lecke offline részeihez (az előzetes ellenőrző eszközhöz és a tesztekhez) csak a kurzus
tárház gyökérkönyvtárából származó függőségeire van szükséged (`python -m pip install -r requirements.txt`).

---

## 1. Miért hosztoljunk ügynököket saját AKS-fürtön?

Gondolj rá úgy, mint annak kiválasztására, **hogy hol fut a számítás**. Az ügynökkód, a Responses protokoll és
az ügynök meghívásának módja változatlan marad. Csak az alattuk lévő gépek üzemeltetője változik.

| Válassz... | Mikor |
|---|---|
| **a Foundry által felügyelt hosztolás** (a 4. és 5. lecke) | A lehető legkevesebb üzemeltetési munkát szeretnéd. A Microsoft üzemelteti a hosztolási infrastruktúrát. Ez az alapértelmezett megoldás, és ez kínálja a legtöbb funkciót. |
| **Saját AKS-fürt** (ez a lecke) | A szabályzat előírja, hogy a munkaterhelések a Kubernetes-környezeteden belül fussanak; már rendelkezel AKS-irányítási, hálózatkezelési, monitorozási és kapacitáskezelési gyakorlattal; vagy ügyfél által felügyelt hálózatkezelésre, identitásokra, tárhelyre és tárolóregisztrációs adatbázisra van szükséged az ügynök számítási erőforrásaihoz. |

A felelősség **megosztott**:

| A Microsoft kezeli | Te kezeled |
|---|---|
| a Foundry Agent Service-t és annak API-jait | az AKS-fürtöt, a csomópontkészleteket, a Kubernetes-verziókat és a csomópontlemezképeket |
| a fürtödbe telepített Foundry-összetevők üzembe helyezését és frissítését | a virtuális hálózatokat, a DNS-t, az útvonalakat, a tűzfalakat és a privát végpontokat |
| az ügynökök vezénylését és a hitelesített hívások irányítását | a felügyelt identitásokat, a szerepkör-hozzárendeléseket, a tárhelyet és az Azure Container Registryt |
| a Foundry szolgáltatás állapotát | az ügynökkódot, a tárolólemezképeket, a fürt kapacitását és a saját monitorozást |

> **Lényeges tudnivaló:** A BYO AKS az **üzemeltetési feladatokat** rád hárítja. Ha a csapatodból senki nem szeretné javítani a csomópontok
> lemezképeit és méretezni a csomópontkészleteket, maradj a Foundry által felügyelt hosztolásnál.

---

## 2. Hogyan működik?

A Foundry marad a **szolgáltatás belépési pontja**. Az ügynök a fürtödben, Kubernetes-munkaterhelésként fut egy
dedikált, elkülönített csomópontkészleten. A Foundry által telepített összetevők (egy AKS-bővítmény)
segítségével a telepített ügynököket Kubernetes-erőforrásokká alakítják, és hozzájuk irányítják a kéréseket.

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

Öt identitás választja el egymástól a felelősségi köröket. Ha tudod, melyik melyik, órákat takaríthatsz meg a
hibakeresés során:

| Identitás | Feladat |
|---|---|
| **Te (az üzemeltető)** | Létrehozza a hosztolási konfigurációt, és ügynököket telepít. A futó ügynök nem használja. |
| **Hosztolási felügyelt identitás** | A Foundry ezt használja a Foundry-összetevők fürtbe telepítéséhez és kezeléséhez. |
| **Munkaterhelés felügyelt identitása** | Az ügynök-munkaterhelések ezt használják a munkamenet-pillanatképek tárhelyének eléréséhez. |
| **AKS kubelet-identitás** | Hitelesíti a csomópontot, amikor az lekéri az ügynök lemezképét az Azure Container Registryből. Az ügynöktároló nem maga tölti le a saját lemezképét. |
| **Ügyny-példány identitása** | Magának a telepített ügynöknek az identitása. Hozzáférésre van szüksége a **modellhez**. |

Az ügynökmunkamenetek felfüggesztésekor és folytatásakor az adott munkamenet saját kezdőkönyvtára egy
tárfiókba **kerül archiválásra, amely**. a te tulajdonod. A Microsoft kezeli a tartalmát, amely megváltozhat vagy törölhető
előzetes értesítés nélkül. Kezeld platformállapotként, ne saját adataid tárolási helyeként.

Olvasd el a teljes [architektúráról szóló cikket](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
a hálózati adatfolyamokról, a belső TLS-ről és a tanúsítványkezelésről.

---

## 3. Építés előtt ellenőrizd a korlátozásokat

A hosztolt ügynökök számos funkciója ugyanúgy működik mindkét hosztolási lehetőségnél, de nem mindegyik. Tervezz
ezekkel a különbségekkel (a 2026. decemberi előzetes verzió állapota szerint; mindig ellenőrizd újra a
[funkciók elérhetőségéről szóló cikket](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Az előzetes verzióban nem támogatott:**

- **Telepítés forráskódból.** A 4. leckében szereplő `azure.yaml` a következőt használja: `codeConfiguration`. AKS-en
  neked kell megadnod egy **tárolólemezképet** helyette, ezért van ennek a leckének saját
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Közvetlen közzététel a Microsoft 365 Copilotban és a Teamsben.
- Munkamenet-számítási parancsok és közzétett munkamenet-portok.
- Azure Policy-irányítás a kimenő forgalomhoz, indítási memóriapillanatképek és a privát készségkatalógus.
- A **Microsoft Copilot-futtatókörnyezet**. egy futtatókörnyezet promptalapú ügynökökhöz (lásd az
  [5. leckét](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ezért itt nem alkalmazható.

**Elérhető, de eltérésekkel:**

- Az egyidejű munkamenetek száma **a csomópontkészlet kapacitásától**, függ, nem egy rögzített platformkorláttól.
- A kimenő hálózati forgalom szabályozása elérhető, kivéve a titkokkal támogatott fejléceket.
- A Terraform használható **önálló** Terraformként, de nem a `azd`.
- Harmadik féltől származó regisztrációs adatbázisok ((JFrog, Harbor)) egy Kubernetes-hitelesítési szolgáltatón keresztül használhatók, amelyet
  a csomópontokra telepítesz.

**Ismert probléma:** Japán nyugati, Lengyelország középső, Svájc nyugati, az Egyesült Királyság nyugati és az Egyesült Államok nyugati középső régiójában
a Foundry és a fürt közötti forgalom a **nyilvános** hálózaton halad, még egyéni virtuális
hálózat használata esetén is.

---

## 4. lépés: Ellenőrizd a fürtödet

Egy majdnem megfelelő fürt esetén a hiba későn, lassan jelentkezik. Az előzetes verzió konkrét beállításokat követel meg, ezért
először ellenőrizd őket. Ez a lecke tartalmazza a [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)fájlt,
amely beolvassa a következő parancs kimenetét: `az aks show` és minden dokumentált követelményről jelentést ad: **MEGFELELT**, **NEM FELELT MEG**
vagy **FIGYELMEZTETÉS**.

| Terület | Követelmény |
|---|---|
| Fürt | AKS **Standard** (nem Automatic)és Kubernetes **1.31-es vagy újabb verzió**, felügyelt identitás (nem szolgáltatásnév) |
| Hálózatkezelés | **Azure CNI Overlay** vagy **Azure CNI Pod Subnet**, hálózati szabályzattal **engedélyezve** engedélyezett (a kubenet és az Azure CNI Node Subnet nem felel meg) |
| Identitás | **OIDC-kiállító** és **Workload Identity** engedélyezve |
| Ügynökcsomópont-készlet | Dedikált **User** készlet **Azure Linux** rendszerrel, **`KataVmIsolation`**, legalább egy csomóponttal, a csomópontlemezkép `AKSAzureLinux-V3katagen2-202608.14.0` vagy újabb verziójával, valamint a címkével `agents.ai.azure.com/sandbox-node=true` |
| Állapot | A fürt **és** az ügynökcsomópont-készlet is ezt jelzi: `Succeeded` |
| Régió | A fürt a **Foundry-fiókkal azonos régióban** van, ugyanabban az előfizetésben |

Futtasd a fürtödön (csak olvasási módban, kizárólag a következőket hívja meg: `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Vagy futtasd mentett kimeneten, Azure-hozzáférés nélkül:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Így néz ki egy néhány hibás beállítással rendelkező fürt (ez egy szintetikus példa):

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

A kilépési kód `0` ha nincs hiba, `1` ha egy követelmény nem teljesül, és `2` ha a fürt
nem olvasható be, így folyamatban is használhatod. Soha nem írja ki az előfizetés- vagy erőforrás-azonosítókat.

> **A sikeres ellenőrzés szükséges, de nem elégséges.** Az eszköz nem ellenőrzi a hálózati és
> tűzfalszabályokat, az engedélyeket, a kvótát vagy az előzetes verzió engedélyezését.

Nincs kompatibilis fürtöd? A hivatalos mintatárház
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
tartalmaz egy `provision_aks` létrehozó szkriptet (Azure CNI Overlay, OIDC, Workload Identity
és egy Kata-homokozó készlet használatával). Futtasd egyszer a `-Apply` paraméter nélkül, hogy először áttekintsd a tervet, majd futtasd le
az előzetes ellenőrzést az eredményen.

---

## 5. lépés: Tervezd meg a hálózatkezelést és az engedélyeket

A Foundrynak el kell érnie a fürtödet, az ügynökeidnek pedig az általuk használt függőségeket. Tekintsd át a
[hálózati és tűzfalszabályokat](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**a** kiépítés előtt. Leggyakrabban ezek a pontok fontosak:

- **Bejövő forgalom.** A Foundry eléri a fürtben lévő `foundry-router` szolgáltatást. Privát
  hálózatkezelés esetén engedélyezd a TCP 443-at a Foundry delegált alhálózatából (egy `/27` vagy nagyobb alhálózatból,
  amelyet a `Microsoft.App/environments`) belső terheléselosztóhoz delegáltak. Ha a Foundry
  fiók nem használ privát virtuálishálózat-befecskendezést, (vagy az alábbiakban felsorolt, ismert problémával érintett régiók egyikében van,),
  a Foundry **nyilvános** terheléselosztót használ: engedélyezd a TCP 443-at annak IP-címére a
  `AzureMachineLearning` szolgáltatáscímkéből (`AzureCloud` az USA keleti 2. és Svédország középső régiójában), és ne
  helyezz elé olyan proxyt vagy webalkalmazási tűzfalat, amely megszakítja a TLS-kapcsolatot.
- **Kimenő forgalom.** Engedélyezd az AKS-bővítmény, a Microsoft Container Registry, a Microsoft Entra ID,
  a regisztrációs adatbázisod, a munkamenet-pillanatképek tárhelye, a telemetria és a Foundry-végpontok elérését. Ne alkalmazz
  TLS-ellenőrzést az AKS vezérlősíkjára, a Microsoft Container Registryre vagy az Entra-bejelentkezésre.
- **Ezeknek a végpontoknak a blokkolása miatt a kiépítés vagy a bővítményfrissítések időtúllépéssel meghiúsulhatnak,**, ezért egy
  elakadt `azd provision` gyakran tűzfalproblémára utal.

---

## 6. lépés: Olvasd el az ügynököt és a jegyzékfájlt

A minta szándékosan kicsi, hogy a **hosztolás** legyen a lecke tárgya, ne az ügynök.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** egy szokásos Microsoft Agent Framework-ügynök, amelyet a
`ResponsesHostServer`szolgál ki, pontosan úgy, mint a 4. leckében. Az egyetlen kiegészítés egy eszköz, a
`describe_runtime`amely adatokat közöl arról a folyamatról, amely a következőkre válaszol: (gazdagép neve, Python-verzió
és hogy jelen vannak-e a Kubernetes szolgáltatásváltozói)A rendszerutasítások arra kérik a modellt, hogy számoljon be ezekről.
csak azt, amit az eszköz visszaad, így az ügynök soha nem *állítja* bizonyíték nélkül, hogy AKS-en fut.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** készíti el a rendszerképet. A hosztolt ügynök rendszerképének figyelnie kell
a(z) **8088** porton, és válaszolnia kell `/readiness`ahogy a 4. leckében.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** jelenik meg a BYO AKS. Három rész fontos:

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

- `agentHosting.clusterResourceId` megadja `azd` azt a fürtöt, amelyhez a Foundry-projektet csatlakoztatni kell.
  Enélkül a `azd` nem hozza létre ezt a kapcsolatot. (Ha a Foundry-erőforrást a(z)
  Azure Portalon hozod létre, és a(z) **Csatlakoztatott AKS-fürt**, lehetőséget választod, a portál létrehozza a kapcsolatot, te pedig
  eltávolítod ezt a blokkot.)
- `docker` a(z) `remoteBuild: true` telepít egy **tárolót**. Nincs `codeConfiguration`,
  mert az AKS nem támogatja a forrásból történő telepítést.
- A modelltelepítés `gpt-5.1`a tanfolyam szabványa. A hivatalos Microsoft-minta a következőt használja:
  `gpt-oss-120b` és ehhez másik klienskönyvtárra vált; ez a minta ugyanazt használja,
  `FoundryChatClient` mint a tanfolyam többi része.

> **Megjegyzés.** A Foundry-fióknak és az AKS-fürtnek ugyanabban a **régióban** és ugyanabban az
> előfizetésben kell lennie. Állítsd be a(z) `AZURE_LOCATION` értékét a fürt régiójára.

---

## 7. 4. lépés: Erőforrások kiépítése és telepítés

Futtasd ezeket innen: `lesson-8-hosted-agents-on-aks`. Ezek számlázható erőforrásokat hoznak létre. Cseréld le a
helyőrzőket a saját értékeidre, és **soha ne véglegesítsd őket**; `azd` a környezeti értékeket a következőben tárolja:
egy, a git által figyelmen kívül hagyott `.azure/` mappában.

**1. Engedélyezd az előzetes verziót abban a rendszerhéjban, amelyből futtatod a(z) `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Hozz létre egy környezetet, és irányítsd a fürtödre:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Építsd ki a Foundry- (fiókot, projektet, modellt és AKS-kapcsolatot), majd telepítsd az ügynököt:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Folytasd, ha a JSON tartalmazza a(z) `instance_identity.principal_id`értéket. Ez az **ügynökpéldány
identitása** a 2. lépésből.

**4. Adj az ügynöknek hozzáférést a modellhez.** A bővítmény nem rendeli hozzá neked ezt a szerepkört. Használd a(z)
ügynökpéldány **egyszerű szolgáltatásnevét, ne a hosztolási vagy munkaterhelési identitást, és hatókörként azt a** Foundry-fiókot add meg, amely a modelltelepítésnek ad otthont:
Foundry-fiókot, amely a modelltelepítésnek ad otthont:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Ellenőrizd a készenlétet, és kommunikálj az ügynökkel:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

A második válasznak tartalmaznia kell a(z) `ORCHID`értéket, ami azt mutatja, hogy a Foundry-munkamenet megőrizte a
beszélgetést. `azd ai agent doctor` nem teszteli a modellhívásokat, ezért a meghívás az igazi próba.
A szerepkör-hozzárendelések propagálása eltarthat néhány percig; ha az első hívás
jogosultsági hibával meghiúsul, várj, majd próbáld újra.

---

## 8. 5. lépés: Ellenőrzés és üzemeltetés

Használj **csak olvasási** parancsokat annak megtekintéséhez, hogyan helyezte el a Foundry az ügynököt. A Foundry kezeli ezeket az
erőforrásokat, ezért csak tekintsd meg őket, ne módosítsd.

A három Kubernetes-eszköznek (`az aks get-credentials`, `kubelogin` és a `kubectl`) mindegyikének ugyanazt kell használnia:
a **kubeconfig-fájlt**. Ez a lecke egy külön fájlt használ, hogy a parancsok ne módosíthassák a
többi fürtkörnyezetedet, és beállítja a(z) `KUBECONFIG` értékét, hogy minden eszköz megtalálja. Egy környezeti változó
csak az aktuális rendszerhéjban érvényes, ezért ezeket a parancsokat egy munkamenetben futtasd.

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

A névterek listájában keresd a(z) `foundry-system` értéket és a projekted névterét. A
`foundry-router` szolgáltatáshoz tartozzon terheléselosztó IP-cím, (ne `<pending>`) és a podja legyen
állapotú. A(z) `Ready`mappa `.azure/` a git által figyelmen kívül hagyott, így a kubeconfig soha nem kerül véglegesítésre.

Olvasd el az ügynök saját naplóit a Foundryban a(z) által kiírt munkamenet-azonosítóval: `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS-en a megfigyelhetőségnek két rétege van. A Foundry rögzíti a **szolgáltatásoldali meghívási nyomkövetéseket** a projektedhez kapcsolt
Application Insights-erőforrásba. **Te** felelsz a csomópontok, a
Kubernetes, a hálózat, a tárolóregisztrációs adatbázis és a tárolás állapotáért, valamint az általad futtatott OpenTelemetry-gyűjtőkért.

**Hibaelhárítás**

| Tünet | Ellenőrzés |
|---|---|
| `azd provision` vagy a bővítmény telepítése időtúllépéssel meghiúsul | Az AKS-bővítményhez és a Microsoft Container Registry-végpontokhoz tartozó kimenő szabályok |
| `azd provision` jogosultsági hibával meghiúsul | Tulajdonos szerepkörre, vagy Közreműködő szerepkörre és Szerepköralapú hozzáférés-vezérlési rendszergazdai szerepkörre van szükséged. Ellenkező esetben kérj meg egy rendszergazdát, hogy [készítse elő manuálisan az erőforrásokat](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| A meghívás modellengedélyezési hibával meghiúsul | A szerepkör a következőn van: **ügynökpéldány** egyszerű szolgáltatásnév, hatóköre pedig a **modellt kiszolgáló fiók**; várj, amíg a módosítás érvénybe lép |
| Még nincs `instance_identity.principal_id` érték | A telepítés még nem fejeződött be. Várj, majd futtasd újra a(z) `azd ai agent show --output json` és a(z) `azd ai agent doctor` |
| A Foundry nem éri el a fürtöt | `foundry-router` rendelkezik terheléselosztó IP-címmel, a bejövő szabály illeszkedik rá, és a régió nem szerepel az ismert problémák listáján |
| Az AKS-beállítást nem ismeri fel a(z) `azd` | Állítsd be a(z) `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` értékét ebben a **rendszerhéjban, és ellenőrizd, hogy a(z)** bővítményed `microsoft.foundry` támogatja-e a BYO AKS-t (a hivatalos minta megjegyzi, hogy a standard csomag még nem feltétlenül tartalmazza az előzetes verziójú funkciót) |
| `kubectl` rossz fürtöt mutat, vagy bejelentkezést kér | `KUBECONFIG` a lecke fájljára mutat **ebben a rendszerhéjban**. Futtasd a(z) `kubectl config current-context`parancsot, majd futtasd újra a(z) `kubelogin convert-kubeconfig -l azurecli` parancsot |

A részletesebb diagnosztikához lásd a hivatalos
[hibaelhárítási útmutatót](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

A lekéréses kérelmek kiértékelési kapuihoz, a füsttesztekhez és az ügynökverziók fokozatos bevezetéséhez lásd:
[13. lecke: CI/és CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

A lekéréses kérelmek kiértékelési kapuihoz, a füsttesztekhez és az ügynökverziók fokozatos bevezetéséhez lásd:
[13. lecke: CI/és CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

---

## 9. Erőforrások törlése

Az AKS-csomópontok, a tárolóregisztrációs adatbázis, a tárolás és a modelltelepítés továbbra is költséget generál, amíg nem törlöd
őket. Ha végeztél, kövesd a szervezeted által jóváhagyott eljárást, például töröld azt az
erőforráscsoportot, amely a Foundry-erőforrásokat tartalmazza:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Ha az AKS-fürtöt kifejezetten ehhez a leckéhez hoztad létre, töröld külön, majd távolítsd el a helyi
kubeconfig-fájlt, hogy ne maradjanak hátra fürthitelesítő adatok. Ne törölj olyan erőforrásokat, amelyek nem a tieid.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Az offline részek tesztelése

A tárház gyökeréből:

```bash
python -m unittest -v tests.test_aks_hosting
```

A tesztek ellenőrzik az előzetes ellenőrzés minden követelményét, (és azt is, hogy mindegyik hibát tud-e jelezni), az Azure CLI- és
ARM REST-tulajdonságnevek helyességét, azt, hogy a jelentés soha nem írja ki az erőforrás-azonosítókat, a jegyzék invariánsait,
(az AKS-kapcsolatot, a tároló telepítését, a(z) `codeConfiguration`)nélküliséget, valamint azt, hogy az ügynök elindul és válaszol
`/readiness` folyamaton belül. A CI a jegyzéken a(z) `azd ai agent doctor --local-only` futtatását is elvégzi.

---

## Gyakorlati feladatok

1. **Találd meg a hibát.** Mentsd el a(z) `az aks show` kimenetét egy tesztfürthöz, majd futtasd az előzetes ellenőrzést.
   Javíts ki minden sikertelen ellenőrzést, vagy magyarázd el, miért nem tudod módosítani egy már meglévő fürtön.
2. **Válassz hosztolási megoldást.** Az alábbi esetekben: (a)) hackathon-bemutató, (b)) egy bank, amelynek szabályzata előírja, hogy minden számítás a
   saját előfizetésében lévő Kubernetes-fürtön fusson, és (c)) egy Kubernetes-szakértelemmel nem rendelkező csapat esetében dönts a
   Foundry által kezelt hosztolás és a saját AKS-fürt között, és indokold meg a választásod.
3. **A jegyzék áttekintése.** A(z) `azure.yaml`keresd meg azt a sort, amely meghatározza, hol fut az ügynök. Mi
   történik ugyanazzal a(z) `azure.yaml` értékkel, ha törlöd?
4. **Az identitások feltérképezése.** Minden lépésnél (a rendszerkép lekérése, a munkamenet pillanatképének készítése, a modellhívás, a
   Foundry-bővítmény telepítése)nevezd meg, melyik identitás hajtja végre a műveletet.
5. **A 4. lecke ügynökének átalakítása.** Mit kell módosítanod a 4. lecke `azure.yaml` fájljában ahhoz, hogy telepíthesd
   az ügynökét AKS-re, és a 4. lecke mely funkcióit veszítenéd el?

---

## Erőforrások

- [Hosztolt ügynök saját AKS-fürtön (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Rövid útmutató: Hosztolt ügynök telepítése AKS-re (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Előfeltételek és AKS-követelmények (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektúra és erőforrások (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funkciók elérhetősége és korlátozások (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Hálózati és tűzfalszabályok konfigurálása BYO-AKS-hez (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Erőforrások manuális előkészítése hosztolt ügynökökhöz saját AKS-fürtön](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Saját AKS-fürtön futó hosztolt ügynökök hibaelhárítása](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Hivatalos minta: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosztolt ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Az Azure Kubernetes Service dokumentációja](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->