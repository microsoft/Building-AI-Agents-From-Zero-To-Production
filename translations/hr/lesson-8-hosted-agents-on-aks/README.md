# Lekcija 8: Hostani agenti na vlastitom AKS klasteru (Pretpregled)

U [Lekciji 4](../lesson-4-agentdeployment/README.md) implementirali ste hostanog agenta, a Microsoft
Foundry ga je pokrenuo umjesto vas. U [Lekciji 5](../lesson-5-hosted-agents-production/README.md) ste
naučili kako njime upravljati. Za mnoge je timove to pravo mjesto zaustavljanja.

Neke organizacije imaju još jedan zahtjev: **radna opterećenja agenata moraju se izvoditi unutar
Kubernetes okruženja kojim već upravljaju**, uz vlastito umrežavanje, pravila, nadzor i
planiranje kapaciteta. Značajka **hostanog agenta u vlastitom AKS klasteru** koja se naziva i
**donesite vlastiti AKS (BYO AKS)**, namijenjena je upravo tom slučaju. Vaš se agent izvodi na klasteru Azure
Kubernetes Service (AKS) koji posjedujete, a **Foundry Agent Service i dalje je mjesto na kojem
implementirate, verzionirate i pozivate agenta**.

> **Pretpregled.** Značajka hostanog agenta u vlastitom AKS klasteru nalazi se u **javnom pretpregledu**. Primjenjuju se
> [Dodatni uvjeti korištenja za pretpreglede usluge Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; skup značajki može se mijenjati, a Microsoftov se primjer opisuje kao predložak koji *nije* za
> spreman za produkciju. Za korištenje je potrebna i pretplata te regija u kojoj je omogućeno
> pretpregledno korištenje. AKS čvorovi, implementacija modela, registar spremnika, pohrana i telemetrija svi
> **podliježu troškovima Azurea**.

> **Što je provjereno u ovom repozitoriju.** Alat za prethodnu provjeru, primjer agenta,
> manifest i testovi u ovoj lekciji obuhvaćeni su izvanmrežnim provjerama CI-ja bez Azure računa.
> Slika spremnika izrađena je lokalno: `/readiness` vratio je HTTP 200, a provjera ispravnosti Docker
> spremnika prošla je. Tijek rada koji se izvodi na GitHubu još nije pokrenut. Koraci za
> dodjelu resursa, implementaciju i provjeru klastera slijede Microsoft Learn i
> službeni primjer, no ovaj ih tečaj **nije proveo od početka do kraja**: za njih su potrebni pretplata s omogućenim pretpregledom i
> AKS čvorovi koji se naplaćuju. Konkretno, `gpt-5.1` implementacija pomoću
> `FoundryChatClient` izbor je ovog tečaja; službeni primjer koristi `gpt-oss-120b`. Prije planiranja na temelju neke značajke provjerite
> [članak o dostupnosti značajke](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> za najnovije informacije o njezinu statusu.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- Odlučiti kada agenta hostati na **vlastitom AKS klasteru** umjesto na hostingu kojim upravlja Foundry.
- Objasniti **tko upravlja čime** (Foundry, vi i Azure) te koji su **identiteti** uključeni.
- Navesti ograničenja **pretpregleda** koja utječu na vaš dizajn prije početka izrade.
- **Provjeriti AKS klaster** u odnosu na dokumentirane zahtjeve pomoću izvršivog alata za prethodnu provjeru.
- Pročitati `azure.yaml` koji povezuje projekt Foundry s klasterom i implementira **spremnik**
  za hostanog agenta.
- Implementirati, pozvati i nadzirati agenta te znati koje dijelove morate nadzirati sami.

---

## Preduvjeti

1. Završili ste [Lekciju 4](../lesson-4-agentdeployment/README.md) (i znate što je hostani agent)
   te pročitali [Lekciju 5](../lesson-5-hosted-agents-production/README.md).
2. Pretplata i regija za Azure **s omogućenim pretpregledom BYO AKS**. Kako bi Foundry mogao izraditi
   potporne identitete i dodjele uloga, vaš račun mora imati ulogu **Vlasnik**, ili
   **Suradnik** te ulogu **Administrator kontrole pristupa na temelju uloga**, na pretplati.
   Administrator ih može unaprijed dodijeliti; pogledajte
   [ručno pripremanje resursa](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvota za implementaciju `gpt-5.1` Global Standard i za skup čvorova AKS agenta.
4. Lokalni alati: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ili noviji**, Python 3.13,
   `kubectl` i Azure `kubelogin`.
5. Proširenja koja koristi pretpregled:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Za izvanmrežne dijelove ove lekcije (alat za prethodnu provjeru i testove) potrebne su vam samo
ovisnosti navedene u repozitoriju tečaja (`python -m pip install -r requirements.txt`).

---

## 1. Zašto hostati agente na vlastitom AKS klasteru?

Razmišljajte o tome kao o izboru **mjesta na kojem se nalazi računalna snaga**. Kôd agenta, protokol Responses i
način pozivanja agenta ostaju isti. Mijenja se samo vlasnik osnovnih računala.

| Odaberite... | Kada |
|---|---|
| **hostingom upravlja Foundry** (Lekcije 4 i 5) | Želite što manje operativnog posla. Microsoft upravlja infrastrukturom za hosting. To je zadana mogućnost i nudi najviše značajki. |
| **Vaš vlastiti AKS klaster** (ova lekcija) | Pravila zahtijevaju izvođenje radnih opterećenja unutar vašeg Kubernetes okruženja; već imate prakse upravljanja, umrežavanja, nadzora i kapaciteta za AKS; ili vam je potrebno umrežavanje, identiteti, pohrana i registar kojima upravlja korisnik za računalne resurse agenta. |

Odgovornosti su **podijeljene**:

| Microsoft upravlja | Vi upravljate |
|---|---|
| Foundry Agent Serviceom i njegovim API-jima | AKS klasterom, skupovima čvorova, verzijama Kubernetesa i slikama čvorova |
| implementacijom i ažuriranjem komponenti Foundry instaliranih u klasteru | virtualnim mrežama, DNS-om, rutama, vatrozidima i privatnim krajnjim točkama |
| orkestracijom agenata i usmjeravanjem autentificiranih poziva | upravljanim identitetima, dodjelama uloga, pohranom i Azure Container Registryjem |
| ispravnošću usluge Foundry | kodom agenta, slikama spremnika, kapacitetom klastera i vlastitim nadzorom |

> **Ključna napomena:** BYO AKS prebacuje **operativne zadatke** na vas. Ako nitko u vašem timu ne želi zakrpati slike
> čvorova i prilagođavati veličinu skupova čvorova, koristite hostingom kojim upravlja Foundry.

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
| **Vi (operator)** | Izrađuje konfiguraciju hostinga i implementira agente. Ne upotrebljava ga pokrenuti agent. |
| **Upravljani identitet hostinga** | Foundry ga koristi za instaliranje i upravljanje komponentama Foundry u vašem klasteru. |
| **Upravljani identitet radnog opterećenja** | Radna opterećenja agenata koriste ga za pristup pohrani snimki sesija. |
| **Identitet kubeleta AKS-a** | Autentificira čvor prilikom dohvaćanja slike agenta iz Azure Container Registryja. Spremnik agenta sam ne dohvaća svoju sliku. |
| **Identitet instance agenta** | Identitet samog implementiranog agenta. Potreban mu je pristup vašem **modelu**. |

Sesije agenata obustavljaju se i nastavljaju arhiviranjem početnog direktorija svake sesije u
račun za pohranu **koji posjedujete**. Microsoft upravlja njegovim sadržajem, koji može biti izmijenjen ili izbrisan
bez prethodne najave. Tretirajte ga kao stanje platforme, a ne kao mjesto za vlastite podatke.

Pročitajte cijeli [članak o arhitekturi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
za informacije o mrežnom prometu, internom TLS-u i rukovanju certifikatima.

---

## 3. Provjerite ograničenja prije početka izrade

Mnoge značajke hostanih agenata funkcioniraju jednako u obje mogućnosti hostinga, no ne sve. Planirajte
uzimajući u obzir te razlike (status vrijedi za pretpregled iz prosinca 2026.; uvijek ponovno provjerite
[članak o dostupnosti značajke](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Nije podržano u pretpregledu:**

- **Implementacija iz izvornog koda.** U Lekciji 4 `azure.yaml` koristi se `codeConfiguration`. Na AKS-u
  morate navesti **sliku spremnika** umjesto toga, zato ova lekcija ima vlastiti
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Izravno objavljivanje u Microsoft 365 Copilot i Teams.
- Naredbe za računalne resurse sesije i izloženi priključci sesije.
- Upravljanje pravilima Azurea za izlazni promet, snimke memorije pri pokretanju i privatni katalog vještina.
- Okruženje za izvođenje **Microsoft Copilot**. namijenjeno je agentima s promptovima (pogledajte
  [Lekciju 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  pa se ovdje ne primjenjuje.

**Dostupno, uz razlike:**

- Broj istodobnih sesija ovisi o **kapacitetu vašeg skupa čvorova**, a ne o fiksnom ograničenju platforme.
- Dostupna su pravila za izlazni mrežni promet, osim zaglavlja koja se temelje na tajnama.
- Terraform je dostupan kao **samostalni** Terraform, ali ne putem `azd`.
- Registre drugih proizvođača (JFrog, Harbor) rade putem pružatelja vjerodajnica Kubernetesa kojeg
  instalirate na čvorovima.

**Poznati problem:** u regijama Japan West, Poland Central, Switzerland West, UK West i West Central US,
promet od Foundryja do vašeg klastera koristi **javno** mrežu, čak i uz prilagođenu virtualnu
mrežu.

---

## 4. Korak 1: Provjerite klaster

Klaster koji je gotovo odgovarajući uzrokuje kasne i dugotrajne neuspjehe. Pretpregled zahtijeva određene postavke, stoga
najprije ih provjerite. Ova lekcija sadrži [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), mali alat koji
čita izlaz naredbe `az aks show` i za svaki dokumentirani zahtjev javlja **PROLAZ**, **NEUSPJEH**
ili **UPOZORENJE**.

| Područje | Zahtjev |
|---|---|
| Klaster | AKS **Standard** (ne Automatic), Kubernetes **1.31 ili noviji**, upravljani identitet (ne glavni servis) |
| Umrežavanje | **Azure CNI Overlay** ili **Azure CNI Pod Subnet**, s **omogućenim pravilima mreže** omogućeno (kubenet i Azure CNI Node Subnet nisu podržani) |
| Identitet | **izdavatelj OIDC-a** i **Workload Identity** omogućeno |
| Skup agenata | Namjenski skup **User** u sustavu **Azure Linux** s **`KataVmIsolation`**, najmanje jednim čvorom, slikom čvora `AKSAzureLinux-V3katagen2-202608.14.0` ili novijom te oznakom `agents.ai.azure.com/sandbox-node=true` |
| Stanje | Klaster **i** skup agenata prijavljuju `Succeeded` |
| Regija | Klaster se nalazi u **istoj regiji** kao račun Foundry, u istoj pretplati |

Pokrenite ga za svoj klaster (u načinu samo za čitanje; poziva samo `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Ili ga pokrenite nad spremljenim izlazom, bez ikakvog pristupa Azureu:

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

Izlazni je kôd `0` ako nema neuspjelih provjera, `1` ako zahtjev nije zadovoljen, a `2` ako se klaster
ne može pročitati, pa ga možete upotrijebiti u tijeku rada. Nikad ne ispisuje ID-ove pretplate ni resursa.

> **Uspješan rezultat nužan je, ali nije dovoljan.** Alat ne provjerava mrežne postavke ni
> pravila vatrozida, dozvole, kvote ili omogućavanje pretpregleda.

Nemate kompatibilan klaster? Službeni ogledni repozitorij
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
sadrži `provision_aks` skriptu koja ga izrađuje (Azure CNI Overlay, OIDC, Workload Identity
i skup izoliranih čvorova Kata). Pokrenite je jednom bez `-Apply` kako biste najprije pregledali plan, a zatim pokrenite
alat za prethodnu provjeru nad rezultatom.

---

## 5. Korak 2: Isplanirajte umrežavanje i dozvole

Foundry mora moći pristupiti vašem klasteru, a vaši agenti svojim ovisnostima. Prođite kroz
[mrežna pravila i pravila vatrozida](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**prije** dodjele resursa. Najvažnije su sljedeće točke:

- **Dolazni promet.** Foundry pristupa `foundry-router` usluzi u klasteru. Uz privatno
  umrežavanje dopustite TCP 443 iz delegirane podmreže Foundryja (veličine `/27` ili veće
  delegirane `Microsoft.App/environments`) prema njegovu internom balanseru opterećenja. Ako vaš račun Foundry
  ne koristi umetanje u privatnu virtualnu mrežu (i nalazi se u nekoj od dolje navedenih regija s poznatim problemom,),
  Foundry koristi **javni** balanser opterećenja: dopustite TCP 443 prema njegovoj IP adresi iz
  `AzureMachineLearning` oznake usluge (`AzureCloud` u regijama East US 2 i Sweden Central), a nemojte
  postaviti proxy ni vatrozid web-aplikacija koji prekida TLS ispred njega.
- **Odlazni promet.** Dopustite proširenje AKS-a, Microsoft Container Registry, Microsoft Entra ID,
  svoj registar, pohranu snimki sesija, telemetriju i krajnje točke Foundryja. Nemojte primjenjivati
  TLS inspekciju na upravljačku ravninu AKS-a, Microsoft Container Registry ni prijavu u Entra.
- **Blokiranje tih krajnjih točaka može uzrokovati vremenska ograničenja pri dodjeli resursa ili ažuriranju proširenja**, pa je
  zastoj `azd provision` često problem s vatrozidom.

---

## 6. Korak 3: Pročitajte agenta i manifest

Primjer je namjerno malen kako bi **hosting** bio glavna tema lekcije, a ne agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** je običan agent Microsoft Agent Frameworka kojem se pristupa putem
`ResponsesHostServer`, baš kao u Lekciji 4. Jedini dodatak jedan je alat,
`describe_runtime`, koji prijavljuje informacije o procesu koji odgovara (naziv glavnog računala, verziju Pythona
i jesu li prisutne varijable usluge Kubernetesa). Upute nalažu modelu da to prijavi
samo ono što alat vrati, pa agent nikad *ne tvrdi* da radi na AKS-u bez dokaza.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** izrađuje sliku. Slika hostiranog agenta mora osluškivati
na priključku **8088** i odgovarati `/readiness`, kao što to čini ona iz Lekcije 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** je mjesto na kojem se pojavljuje BYO AKS. Važna su tri dijela:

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

- `agentHosting.clusterResourceId` govori `azd` s kojim klasterom povezati projekt Foundry.
  Bez toga `azd` ne uspostavlja tu vezu. (Ako resurs Foundry stvarate na portalu
  Azure i odaberete **Povezani AKS klaster**, portal uspostavlja vezu, a vi
  uklonite ovaj blok.)
- `docker` s `remoteBuild: true` implementira **spremnik**. Nema `codeConfiguration`,
  jer implementacija iz izvornog koda nije podržana na AKS-u.
- Implementacija modela je `gpt-5.1`, što je standard ovog tečaja. Službeni Microsoftov primjer upotrebljava
  `gpt-oss-120b` i za njega prelazi na druge klijentske biblioteke; ovaj primjer zadržava isti
  `FoundryChatClient` kao i ostatak tečaja.

> **Napomena.** Račun Foundry i klaster AKS moraju biti u **istoj regiji** i istoj
> pretplati. Postavite `AZURE_LOCATION` na regiju klastera.

---

## 7. Korak 4: Dodjela resursa i implementacija

Pokrenite ove naredbe iz `lesson-8-hosted-agents-on-aks`. Njima se stvaraju resursi koji se naplaćuju. Zamijenite
rezervirana mjesta vlastitim vrijednostima i **nikad ih nemojte pohraniti u repozitorij**; `azd` pohranjuje vrijednosti okruženja u
mapu izuzetu iz Gita `.azure/` .

**1. Omogućite pretpregled u ljusci u kojoj se izvršava `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Stvorite okruženje i povežite ga sa svojim klasterom:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Dodijelite resurse Foundryja (računa, projekta, modela i AKS veze), a zatim implementirajte agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Nastavite kada JSON sadrži `instance_identity.principal_id`. To je **identitet instance
agenta** iz 2. koraka.

**4. Omogućite agentu pristup modelu.** Proširenje vam ne dodjeljuje tu ulogu. Upotrijebite
sigurnosni **principal instance agenta** umjesto identiteta za hosting ili radno opterećenje i postavite opseg na
račun Foundry na kojem je implementiran model:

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

Drugi odgovor trebao bi sadržavati `ORCHID`, što pokazuje da je sesija Foundry zadržala
razgovor. `azd ai agent doctor` ne testira pozive modela, pa je poziv stvarni test.
Može proći nekoliko minuta dok se dodjele uloga ne primijene; ako prvi poziv ne uspije zbog
pogreške autorizacije, pričekajte i pokušajte ponovno.

---

## 8. Korak 5: Provjera i upravljanje

Upotrijebite **naredbe samo za čitanje** da biste vidjeli kako je Foundry postavio vašeg agenta. Foundry upravlja tim
resursima, zato ih pregledajte, ali nemojte ih mijenjati.

Tri Kubernetes alata (`az aks get-credentials`, `kubelogin` i `kubectl`) moraju svi upotrebljavati
istu **datoteku kubeconfig**. U ovoj se lekciji upotrebljava namjenska datoteka kako naredbe ne bi mogle mijenjati vaše
druge kontekste klastera, a postavlja se i `KUBECONFIG` kako bi je svaki alat mogao pronaći. Varijabla okruženja
vrijedi samo u trenutačnoj ljusci, stoga sve ove naredbe pokrenite u istoj sesiji.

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

Na popisu prostora imena potražite `foundry-system` i prostor imena svojeg projekta. Usluga
`foundry-router` trebala bi imati IP adresu balansera opterećenja (umjesto `<pending>`) a njezin bi pod trebao biti
u stanju `Ready`. Mapa `.azure/` izuzeta je iz Gita, tako da kubeconfig nikad neće završiti u predaji.

Zapisnike agenta pročitajte putem Foundryja pomoću ID-a sesije koji ispisuje `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Na AKS-u observabilnost ima dva sloja. Foundry bilježi **tragove poziva na strani usluge** u resurs
Application Insights povezan s vašim projektom. **Vi** ste odgovorni za stanje čvorova,
Kubernetesa, mreže, registra i pohrane te za svaki OpenTelemetry kolektor koji pokrećete.

**Otklanjanje poteškoća**

| Simptom | Provjera |
|---|---|
| `azd provision` ili instalacija proširenja istječe | Izlazna pravila za krajnje točke proširenja AKS-a i Microsoft Container Registryja |
| `azd provision` ne uspijeva zbog pogreške dopuštenja | Potrebna vam je uloga Owner ili uloga Contributor uz ulogu Role Based Access Control Administrator. U suprotnom zamolite administratora da [ručno pripremi resurse](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Poziv ne uspijeva zbog pogreške autorizacije modela | Uloga je dodijeljena **principalu instance agenta** i njezin je opseg postavljen na **račun na kojem se nalazi model**; pričekajte da se promjene primijene |
| Još nema `instance_identity.principal_id` IP adrese | Implementacija nije dovršena. Pričekajte, a zatim ponovno pokrenite `azd ai agent show --output json` i `azd ai agent doctor` |
| Foundry ne može pristupiti klasteru | `foundry-router` ima IP adresu balansera opterećenja, ulazno pravilo odgovara toj adresi, a regija nije na popisu poznatih problema |
| Postavka AKS-a nije prepoznata u `azd` | Postavili ste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` u **toj** ljusci, a vaše `microsoft.foundry` proširenje podržava BYO AKS (službeni primjer napominje da standardni paket možda još ne uključuje mogućnost pretpregleda) |
| `kubectl` prikazuje pogrešan klaster ili traži da se prijavite | `KUBECONFIG` upućuje na datoteku lekcije **u ovoj ljusci**. Pokrenite `kubectl config current-context`, a zatim ponovno pokrenite `kubelogin convert-kubeconfig -l azurecli` ponovno |

Pogledajte službeni
[vodič za otklanjanje poteškoća](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
za detaljniju dijagnostiku.

Informacije o vratima za evaluaciju zahtjeva za povlačenje, testovima ispravnosti i postupnom promicanju verzija agenata potražite u lekciji
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

Informacije o vratima za evaluaciju zahtjeva za povlačenje, testovima ispravnosti i postupnom promicanju verzija agenata potražite u lekciji
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

## 9. Čišćenje

Čvorovi AKS-a, registar, pohrana i implementacija modela nastavljaju stvarati troškove dok ih ne izbrišete
ih. Kada završite, slijedite odobreni postupak svoje organizacije, primjerice izbrišite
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

## Testiranje dijelova izvanmrežno

Iz korijenske mape repozitorija:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testovi provjeravaju sve preduvjete prije pokretanja (i da svaki od njih može uzrokovati neuspjeh), ispravnost naziva svojstava u Azure CLI-ju i
ARM REST-u, da izvješće nikad ne ispisuje ID-ove resursa te invarijante manifesta
(povezuje AKS, implementira spremnik, nema `codeConfiguration`)i da se agent pokreće i odgovara
`/readiness` u istom procesu. CI također pokreće `azd ai agent doctor --local-only` na manifestu.

---

## Praktične vježbe

1. **Pronađite pogrešku.** Spremite izlaz naredbe `az aks show` za testni klaster i pokrenite provjeru prije pokretanja.
   Ispravite svaku provjeru koja nije prošla ili objasnite zašto je ne možete promijeniti na postojećem klasteru.
2. **Odaberite okruženje za hosting.** Za (a) demonstraciju na hackathonu, (b) banku čija pravila zahtijevaju da se sva računalna infrastruktura nalazi unutar
   Kubernetesa u vlastitoj pretplati, i (c) tim bez stručnog znanja o Kubernetesu, odlučite između
   hostinga kojim upravlja Foundry i vlastitog klastera AKS te obrazložite svoj izbor.
3. **Pročitajte manifest.** U `azure.yaml`, pronađite redak koji određuje gdje se agent pokreće. Što
   se događa s istim `azure.yaml` ako ga izbrišete?
4. **Povežite identitete s radnjama.** Za svaki korak (preuzimanje slike, snimku sesije, poziv modela, instalaciju proširenja
   Foundry)navedite identitet koji ga izvršava.
5. **Pretvorite agenta iz Lekcije 4.** Što morate promijeniti u `azure.yaml` Lekcije 4 da biste implementirali
   agenta na AKS-u i koje biste značajke iz Lekcije 4 izgubili?

---

## Resursi

- [Hostirani agent na vlastitom klasteru AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Brzi početak: implementacija hostiranog agenta na AKS-u (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Preduvjeti i zahtjevi za AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arhitektura i resursi (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostupnost značajki i ograničenja (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfiguriranje mrežnih pravila i pravila vatrozida za BYO-AKS (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ručna priprema resursa za hostirane agente na vlastitom klasteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Otklanjanje poteškoća s hostiranim agentima na vlastitom klasteru AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Službeni primjer: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostirani agenti u Foundry Agent Serviceu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentacija za Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->