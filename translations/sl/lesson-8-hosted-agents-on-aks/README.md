# Lekcija 8: Gostovani agenti v lastnem gruči AKS (Predogled)

V [Lekciji 4](../lesson-4-agentdeployment/README.md) ste uvedli gostovanega agenta, Microsoft
Foundry pa ga je izvajal namesto vas. V [Lekciji 5](../lesson-5-hosted-agents-production/README.md) ste
se naučili, kako ga upravljati. Za številne ekipe je to prava točka, kjer se lahko ustavijo.

Nekatere organizacije imajo še eno zahtevo: **obremenitve agentov morajo delovati znotraj
meje Kubernetes, ki jo že upravljajo**, z lastnim omrežjem, pravilniki, nadzorom in
načrtovanjem zmogljivosti. Funkcija Foundry **gostovani agent v lastni gruči AKS** imenovana tudi
**uporaba lastnega AKS (BYO AKS)**, je namenjena prav temu primeru. Vaš agent deluje v gruči
Azure Kubernetes Service (AKS) ki je v vaši lasti, **Foundry Agent Service pa ostaja mesto, kjer
agenta uvedete, upravljate različice in ga prikličete**.

> **Predogled.** Gostovani agent v lastni gruči AKS je v **javni predogledni različici**. Veljajo
> [dodatni pogoji uporabe za predogledne različice Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> nabor funkcij se lahko spremeni, Microsoftov lastni vzorec pa je opisan kot *ne* predloga, pripravljena za
> produkcijsko uporabo. Potrebujete tudi naročnino in regijo, ki sta omogočeni za
> predogledno različico. Vozlišča AKS, uvedba modela, register vsebnikov, shramba in telemetrija so
> **plačljivi viri Azure**.

> **Kaj je preverjeno v tem skladišču.** Orodje za predhodno preverjanje, vzorčni agent,
> manifest in preizkusi v tej lekciji so zajeti v preverjanjih CI brez povezave, za katera ne potrebujete računa Azure.
> Slika vsebnika je bila izdelana lokalno: `/readiness` je vrnil HTTP 200, preverjanje stanja Dockerja pa
> je bilo uspešno. Potek dela, gostovan v GitHubu, še ni bil zagnan. Koraki za
> pripravo, uvedbo in preverjanje gruče sledijo dokumentaciji Microsoft Learn in
> uradnemu vzorcu, vendar jih ta tečaj **ni izvedel od začetka do konca**: potrebujejo naročnino, omogočeno za predogledno različico,
> in plačljiva vozlišča AKS. Zlasti `gpt-5.1` uvedba z
> `FoundryChatClient` je izbira tega tečaja; uradni vzorec uporablja `gpt-oss-120b`. Preden načrtujete uporabo funkcije, preverite
> [članek o razpoložljivosti funkcij](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> za najnovejše stanje.

## Cilji učenja

Ob koncu te lekcije boste znali:

- Odločiti se, kdaj agenta gostiti v **lastni gruči AKS** namesto v okolju, ki ga upravlja Foundry.
- Pojasniti, **kdo upravlja kateri del** (Foundry, vi in Azure) ter katere **identitete** so vključene.
- Našteti omejitve **predogledne različice** ki vplivajo na zasnovo, preden začnete graditi.
- **Preveriti gručo AKS** glede na dokumentirane zahteve z orodjem za predhodno preverjanje, ki ga je mogoče zagnati.
- Prebrati `azure.yaml` ki poveže projekt Foundry z gručo in uvede **vsebnik**
  z gostovanim agentom.
- Uvesti, priklicati in nadzorovati agenta ter vedeti, katere dele morate nadzorovati sami.

---

## Predpogoji

1. Dokončali ste [Lekcijo 4](../lesson-4-agentdeployment/README.md) (in veste, kaj je gostovani agent)
   ter prebrali [Lekcijo 5](../lesson-5-hosted-agents-production/README.md).
2. Naročnina Azure in regija, **omogočeni za predogledno različico BYO AKS**. Da lahko Foundry ustvari
   podporne identitete in dodelitve vlog, mora imeti vaš račun **vlogo Owner**, ali
   **Contributor** ter vlogo **Role Based Access Control Administrator**, za naročnino.
   Skrbnik lahko te vire vnaprej pripravi ročno; glejte
   [ročno pripravo virov](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvote za uvedbo `gpt-5.1` Global Standard in za skupino vozlišč agentov AKS.
4. Lokalna orodja: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ali novejši**, Python 3.13,
   `kubectl` in Azure `kubelogin`.
5. Razširitve, ki jih uporablja predogledna različica:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Za dele te lekcije, ki ne potrebujejo povezave (orodje za predhodno preverjanje in preizkuse) potrebujete samo odvisnosti tečaja
iz korenske mape skladišča (`python -m pip install -r requirements.txt`).

---

## 1. Zakaj gostiti agente v lastni gruči AKS?

Predstavljajte si, da izbirate, **kje bo delovala računska infrastruktura**. Koda agenta, protokol Responses in
način priklica agenta ostanejo enaki. Spremeni se samo lastnik osnovnih računalnikov.

| Izberite ... | Kdaj |
|---|---|
| **gostovanje, ki ga upravlja Foundry** (Lekciji 4 in 5) | Želite čim manj operativnega dela. Microsoft upravlja gostovalno infrastrukturo. To je privzeta možnost z največ funkcijami. |
| **Vaša lastna gruča AKS** (ta lekcija) | Pravilniki zahtevajo, da se obremenitve izvajajo znotraj vaše meje Kubernetes; že uporabljate upravljanje AKS, omrežje, nadzor in postopke za zmogljivost; ali pa za računalniško infrastrukturo agenta potrebujete omrežje, identitete, shrambo in register, ki jih upravlja stranka. |

Odgovornost je **deljena**:

| Microsoft upravlja | Vi upravljate |
|---|---|
| Foundry Agent Service in njegove API-je | gručo AKS, skupine vozlišč, različice Kubernetes in slike vozlišč |
| uvajanje in posodabljanje komponent Foundry, nameščenih v vaši gruči | navidezna omrežja, DNS, poti, požarne zidove in zasebne končne točke |
| orkestracijo agentov in usmerjanje preverjenih klicev | upravljane identitete, dodelitve vlog, shrambo in Azure Container Registry |
| stanje storitve Foundry | kodo agenta, slike vsebnikov, zmogljivost gruče in lasten nadzor |

> **Ključna točka:** BYO AKS prenese **upravljanje** na vas. Če nihče v vaši ekipi ne želi nameščati popravkov za slike
> in prilagajati velikosti skupin vozlišč, ostanite pri gostovanju, ki ga upravlja Foundry.

---

## 2. Kako deluje

Foundry ostaja **vstopna točka storitve**. Agent deluje kot obremenitev Kubernetes v
namenski, izolirani skupini vozlišč v vaši gruči. Komponente, ki jih namesti Foundry, (razširitev AKS)
pretvorijo uvedbe agentov v vire Kubernetes in jim usmerjajo zahteve.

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

Pet identitet zagotavlja ločitev odgovornosti. Če veste, katera je katera, si prihranite ure
odpravljanja napak:

| Identiteta | Namen |
|---|---|
| **Vi (upravljavec)** | Ustvari konfiguracijo gostovanja in uvede agente. Delujoči agent je ne uporablja. |
| **Upravljana identiteta gostovanja** | Foundry jo uporablja za namestitev in upravljanje komponent Foundry v vaši gruči. |
| **Upravljana identiteta obremenitve** | Obremenitve agentov jo uporabljajo za dostop do shrambe posnetkov sej. |
| **Identiteta kubelet AKS** | Preveri pristnost vozlišča, ko iz Azure Container Registry prenese vašo sliko agenta. Vsebnik agenta ne prenese lastne slike. |
| **Identiteta primerka agenta** | Identiteta samega uvedenega agenta. Potrebuje dostop do vašega **modela**. |

Seje agentov se začasno ustavijo in nadaljujejo tako, da se domači imenik vsake seje arhivira v
račun za shranjevanje **ki je v vaši lasti**. Microsoft upravlja njegovo vsebino, ki se lahko spremeni ali izbriše
brez obvestila. Obravnavajte jo kot stanje platforme, ne kot prostor za lastne podatke.

Preberite celoten članek o [arhitekturi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
za poteke omrežnega prometa, notranji TLS in upravljanje potrdil.

---

## 3. Pred gradnjo preverite omejitve

Številne funkcije gostovanih agentov delujejo enako pri obeh možnostih gostovanja, vendar ne vse. Načrtujte
ob upoštevanju teh razlik (stanje predogledne različice decembra 2026; vedno znova preverite
[članek o razpoložljivosti funkcij](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**V predogledni različici ni podprto:**

- **Uvajanje iz izvorne kode.** Funkcija iz Lekcije 4 `azure.yaml` uporablja `codeConfiguration`. V gruči AKS morate
  namesto tega zagotoviti **sliko vsebnika** zato ima ta lekcija svoj vzorec.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Neposredna objava v Microsoft 365 Copilot in Teams.
- Ukazi za računanje sej in izpostavljena vrata sej.
- Upravljanje z Azure Policy za izhodni promet, posnetki pomnilnika ob zagonu in zasebni katalog veščin.
- Orodje **Microsoft Copilot**. je izvajalno okolje za agentske pozive; (glejte
  [Lekcijo 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  zato tukaj ni relevantno.

**Na voljo, vendar z razlikami:**

- Število sočasnih sej je odvisno od **zmogljivosti vaše skupine vozlišč,**, ne pa od fiksne omejitve platforme.
- Pravilnik za izhodni omrežni promet je na voljo, razen za glave, ki temeljijo na skrivnostih.
- Terraform deluje kot **samostojni** Terraform, ne pa prek `azd`.
- Registre drugih ponudnikov (JFrog, Harbor) lahko uporabljate prek ponudnika poverilnic Kubernetes, ki ga
  namestite v vozlišča.

**Znana težava:** v regijah Japan West, Poland Central, Switzerland West, UK West in West Central US
promet od Foundryja do vaše gruče poteka prek **javnega** omrežja, tudi z navideznim omrežjem po meri.
omrežja.

---

## 4. 1. korak: Preverite svojo gručo

Grozd, ki je skoraj ustrezen, povzroči pozno in počasno odpoved. Predogledna različica zahteva določene nastavitve, zato
jih najprej preverite. Ta lekcija vključuje [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), majhno orodje, ki
prebere izhod ukaza `az aks show` in vsako dokumentirano zahtevo označi kot **PASS**, **FAIL**
ali **WARN**.

| Področje | Zahteva |
|---|---|
| Gruča | AKS **Standard** (ne Automatic), Kubernetes **1.31 ali novejši**, upravljana identiteta (ne pa glavni storitveni račun) |
| Omrežje | **Azure CNI Overlay** ali **Azure CNI Pod Subnet**, z omogočenim **pravilnikom omrežja** kubenet in Azure CNI Node Subnet ne ustrezata (kubenet in Azure CNI Node Subnet ne ustrezata) |
| Identiteta | **izdajatelj OIDC** in **Workload Identity** sta omogočena |
| Skupina agentov | Namenska **uporabniška** skupina na **Azure Linux** z **`KataVmIsolation`**, vsaj enim vozliščem, sliko vozlišča `AKSAzureLinux-V3katagen2-202608.14.0` ali novejšo in oznako `agents.ai.azure.com/sandbox-node=true` |
| Stanje | Gruča **in** skupina agentov obe poročata `Succeeded` |
| Regija | Gruča je v **isti regiji** kot račun Foundry, v isti naročnini |

Zaženite ga v svoji gruči (v načinu samo za branje; izvaja samo klice `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Lahko pa ga zaženete nad shranjenim izhodom, brez dostopa do Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Tako je videti gruča z nekaj napakami (to je sintetični primer):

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

Izhodna koda je `0` če ni napak, `1` če zahteva ni izpolnjena in `2` če gruče
ni mogoče prebrati, zato ga lahko uporabite v cevovodu. Nikoli ne izpiše ID-jev naročnin ali virov.

> **Uspešen rezultat je nujen, vendar ne zadosten.** Orodje ne preverja omrežja in
> pravil požarnega zidu, dovoljenj, kvot ali omogočenosti predogledne različice.

Nimate združljive gruče? Uradno vzorčno skladišče,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
vsebuje `provision_aks` skript, ki jo ustvari (Azure CNI Overlay, OIDC, Workload Identity
in skupino vozlišč Kata sandbox). Zaženite ga enkrat brez `-Apply` da najprej pregledate načrt, nato pa zaženite
predhodno preverjanje ustvarjene gruče.

---

## 5. 2. korak: Načrtujte omrežje in dovoljenja

Foundry mora doseči vašo gručo, agenti pa svoje odvisnosti. Preglejte
[omrežna pravila in pravila požarnega zidu](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**pred** pripravo virov. Najpomembnejše točke:

- **Vhodni promet.** Foundry dostopa do `foundry-router` storitve v gruči. Pri zasebnem
  omrežju dovolite TCP 443 iz podomrežja, delegiranega Foundryju, (z `/27` velikostjo podomrežja vsaj
  delegiranega za `Microsoft.App/environments`) notranji izravnalnik obremenitve. Če vaš račun Foundry
  ne uporablja vstavljanja v zasebno navidezno omrežje (in v spodaj navedenih regijah z znano težavo),
  Foundry namesto tega uporablja **javni** izravnalnik obremenitve: dovolite TCP 443 do njegovega naslova IP iz
  `AzureMachineLearning` oznake storitve (`AzureCloud` v regijah East US 2 in Sweden Central)in pred njega ne
  postavljajte posredniškega strežnika ali požarnega zidu za spletne aplikacije, ki prekine TLS.
- **Izhodni promet.** Dovolite razširitev AKS, Microsoft Container Registry, Microsoft Entra ID,
  vaš register, shrambo posnetkov sej, telemetrijo in končne točke Foundry. Ne uporabljajte
  pregledovanja TLS za nadzorno ravnino AKS, Microsoft Container Registry ali prijavo v Entra.
- **Blokiranje teh končnih točk lahko povzroči časovno prekoračitev priprave virov ali posodobitev razširitve,**, zato je
  zastoj `azd provision` pogosto posledica težave s požarnim zidom.

---

## 6. 3. korak: Preberite agenta in manifest

Vzorec je namenoma majhen, da je **gostovanje** osrednja tema lekcije, ne pa agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je običajen agent Microsoft Agent Framework, ki ga streže
`ResponsesHostServer`, tako kot v Lekciji 4. Dodano je le eno orodje,
`describe_runtime`, ki poroča o dejstvih glede procesa, ki odgovarja na (ime gostitelja, različico Pythona
in o tem, ali so prisotne spremenljivke storitve Kubernetes). Navodila modelu naročajo, naj poroča
samo tisto, kar vrne orodje, zato agent nikoli *ne trdi* da deluje v AKS brez dokazov.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** zgradi sliko. Slika gostovanega agenta mora poslušati
na vratih **8088** in odgovarjati `/readiness`, kot to počne lekcija 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** je mesto, kjer se pojavi BYO AKS. Pomembni so trije deli:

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

- `agentHosting.clusterResourceId` pove `azd` s katero gručo povezati projekt Foundry.
  Brez tega `azd` ne ustvari te povezave. (Če vir Foundry ustvarite v
  portalu Azure in izberete **Povezana gruča AKS**, portal vzpostavi povezavo, zato
  odstranite ta blok.)
- `docker` z `remoteBuild: true` uvede **vsebnik**. Ni `codeConfiguration`,
  ker uvedba izvorne kode v AKS ni podprta.
- Uvedba modela je `gpt-5.1`, kar je standard tečaja. Uradni Microsoftov primer uporablja
  `gpt-oss-120b` in zanj zamenja odjemalske knjižnice; ta primer uporablja enako
  `FoundryChatClient` kot preostali del tečaja.

> **Opomba.** Račun Foundry in gruča AKS morata biti v **isti regiji** in isti
> naročnini. Nastavite `AZURE_LOCATION` na regijo gruče.

---

## 7. korak 4: Zagotavljanje virov in uvedba

Te ukaze zaženite iz `lesson-8-hosted-agents-on-aks`. Ustvarijo zaračunljive vire. Zamenjajte
nadomestna mesta s svojimi vrednostmi in **jih nikoli ne objavite**; `azd` vrednosti okolja shranjuje v
mapi, ki jo Git prezre, `.azure/` .

**1. Omogočite predogled v lupini, v kateri se izvaja `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Ustvarite okolje in ga povežite z gručo:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Zagotovite vire Foundry (račun, projekt, model in povezavo z AKS), nato pa uvedite agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Nadaljujte, ko JSON vsebuje `instance_identity.principal_id`. To je **primerek agenta
identiteta** iz 2. koraka.

**4. Agentu omogočite dostop do modela.** Razširitev vam te vloge ne dodeli. Uporabite
identiteto **primerka agenta** kot principal, ne identitete gostovanja ali delovne obremenitve, in jo omejite na
račun Foundry, v katerem gostuje uvedeni model:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Preverite pripravljenost in se pogovorite z agentom:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Drugi odgovor mora vsebovati `ORCHID`, kar kaže, da je seja Foundry ohranila
pogovor. `azd ai agent doctor` ne preizkuša klicev modela, zato je klic dejanski preizkus.
Dodelitve vlog se lahko uveljavljajo nekaj minut; če prvi klic spodleti z
napako pri avtorizaciji, počakajte in poskusite znova.

---

## 8. korak 5: Preverjanje in upravljanje

Uporabite ukaze, ki omogočajo samo **branje,** da vidite, kako je Foundry namestil vašega agenta. Foundry upravlja te
vire, zato si jih oglejte, vendar jih ne spreminjajte.

Vsa tri orodja Kubernetes (`az aks get-credentials`, `kubelogin` in `kubectl`) morajo uporabljati
isto **datoteko kubeconfig.**. Ta lekcija uporablja namensko datoteko, da ukazi ne morejo spreminjati kontekstov
drugih gruč, in nastavi `KUBECONFIG` tako, da jo najdejo vsa orodja. Spremenljivka okolja
velja samo v trenutni lupini, zato vse te ukaze zaženite v isti seji.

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

Na seznamu imenskih prostorov poiščite `foundry-system` in imenski prostor svojega projekta. Storitev
`foundry-router` mora imeti naslov IP izravnalnika obremenitve, (ne pa `<pending>`) njena gručna enota pa mora biti
v stanju `Ready`. Mapa `.azure/` je prezrta v Gitu, zato datoteka kubeconfig nikoli ne konča v objavi.

Dnevnike samega agenta si oglejte prek Foundryja z ID-jem seje, ki ga izpiše `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

V AKS ima opazljivost dve plasti. Foundry beleži **sledi klicev na strani storitve** v vir
Application Insights, povezan z vašim projektom. **Sami** ste odgovorni za stanje vozlišč,
Kubernetes, omrežja, registra in shrambe ter za vse zbiralnike OpenTelemetry, ki jih uporabljate.

**Odpravljanje težav**

| Simptom | Preverjanje |
|---|---|
| `azd provision` ali namestitev razširitve poteče | Odhodna pravila za razširitev AKS in končne točke Microsoft Container Registry |
| `azd provision` spodleti z napako dovoljenj | Potrebujete vlogo Owner ali kombinacijo vlog Contributor in Role Based Access Control Administrator. Sicer naj skrbnik [ročno pripravi vire](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Klic ne uspe zaradi napake pri avtorizaciji modela | Vloga je dodeljena **principal-u primerka agenta** in omejena na **račun, ki gosti model**; Počakajte, da se spremembe uveljavijo |
| Še ni `instance_identity.principal_id` prisoten | Uvedba še ni končana. Počakajte in znova zaženite `azd ai agent show --output json` ter `azd ai agent doctor` |
| Foundry ne more doseči gruče | `foundry-router` ima naslov IP izravnalnika obremenitve, vhodno pravilo se ujema z njim, regija pa ni na seznamu znanih težav |
| Nastavitve AKS ne prepozna `azd` | V tej lupini ste nastavili `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` v **tej** lupini, vaša `microsoft.foundry` razširitev pa podpira BYO AKS (uradni primer navaja, da standardni paket morda še ne vključuje zmogljivosti v predogledu) |
| `kubectl` prikazuje napačno gručo ali zahteva vpis | `KUBECONFIG` kaže na datoteko te lekcije **v tej lupini**. Zaženite `kubectl config current-context`, nato pa znova zaženite `kubelogin convert-kubeconfig -l azurecli` še enkrat |

Glejte uradni
[vodnik za odpravljanje težav](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
za podrobnejšo diagnostiko.

Za ocenjevalna vrata pri zahtevkih za združitev, hitre preizkuse in postopno promocijo različic agentov glejte
[Lekcija 13: CI/in CD za agente](../lesson-13-agent-cicd/README.md).

Za ocenjevalna vrata pri zahtevkih za združitev, hitre preizkuse in postopno promocijo različic agentov glejte
[Lekcija 13: CI/in CD za agente](../lesson-13-agent-cicd/README.md).

---

## 9. Čiščenje

Vozlišča AKS, register, shramba in uvedba modela še naprej povzročajo stroške, dokler jih ne izbrišete
jih. Ko končate, upoštevajte odobreni postopek svoje organizacije, na primer izbrišite
skupino virov, v kateri so viri Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Če ste gručo AKS ustvarili za to lekcijo, jo izbrišite posebej in odstranite lokalno datoteko
kubeconfig, da za vami ne ostanejo poverilnice za gručo. Ne brišite virov, ki niso vaši.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Preizkusite dele brez povezave

V korenskem imeniku repozitorija zaženite:

```bash
python -m unittest -v tests.test_aks_hosting
```

Preizkusi preverijo vsako zahtevo pred preverjanjem pogojev (in da lahko vsaka od njih spodleti), tako črkovanje lastnosti v Azure CLI in
ARM REST, da poročilo nikoli ne izpiše ID-jev virov, ter nespremenljivosti manifesta
(poveže AKS, uvede vsebnik, brez `codeConfiguration`), ter da se agent zažene in odgovarja
`/readiness` v istem procesu. CI prav tako zažene `azd ai agent doctor --local-only` za manifest.

---

## Praktične vaje

1. **Poiščite napako.** Shranite izhod ukaza `az aks show` za preskusno gručo in zaženite preverjanje predpogojev.
   Odpravite vsako neuspešno preverjanje ali pojasnite, zakaj ga v obstoječi gruči ne morete spremeniti.
2. **Izberite gostovanje.** Za (a)) predstavitev na hackathonu, (b)) banko, katere pravilnik zahteva, da je vsa računska moč znotraj
   Kubernetesa v njeni naročnini, in (c)) ekipo brez strokovnega znanja o Kubernetesu se odločite med
   gostovanjem, ki ga upravlja Foundry, in lastno gručo AKS ter utemeljite izbiro.
3. **Preberite manifest.** V datoteki `azure.yaml`poiščite vrstico, ki določa, kje se agent izvaja. Kaj
   se zgodi z istim `azure.yaml` če jo izbrišete?
4. **Preslikajte identitete.** Za vsak korak (pridobivanje slike, posnetek seje, klic modela in namestitev razširitve
   Foundry)navedite identiteto, ki ga izvede.
5. **Pretvorite agenta iz lekcije 4.** Kaj morate spremeniti v datoteki `azure.yaml` lekcije 4, da uvedete
   agenta v AKS, in katere funkcije iz lekcije 4 bi izgubili?

---

## Viri

- [Gostovani agent v lastni gruči AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hitri začetek: Uvedba gostovanega agenta v AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Predpogoji in zahteve za AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arhitektura in viri (predogled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Razpoložljivost funkcij in omejitve (predogled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfiguracija omrežja in pravil požarnega zidu za BYO-AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ročna priprava virov za gostovane agente v lastni gruči AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Odpravljanje težav z gostovanimi agenti v lastni gruči AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Uradni primer: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Gostovani agenti v storitvi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentacija za Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->