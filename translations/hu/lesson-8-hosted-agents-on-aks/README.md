# 8. lecke: Hosztolt ügynökök saját AKS-fürtön (Előzetes verzió)

A [4. leckében](../lesson-4-agentdeployment/README.md) telepítettél egy hosztolt ügynököt, a Microsoft
Foundry pedig futtatta helyetted. Az [5. leckében](../lesson-5-hosted-agents-production/README.md) megtanultad, hogyan irányítsd. Sok csapat számára itt érdemes megállni.
Egyes szervezeteknek azonban van még egy követelményük:

Egyes szervezeteknek van még egy követelményük: **az ügynökök számítási feladatainak azon a
Kubernetes-környezeten belül kell futniuk, amelyet már üzemeltetnek**, saját hálózattal, szabályzatokkal, felügyelettel és
kapacitástervezéssel. A Foundry **hosztolt ügynök saját AKS-fürtön** nevű funkcióját, amelyet
**saját AKS használatának ((BYO AKS))**, is neveznek, erre az esetre tervezték. Az ügynök egy általad birtokolt Azure
Kubernetes Service- ((AKS-)) fürtön fut, a **Foundry Agent Service pedig továbbra is az a hely marad, ahol
telepíted, verziózod és meghívod**.

> **Előzetes verzió.** A hosztolt ügynök saját AKS-fürtön funkció **nyilvános előzetes verzióban**. van. A
> [Microsoft Azure előzetes verzióira vonatkozó kiegészítő használati feltételek](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> érvényesek, a funkciókészlet változhat, a Microsoft saját mintája pedig kifejezetten *nem* tekintendő
> éles használatra kész sablonnak. Emellett az előzetes verzióhoz engedélyezett előfizetésre és régióra is szükség van. Az AKS-csomópontok, a modelltelepítés, a tárolóregisztrációs adatbázis, a tárhely és a telemetria mind
> Azure-díjakat vonnak maguk után
> **Azure-díjakat vonnak maguk után**.

> **Amit ez az adattár ellenőriz.** Az előzetes ellenőrző eszközre, a mintául szolgáló ügynökre, a
> jegyzékfájlra és az e leckében található tesztekre Azure-fiók nélkül, offline CI-ellenőrzések vonatkoznak.
> A tárolólemezkép helyben készült: `/readiness` 200-as HTTP-választ adott, és a Docker állapot-
> ellenőrzése sikeres volt. A GitHub által üzemeltetett munkafolyamat még nem futott le. A
> kiépítési, telepítési és fürtellenőrzési lépések a Microsoft Learn és a
> hivatalos minta útmutatását követik, de ez a kurzus **nem futtatta le őket az elejétől a végéig**: Ehhez előzetes verzióra engedélyezett
> előfizetés és díjköteles AKS-csomópontok szükségesek. Különösen a `gpt-5.1` telepítés a
> `FoundryChatClient` kurzus választása; a hivatalos minta a következőt használja: `gpt-oss-120b`. Mielőtt egy funkcióra alapoznád a terveidet, ellenőrizd a
> [funkciók elérhetőségéről szóló cikket](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> az aktuális állapotért.

## Tanulási célok

A lecke végére képes leszel a következőkre:

- Eldönteni, mikor érdemes egy ügynököt **saját AKS-fürtön** futtatni a Foundry által felügyelt üzemeltetés helyett.
- Elmagyarázni, **ki miért felel** (a Foundry, te és az Azure közül,) és mely **identitások** érintettek.
- Felsorolni az előzetes verzió **korlátozásait** és az építés előtt figyelembe venni a tervezés során.
- **Ellenőrizni egy AKS-fürtöt** a dokumentált követelmények alapján egy futtatható előzetes ellenőrző eszközzel.
- Elolvasni egy `azure.yaml` Foundry-projektet egy fürthöz kapcsoló és egy **tárolót**
  hosztolt ügynökként telepítő fájlt.
- Telepíteni, meghívni és felügyelni az ügynököt, és tudni, mely részeket kell saját magadnak felügyelned.

---

## Előfeltételek

1. Elvégezted a [4. leckét;](../lesson-4-agentdeployment/README.md) (tudod, mi az a hosztolt ügynök,)
   és elolvastad az [5. leckét.](../lesson-5-hosted-agents-production/README.md).
2. Az Azure-előfizetésnek és -régiónak **engedélyezve kell lennie a BYO AKS előzetes verziójához.**. Ahhoz, hogy a Foundry létrehozhassa
   a támogató identitásokat és szerepkör-hozzárendeléseket, fiókodnak **Tulajdonos**, vagy
   **Közreműködő** szerepkörre, valamint **Szerepköralapú hozzáférés-vezérlési rendszergazda**, szerepkörre van szüksége az előfizetésen.
   Ezeket egy rendszergazda előre is létrehozhatja; lásd:
   [erőforrások manuális előkészítése.](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvóta egy `gpt-5.1` Global Standard üzembe helyezéshez és az AKS-ügynökcsomópont-készlethez.
4. Helyi eszközök: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 vagy újabb verzió,**, Python 3.13,
   `kubectl` és az Azure `kubelogin`.
5. A bővítmények, amelyeket az előzetes verzió használ:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

A lecke offline részeihez (az előzetes ellenőrző eszközhöz és a tesztekhez) csak a kurzus
adattárának gyökérkönyvtárában található függőségekre van szükség. (`python -m pip install -r requirements.txt`).

---

## 1. Miért érdemes ügynököket saját AKS-fürtön futtatni?

Tekints rá úgy, mint annak megválasztására, **hogy hol fusson a számítási kapacitás.**. Az ügynök kódja, a Responses protokoll és
az ügynök meghívásának módja változatlan marad. Csak az alattuk futó gépek tulajdonosa változik.

| Válaszd a… | Amikor… |
|---|---|
| **A Foundry által felügyelt üzemeltetést** ((4. és 5. lecke)) | a lehető legkevesebb üzemeltetési feladatra vágysz. A Microsoft üzemelteti az infrastruktúrát. Ez az alapértelmezett megoldás, és ez kínálja a legtöbb funkciót. |
| **A saját AKS-fürtödet** ((ezt a leckét),) | ha a szabályzat előírja, hogy a számítási feladatok a saját Kubernetes-környezetedben fussanak; ha már rendelkezel AKS-irányítási, hálózati, felügyeleti és kapacitáskezelési gyakorlattal; vagy ha az ügynök számítási kapacitásához ügyfél által felügyelt hálózatra, identitásokra, tárhelyre és regisztrációs adatbázisra van szükséged. |

A felelősség **megoszlik:**:

| A Microsoft kezeli | Te kezeled |
|---|---|
| a Foundry Agent Service-t és annak API-jait | az AKS-fürtöt, a csomópontkészleteket, a Kubernetes-verziókat és a csomópontlemezképeket |
| a fürtbe telepített Foundry-összetevők üzembe helyezését és frissítését | a virtuális hálózatokat, a DNS-t, az útvonalakat, a tűzfalakat és a privát végpontokat |
| az ügynökök vezénylését és a hitelesített meghívások útválasztását | a felügyelt identitásokat, a szerepkör-hozzárendeléseket, a tárhelyet és az Azure Container Registryt |
| a Foundry szolgáltatás állapotát | az ügynökkódot, a tárolólemezképeket, a fürt kapacitását és a saját felügyeleti rendszereidet |

> **Fontos:** A BYO AKS az **üzemeltetési feladatokat** rád hárítja. Ha a csapatodban senki sem szeretné javítani a csomópont-
> lemezképeket és méretezni a csomópontkészleteket, maradj a Foundry által felügyelt üzemeltetésnél.

---

## 2. A működés áttekintése

A Foundry marad a **szolgáltatás belépési pontja.**. Az ügynök a fürtöd
dedikált, elkülönített csomópontkészletében futó Kubernetes-számítási feladatként működik. A Foundry által telepített összetevők – (egy AKS-bővítmény –)
a Kubernetes-erőforrásokká alakítják az ügynökök telepítéseit, és hozzájuk irányítják a kéréseket.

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

Öt identitás választja külön a felelősségi köröket. Ha tudod, melyik micsoda, órákat takaríthatsz meg a
hibakeresés során:

| Identitás | Feladat |
|---|---|
| **Te (az üzemeltető)** | Létrehozza az üzemeltetési konfigurációt és telepíti az ügynököket. A futó ügynök nem használja. |
| **Üzemeltetési felügyelt identitás** | A Foundry ezt használja a fürtbe telepített Foundry-összetevők telepítésére és kezelésére. |
| **Számítási feladathoz tartozó felügyelt identitás** | Az ügynökök számítási feladatai a munkamenet-pillanatkép tárhelyének eléréséhez használják. |
| **AKS-kubelet-identitás** | Hitelesíti a csomópontot, amikor az lekéri az ügynök lemezképét az Azure Container Registryből. Az ügynöktároló nem maga tölti le a saját lemezképét. |
| **Ügynökpéldány-identitás** | A telepített ügynök saját identitása. Hozzáférésre van szüksége a **modellhez.**. |

Az ügynökmunkamenetek felfüggesztése és folytatása úgy történik, hogy minden munkamenet saját könyvtárát archiválják egy általad birtokolt
tárfiókba, **amelyet te birtokolsz.**. A Microsoft kezeli annak tartalmát, amely megváltozhat vagy törlődhet
előzetes értesítés nélkül. Kezeld platformállapotként, ne saját adataid tárolási helyeként.

Olvasd el a teljes [architektúracikket](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
a hálózati forgalom, a belső TLS és a tanúsítványkezelés részleteiért.

---

## 3. Építés előtt ellenőrizd a korlátozásokat

A hosztolt ügynökök számos funkciója mindkét üzemeltetési lehetőségnél ugyanúgy működik, de nem mindegyik. Tervezéskor vedd figyelembe
ezeket az eltéréseket (a 2026. decemberi előzetes verzió állapota szerint; mindig ellenőrizd újra a
[funkciók elérhetőségéről szóló cikket.](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Az előzetes verzióban nem támogatott:**

- **Forráskódból való telepítés.** A 4. lecke `azure.yaml` eszköze `codeConfiguration`ezt használja. AKS-en
  neked kell megadnod egy **tárolólemezképet** helyette, ezért van ennek a leckének saját
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Közvetlen közzététel a Microsoft 365 Copilotban és a Teamsben.
- Munkamenet-számítási parancsok és közzétett munkamenetportok.
- Azure Policy-alapú irányítás a kimenő forgalomhoz, indítási memóriapillanatképek és a privát képességkatalógus.
- A **Microsoft Copilot-futtatókörnyezet**. a promptügynökök futtatókörnyezete; (lásd:
  [5. lecke,](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ezért itt nem alkalmazható.

**Elérhető, de eltérésekkel:**

- Az egyidejű munkamenetek száma **a csomópontkészlet kapacitásától**, függ, nem rögzített platformkorláttól.
- A hálózati kimenő forgalom szabályozása elérhető, kivéve a titkokból származó fejlécek esetén.
- A Terraform **önálló** Terraformként működik, de a következőn keresztül nem: `azd`.
- Harmadik féltől származó regisztrációs adatbázisok ((JFrog, Harbor)) a csomópontokra
  telepített Kubernetes-hitelesítési szolgáltatón keresztül működnek.

**Ismert probléma:** Japán nyugati részén, Lengyelország középső részén, Svájc nyugati részén, az Egyesült Királyság nyugati részén és az Egyesült Államok nyugati-középső régiójában
a Foundrytól a fürtig haladó forgalom a **nyilvános** hálózatot használja, még egyéni virtuális
hálózat esetén is.

---

## 4. lépés: Ellenőrizd a fürtöt

Egy majdnem megfelelő fürt későn és lassan vall kudarcot. Az előzetes verzió meghatározott beállításokat igényel, ezért
először ellenőrizd őket. A lecke tartalmazza a [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)nevű kis eszközt, amely
beolvassa a `az aks show` kimenetét, és minden dokumentált követelményt a következők egyikével jelöl: **MEGFELELT**, **NEM FELELT MEG**
vagy **FIGYELMEZTETÉS**.

| Terület | Követelmény |
|---|---|
| Fürt | AKS **Standard** (ne Automatic)üzemmód, Kubernetes **1.31-es vagy újabb verzió**, felügyelt identitás (ne szolgáltatásnév) |
| Hálózat | **Azure CNI Overlay** vagy **Azure CNI Pod Subnet**, a következővel: **hálózati házirend** engedélyezve (a kubenet és az Azure CNI Node Subnet nem felel meg) |
| Identitás | **OIDC-kiállító** és **Workload Identity** engedélyezve |
| Ügynökcsomópont-készlet | Dedikált **User** csomópontkészlet **Azure Linux** rendszerrel, **`KataVmIsolation`**, legalább egy csomóponttal, és legalább ennyit támogató csomópontlemezkép-verzióval: `AKSAzureLinux-V3katagen2-202608.14.0` vagy újabb, továbbá a címkével `agents.ai.azure.com/sandbox-node=true` |
| Állapot | A fürt **és** az ügynökcsomópont-készlet egyaránt ezt jelenti: `Succeeded` |
| Régió | A fürt ugyanabban a **régióban** található, mint a Foundry-fiók, és ugyanahhoz az előfizetéshez tartozik. |

Futtasd a fürtön (csak olvasható, kizárólag ezt hívja meg: `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Vagy futtasd mentett kimeneten, bármilyen Azure-hozzáférés nélkül:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Így néz ki egy néhány hibás beállítással rendelkező fürt (ez egy mesterséges példa):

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

A kilépési kód `0` ha nincs hiba, `1` ha valamelyik követelmény nem teljesül, és `2` ha a fürt
nem olvasható be, így folyamatban is használhatod. Soha nem jeleníti meg az előfizetés- vagy erőforrás-azonosítókat.

> **A sikeres ellenőrzés szükséges, de nem elégséges.** Az eszköz nem ellenőrzi a hálózati és
> tűzfalszabályokat, engedélyeket, kvótát vagy az előzetes verzió engedélyezését.

Nincs kompatibilis fürtöd? A hivatalos mintatár
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
tartalmaz egy `provision_aks` fürtöt létrehozó parancsfájlt (Azure CNI Overlay, OIDC, Workload Identity
és egy Kata-elkülönített csomópontkészlet használatával)Futtasd egyszer a `-Apply` nélkül, hogy először áttekintsd a tervet, majd futtasd
az előzetes ellenőrzést az eredményen.

---

## 5. lépés: Tervezd meg a hálózatot és az engedélyeket

A Foundrynak el kell érnie a fürtödet, az ügynököknek pedig az általuk igénybe vett függőségeket. Nézd át a
[hálózati és tűzfalszabályokat](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**a** kiépítés előtt. A leggyakrabban fontos szempontok:

- **Bejövő forgalom.** A Foundry eléri a fürtben lévő `foundry-router` szolgáltatást. Privát
  hálózat esetén engedélyezd a TCP 443-at a Foundry delegált alhálózatáról (egy `/27` vagy annál nagyobb alhálózaton
  keresztül delegálva `Microsoft.App/environments`) a belső terheléselosztóhoz. Ha a Foundry
  fiók nem használ privát virtuális hálózati injektálást, (illetve az alább felsorolt, ismert problémákkal érintett régiókban,),
  a Foundry **nyilvános** terheléselosztót használ helyette: engedélyezd a TCP 443-at annak IP-címére a
  `AzureMachineLearning` szolgáltatáscímke (`AzureCloud` felől az USA keleti 2. és Svédország középső régiójában,)és ne
  helyezz TLS-t lezáró proxyt vagy webalkalmazási tűzfalat elé.
- **Kimenő forgalom.** Engedélyezd az AKS-bővítmény, a Microsoft Container Registry, a Microsoft Entra ID,
  a saját regisztrációs adatbázisod, a munkamenet-pillanatképek tárhelye, a telemetria és a Foundry-végpontok elérését. Ne alkalmazz
  TLS-vizsgálatot az AKS vezérlősíkjára, a Microsoft Container Registryre vagy az Entra-bejelentkezésre.
- **E végpontok letiltása miatt a kiépítés vagy a bővítményfrissítések időtúllépéssel leállhatnak,**, ezért a
  elakadt `azd provision` folyamat gyakran tűzfalproblémára utal.

---

## 6. lépés: Olvasd el az ügynököt és a jegyzékfájlt

A minta szándékosan egyszerű, hogy a **üzemeltetés** legyen a lecke tárgya, ne az ügynök.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** egy szokásos Microsoft Agent Framework-ügynök, amelyet a
`ResponsesHostServer`szolgál ki, pontosan úgy, mint a 4. leckében. Az egyetlen kiegészítés egy eszköz, a
`describe_runtime`amely a válaszoló folyamat jellemzőiről ad tájékoztatást: (állomásnév, Python-verzió,
és hogy jelen vannak-e a Kubernetes szolgáltatásváltozói).
csak azt, amit az eszköz visszaad, így az ügynök soha nem *állítja* bizonyíték nélkül, hogy AKS-en fut.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** készíti el a képet. A hosztolt ügynök képének figyelnie kell
a **8088** 8088-as porton, és választ kell adnia `/readiness`-ra, ahogy a 4. leckében.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** Itt jelenik meg a saját AKS-fürt használata. Három rész fontos:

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

- `agentHosting.clusterResourceId` megadja `azd` melyik fürthöz csatlakozzon a Foundry-projekt.
  Enélkül a `azd` nem hozza létre ezt a kapcsolatot. (Ha a Foundry-erőforrást az
  Azure Portalon hozod létre, és a **Connected AKS cluster lehetőséget választod**, a portál létrehozza a kapcsolatot, te pedig
  töröld ezt a blokkot.)
- `docker` a `remoteBuild: true` segítségével **tárolót helyez üzembe**. Nincs `codeConfiguration`,
  lehetőség, mert az AKS nem támogatja a forrásból történő üzembe helyezést.
- A modell üzembe helyezése `gpt-5.1`a kurzusban használt szabvány. A Microsoft hivatalos mintája a
  `gpt-oss-120b` modellt használja, és más klienskönyvtárakra vált; ez a minta ugyanazt a
  `FoundryChatClient` változatot használja, mint a kurzus többi része.

> **Megjegyzés.** A Foundry-fióknak és az AKS-fürtnek **ugyanabban a régióban** és ugyanabban az
> előfizetésben kell lennie. Állítsd be a `AZURE_LOCATION` értékét a fürt régiójára.

---

## 7. 4. lépés: Erőforrások létrehozása és üzembe helyezés

Futtasd ezeket a parancsokat innen: `lesson-8-hosted-agents-on-aks`. Számlázható erőforrásokat hoznak létre. Cseréld le a
helyőrzőket a saját értékeidre, és **soha ne véglegesítsd őket**; `azd` a környezeti értékeket
a Git által figyelmen kívül hagyott `.azure/` mappában tárolja.

**1. Engedélyezd az előzetes verziót futtató rendszerhéjban a következőt: `azd provision`:**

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

**3. Hozd létre a Foundry- (fiókot, projektet, modellt és AKS-kapcsolatot), majd helyezd üzembe az ügynököt:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Folytasd, amikor a JSON tartalmazza a következőt: `instance_identity.principal_id`. Ez az **ügynökpéldány
identitása** a 2. lépésből.

**4. Adj az ügynöknek hozzáférést a modellhez.** A bővítmény nem rendeli hozzá helyetted ezt a szerepkört. Használd a
következő **ügynökpéldány** rendszerbiztonsági tagot, ne a hosztolási vagy a munkaterhelés-identitást, és állítsd be hatókörként azt a
Foundry-fiókot, amely a modell üzembe helyezését tárolja:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Ellenőrizd a készenlétet, és beszélj az ügynökkel:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

A második válasznak tartalmaznia kell a következőt: `ORCHID`, ami azt mutatja, hogy a Foundry-munkamenet megőrizte a
beszélgetést. `azd ai agent doctor` nem teszteli a modellhívásokat, ezért az invoke a valódi próba.
A szerepkör-hozzárendelések érvénybe lépése néhány percet vehet igénybe; ha az első hívás
engedélyezési hibával meghiúsul, várj, majd próbáld újra.

---

## 8. 5. lépés: Ellenőrzés és üzemeltetés

Használj **csak olvasási** parancsokat annak megtekintéséhez, hogyan helyezte üzembe a Foundry az ügynököt. A Foundry kezeli ezeket az
erőforrásokat, ezért csak tekintsd meg, ne módosítsd őket.

Mindhárom Kubernetes-eszköznek (`az aks get-credentials`, `kubelogin` és a `kubectl`) következőnek is ugyanazt a
kell használnia: **kubeconfig-fájlt**. Ez a lecke egy külön fájlt használ, így a parancsok nem módosíthatják a
többi fürtkontextusodat, és beállítja a `KUBECONFIG` változót, hogy minden eszköz megtalálja. Egy környezeti változó
csak az aktuális rendszerhéjban marad érvényben, ezért ezeket a parancsokat egyetlen munkamenetben futtasd.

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

A névtérlistában keresd meg a következőt: `foundry-system` és a projekted névterét. A
`foundry-router` szolgáltatásnak terheléselosztó IP-címmel kell rendelkeznie (pedig nem `<pending>`) ; a podjának pedig
kell lennie `Ready`. A `.azure/` mappát a Git figyelmen kívül hagyja, ezért a kubeconfig nem kerül bele egyetlen véglegesítésbe sem.

Olvasd el az ügynök saját naplóit a Foundryn keresztül, a következő által kiírt munkamenet-azonosítóval: `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Az AKS-en a megfigyelhetőségnek két rétege van. A Foundry rögzíti a **szolgáltatásoldali meghívási nyomkövetéseket** a projektedhez csatlakoztatott
Application Insights-erőforrásba. **Te** felelsz a csomópontok, a
Kubernetes, a hálózat, a tárolóregiszter és a tároló állapotáért, valamint az általad futtatott OpenTelemetry-gyűjtőért.

**Hibaelhárítás**

| Tünet | Ellenőrzés |
|---|---|
| `azd provision` vagy a bővítmény telepítése időtúllépés miatt meghiúsul | Az AKS-bővítményhez és a Microsoft Container Registry-végpontokhoz tartozó kimenő szabályok |
| `azd provision` engedélyezési hiba miatt meghiúsul | Tulajdonosi szerepkörre vagy Közreműködői szerepkörre és szerepköralapú hozzáférés-vezérlési rendszergazdai szerepkörre van szükséged. Ellenkező esetben kérj meg egy rendszergazdát, hogy [készítse elő manuálisan az erőforrásokat](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| A meghívás modellengedélyezési hiba miatt meghiúsul | A szerepkör az **ügynökpéldány** rendszerbiztonsági tagjához van rendelve, a hatóköre pedig a **modellt üzemeltető fiók**; várd meg, amíg érvénybe lép |
| Még nincs `instance_identity.principal_id` sem | Az üzembe helyezés még nem fejeződött be. Várj, majd futtasd újra a következőt: `azd ai agent show --output json` és a `azd ai agent doctor` |
| A Foundry nem éri el a fürtöt | `foundry-router` terheléselosztó IP-címmel rendelkezik, a bejövő szabály illeszkedik rá, és a régió nem szerepel az ismert problémák listáján |
| Az AKS-beállítást nem ismeri fel a következő: `azd` | A következőt állítottad be: `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` a **rendszerhéjban, és a** bővítményed támogatja a saját AKS-fürt használatát `microsoft.foundry` (azaz a BYO AKS-t) (a hivatalos minta megjegyzi, hogy az alapértelmezett csomag még nem feltétlenül tartalmaz előzetes verziójú képességet) |
| `kubectl` nem a megfelelő fürtöt jeleníti meg, vagy bejelentkezést kér | `KUBECONFIG` az adott lecke fájljára mutat **ebben a rendszerhéjban**. Futtasd a következőt: `kubectl config current-context`, majd futtasd újra a következőt: `kubelogin convert-kubeconfig -l azurecli` is |

A részletesebb diagnosztikáért tekintsd meg a hivatalos
[hibaelhárítási útmutatót](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

A lekéréses kérelmek kiértékelési kapuihoz, a füsttesztekhez és az ügynökverziók szakaszos előléptetéséhez lásd:
[13. lecke: CI/CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

A lekéréses kérelmek kiértékelési kapuihoz, a füsttesztekhez és az ügynökverziók szakaszos előléptetéséhez lásd:
[13. lecke: CI/CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

---

## 9. Erőforrások törlése

Az AKS-csomópontok, a tárolóregiszter, a tárhely és a modell üzembe helyezése továbbra is pénzbe kerül, amíg nem törlöd
őket. Ha végeztél, kövesd a szervezeted által jóváhagyott eljárást; például töröld azt az
erőforráscsoportot, amely a Foundry-erőforrásokat tartalmazza:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Ha az AKS-fürtöt ehhez a leckéhez hoztad létre, külön töröld, és távolítsd el a helyi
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

A tesztek minden előzetes követelményt ellenőriznek (és azt is, hogy mindegyik meghiúsulhat), az Azure CLI- és
ARM REST-tulajdonságnevek helyességét, azt, hogy a jelentés soha ne írjon ki erőforrás-azonosítókat, valamint a jegyzék invariánsait:
(az AKS-kapcsolatot, a tároló üzembe helyezését, a `codeConfiguration`)nélküliséget, valamint azt, hogy az ügynök elindul és válaszol
`/readiness` folyamaton belül. A CI a jegyzéken is futtatja a `azd ai agent doctor --local-only` teszteket.

---

## Gyakorlati feladatok

1. **Keresd meg a hibát.** Mentsd el a következő parancs kimenetét: `az aks show` egy tesztfürthöz, majd futtasd az előzetes ellenőrzést.
   Javítsd ki az összes sikertelen ellenőrzést, vagy magyarázd meg, miért nem módosítható egy már meglévő fürt.
2. **Válassz üzemeltetési környezetet.** A következőkhöz: (egy) hackathon-bemutatóhoz, (b) egy olyan bankhoz, amelynek szabályzata szerint minden számításnak
   a saját előfizetéséhez tartozó Kubernetes-fürtön kell futnia, valamint (c) egy Kubernetes-szakértelemmel nem rendelkező csapathoz döntsd el, hogy
   a Foundry által felügyelt üzemeltetést vagy a saját AKS-fürt használatát választanád, és indokold meg.
3. **Olvasd el a jegyzéket.** A(z) `azure.yaml`fájlban keresd meg azt a sort, amely meghatározza, hol fut az ügynök. Mi
   történik ugyanazzal a `azure.yaml` beállítással, ha törlöd?
4. **Térképezd fel az identitásokat.** Minden lépésnél (– a képletöltésnél, a munkamenet-pillanatkép mentésénél, a modellhívásnál és a
   Foundry-bővítmény telepítésénél)– nevezd meg, melyik identitás végzi a műveletet.
5. **Alakíts át egy 4. leckében készített ügynököt.** Mit kell megváltoztatnod a 4. lecke `azure.yaml` fájljában, hogy üzembe helyezd
   az ügynököt AKS-en, és a 4. lecke mely funkcióiról kell lemondanod?

---

## Források

- [Hosztolt ügynök a saját AKS-fürtödön (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Rövid útmutató: Hosztolt ügynök üzembe helyezése AKS-en (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Előfeltételek és AKS-követelmények (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektúra és erőforrások (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funkciók elérhetősége és korlátozások (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Hálózati és tűzfalszabályok konfigurálása saját AKS-fürt használatához (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Erőforrások manuális előkészítése hosztolt ügynökökhöz a saját AKS-fürtön](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Hosztolt ügynökök hibaelhárítása a saját AKS-fürtön](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Hivatalos minta: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosztolt ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Az Azure Kubernetes Service dokumentációja](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->