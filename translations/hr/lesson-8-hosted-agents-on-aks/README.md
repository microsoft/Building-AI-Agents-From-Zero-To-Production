# Lekcija 8: Hostani agenti na vlastitom AKS klasteru (Pretpregled)

U [Lekciji 4](../lesson-4-agentdeployment/README.md) implementirali ste hostanog agenta, a Microsoft
Foundry ga je pokrenuo umjesto vas. U [Lekciji 5](../lesson-5-hosted-agents-production/README.md) ste
naučili kako njime upravljati. Za mnoge je timove to pravo mjesto zaustavljanja.

Neke organizacije imaju još jedan zahtjev: **radna opterećenja agenata moraju se izvoditi unutar
Kubernetes okruženja kojim već upravljaju**, uz vlastito umrežavanje, pravila, nadzor i
planiranje kapaciteta. Značajka **hostanog agenta na vlastitom AKS klasteru** u nastavku nazvana i
**donesite vlastiti AKS (BYO AKS)**, namijenjena je upravo tom slučaju. Vaš se agent izvodi na klasteru usluge Azure
Kubernetes Service (AKS) koji je u vašem vlasništvu, a **Foundry Agent Service ostaje mjesto na kojem
ga implementirate, verzionirate i pozivate**.

> **Pretpregled.** Hostani agent na vlastitom AKS klasteru dostupan je u **javnom pretpregledu**. Primjenjuju se
> [Dodatni uvjeti korištenja za pretpreglede usluge Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> skup značajki može se promijeniti, a Microsoftov vlastiti primjer opisan je kao *ne* predložak spreman za
> produkciju. Potrebni su i pretplata i regija u kojima je omogućeno
> pretpregledno izdanje. AKS čvorovi, implementacija modela, registar spremnika, pohrana i telemetrija
> **uzrokuju troškove za Azure**.

> **Što je provjereno u ovom repozitoriju.** Alat za provjeru preduvjeta, primjer agenta,
> manifest i testovi u ovoj lekciji obuhvaćeni su izvanmrežnim CI provjerama za koje nije potreban račun za Azure.
> Slika spremnika izgrađena je lokalno: `/readiness` vratio je HTTP 200, a Dockerova provjera ispravnosti
> prošla je. Tijek rada na GitHubu još nije pokrenut. Koraci za
> dodjelu resursa, implementaciju i provjeru klastera slijede Microsoft Learn i
> službeni primjer, no ovaj ih tečaj **nije proveo od početka do kraja**: za njih su potrebni pretplata s omogućenim pretpregledom
> i AKS čvorovi koji se naplaćuju. Konkretno, `gpt-5.1` implementacija s
> `FoundryChatClient` odabrana je u ovom tečaju; službeni primjer koristi `gpt-oss-120b`. Prije planiranja korištenja značajke provjerite
> [članak o dostupnosti značajke](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> za najnoviji status.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- odlučiti kada agenta hostati na **vlastitom AKS klasteru** umjesto na infrastrukturi kojom upravlja Foundry.
- Objasniti **tko čime upravlja** (Foundry, vi i Azure) te koji su **identiteti** uključeni.
- Navesti ograničenja pretpreglednog **izdanja** koja utječu na dizajn prije izrade.
- **Provjeriti AKS klaster** u odnosu na dokumentirane zahtjeve pomoću alata za provjeru preduvjeta koji se može pokrenuti.
- Pročitati `azure.yaml` koji povezuje projekt Foundry s klasterom i implementira **spremnik**
  s hostanim agentom.
- Implementirati agenta, pozvati ga i nadzirati te znati koje dijelove morate nadzirati sami.

---

## Preduvjeti

1. Završili ste [Lekciju 4](../lesson-4-agentdeployment/README.md) (i znate što je hostani agent)
   te ste pročitali [Lekciju 5](../lesson-5-hosted-agents-production/README.md).
2. Pretplata i regija za Azure **s omogućenim pretpregledom BYO AKS**. Da bi Foundry mogao stvoriti
   prateće identitete i dodjele uloga, vaš račun mora imati ulogu **Vlasnik**, ili
   **Suradnik** te ulogu **Administrator kontrole pristupa utemeljene na ulogama**, za pretplatu.
   Administrator ih može unaprijed dodijeliti; pogledajte
   [ručno pripremanje resursa](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvota za implementaciju `gpt-5.1` Global Standard i za skup čvorova agenta na AKS-u.
4. Lokalni alati: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ili noviji**, Python 3.13,
   `kubectl` i Azure `kubelogin`.
5. Proširenja koja koristi pretpregled:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Za izvanmrežne dijelove ove lekcije (alat za provjeru preduvjeta i testove) potrebne su vam samo
ovisnosti tečaja iz korijena repozitorija (`python -m pip install -r requirements.txt`).

---

## 1. Zašto hostati agente na vlastitom AKS klasteru?

Zamislite to kao odabir **mjesta na kojem se nalazi računalna infrastruktura**. Kôd agenta, protokol Responses i
način pozivanja agenta ostaju isti. Mijenja se samo vlasnik računala na kojima se sve izvodi.

| Odaberite... | Kada |
|---|---|
| **infrastrukturu kojom upravlja Foundry** (lekcije 4 i 5) | Želite što manje operativnog posla. Microsoft upravlja infrastrukturom za hostanje. To je zadana mogućnost i nudi najviše značajki. |
| **vlastiti AKS klaster** (ova lekcija) | Pravila zahtijevaju da se radna opterećenja izvode unutar vašeg Kubernetes okruženja; već imate prakse upravljanja AKS-om, umrežavanja, nadzora i kapaciteta; ili su vam za računalnu infrastrukturu agenta potrebni umrežavanje, identiteti, pohrana i registar kojima upravlja korisnik. |

Odgovornost je **podijeljena**:

| Microsoft upravlja | Vi upravljate |
|---|---|
| uslugom Foundry Agent Service i njezinim API-jima | AKS klasterom, skupovima čvorova, verzijama Kubernetesa i slikama čvorova |
| implementacijom i ažuriranjem komponenti Foundry instaliranih u vašem klasteru | virtualnim mrežama, DNS-om, rutama, vatrozidima i privatnim krajnjim točkama |
| orkestracijom agenata i usmjeravanjem autoriziranih poziva | upravljanim identitetima, dodjelama uloga, pohranom i registrom spremnika Azure Container Registry |
| ispravnošću usluge Foundry | kodom agenta, slikama spremnika, kapacitetom klastera i vlastitim nadzorom |

> **Važno:** BYO AKS prebacuje **operativne zadatke** na vas. Ako nitko u vašem timu ne želi ažurirati slike
> čvorova i određivati veličinu skupova čvorova, ostanite na infrastrukturi kojom upravlja Foundry.

---

## 2. Kako funkcionira

Foundry ostaje **ulazna točka usluge**. Agent se izvodi kao radno opterećenje Kubernetesa u
namjenskom, izoliranom skupu čvorova u vašem klasteru. Komponente koje instalira Foundry (proširenje AKS-a)
prevode implementacije agenata u resurse Kubernetesa i usmjeravaju zahtjeve prema njima.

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

Pet identiteta razdvaja odgovornosti. Ako znate koji je koji, uštedjet ćete sate
otklanjanja poteškoća:

| Identitet | Namjena |
|---|---|
| **Vi (operator)** | Stvarate konfiguraciju hostanja i implementirate agente. Ne koristi se za pokrenutog agenta. |
| **Upravljani identitet za hostanje** | Foundry ga koristi za instalaciju i upravljanje komponentama Foundry u vašem klasteru. |
| **Upravljani identitet radnog opterećenja** | Radna opterećenja agenata koriste ga za pristup pohrani snimki sesija. |
| **Identitet kubeleta AKS-a** | Autentificira čvor prilikom dohvaćanja slike agenta iz usluge Azure Container Registry. Spremnik agenta ne dohvaća vlastitu sliku. |
| **Identitet instance agenta** | Identitet samog implementiranog agenta. Potreban mu je pristup vašem **modelu**. |

Sesije agenata obustavljaju se i nastavljaju arhiviranjem matične mape svake sesije na
račun za pohranu **koji je u vašem vlasništvu**. Microsoft upravlja njegovim sadržajem, koji se može promijeniti ili izbrisati
bez prethodne obavijesti. Smatrajte ga stanjem platforme, a ne mjestom za vlastite podatke.

Pročitajte cijeli [članak o arhitekturi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
za informacije o mrežnim tokovima, internom TLS-u i rukovanju certifikatima.

---

## 3. Provjerite ograničenja prije izrade

Mnoge značajke hostanih agenata funkcioniraju jednako u obje mogućnosti hostanja, ali ne sve. Planirajte
uzimajući u obzir te razlike (status prema pretpregledu iz prosinca 2026.; uvijek ponovno provjerite
[članak o dostupnosti značajki](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Nije podržano u pretpregledu:**

- **Implementacija iz izvornog koda.** Lekcija 4 koristi `azure.yaml` koji upotrebljava `codeConfiguration`. Na AKS-u
  morate navesti **sliku spremnika** umjesto toga, zato ova lekcija ima vlastiti
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Izravno objavljivanje u Microsoft 365 Copilot i Teams.
- Naredbe za računalne resurse sesije i izloženi portovi sesije.
- Upravljanje pravilima usluge Azure Policy za izlazni promet, snimke memorije pri pokretanju i privatni katalog vještina.
- Okruženje **Microsoft Copilot**. izvršno je okruženje za agente koji koriste upite (pogledajte
  [Lekciju 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  pa se ovdje ne primjenjuje.

**Dostupno uz razlike:**

- Istodobne sesije ovise o **kapacitetu vašeg skupa čvorova**, a ne o fiksnom ograničenju platforme.
- Pravila izlaznog mrežnog prometa dostupna su, osim zaglavlja koja se temelje na tajnama.
- Terraform funkcionira kao **samostalni** Terraform, ali ne putem `azd`.
- Registre drugih proizvođača (JFrog, Harbor) funkcioniraju putem davatelja vjerodajnica Kubernetesa kojeg
  instalirate na čvorove.

**Poznati problem:** u regijama Japan West, Poland Central, Switzerland West, UK West i West Central US,
promet od Foundryja do vašeg klastera koristi **javnu** mrežu, čak i uz prilagođenu virtualnu
mrežu.

---

## 4. 1. korak: Provjerite klaster

Klaster koji je gotovo ispravan zakazuje kasno i sporo. Pretpregled zahtijeva određene postavke, stoga
najprije ih provjerite. Ova lekcija sadrži [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), mali alat koji
čita izlaz naredbe `az aks show` i prijavljuje svaki dokumentirani zahtjev kao **USPJEŠNO**, **NEUSPJEŠNO**
ili **UPOZORENJE**.

| Područje | Zahtjev |
|---|---|
| Klaster | AKS **Standard** (ne Automatic), Kubernetes **1.31 ili noviji**, upravljani identitet (a ne glavni servis) |
| Umrežavanje | **Azure CNI Overlay** ili **Azure CNI Pod Subnet**, s **pravilima mreže** omogućenima (kubenet i Azure CNI Node Subnet ne prolaze provjeru) |
| Identitet | **izdavatelj OIDC-a** i **Workload Identity** omogućeni |
| Skup agenata | namjenski skup **User** na sustavu **Azure Linux** s **`KataVmIsolation`**, najmanje jednim čvorom, slikom čvora `AKSAzureLinux-V3katagen2-202608.14.0` ili novijom te oznakom `agents.ai.azure.com/sandbox-node=true` |
| Stanje | Klaster **i** skup agenata prikazuju stanje `Succeeded` |
| Regija | Klaster se nalazi u **istoj regiji** kao račun Foundry, u istoj pretplati |

Pokrenite ga za svoj klaster (samo za čitanje; poziva samo `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Ili ga pokrenite na spremljenom izlazu, bez ikakvog pristupa Azureu:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ovako izgleda klaster s nekoliko pogrešaka (ovo je sintetički primjer):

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

Kôd izlaza je `0` ako nema neuspjeha, `1` ako neki zahtjev nije zadovoljen, a `2` ako se klaster
ne može pročitati, pa ga možete koristiti u cjevovodu. Nikad ne ispisuje ID-ove pretplate ni resursa.

> **Prolazna provjera nužna je, ali nije dovoljna.** Alat ne provjerava umrežavanje ni
> pravila vatrozida, dozvole, kvotu ni omogućavanje pretpregleda.

Nemate kompatibilan klaster? Službeni primjer repozitorija
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
sadrži `provision_aks` skriptu koja ga stvara (Azure CNI Overlay, OIDC, Workload Identity
i skup Kata sandbox čvorova). Pokrenite je jednom bez `-Apply` kako biste najprije pregledali plan, a zatim pokrenite
provjeru preduvjeta za dobiveni rezultat.

---

## 5. 2. korak: Planirajte umrežavanje i dozvole

Foundry mora moći komunicirati s vašim klasterom, a vaši agenti moraju moći pristupiti svojim ovisnostima. Pregledajte
[pravila umrežavanja i vatrozida](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**prije** dodjele resursa. Najčešće su važni sljedeći aspekti:

- **Ulazni promet.** Foundry pristupa `foundry-router` usluzi u klasteru. U slučaju privatnog
  umrežavanja dopustite TCP 443 iz delegirane podmreže Foundryja (s `/27` podmrežom veličine /24
  delegirane `Microsoft.App/environments`) do njegova internog balansera opterećenja. Ako vaš račun Foundry
  ne koristi umetanje u privatnu virtualnu mrežu (i nalazi se u jednoj od regija s poznatim problemom navedenih u nastavku,),
  Foundry koristi **javni** balanser opterećenja: dopustite TCP 443 prema njegovoj IP adresi iz
  `AzureMachineLearning` oznake usluge (`AzureCloud` u regijama East US 2 i Sweden Central), a ispred njega nemojte
  postaviti proxy ni vatrozid web-aplikacije koji prekida TLS.
- **Izlazni promet.** Dopustite proširenje AKS-a, Microsoft Container Registry, Microsoft Entra ID,
  svoj registar, pohranu snimki sesija, telemetriju i krajnje točke Foundryja. Nemojte primjenjivati
  TLS inspekciju na upravljačku ravninu AKS-a, Microsoft Container Registry ni prijavu u Entra.
- **Blokiranje tih krajnjih točaka može uzrokovati istek vremena tijekom dodjele resursa ili ažuriranja proširenja**, pa je
  zastoj `azd provision` često posljedica problema s vatrozidom.

---

## 6. 3. korak: Pročitajte agenta i manifest

Primjer je namjerno malen kako bi **hostanje** bilo tema lekcije, a ne agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je uobičajeni agent Microsoft Agent Framework koji poslužuje
`ResponsesHostServer`, baš kao u Lekciji 4. Jedini je dodatak jedan alat,
`describe_runtime`, koji izvješćuje o činjenicama procesa koji odgovara na (naziv hosta, verziju Pythona
i o tome jesu li prisutne varijable usluge Kubernetesa). Upute nalažu modelu da izvijesti
samo ono što alat vraća, pa agent nikad ne *tvrdi* da radi na AKS-u bez dokaza.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** izgrađuje sliku. Slika hostanog agenta mora slušati
na priključku **8088** i odgovarati `/readiness`, kao što to čini ona iz Lekcije 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** mjesto je gdje se pojavljuje BYO AKS. Važna su tri dijela:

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

- `agentHosting.clusterResourceId` govori `azd` s kojim se klasterom povezuje projekt Foundry.
  Bez toga, `azd` ne stvara tu vezu. (Ako stvorite resurs Foundryja na
  portalu Azure i odaberete **Povezani klaster AKS**, portal uspostavlja vezu, a vi
  uklanjate ovaj blok.)
- `docker` s `remoteBuild: true` implementira **spremnik**. Nema `codeConfiguration`,
  jer implementacija iz izvornog koda nije podržana na AKS-u.
- Implementacija modela je `gpt-5.1`, standard za ovaj tečaj. Službeni Microsoftov primjer upotrebljava
  `gpt-oss-120b` i za njega mijenja klijentske biblioteke; ovaj primjer zadržava isti
  `FoundryChatClient` kao i ostatak tečaja.

> **Napomena.** Račun Foundry i klaster AKS moraju biti u **istoj regiji** i istoj
> pretplati. Postavite `AZURE_LOCATION` na regiju klastera.

---

## 7. 4. korak: Dodjela resursa i implementacija

Pokrenite ove naredbe iz `lesson-8-hosted-agents-on-aks`. Njima se stvaraju resursi koji se naplaćuju. Zamijenite
rezervirana mjesta vlastitim vrijednostima i **nikad ih nemojte uvrštavati**; `azd` pohranjuje vrijednosti okruženja u
mapu koju Git zanemaruje `.azure/` .

**1. Omogućite pretpregled u ljusci koja pokreće `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Stvorite okruženje i povežite ga s klasterom:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Dodijelite resurse Foundryja (računa, projekta, modela i veze s AKS-om), a zatim implementirajte agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Nastavite kada JSON sadrži `instance_identity.principal_id`. To je **instanca agenta
identitet** iz 2. koraka.

**4. Dodijelite agentu pristup modelu.** Proširenje vam ne dodjeljuje tu ulogu. Upotrijebite
glavnu **instancu agenta** umjesto identiteta za hosting ili radno opterećenje, a opseg postavite na
račun Foundryja na kojem se nalazi implementacija modela:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Provjerite spremnost i razgovarajte s agentom:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Drugi odgovor trebao bi sadržavati `ORCHID`, što pokazuje da je sesija Foundryja zadržala
razgovor. `azd ai agent doctor` ne testira pozive modela, pa je poziv stvarni test.
Dodjelama uloga može trebati nekoliko minuta da se propagiraju; ako prvi poziv ne uspije uz
pogrešku autorizacije, pričekajte pa pokušajte ponovno.

---

## 8. 5. korak: Provjera i rad

Upotrijebite **naredbe samo za čitanje** da biste vidjeli kako je Foundry postavio vašeg agenta. Foundry upravlja tim
resursima, stoga ih pregledavajte, ali nemojte mijenjati.

Tri alata Kubernetes (`az aks get-credentials`, `kubelogin` i `kubectl`) moraju svi upotrebljavati
istu **datoteku kubeconfiga**. Ova lekcija upotrebljava namjensku datoteku kako naredbe ne bi mogle promijeniti kontekste
drugih klastera, a postavlja `KUBECONFIG` da bi je svi alati pronašli. Varijabla okruženja
vrijedi samo za trenutačnu ljusku, pa sve ove naredbe pokrenite u jednoj sesiji.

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

Na popisu prostora naziva potražite `foundry-system` i prostor naziva svojeg projekta. Usluga
`foundry-router` trebala bi imati IP adresu raspodjeljivača opterećenja (a ne `<pending>`) i njezin pod trebao bi biti
u `Ready`. Mapa `.azure/` zanemaruje se u Gitu, pa kubeconfig nikad neće završiti u predaji.

Pročitajte vlastite zapisnike agenta putem Foundryja koristeći ID sesije koji ispisuje `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Na AKS-u vidljivost ima dva sloja. Foundry bilježi **tragove pozivanja na strani usluge** u resurs
Application Insights povezan s vašim projektom. **Vi** ste odgovorni za ispravnost čvorova,
Kubernetesa, mreže, registra i pohrane te svih prikupljača OpenTelemetryja koje pokrećete.

**Otklanjanje poteškoća**

| Simptom | Provjera |
|---|---|
| `azd provision` ili instalacija proširenja istječe | Izlazna pravila za proširenje AKS-a i krajnje točke Microsoft Container Registryja |
| `azd provision` ne uspijeva zbog pogreške u dozvolama | Potrebna vam je uloga Vlasnik ili Suradnik uz ulogu Administrator kontrole pristupa na temelju uloga. U suprotnom zatražite od administratora da [ručno pripremi resurse](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Poziv ne uspijeva zbog pogreške autorizacije modela | Uloga je dodijeljena **glavnom identitetu instance agenta** i opseg joj je postavljen na **račun na kojem se nalazi model**; pričekajte da se promjena propagira |
| Još nema `instance_identity.principal_id` adrese | Implementacija nije dovršena. Pričekajte, a zatim ponovno pokrenite `azd ai agent show --output json` i `azd ai agent doctor` |
| Foundry ne može pristupiti klasteru | `foundry-router` ima IP adresu raspodjeljivača opterećenja, dolazno pravilo odgovara toj adresi, a regija nije na popisu poznatih problema |
| Postavku AKS-a ne prepoznaje `azd` | Postavili ste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` u **toj** ljusci, a vaše `microsoft.foundry` proširenje podržava BYO AKS (službeni primjer napominje da standardni paket možda još ne uključuje mogućnost pretpregleda) |
| `kubectl` prikazuje pogrešan klaster ili traži prijavu | `KUBECONFIG` upućuje na datoteku iz lekcije **u ovoj ljusci**. Pokrenite `kubectl config current-context`, a zatim ponovno pokrenite `kubelogin convert-kubeconfig -l azurecli` ponovno |

Pogledajte službeni
[vodič za otklanjanje poteškoća](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
za detaljniju dijagnostiku.

Informacije o vratima za evaluaciju zahtjeva za povlačenje, testovima provjere ispravnosti i postupnom promicanju verzija agenata potražite u lekciji
[13. lekcija: CI/CD za agente](../lesson-13-agent-cicd/README.md).

Informacije o vratima za evaluaciju zahtjeva za povlačenje, testovima provjere ispravnosti i postupnom promicanju verzija agenata potražite u lekciji
[13. lekcija: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

## 9. Čišćenje resursa

Čvorovi AKS-a, registar, pohrana i implementacija modela nastavljaju stvarati troškove dok ih ne izbrišete
ih. Kad završite, slijedite odobreni postupak svoje organizacije, na primjer izbrišite
grupu resursa koja sadrži resurse Foundryja:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Zasebno izbrišite klaster AKS ako ste ga stvorili za ovu lekciju i uklonite lokalni
kubeconfig kako ne bi ostale vjerodajnice klastera. Nemojte brisati resurse koji nisu vaši.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testiranje dijelova izvan mreže

Iz korijena spremišta:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testovi provjeravaju svaki preduvjet prije provjere (i da svaki od njih može pasti), i Azure CLI i
nazive svojstava ARM REST API-ja, da izvješće nikad ne ispisuje ID-ove resursa, invarijante manifesta
(povezuje AKS, implementira spremnik, nema `codeConfiguration`)i da se agent pokreće i odgovara
`/readiness` unutar procesa. CI također pokreće `azd ai agent doctor --local-only` nad manifestom.

---

## Praktične vježbe

1. **Uočite pogrešku.** Spremite izlaz naredbe `az aks show` za probni klaster i pokrenite provjeru preduvjeta.
   Ispravite svaku provjeru koja ne prolazi ili objasnite zašto je ne možete promijeniti na postojećem klasteru.
2. **Odaberite okruženje.** Za (a) demonstraciju na hackathonu, (b) banku čija pravila zahtijevaju da se sva računalna obrada odvija unutar
   Kubernetesa u vlastitoj pretplati, i (c) tim bez stručnosti za Kubernetes, odlučite između
   hostinga kojim upravlja Foundry i vlastitog klastera AKS te obrazložite izbor.
3. **Pročitajte manifest.** U `azure.yaml`, pronađite redak koji određuje gdje se agent pokreće. Što
   se događa s istim `azure.yaml` ako ga izbrišete?
4. **Odredite identitete.** Za svaki korak ((preuzimanje slike, snimka sesije, poziv modela, instaliranje
   proširenja Foundryja)) navedite identitet koji ga obavlja.
5. **Prilagodite agenta iz Lekcije 4.** Što morate promijeniti u `azure.yaml` manifestu iz Lekcije 4 da biste implementirali
   agenta na AKS-u i koje biste značajke Lekcije 4 izgubili?

---

## Resursi

- [Hostani agent u vlastitom klasteru AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Kratki vodič: implementacija hostanog agenta na AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Preduvjeti i zahtjevi za AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arhitektura i resursi (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostupnost značajki i ograničenja (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfiguriranje mrežnih pravila i pravila vatrozida za BYO-AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ručna priprema resursa za hostane agente u vlastitom klasteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Otklanjanje poteškoća s hostanim agentima u vlastitom klasteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Službeni primjer: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostani agenti u Foundry Agent Serviceu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentacija za Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->