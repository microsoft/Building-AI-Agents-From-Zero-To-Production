# Lekcija 8: Gostovani agenti v lastni gruči AKS (Predogled)

V [Lekcija 4](../lesson-4-agentdeployment/README.md) ste namestili gostovanega agenta, Microsoft
Foundry pa ga je zagnal namesto vas. V [Lekcija 5](../lesson-5-hosted-agents-production/README.md) ste
se naučili, kako ga upravljati. Za številne ekipe je to prava točka, kjer se lahko ustavijo.

Nekatere organizacije imajo še eno zahtevo: **obremenitve agentov se morajo izvajati znotraj
meje Kubernetes, ki jo že upravljajo**, z lastnim omrežjem, pravilniki, nadzorom in
načrtovanjem zmogljivosti. Funkcija Foundry **gostovani agent v lastni gruči AKS** imenovana tudi
**uporaba lastnega AKS (BYO AKS)**, je namenjena prav temu primeru. Agent se izvaja v gruči storitve Azure
Kubernetes Service (AKS) ki je v vaši lasti, medtem ko **Foundry Agent Service ostane mesto, kjer
agenta namestite, upravljate njegove različice in ga prikličete**.

> **Predogled.** Gostovani agent v lastni gruči AKS je v **javni predogledni različici**. Veljajo
> [dodatni pogoji uporabe za predoglede Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> nabor funkcij se lahko spremeni, Microsoftov lastni primer pa je opisan kot *ne* predloga, pripravljena za
> produkcijo. Potrebujete tudi naročnino in regijo, omogočeni za
> predogled. Vozlišča AKS, uvedba modela, register vsebnikov, shramba in telemetrija so plačljivi
> **viri Azure**.

> **Kaj je preverjeno v tem skladišču.** Orodje za predhodno preverjanje, vzorčni agent,
> manifest in testi v tej lekciji so zajeti s preverjanji CI brez povezave, pri katerih ne potrebujete računa Azure.
> Slika vsebnika je bila ustvarjena lokalno: `/readiness` vrnil je HTTP 200, preverjanje stanja Docker pa
> je bilo uspešno. Potek dela, gostovan v GitHubu, še ni bil zagnan. Koraki za
> zagotavljanje virov, uvajanje in preverjanje gruče sledijo Microsoft Learn in
> uradnemu vzorcu, vendar jih ta tečaj **ni izvedel od začetka do konca**: za to sta potrebna naročnina z omogočenim predogledom in
> plačljiva vozlišča AKS. Zlasti je `gpt-5.1` uvajanje z
> `FoundryChatClient` izbira tega tečaja; uradni vzorec uporablja `gpt-oss-120b`. Pred načrtovanjem uporabe funkcije preverite
> [članek o razpoložljivosti funkcij](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> za najnovejše stanje.

## Cilji učenja

Ob koncu te lekcije boste znali:

- se odločiti, kdaj agenta gostiti v **lastni gruči AKS** namesto v gostovanju, ki ga upravlja Foundry.
- Pojasniti, **kdo upravlja kaj** (Foundry, vi in Azure) ter katere **identitete** so vključene.
- Našteti omejitve **predogledne različice** ki vplivajo na vašo zasnovo, še preden jo začnete graditi.
- **Preveriti gručo AKS** glede na dokumentirane zahteve z izvedljivim orodjem za predhodno preverjanje.
- Prebrati `azure.yaml` ki poveže projekt Foundry z gručo in uvede **vsebnik**
  z gostovanim agentom.
- Uvesti, priklicati in nadzirati agenta ter vedeti, katere dele morate nadzirati sami.

---

## Pogoji

1. Dokončali ste [Lekcijo 4](../lesson-4-agentdeployment/README.md) (in veste, kaj je gostovani agent)
   ter prebrali [Lekcijo 5](../lesson-5-hosted-agents-production/README.md).
2. Naročnina in regija Azure **z omogočeno predogledno različico BYO AKS**. Da lahko Foundry ustvari
   podporne identitete in dodelitve vlog, vaš račun potrebuje vlogo **Owner**, ali
   **Contributor** ter **Role Based Access Control Administrator**, za naročnino.
   Namesto tega jih lahko vnaprej zagotovi skrbnik; glejte
   [ročno pripravo virov](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvota za uvedbo `gpt-5.1` Global Standard in za nabor vozlišč agenta AKS.
4. Lokalna orodja: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ali novejši**, Python 3.13,
   `kubectl` in Azure `kubelogin`.
5. Razširitve, ki jih uporablja predogledna različica:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Za dele te lekcije, ki ne zahtevajo povezave (orodje za predhodno preverjanje in teste) potrebujete samo
odvisnosti tečaja iz korenske mape skladišča (`python -m pip install -r requirements.txt`).

---

## 1. Zakaj gostiti agente v lastni gruči AKS?

Razmišljajte o tem kot o izbiri, **kje se izvaja računska obremenitev**. Koda agenta, protokol Responses in
način klicanja agenta ostanejo enaki. Spremeni se samo lastništvo osnovnih računalnikov.

| Izberite ... | Kdaj |
|---|---|
| **gostovanje, ki ga upravlja Foundry** (Lekciji 4 in 5) | Želite čim manj operativnega dela. Microsoft upravlja infrastrukturo gostovanja. To je privzeta možnost z največ funkcijami. |
| **Vaša lastna gruča AKS** (ta lekcija) | Pravilnik zahteva, da se obremenitve izvajajo znotraj vaše meje Kubernetes; že imate uveljavljene prakse za upravljanje AKS, omrežje, nadzor in zmogljivost; ali pa za računsko okolje agenta potrebujete omrežje, identitete, shrambo in register, ki jih upravljate sami. |

Odgovornost je **deljena**:

| Microsoft upravlja | Vi upravljate |
|---|---|
| Foundry Agent Service in njegove API-je | gručo AKS, nabore vozlišč, različice Kubernetes in slike vozlišč |
| uvajanje in posodabljanje komponent Foundry, nameščenih v vaši gruči | navidezna omrežja, DNS, poti, požarne zidove in zasebne končne točke |
| orkestracijo agentov in usmerjanje preverjenih klicev | upravljane identitete, dodelitve vlog, shrambo in Azure Container Registry |
| stanje storitve Foundry | kodo agenta, slike vsebnikov, zmogljivost gruče in lastni nadzor |

> **Ključna točka:** BYO AKS prenaša **upravljanje** na vas. Če nihče v vaši ekipi ne želi popravljati slik
> vozlišč in prilagajati velikosti naborov vozlišč, ostanite pri gostovanju, ki ga upravlja Foundry.

---

## 2. Kako deluje

Foundry ostane **vstopna točka storitve**. Agent se izvaja kot delovna obremenitev Kubernetes v
namenskem, izoliranem naboru vozlišč v vaši gruči. Komponente, ki jih namesti Foundry, (razširitev AKS)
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

Odgovornosti ločuje pet identitet. Če veste, katera je katera, si prihranite ure
odpravljanja napak:

| Identiteta | Namen |
|---|---|
| **Vi (upravljavec)** | Ustvari konfiguracijo gostovanja in uvede agente. Ne uporablja je delujoči agent. |
| **Upravljana identiteta gostovanja** | Foundry jo uporablja za namestitev in upravljanje komponent Foundry v vaši gruči. |
| **Upravljana identiteta delovne obremenitve** | Delovne obremenitve agentov jo uporabljajo za dostop do shrambe posnetkov sej. |
| **Identiteta kubelet storitve AKS** | Preverja pristnost vozlišča, ko ta iz storitve Azure Container Registry pridobiva sliko vašega agenta. Vsebnik agenta slike ne pridobiva sam. |
| **Identiteta primerka agenta** | Identiteta samega uvedenega agenta. Potrebuje dostop do vašega **modela**. |

Seje agentov se zaustavijo in nadaljujejo tako, da se domači imenik posamezne seje arhivira v
račun za shranjevanje **v vaši lasti**. Microsoft upravlja njegovo vsebino, ki se lahko spremeni ali izbriše
brez predhodnega obvestila. Obravnavajte jo kot stanje platforme, ne kot mesto za lastne podatke.

Preberite celoten članek o [arhitekturi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
za potek omrežnega prometa, notranji TLS in upravljanje potrdil.

---

## 3. Pred gradnjo preverite omejitve

Številne funkcije gostovanih agentov delujejo enako pri obeh možnostih gostovanja, vendar ne vse. Pri načrtovanju
upoštevajte te razlike (stanje predogledne različice decembra 2026; vedno znova preverite
[članek o razpoložljivosti funkcij](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**V predogledni različici ni podprto:**

- **Uvajanje iz izvorne kode.** funkcija iz Lekcije 4 `azure.yaml` uporablja `codeConfiguration`. V AKS morate
  namesto tega zagotoviti **sliko vsebnika** zato ima ta lekcija svoj vzorec.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Neposredno objavljanje v Microsoft 365 Copilot in Teams.
- Ukazi za računske seje in izpostavljena vrata sej.
- Upravljanje Azure Policy za izhodni promet, posnetke pomnilnika ob zagonu in zasebni katalog znanj.
- Orodje **Microsoft Copilot**. je izvajalno okolje za agentske pozive (glejte
  [Lekcijo 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  zato tukaj ni relevantno.

**Na voljo, vendar z razlikami:**

- Število sočasnih sej je odvisno od **zmogljivosti vašega nabora vozlišč**, in ne od fiksne omejitve platforme.
- Pravilnik za izhodni omrežni promet je na voljo, razen za glave, ki temeljijo na skrivnostih.
- Terraform deluje kot **samostojni** Terraform, ne pa prek `azd`.
- Registri drugih ponudnikov (JFrog, Harbor) delujejo prek ponudnika poverilnic Kubernetes, ki ga
  namestite na vozlišča.

**Znana težava:** na Japonskem zahodu, Poljski v osrednjem delu, Švici zahodu, Združenem kraljestvu zahodu in zahodu osrednjega dela ZDA
promet od Foundry do vaše gruče poteka prek **javnega** omrežja, tudi pri uporabi navideznega omrežja po meri
.

---

## 4. 1. korak: Preverite svojo gručo

Gruča, ki je skoraj ustrezna, povzroči pozno in dolgotrajno napako. Predogledna različica zahteva določene nastavitve, zato
jih najprej preverite. Ta lekcija vključuje [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), majhno orodje, ki
prebere izpis ukaza `az aks show` in vsako dokumentirano zahtevo označi kot **PASS**, **FAIL**
ali **WARN**.

| Področje | Zahteva |
|---|---|
| Gruča | AKS **Standard** (ne Automatic), Kubernetes **1.31 ali novejši**, upravljana identiteta (ne glavni uporabnik storitve) |
| Omrežje | **Azure CNI Overlay** ali **Azure CNI Pod Subnet**, s **omogočenim pravilnikom omrežja** kubenet in Azure CNI Node Subnet nista ustrezna (ne ustrezata) |
| Identiteta | **izdajatelj OIDC** in **Workload Identity** sta omogočena |
| Nabor agentov | namenski **User** nabor v sistemu **Azure Linux** z **`KataVmIsolation`**, vsaj enim vozliščem, sliko vozlišča `AKSAzureLinux-V3katagen2-202608.14.0` ali novejšo ter oznako `agents.ai.azure.com/sandbox-node=true` |
| Stanje | Gruča **in** nabor agentov oba poročata o stanju `Succeeded` |
| Regija | Gruča je v **isti regiji** kot račun Foundry, v isti naročnini |

Zaženite ga v svoji gruči (v načinu samo za branje; izvaja samo klice `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Lahko pa ga zaženete s shranjenim izpisom, brez dostopa do Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Takole je videti gruča z nekaj napakami (to je sintetični primer):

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

> **Uspešen rezultat je nujen, vendar ne zadosten.** Orodje ne preverja omrežnih in
> požarnozidnih pravil, dovoljenj, kvote ali omogočenosti predogledne različice.

Nimate združljive gruče? Uradno vzorčno skladišče,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
vključuje `provision_aks` skript, ki ustvari gručo (Azure CNI Overlay, OIDC, Workload Identity
in nabor peskovnika Kata). Zaženite ga enkrat brez `-Apply` da najprej pregledate načrt, nato pa zaženite
predhodno preverjanje ustvarjene gruče.

---

## 5. 2. korak: Načrtujte omrežje in dovoljenja

Foundry mora doseči vašo gručo, vaši agenti pa svoje odvisnosti. Preglejte
[omrežna pravila in pravila požarnega zidu](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**pred** zagotavljanjem virov. Najpomembnejše so običajno naslednje točke:

- **Vhodni promet.** Foundry dostopa do `foundry-router` storitve v gruči. Pri zasebnem
  omrežju dovolite TCP 443 iz podomrežja, dodeljenega storitvi Foundry, (ki je `/27` velikosti /24 ali večjega
  in je dodeljeno `Microsoft.App/environments`) njenemu notranjemu izravnalniku obremenitve. Če vaš račun Foundry
  ne uporablja vstavljanja v zasebno navidezno omrežje (ali je v eni od spodaj navedenih regij z znano težavo,),
  Foundry namesto tega uporabi **javni** izravnalnik obremenitve: dovolite TCP 443 do njegovega naslova IP iz
  `AzureMachineLearning` oznake storitve (`AzureCloud` v vzhodnem delu ZDA 2 in osrednjem delu Švedske), pred njim pa ne
  postavite posredniškega strežnika ali požarnega zidu za spletne aplikacije, ki prekine TLS.
- **Izhodni promet.** Dovolite razširitvi AKS, storitvi Microsoft Container Registry, Microsoft Entra ID,
  vašemu registru, shrambi posnetkov sej, telemetriji in končnim točkam Foundry. Ne uporabljajte
  pregledovanja TLS v ravnini nadzora AKS, storitvi Microsoft Container Registry ali prijavi Entra.
- **Blokiranje teh končnih točk lahko povzroči časovne prekoračitve pri zagotavljanju virov ali posodabljanju razširitev,**, zato je
  zastoj `azd provision` pogosto posledica težave s požarnim zidom.

---

## 6. 3. korak: Preberite agenta in manifest

Vzorec je namenoma majhen, da je **gostovanje** osrednja tema lekcije, ne pa agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je običajen agent Microsoft Agent Framework, ki ga streže
`ResponsesHostServer`, natanko tako kot v Lekciji 4. Edini dodatek je orodje,
`describe_runtime`, ki poroča o podatkih procesa, ki odgovarja na (ime gostitelja, različico Pythona
in o tem, ali so na voljo spremenljivke storitve Kubernetes). Navodila modelu povedo, naj poroča
samo tisto, kar orodje vrne, zato agent nikoli *ne trdi* da se izvaja v AKS brez dokazov.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** izdela sliko. Slika gostujočega agenta mora poslušati
na vratih **8088** in odgovoriti `/readiness`, kot to počne lekcija 4.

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

- `agentHosting.clusterResourceId` pove `azd` s katero gručo naj se poveže projekt Foundry.
  Brez tega `azd` ne ustvari te povezave. (Če ustvarite vir Foundry v
  portalu Azure in izberete **povezano gručo AKS**, portal vzpostavi povezavo, zato
  odstranite ta blok.)
- `docker` z `remoteBuild: true` uvede **vsebnik**. Ni `codeConfiguration`,
  ker uvedba izvorne kode v AKS ni podprta.
- Uvedba modela je `gpt-5.1`, standard tečaja. Uradni Microsoftov primer uporablja
  `gpt-oss-120b` in zamenja odjemalske knjižnice zanjo; ta primer ohrani enake
  `FoundryChatClient` kot preostali del tečaja.

> **Opomba.** Račun Foundry in gruča AKS morata biti v **isti regiji** in isti
> naročnini. Nastavite `AZURE_LOCATION` na regijo gruče.

---

## 7. 4. korak: zagotavljanje virov in uvedba

Te ukaze zaženite iz `lesson-8-hosted-agents-on-aks`. Ustvarijo plačljive vire. Zamenjajte
nadomestne vrednosti s svojimi in **jih nikoli ne objavite**; `azd` shranjuje vrednosti okolja v
mapo, prezrto v Gitu `.azure/` .

**1. Omogočite predogled v lupini, v kateri se izvaja `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Ustvarite okolje in ga usmerite na svojo gručo:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Zagotovite vire Foundry (račun, projekt, model in povezavo AKS), nato uvedite agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Nadaljujte, ko JSON vsebuje `instance_identity.principal_id`. To je **identiteta primerka
agenta** iz 2. koraka.

**4. Omogočite agentu dostop do modela.** Razširitev vam te vloge ne dodeli. Uporabite
glavnega uporabnika **primerka agenta** , ne identitete gostovanja ali delovne obremenitve, in omejite obseg na
račun Foundry, ki gosti uvedbo modela:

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
pogovor. `azd ai agent doctor` ne preizkusi klicev modela, zato je klic invoke pravi preizkus.
Dodelitve vlog se lahko uveljavijo šele čez nekaj minut; če prvi klic ne uspe z napako
pri avtorizaciji, počakajte in poskusite znova.

---

## 8. 5. korak: preverjanje in upravljanje

Uporabite **samo za branje** ukaze, da vidite, kako je Foundry postavil vašega agenta. Foundry upravlja te
vire, zato si jih oglejte, vendar jih ne spreminjajte.

Vsa tri orodja Kubernetes (`az aks get-credentials`, `kubelogin` in `kubectl`) morajo uporabljati
isto **datoteko kubeconfig**. Ta lekcija uporablja namensko datoteko, tako da ukazi ne morejo spreminjati vaših
drugih kontekstov gruče, in nastavi `KUBECONFIG` , da jo vsako orodje najde. Spremenljivka okolja
velja samo za trenutno lupino, zato vse te ukaze zaženite v eni seji.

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
`foundry-router` mora imeti naslov IP izravnalnika obremenitve (in ne `<pending>`) , njen pod pa mora biti
pripravljen `Ready`. Mapa `.azure/` je prezrta v Gitu, zato datoteka kubeconfig nikoli ne konča v objavi.

Preberite dnevnike samega agenta prek Foundry z ID-jem seje, ki ga izpiše `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

V AKS ima opazljivost dve plasti. Foundry beleži **sledi klicev na strani storitve** v vir
Application Insights, povezan z vašim projektom. **Sami** ste odgovorni za stanje vozlišč,
Kubernetes, omrežja, registra in shrambe ter za vse zbiralnike OpenTelemetry, ki jih izvajate.

**Odpravljanje težav**

| Simptom | Preverjanje |
|---|---|
| `azd provision` ali namestitev razširitve poteče | Izhodna pravila za končne točke razširitve AKS in Microsoft Container Registry |
| `azd provision` ne uspe z napako dovoljenj | Potrebujete vlogo Owner ali Contributor skupaj z vlogo Role Based Access Control Administrator. V nasprotnem primeru naj skrbnik [ročno pripravi vire](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Klic invoke ne uspe zaradi napake pri avtorizaciji modela | Vloga je dodeljena **glavnemu uporabniku** primerka agenta in omejena na **račun, ki gosti model**; počakajte na uveljavitev |
| Še ni `instance_identity.principal_id` na voljo | Uvedba še ni končana. Počakajte in znova zaženite `azd ai agent show --output json` ter `azd ai agent doctor` |
| Foundry ne more dostopati do gruče | `foundry-router` ima naslov IP izravnalnika obremenitve, vhodno pravilo se ujema z njim, regija pa ni na seznamu znanih težav |
| Nastavitve AKS ne prepozna `azd` | Nastavili ste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` v **tej** lupini, vaša `microsoft.foundry` razširitev pa podpira BYO AKS (uradni primer navaja, da standardni paket morda še ne vključuje zmožnosti predogleda) |
| `kubectl` prikaže napačno gručo ali zahteva vpis | `KUBECONFIG` kaže na datoteko te lekcije **v tej lupini**. Zaženite `kubectl config current-context`, nato znova zaženite `kubelogin convert-kubeconfig -l azurecli` še enkrat |

Oglejte si uradni
[vodnik za odpravljanje težav](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
za podrobnejšo diagnostiko.

Za ocenjevalna vrata pri zahtevah za združitev, preizkuse delovanja in postopno promocijo različic agentov glejte
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

Za ocenjevalna vrata pri zahtevah za združitev, preizkuse delovanja in postopno promocijo različic agentov glejte
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

## 9. Čiščenje virov

Vozlišča AKS, register, shramba in uvedba modela še naprej povzročajo stroške, dokler jih ne izbrišete.
Ko končate, upoštevajte odobreni postopek svoje organizacije, na primer izbrišite
skupino virov, v kateri so viri Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Če ste gručo AKS ustvarili za to lekcijo, jo izbrišite posebej in odstranite lokalno datoteko
kubeconfig, da za vami ne ostanejo poverilnice gruče. Ne brišite virov, ki niso vaši.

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

V korenski mapi repozitorija:

```bash
python -m unittest -v tests.test_aks_hosting
```

Preizkusi preverijo vse zahteve predhodnega preverjanja (in da lahko vsaka od njih povzroči neuspeh), tako ukaze Azure CLI kot
poimenovanja lastnosti ARM REST, preverijo, da poročilo nikoli ne izpiše ID-jev virov, ter nespremenljivosti manifesta
(poveže AKS, uvede vsebnik, brez `codeConfiguration`)in da se agent zažene ter odgovori
`/readiness` v istem procesu. CI zažene tudi `azd ai agent doctor --local-only` nad manifestom.

---

## Praktične vaje

1. **Poiščite napako.** Shranite izhod ukaza `az aks show` za testno gručo in zaženite predhodno preverjanje.
   Odpravite vsako neuspešno preverjanje ali pojasnite, zakaj ga v obstoječi gruči ne morete spremeniti.
2. **Izberite gostitelja.** Za (a) predstavitev na hackathonu, (b) banko, katere politika zahteva, da se vsa računska sredstva izvajajo znotraj
   Kubernetes v lastni naročnini, in (c) ekipo brez strokovnega znanja o Kubernetesu se odločite med
   gostovanjem, ki ga upravlja Foundry, in lastno gručo AKS ter svojo odločitev utemeljite.
3. **Preberite manifest.** V `azure.yaml`poiščite vrstico, ki določa, kje se agent izvaja. Kaj
   se zgodi z istim `azure.yaml` če jo izbrišete?
4. **Določite identitete.** Za vsak korak (prenos slike, posnetek seje, klic modela, namestitev razširitve
   Foundry)navedite identiteto, ki ga izvede.
5. **Pretvorite agenta iz lekcije 4.** Kaj morate spremeniti v datoteki `azure.yaml` iz lekcije 4, da uvedete
   njenega agenta v AKS, in katere funkcije lekcije 4 bi izgubili?

---

## Viri

- [Gostovani agent v lastni gruči AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hitri začetek: uvedba gostovanega agenta v AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Predpogoji in zahteve za AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arhitektura in viri (predogled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Razpoložljivost funkcij in omejitve (predogled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfiguracija omrežnih pravil in pravil požarnega zidu za BYO-AKS (predogled)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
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