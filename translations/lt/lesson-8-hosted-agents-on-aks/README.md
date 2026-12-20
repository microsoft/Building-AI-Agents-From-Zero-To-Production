# 8 pamoka. Jūsų AKS klasteryje talpinami agentai (Peržiūra)

Baigę [4 pamoką](../lesson-4-agentdeployment/README.md) įdiegėte talpinamą agentą, o Microsoft
o [5 pamokoje](../lesson-5-hosted-agents-production/README.md) išmokote jį valdyti. Daugeliui komandų tai yra tinkama vieta sustoti.
Kai kurioms organizacijoms keliami papildomi reikalavimai:

Kai kurioms organizacijoms keliami papildomi reikalavimai: **agentų apkrovos turi veikti jų pačių valdomoje
Kubernetes aplinkoje**, su jų tinklais, strategijomis, stebėsena ir
pajėgumų planavimu. Foundry funkcija **Foundry agentas jūsų AKS klasteryje** dar vadinama
**savo AKS naudojimu (BYO AKS)**, skirta būtent tokiam atvejui. Jūsų agentas veikia jums priklausančiame Azure
Kubernetes Service (AKS) klasteryje, o **Foundry Agent Service išlieka vieta, kurioje
jį diegiate, versijuojate ir iškviečiate**.

> **Peržiūra.** Funkcija „Foundry agentas jūsų AKS klasteryje“ yra **viešosios peržiūros**. Taikomos
> [„Microsoft Azure“ peržiūrų papildomos naudojimo sąlygos](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; funkcijų rinkinys gali keistis, o pačiame Microsoft pavyzdyje nurodoma, kad tai *nėra* paruoštas naudoti
> gamyboje skirtas šablonas. Be to, reikia peržiūros funkciją palaikančios
> peržiūros. AKS mazgai, modelio diegimas, konteinerių registras, saugykla ir telemetrija – visa tai
> **apmokestinama pagal Azure kainas**.

> **Kas patikrinta šioje saugykloje.** Šioje pamokoje aprašytas išankstinės patikros įrankis, agento pavyzdys,
> manifestas ir testai tikrinami neprisijungus veikiančios CI patikros metu, nenaudojant Azure paskyros.
> Konteinerio atvaizdas buvo sukurtas vietoje: `/readiness` grąžino HTTP 200, o Docker sveikatos
> patikra buvo sėkminga. GitHub priglobta darbo eiga dar nebuvo paleista. Toliau aprašyti
> aprūpinimo, diegimo ir klasterio patikros veiksmai paremti Microsoft Learn ir
> oficialiu pavyzdžiu, tačiau šiame kurse jie **nebuvo atlikti nuo pradžios iki galo**: jiems reikia peržiūrai įgalintos
> prenumeratos ir apmokestinamų AKS mazgų. Visų pirma, `gpt-5.1` diegimas naudojant
> `FoundryChatClient` yra šio kurso pasirinkimas; oficialiame pavyzdyje naudojama `gpt-oss-120b`. Prieš planuodami naudoti šią funkciją, patikrinkite
> [funkcijų pasiekiamumo straipsnį](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ir sužinokite naujausią informaciją.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Nuspręsti, kada agentą talpinti **savo AKS klasteryje** vietoj Foundry valdomos aplinkos.
- Paaiškinti, **kas ką valdo** (Foundry, jūs ir Azure) ir kokios **tapatybės** dalyvauja.
- Išvardyti peržiūros **apribojimus** į kuriuos reikia atsižvelgti projektuojant sprendimą.
- **Patikrinti AKS klasterį** pagal dokumentuotus reikalavimus naudojant paleidžiamą išankstinės patikros įrankį.
- Perskaityti `azure.yaml` failą, kuriuo Foundry projektas susiejamas su klasteriu ir į jį įdiegiamas **konteineriu**
  talpinamas agentas.
- Įdiegti, iškviesti ir stebėti agentą bei žinoti, kurias dalis reikia stebėti patiems.

---

## Būtinosios sąlygos

1. Baigėte [4 pamoką](../lesson-4-agentdeployment/README.md) (ir žinote, kas yra talpinamas agentas)
   bei perskaitėte [5 pamoką](../lesson-5-hosted-agents-production/README.md).
2. Azure prenumerata ir regionas **kuriuose įgalinta BYO AKS peržiūra**. Kad Foundry galėtų sukurti
   pagalbines tapatybes ir vaidmenų priskyrimus, jūsų paskyrai prenumeratoje reikia vaidmens **Owner**, arba
   **Contributor** ir vaidmens **Role Based Access Control Administrator**, .
   Vietoj to administratorius gali iš anksto aprūpinti šiuos išteklius; žr.
   [rankinį išteklių paruošimą](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvota `gpt-5.1` Global Standard diegimui ir AKS agentų mazgų telkiniui.
4. Vietiniai įrankiai: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 arba naujesnė versija**, Python 3.13,
   `kubectl` ir Azure `kubelogin`.
5. Peržiūroje naudojami plėtiniai:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Šios pamokos dalims, kurias galima atlikti neprisijungus (išankstinės patikros įrankiui ir testams) reikia tik kurso
priklausomybių iš saugyklos šakninio katalogo (`python -m pip install -r requirements.txt`).

---

## 1. Kodėl agentus talpinti savo AKS klasteryje?

Tai galima suprasti kaip pasirinkimą, **kur veiks skaičiavimo ištekliai**. Agento kodas, Responses protokolas ir
agento iškvietimo būdas nesikeičia. Pasikeičia tik tai, kam priklauso pagrindinės mašinos.

| Rinkitės... | Kada |
|---|---|
| **Foundry valdoma aplinka** (4 ir 5 pamokos) | Norite kuo mažiau operacinio darbo. Microsoft valdo talpinimo infrastruktūrą. Tai numatytasis pasirinkimas, turintis daugiausia funkcijų. |
| **Jūsų AKS klasteris** (ši pamoka) | Strategija reikalauja, kad apkrovos veiktų jūsų Kubernetes aplinkoje; jau turite AKS valdymo, tinklų, stebėsenos ir pajėgumų planavimo praktiką; arba agento skaičiavimo ištekliams reikia kliento valdomų tinklų, tapatybių, saugyklos ir registro. |

Atsakomybė yra **bendroji**:

| Microsoft valdo | Jūs valdote |
|---|---|
| Foundry Agent Service ir jo API | AKS klasterį, mazgų telkinius, Kubernetes versijas ir mazgų atvaizdus |
| Klasteryje įdiegtų Foundry komponentų diegimą ir atnaujinimą | Virtualiuosius tinklus, DNS, maršrutus, užkardas ir privačius galinius punktus |
| Agento orkestravimą ir autentifikuotų iškvietimų maršrutizavimą | Valdomąsias tapatybes, vaidmenų priskyrimus, saugyklą ir Azure Container Registry |
| Foundry tarnybos būklę | Agento kodą, konteinerių atvaizdus, klasterio pajėgumą ir savo stebėseną |

> **Svarbu:** Naudojant BYO AKS, **valdymo darbai** tenka jums. Jei niekas iš jūsų komandos nenori taisyti mazgų
> atvaizdų ir keisti mazgų telkinių dydžio, rinkitės Foundry valdomą aplinką.

---

## 2. Kaip tai veikia

Foundry išlieka **paslaugos prieigos tašku**. Agentas veikia kaip Kubernetes apkrova
atskirame smėlio dėžės mazgų telkinyje jūsų klasteryje. Foundry įdiegti komponentai (AKS plėtinys)
agento diegimus paverčia Kubernetes ištekliais ir nukreipia į juos užklausas.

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

Penkios tapatybės padeda atskirti atsakomybes. Žinodami, kuri yra kuri, sutaupysite daug laiko
derindami triktis:

| Tapatybė | Paskirtis |
|---|---|
| **Jūs (operatorius)** | Sukuria talpinimo konfigūraciją ir įdiegia agentus. Veikiantis agentas jos nenaudoja. |
| **Talpinimo valdoma tapatybė** | Foundry naudoja ją Foundry komponentams klasteryje įdiegti ir valdyti. |
| **Apkrovos valdoma tapatybė** | Agentų apkrovos naudoja ją seanso momentinių kopijų saugyklai pasiekti. |
| **AKS kubelet tapatybė** | Autentifikuoja mazgą, kai šis iš Azure Container Registry paima jūsų agento atvaizdą. Agento konteineris pats savo atvaizdo neima. |
| **Agento egzemplioriaus tapatybė** | Tai įdiegto agento tapatybė. Jai reikia prieigos prie jūsų **modelio**. |

Agento seansai pristabdomi ir pratęsiami kiekvieno seanso namų katalogą archyvuojant į
saugyklos paskyrą **kuri priklauso jums**. Microsoft tvarko jos turinį, kuris gali būti pakeistas arba ištrintas
be įspėjimo. Laikykite jį platformos būsena, o ne savo duomenų saugojimo vieta.

Perskaitykite visą [architektūros straipsnį](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
apie tinklo srautus, vidinį TLS ir sertifikatų tvarkymą.

---

## 3. Prieš kurdami sprendimą patikrinkite apribojimus

Daugelis talpinamų agentų funkcijų abiejose talpinimo parinktyse veikia vienodai, tačiau ne visos. Planuokite atsižvelgdami
į šiuos skirtumus (būsena pagal 2026 m. gruodžio mėn. peržiūrą; visada iš naujo patikrinkite
[funkcijų pasiekiamumo straipsnį](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Peržiūroje nepalaikoma:**

- **Diegimas iš pradinio kodo.** 4 pamokoje naudojamas `azure.yaml` naudoja `codeConfiguration`. AKS aplinkoje
  turite pateikti **konteinerio atvaizdą** vietoj to, todėl šioje pamokoje yra atskiras
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Tiesioginis publikavimas į Microsoft 365 Copilot ir Teams.
- Seanso skaičiavimo komandos ir atviri seanso prievadai.
- Azure Policy valdymas, skirtas išsiunčiamam srautui, paleisties atminties momentinės kopijos ir privatus įgūdžių katalogas.
- „Microsoft Copilot“ **aplinka**. Tai raginimais valdomų agentų vykdymo aplinka (žr.
  [5 pamoką](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  todėl šiuo atveju ji netaikoma.

**Prieinama, tačiau yra skirtumų:**

- Vienalaikių seansų skaičius priklauso nuo **jūsų mazgų telkinio pajėgumo**, o ne nuo fiksuoto platformos apribojimo.
- Išeinančio tinklo srauto strategija galima, išskyrus antraštes, pagrįstas slaptažodžiais.
- Terraform galima naudoti kaip **atskirą** Terraform, bet ne per `azd`.
- Trečiųjų šalių registrai (JFrog, Harbor) veikia naudojant Kubernetes kredencialų teikėją, kurį
  įdiegiate mazguose.

**Žinoma problema:** Japan West, Poland Central, Switzerland West, UK West ir West Central US regionuose
srautas iš Foundry į jūsų klasterį naudoja **viešąjį** tinklą, net ir naudojant pasirinktinį virtualųjį
tinklą.

---

## 4. 1 žingsnis: patikrinkite klasterį

Klasteris, kuris beveik atitinka reikalavimus, sugenda vėlai ir ilgai. Peržiūrai reikia konkrečių nustatymų, todėl
pirmiausia juos patikrinkite. Šioje pamokoje pateikiamas [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), nedidelis įrankis, kuris
nuskaito išvestį iš `az aks show` ir pateikia kiekvieno dokumentuoto reikalavimo būseną: **PASS**, **FAIL**
arba **WARN**.

| Sritis | Reikalavimas |
|---|---|
| Klasteris | AKS **Standard** (ne Automatic), Kubernetes **1.31 arba naujesnė versija**, valdoma tapatybė (ne paslaugos pagrindinė tapatybė) |
| Tinklai | **Azure CNI Overlay** arba **Azure CNI Pod Subnet**, su įgalinta **tinklo strategija** kubenet ir Azure CNI Node Subnet netinka (kubenet ir Azure CNI Node Subnet netinka) |
| Tapatybė | **OIDC išdavėjas** ir **Workload Identity** įgalinti |
| Agentų telkinys | Atskiras **User** telkinys su **Azure Linux** ir **`KataVmIsolation`**, bent vienu mazgu; mazgo atvaizdas `AKSAzureLinux-V3katagen2-202608.14.0` arba naujesnis, ir žyma `agents.ai.azure.com/sandbox-node=true` |
| Būsena | Klasteris **ir** agentų telkinys abu nurodo `Succeeded` |
| Regionas | Klasteris yra **tame pačiame regione** kaip Foundry paskyra ir toje pačioje prenumeratoje |

Paleiskite jį savo klasteryje (tik skaitymo režimu, jis tik iškviečia `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Arba paleiskite jį pagal išsaugotą išvestį, visai neprisijungdami prie Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Štai kaip atrodo klasteris, kuriame yra keletas klaidų (tai sintetinis pavyzdys):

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

Išėjimo kodas yra `0` kai nėra klaidų, `1` kai reikalavimas neįvykdytas, o `2` kai klasterio
nepavyksta nuskaityti, todėl įrankį galima naudoti konvejeryje. Jis niekada nespausdina prenumeratos ar išteklių ID.

> **Sėkmingas patikros rezultatas būtinas, bet jo nepakanka.** Įrankis netikrina tinklo ir
> užkardos taisyklių, teisių, kvotos ar peržiūros įgalinimo.

Neturite suderinamo klasterio? Oficialioje pavyzdžių saugykloje
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
yra `provision_aks` scenarijus, kuris jį sukuria (Azure CNI Overlay, OIDC, Workload Identity
ir Kata smėlio dėžės telkinys). Paleiskite jį vieną kartą be `-Apply` kad pirmiausia peržiūrėtumėte planą, tada paleiskite
išankstinę patikrą gautam rezultatui.

---

## 5. 2 žingsnis: suplanuokite tinklus ir teises

Foundry turi pasiekti jūsų klasterį, o jūsų agentai – savo priklausomybes. Peržiūrėkite
[tinklo ir užkardos taisykles](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**prieš** aprūpindami išteklius. Dažniausiai svarbu atsižvelgti į šiuos dalykus:

- **Įeinantis srautas.** Foundry pasiekia klasteryje veikiančią `foundry-router` tarnybą. Naudojant privatų
  tinklą, leiskite TCP 443 srautą iš Foundry deleguoto potinklio (– `/27` arba didesnio potinklio,
  deleguoto `Microsoft.App/environments`) vidiniam apkrovos balansavimo įrenginiui. Jei jūsų Foundry
  paskyroje nenaudojamas privataus virtualiojo tinklo įterpimas (arba jei esate toliau nurodytuose žinomos problemos regionuose,),
  Foundry naudoja **viešąjį** apkrovos balansavimo įrenginį: leiskite TCP 443 srautą į jo IP adresą iš
  `AzureMachineLearning` paslaugos žymos (`AzureCloud` East US 2 ir Sweden Central regionuose); nedėkite
  prieš jį tarpinio serverio ar žiniatinklio programų užkardos, kuri nutraukia TLS.
- **Išeinantis srautas.** Leiskite srautą AKS plėtiniui, Microsoft Container Registry, Microsoft Entra ID,
  jūsų registrui, seansų momentinių kopijų saugyklai, telemetrijai ir Foundry galiniams punktams. Netaikykite
  TLS tikrinimo AKS valdymo plokštumai, Microsoft Container Registry ar Entra prisijungimo paslaugai.
- **Užblokavus šiuos galinius punktus, aprūpinimas ištekliais arba plėtinio atnaujinimai gali baigtis skirtajam laikui pasibaigus,**, todėl
  užstrigęs `azd provision` procesas dažnai rodo užkardos problemą.

---

## 6. 3 žingsnis: perskaitykite agento kodą ir manifestą

Pavyzdys sąmoningai paprastas, kad **talpinimas** būtų pamokos tema, o ne agentas.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** yra įprastas Microsoft Agent Framework agentas, aptarnaujamas naudojant
`ResponsesHostServer`, kaip ir 4 pamokoje. Vienintelis papildymas – įrankis,
`describe_runtime`, kuris pateikia faktus apie procesą, atsakantį į (pagrindinio kompiuterio pavadinimą, Python versiją
ir informaciją, ar yra Kubernetes tarnybos kintamųjų). Instrukcijose modeliui nurodoma pateikti
tik tai, ką grąžina įrankis, todėl agentas niekada *netvirtina* veikiantis AKS be įrodymų.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** sukuria atvaizdą. Priglobto agento atvaizdas turi klausytis
prievado **8088** ir atsakyti `/readiness`, kaip tai daro 4 pamokos agentas.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** atsiranda jūsų pačių AKS. Svarbios trys dalys:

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

- `agentHosting.clusterResourceId` nurodo `azd` su kuriuo klasteriu susieti Foundry projektą.
  Be jo `azd` nesukuria šio ryšio. (Jei Foundry išteklių kuriate
  Azure portale ir pasirenkate **Connected AKS cluster**, portalas užmezga ryšį, o jūs
  pašalinate šį bloką.)
- `docker` su `remoteBuild: true` įdiegia **konteinerį**. Nėra `codeConfiguration`,
  nes AKS nepalaiko diegimo iš šaltinio kodo.
- Modelio diegimas yra `gpt-5.1`, kurį naudoja kursas. Oficialiajame „Microsoft“ pavyzdyje naudojamas
  `gpt-oss-120b` ir tam skirtos kitos klientų bibliotekos; šiame pavyzdyje naudojamas tas pats
  `FoundryChatClient` kaip ir likusioje kurso dalyje.

> **Pastaba.** Foundry paskyra ir AKS klasteris turi būti tame pačiame **regione** ir toje pačioje
> prenumeratoje. Nustatykite `AZURE_LOCATION` į klasterio regioną.

---

## 7. 4 veiksmas: paruošimas ir diegimas

Vykdykite šias komandas iš `lesson-8-hosted-agents-on-aks`. Jos sukuria mokamus išteklius. Pakeiskite
vietos rezervavimo žymenis savo reikšmėmis ir **niekada jų neįtraukite į „Git“**; `azd` aplinkos reikšmes saugo
„Git“ ignoruojamame `.azure/` aplanke.

**1. Įjunkite peržiūros funkciją apvalkale, kuriame vykdoma `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Sukurkite aplinką ir susiekite ją su klasteriu:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Paruoškite Foundry (paskyrą, projektą, modelį ir AKS ryšį), tada įdiekite agentą:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Tęskite, kai JSON bus `instance_identity.principal_id`. Tai yra **agento egzemplioriaus
tapatybė** iš 2 veiksmo.

**4. Suteikite agentui prieigą prie modelio.** Plėtinys šio vaidmens jums nepriskiria. Naudokite
agento **egzemplioriaus** pagrindinę tapatybę, o ne priglobimo ar darbo krūvio tapatybę, ir apribokite jos aprėptį iki
Foundry paskyros, kurioje priglobtas modelio diegimas:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Patikrinkite parengtį ir pasikalbėkite su agentu:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Antrajame atsakyme turėtų būti `ORCHID`, tai rodo, kad Foundry seansas išsaugojo
pokalbį. `azd ai agent doctor` netikrina modelio iškvietimų, todėl tikrasis bandymas yra iškvietimas.
Vaidmenų priskyrimai gali būti pritaikomi kelias minutes; jei pirmasis iškvietimas nepavyksta dėl
autorizavimo klaidos, palaukite ir bandykite dar kartą.

---

## 8. 5 veiksmas: patikra ir eksploatavimas

Naudokite **tik skaitymo** komandas, kad pamatytumėte, kaip Foundry įdiegė agentą. Šiuos išteklius valdo Foundry,
todėl juos tik apžiūrėkite, bet nekeiskite.

Visi trys Kubernetes įrankiai (`az aks get-credentials`, `kubelogin` ir `kubectl`) turi naudoti
tą patį **kubeconfig failą.**. Šioje pamokoje naudojamas atskiras failas, kad komandos negalėtų pakeisti kitų jūsų klasterio kontekstų, o nustatoma
taip `KUBECONFIG` kad visi įrankiai jį rastų. Aplinkos kintamasis
galioja tik dabartiniame apvalkale, todėl visas šias komandas vykdykite viename seanse.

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

Vardų sričių sąraše ieškokite `foundry-system` ir savo projekto vardų srities. Tarnyba
`foundry-router` turėtų turėti apkrovos balansavimo įrenginio IP adresą, (o ne `<pending>`) ir jos podas turėtų būti
būsenos `Ready`. `.azure/` Aplankas ignoruojamas „Git“, todėl kubeconfig niekada nepateks į įrašą.

Skaitykite paties agento žurnalus per Foundry, naudodami išspausdintą seanso ID `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS stebimumas turi du sluoksnius. Foundry registruoja **tarnybos pusės iškvietimų sekimo duomenis** į su projektu susietą
Application Insights išteklių. **Jūs** atsakote už mazgų,
Kubernetes, tinklo, registro ir saugyklos būklę, taip pat už jūsų naudojamą „OpenTelemetry“ rinktuvą.

**Trikčių šalinimas**

| Požymis | Ką patikrinti |
|---|---|
| `azd provision` arba plėtinio diegimas baigiasi skirtojo laiko klaida | AKS plėtinio ir Microsoft Container Registry galinių punktų išeinančiojo srauto taisykles |
| `azd provision` nepavyksta dėl teisių klaidos | Jums reikia Owner vaidmens arba Contributor ir Role Based Access Control Administrator vaidmenų. Kitu atveju paprašykite administratoriaus [paruošti išteklius rankiniu būdu](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Iškvietimas nepavyksta dėl modelio autorizavimo klaidos | Vaidmuo priskirtas **agento egzemplioriaus** pagrindinei tapatybei ir jo aprėptis nustatyta **modelį priglobiančiai paskyrai**; palaukite, kol pakeitimai bus pritaikyti |
| Kol kas nėra `instance_identity.principal_id` ? | Diegimas dar nebaigtas. Palaukite, tada paleiskite dar kartą `azd ai agent show --output json` ir `azd ai agent doctor` |
| Foundry negali pasiekti klasterio | `foundry-router` turi apkrovos balansavimo įrenginio IP adresą, įeinančiojo srauto taisyklė atitinka jį, o regionas nėra žinomų problemų sąraše |
| AKS nustatymo neatpažįsta `azd` | Nustatėte `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` šiame **apvalkale, o jūsų** plėtinys palaiko jūsų pačių AKS naudojimą `microsoft.foundry` oficialiame pavyzdyje pažymima, kad standartiniame rinkinyje peržiūros funkcijos gali dar nebūti (– oficialiame pavyzdyje pažymima, kad standartiniame rinkinyje peržiūros funkcijos gali dar nebūti) |
| `kubectl` rodomas netinkamas klasteris arba prašoma prisijungti | `KUBECONFIG` nurodo į pamokos failą **šiame apvalkale**. Paleiskite `kubectl config current-context`, tada paleiskite `kubelogin convert-kubeconfig -l azurecli` dar kartą |

Išsamesnės diagnostikos ieškokite oficialiame
[trikčių šalinimo vadove](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Informacijos apie „pull request“ vertinimo vartus, veikimo patikras ir etapais atliekamą agentų versijų diegimą ieškokite
[13 pamokoje: CI// CD agentams](../lesson-13-agent-cicd/README.md).

Informacijos apie „pull request“ vertinimo vartus, veikimo patikras ir etapais atliekamą agentų versijų diegimą ieškokite
[13 pamokoje: CI// CD agentams](../lesson-13-agent-cicd/README.md).

---

## 9. Išteklių išvalymas

AKS mazgai, registras, saugykla ir modelio diegimas toliau kainuos, kol jų
neištrinsite. Baigę vadovaukitės savo organizacijos patvirtinta tvarka, pavyzdžiui, ištrinkite
išteklių grupę, kurioje yra Foundry ištekliai:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Jei AKS klasterį sukūrėte šiai pamokai, ištrinkite jį atskirai ir pašalinkite vietinį
kubeconfig, kad neliktų klasterio kredencialų. Neištrinkite jums nepriklausančių išteklių.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Neprisijungus veikiančių dalių testavimas

Iš saugyklos šakninio katalogo:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testais patikrinami visi išankstiniai reikalavimai (ir tai, ar kiekvienas jų gali būti neįvykdytas), tiek Azure CLI, tiek
ARM REST ypatybių rašyba, ataskaitoje niekada nespausdinami išteklių ID, aprašo invariantai
(AKS prijungimas, konteinerio diegimas, jokių `codeConfiguration`), taip pat tai, ar agentas paleidžiamas ir atsako
`/readiness` procese. CI taip pat vykdo `azd ai agent doctor --local-only` su aprašu.

---

## Praktinės užduotys

1. **Pastebėkite klaidą.** Išsaugokite komandos `az aks show` testinio klasterio išvestį ir paleiskite išankstinę patikrą.
   Ištaisykite kiekvieną nepavykusią patikrą arba paaiškinkite, kodėl negalite pakeisti esamo klasterio.
2. **Pasirinkite priglobimo variantą.** Jei tai (a) programavimo maratono demonstracija, (b) bankas, kurio politika reikalauja, kad visi skaičiavimo ištekliai būtų jo
   paties prenumeratos Kubernetes aplinkoje, arba (c) komanda, neturinti Kubernetes patirties, nuspręskite, ar rinktis
   Foundry valdomą priglobimą, ar savo AKS klasterį, ir pagrįskite pasirinkimą.
3. **Perskaitykite aprašą.** Faile `azure.yaml`raskite eilutę, nurodančią, kur veikia agentas. Kas
   nutinka tam pačiam `azure.yaml` jei ją ištrinate?
4. **Susiekite tapatybes.** Kiekvienam veiksmui (atvaizdo paėmimui, seanso momentinės kopijos kūrimui, modelio iškvietimui,
   Foundry plėtinio įdiegimui)nurodykite, kuri tapatybė jį atlieka.
5. **Konvertuokite 4 pamokos agentą.** Ką reikia pakeisti 4 pamokos `azure.yaml` faile, kad būtų įdiegtas
   agentas AKS aplinkoje, ir kokių 4 pamokos funkcijų netektumėte?

---

## Ištekliai

- [Priglobtas agentas jūsų AKS klasteryje (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Trumpasis vadovas: priglobto agento diegimas AKS aplinkoje (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Būtinosios sąlygos ir AKS reikalavimai (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektūra ir ištekliai (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funkcijų prieinamumas ir apribojimai (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Tinklo ir užkardos taisyklių konfigūravimas naudojant savo AKS (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Išteklių paruošimas rankiniu būdu priglobtiems agentams jūsų AKS klasteryje](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Priglobtų agentų jūsų AKS klasteryje trikčių šalinimas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficialus pavyzdys: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Priglobti agentai Foundry Agent Service aplinkoje](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service dokumentacija](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->