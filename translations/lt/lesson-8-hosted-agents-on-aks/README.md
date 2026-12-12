# 8 pamoka: priglobti agentai jūsų AKS klasteryje (Peržiūros versija)

4 pamokoje [4 pamokoje](../lesson-4-agentdeployment/README.md) įdiegėte priglobtą agentą, o Microsoft
Foundry jį paleido už jus. 5 pamokoje [5 pamokoje](../lesson-5-hosted-agents-production/README.md) sužinojote, kaip jį valdyti. Daugeliui komandų čia ir reikėtų sustoti.
Kai kurioms organizacijoms keliama dar viena sąlyga:

Kai kurioms organizacijoms keliama dar viena sąlyga: **agentų darbo krūviai turi veikti jų jau valdomoje
Kubernetes aplinkoje**, su jų tinklais, strategijomis, stebėsena ir
pajėgumų planavimu. Foundry funkcija **priglobtas agentas jūsų AKS klasteryje** dar vadinama
**atsineškite savo AKS (BYO AKS)**, skirta būtent tokiam atvejui. Jūsų agentas veikia jums priklausančiame Azure
Kubernetes Service (AKS) klasteryje, o **Foundry Agent Service lieka vieta, kurioje
jį įdiegiate, nustatote versijas ir iškviečiate**.

> **Peržiūros versija.** Priglobtas agentas jūsų AKS klasteryje yra **viešosios peržiūros versijoje**. Taikomos
> [Papildomos „Microsoft Azure“ peržiūrų naudojimo sąlygos](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ši funkcija gali keistis, o pačiame Microsoft pavyzdyje ji apibūdinama kaip *ne* paruoštas
> produkcinis šablonas. Be to, jai reikia prenumeratos ir regiono, kuriuose įgalinta
> peržiūros versija. Už AKS mazgus, modelio diegimą, konteinerių registrą, saugyklą ir telemetriją
> **reikia mokėti Azure mokesčius**.

> **Kas patikrinta šioje saugykloje.** Išankstinio patikrinimo įrankis, pavyzdinis agentas,
> manifestas ir šios pamokos testai aprėpti neprisijungus vykdomais CI patikrinimais, kuriems nereikia Azure paskyros.
> Konteinerio atvaizdas sukurtas vietoje: `/readiness` grąžino HTTP 200, o Docker veikimo
> patikra sėkmingai praėjo. GitHub priglobta darbo eiga dar nevykdyta. Toliau aprašyti
> išteklių parengimo, diegimo ir klasterio patikros veiksmai paremti Microsoft Learn ir
> oficialiu pavyzdžiu, tačiau šiame kurse jie **nebuvo atlikti nuo pradžios iki galo**: jiems reikia peržiūrai įgalintos
> prenumeratos ir mokamų AKS mazgų. Visų pirma, `gpt-5.1` diegimas naudojant
> `FoundryChatClient` yra šio kurso pasirinkimas; oficialiame pavyzdyje naudojama `gpt-oss-120b`. Prieš planuodami naudoti šią funkciją, patikrinkite
> [funkcijų pasiekiamumo straipsnį](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ir sužinokite dabartinę jos būseną.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- nuspręsti, kada agentą priglobti **savo AKS klasteryje** vietoj Foundry valdomos priglobimo aplinkos.
- Paaiškinti, **kas ką valdo** (Foundry, jūs ir Azure) ir kokios **tapatybės** dalyvauja.
- Išvardyti peržiūros versijos **apribojimus** į kuriuos reikia atsižvelgti kuriant sprendimą.
- **Patikrinti, ar AKS klasteris** atitinka dokumentuotus reikalavimus, naudojant paleidžiamą išankstinio patikrinimo įrankį.
- Perskaityti `azure.yaml` kuris susieja Foundry projektą su klasteriu ir įdiegia **konteinerį**
  su priglobtu agentu.
- Įdiegti agentą, jį iškviesti ir stebėti, taip pat žinoti, kuriuos komponentus turite stebėti patys.

---

## Būtinosios sąlygos

1. Užbaigėte [4 pamoką](../lesson-4-agentdeployment/README.md) (ir žinote, kas yra priglobtas agentas)
   ir perskaitėte [5 pamoką](../lesson-5-hosted-agents-production/README.md).
2. Azure prenumerata ir regionas, **kuriuose įgalinta BYO AKS peržiūros versija**. Kad Foundry galėtų sukurti
   reikiamas tapatybes ir vaidmenų priskyrimus, jūsų paskyrai prenumeratoje reikia vaidmens **Owner**, arba
   **Contributor** ir **Role Based Access Control Administrator**, .
   Vietoj to administratorius gali iš anksto parengti šiuos išteklius; žr.
   [išteklių parengimą rankiniu būdu](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvota `gpt-5.1` Global Standard diegimui ir AKS agento mazgų telkiniui.
4. Vietiniai įrankiai: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 arba naujesnė versija**, Python 3.13,
   `kubectl` ir Azure `kubelogin`.
5. Peržiūros versijai reikalingi plėtiniai:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Šios pamokos dalims, kurias atliekate neprisijungę, (išankstinio patikrinimo įrankiui ir testams,) jums reikia tik kurso
priklausomybių iš saugyklos šakninio katalogo (`python -m pip install -r requirements.txt`).

---

## 1. Kodėl verta priglobti agentus savo AKS klasteryje?

Tai galima laikyti pasirinkimu, **kur veikia skaičiavimo ištekliai**. Agento kodas, Responses protokolas ir
agento iškvietimo būdas lieka tokie patys. Pasikeičia tik tai, kam priklauso pagrindinės mašinos.

| Pasirinkite... | Kada |
|---|---|
| **Foundry valdoma priglobimo aplinka** (4 ir 5 pamokos) | Norite kuo mažiau operacinio darbo. Microsoft valdo priglobimo infrastruktūrą. Tai numatytasis variantas, turintis daugiausia funkcijų. |
| **Jūsų AKS klasteris** (ši pamoka) | Strategija reikalauja, kad darbo krūviai veiktų jūsų Kubernetes aplinkoje; jau turite AKS valdymo, tinklo, stebėsenos ir pajėgumų užtikrinimo praktiką; arba agento skaičiavimo ištekliams reikia jūsų valdomų tinklo, tapatybių, saugyklos ir registro. |

Atsakomybė yra **bendra**:

| Microsoft valdo | Jūs valdote |
|---|---|
| Foundry Agent Service ir jo API | AKS klasterį, mazgų telkinius, Kubernetes versijas ir mazgų atvaizdus |
| Jūsų klasteryje įdiegtų Foundry komponentų diegimą ir naujinimą | Virtualiuosius tinklus, DNS, maršrutus, užkardas ir privačius galinius taškus |
| Agento orkestravimą ir autentifikuotą iškvietimų maršrutizavimą | Valdomas tapatybes, vaidmenų priskyrimus, saugyklą ir Azure Container Registry |
| Foundry paslaugos veikimą | Agento kodą, konteinerių atvaizdus, klasterio pajėgumą ir jūsų stebėseną |

> **Svarbiausia:** Naudojant BYO AKS, **valdymas** perduodamas jums. Jei komandoje niekas nenori naujinti mazgų
> atvaizdų ir parinkti mazgų telkinių dydžio, rinkitės Foundry valdomą priglobimo aplinką.

---

## 2. Kaip tai veikia

Foundry lieka **paslaugos prieigos tašku**. Agentas veikia kaip Kubernetes darbo krūvis
jūsų klasteryje esančiame atskirame smėlio dėžės mazgų telkinyje. Foundry įdiegti komponentai (AKS plėtinys)
agentų diegimus paverčia Kubernetes ištekliais ir nukreipia į juos užklausas.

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

Atsakomybės atskiriamos naudojant penkias tapatybes. Žinodami, kuri yra kuri, sutaupysite daug
derinimo laiko:

| Tapatybė | Paskirtis |
|---|---|
| **Jūs (operatorius)** | Sukuria priglobimo konfigūraciją ir įdiegia agentus. Veikiantis agentas jos nenaudoja. |
| **Priglobimo valdoma tapatybė** | Foundry ją naudoja klasteryje esantiems Foundry komponentams įdiegti ir valdyti. |
| **Darbo krūvio valdoma tapatybė** | Agentų darbo krūviai ją naudoja seanso momentinių kopijų saugyklai pasiekti. |
| **AKS kubelet tapatybė** | Autentifikuoja mazgą, kai šis iš Azure Container Registry gauna jūsų agento atvaizdą. Agento konteineris pats savo atvaizdo neatsisiunčia. |
| **Agento egzemplioriaus tapatybė** | Tai įdiegto agento tapatybė. Jai reikia prieigos prie jūsų **modelio**. |

Agento seansai sustabdomi ir pratęsiami archyvuojant kiekvieno seanso namų katalogą į
saugyklos paskyrą **kuri priklauso jums**. Microsoft valdo šios saugyklos turinį, kuris gali būti pakeistas arba ištrintas
be įspėjimo. Laikykite jį platformos būsena, o ne savo duomenų saugojimo vieta.

Visą informaciją apie [architektūrą](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ir tinklo srautus, vidinį TLS bei sertifikatų tvarkymą rasite straipsnyje.

---

## 3. Prieš kurdami sprendimą patikrinkite apribojimus

Daugelis priglobtų agentų funkcijų abiejose priglobimo parinktyse veikia vienodai, tačiau ne visos. Atsižvelkite į
šiuos skirtumus (būseną 2026 m. gruodžio mėn. peržiūros versijoje; visada iš naujo patikrinkite
[funkcijų pasiekiamumo straipsnį](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Peržiūros versijoje nepalaikoma:**

- **Diegimas iš pirminio kodo.** 4 pamokoje naudojamas `azure.yaml` naudoja `codeConfiguration`. AKS aplinkoje
  vietoj to turite pateikti **konteinerio atvaizdą** , todėl šioje pamokoje yra atskiras
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Tiesioginis publikavimas į Microsoft 365 Copilot ir Teams.
- Seanso skaičiavimo komandos ir atskleidžiami seanso prievadai.
- Azure Policy valdymas, skirtas išeinančiam srautui, paleisties atminties momentinėms kopijoms ir privačiam įgūdžių katalogui.
- Funkcija **Microsoft Copilot vykdymo aplinka**. Tai yra prompt agentų vykdymo aplinka; (žr.
  [5 pamoką](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  todėl čia ji netaikoma.

**Pasiekiama, bet su skirtumais:**

- Vienalaikių seansų skaičius priklauso nuo **jūsų mazgų telkinio pajėgumo,**, o ne nuo nekintamos platformos ribos.
- Išeinančio tinklo srauto strategija pasiekiama, išskyrus antraštes, kuriose naudojamos paslaptys.
- Terraform veikia kaip **atskira** Terraform, bet ne per `azd`.
- Trečiųjų šalių registrai (JFrog, Harbor) veikia naudojant Kubernetes kredencialų teikėją, kurį
  įdiegiate mazguose.

**Žinoma problema:** Japan West, Poland Central, Switzerland West, UK West ir West Central US regionuose
srautas iš Foundry į jūsų klasterį keliauja viešuoju **tinklu,** net jei naudojamas pasirinktinis virtualusis
tinklas.

---

## 4. 1 veiksmas: patikrinkite klasterį

Klasteris, kuris beveik atitinka reikalavimus, gali vėluodamas sutrikti. Peržiūros versijai reikia konkrečių parametrų, todėl
pirmiausia juos patikrinkite. Šioje pamokoje pateikiamas [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)nedidelis įrankis, kuris
nuskaito komandos `az aks show` išvestį ir kiekvieną dokumentuotą reikalavimą pažymi kaip **PASS**, **FAIL**
arba **WARN**.

| Sritis | Reikalavimas |
|---|---|
| Klasteris | AKS **Standard** (ne Automatic), Kubernetes **1.31 arba naujesnė versija**, valdoma tapatybė (ne paslaugos pagrindinė tapatybė) |
| Tinklas | **Azure CNI Overlay** arba **Azure CNI Pod Subnet**, su įgalinta **tinklo strategija** įjungta (kubenet ir Azure CNI Node Subnet netinka) |
| Tapatybė | **OIDC išdavėjas** ir **Workload Identity** įgalinta |
| Agento telkinys | Atskiras **User** telkinys su **Azure Linux** ir **`KataVmIsolation`**, bent vienu mazgu, mazgo atvaizdo versija `AKSAzureLinux-V3katagen2-202608.14.0` ar naujesnė ir žyma `agents.ai.azure.com/sandbox-node=true` |
| Būsena | Klasteris **ir** agento telkinys abu nurodo `Succeeded` |
| Regionas | Klasteris yra **tame pačiame regione** kaip Foundry paskyra ir toje pačioje prenumeratoje |

Paleiskite įrankį savo klasteryje (tik skaitymo režimu, jis tik iškviečia `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Arba paleiskite jį su išsaugota išvestimi, visiškai neprisijungdami prie Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Štai kaip atrodo klasteris su keliomis klaidomis (tai sintetinis pavyzdys):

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

Išeities kodas yra `0` kai nėra klaidų, `1` kai reikalavimas neįvykdytas, o `2` kai klasterio
nepavyksta nuskaityti, todėl įrankį galite naudoti konvejeryje. Jis niekada neišveda prenumeratos ar išteklių ID.

> **Sėkmingas patikrinimas būtinas, bet jo nepakanka.** Įrankis netikrina tinklo ir
> užkardos taisyklių, teisių, kvotos ar peržiūros versijos įgalinimo.

Neturite suderinamo klasterio? Oficialioje pavyzdžių saugykloje
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
yra `provision_aks` klasterį sukuriantis scenarijus (Azure CNI Overlay, OIDC, Workload Identity
ir Kata smėlio dėžės telkinys). Pirmiausia paleiskite jį be `-Apply` ir peržiūrėkite planą, tada paleiskite
išankstinį patikrinimą sukurtam klasteriui.

---

## 5. 2 veiksmas: suplanuokite tinklą ir teises

Foundry turi pasiekti jūsų klasterį, o agentai – savo priklausomybes. Peržiūrėkite
[tinklo ir užkardos taisykles](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**prieš** parengdami išteklius. Dažniausiai svarbūs šie aspektai:

- **Įeinantis srautas.** Foundry pasiekia klasteryje esančią `foundry-router` paslaugą. Naudojant privatų
  tinklą, leiskite TCP 443 srautą iš Foundry deleguoto potinklio (/ `/27` arba didesnio potinklio,
  deleguoto `Microsoft.App/environments`) vidiniam apkrovos balansavimo įrenginiui. Jei jūsų Foundry
  paskyroje nenaudojamas privataus virtualiojo tinklo įterpimas (arba jei naudojamas vienas iš toliau nurodytų žinomų problemų regionų,),
  Foundry naudoja **viešąjį** apkrovos balansavimo įrenginį: leiskite TCP 443 srautą į jo IP adresą iš
  `AzureMachineLearning` paslaugos žymos (`AzureCloud` East US 2 ir Sweden Central regionuose), taip pat nedėkite
  prieš jį tarpinio serverio ar žiniatinklio programų užkardos, kuri nutraukia TLS.
- **Išeinantis srautas.** Leiskite srautą AKS plėtiniui, Microsoft Container Registry, Microsoft Entra ID,
  jūsų registrui, seanso momentinių kopijų saugyklai, telemetrijai ir Foundry galiniams taškams. Netaikykite
  TLS tikrinimo AKS valdymo plokštumai, Microsoft Container Registry ar Entra prisijungimo srautui.
- **Užblokavus šiuos galinius taškus, išteklių parengimas arba plėtinio naujinimas gali baigtis skirtojo laiko viršijimu,**, todėl
  užstrigęs `azd provision` procesas dažnai reiškia užkardos problemą.

---

## 6. 3 veiksmas: perskaitykite agento kodą ir manifestą

Pavyzdys sąmoningai nedidelis, kad **priglobimas** būtų pamokos tema, o ne agentas.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** yra įprastas Microsoft Agent Framework agentas, pateikiamas per
`ResponsesHostServer`, kaip ir 4 pamokoje. Vienintelis papildymas – įrankis
`describe_runtime`, kuris pateikia informaciją apie procesą, atsakantį į (pagrindinio kompiuterio pavadinimą, Python versiją
ir tai, ar yra Kubernetes paslaugos kintamųjų). Instrukcijose modeliui nurodoma pateikti ataskaitą
tik tai, ką grąžina įrankis, todėl agentas niekada *netvirtina* kad veikia AKS aplinkoje, neturėdamas įrodymų.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** sukuria atvaizdą. Prieglobos agento atvaizdas turi klausytis
prievado **8088** ir atsakyti `/readiness`, kaip tai daro 4 pamokos atveju.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** yra vieta, kur atsiranda BYO AKS. Svarbios trys dalys:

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
  Be jo, `azd` nesukuria šio ryšio. (Jei Foundry išteklių sukuriate
  Azure portale ir pasirenkate **Connected AKS cluster**, portalas sukuria ryšį, o jūs
  pašalinate šį bloką.)
- `docker` su `remoteBuild: true` įdiegia **konteinerį**. Nėra `codeConfiguration`,
  nes AKS nepalaiko diegimo iš šaltinio kodo.
- Modelio diegimas yra `gpt-5.1`, kaip įprasta šiame kurse. Oficialiajame Microsoft pavyzdyje naudojama
  `gpt-oss-120b` ir vietoj jos naudojamos kitos kliento bibliotekos; šiame pavyzdyje paliekama ta pati
  `FoundryChatClient` kaip ir likusioje kurso dalyje.

> **Pastaba.** Foundry paskyra ir AKS klasteris turi būti tame pačiame **regione** ir toje pačioje
> prenumeratoje. Nustatykite `AZURE_LOCATION` į klasterio regioną.

---

## 7. 4 veiksmas: paruošimas ir diegimas

Vykdykite šias komandas iš `lesson-8-hosted-agents-on-aks`. Jos sukuria mokamus išteklius. Pakeiskite
vietos rezervavimo žymeklius savo reikšmėmis ir **niekada jų neįrašykite į saugyklą**; `azd` aplinkos reikšmes saugo
Git ignoruojamame `.azure/` aplanke.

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
agento **egzemplioriaus** pagrindinę tapatybę, o ne prieglobos ar darbo krūvio tapatybę, ir priskirkite ją
Foundry paskyrai, kurioje priglobtas modelio diegimas:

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

Antrame atsakyme turėtų būti `ORCHID`, tai rodo, kad Foundry seansas išsaugojo
pokalbį. `azd ai agent doctor` netikrina modelio iškvietimų, todėl tikrasis bandymas yra iškvietimas.
Vaidmenų priskyrimai gali būti pritaikomi kelias minutes; jei pirmasis iškvietimas nepavyksta dėl
autorizavimo klaidos, palaukite ir bandykite dar kartą.

---

## 8. 5 veiksmas: patikra ir valdymas

Naudokite **tik skaitymo** komandas, kad pamatytumėte, kaip Foundry įdiegė agentą. Šiuos išteklius valdo Foundry,
todėl juos tik peržiūrėkite, nekeiskite.

Visi trys Kubernetes įrankiai (`az aks get-credentials`, `kubelogin` ir `kubectl`) turi naudoti
tą **patį kubeconfig failą.**. Šioje pamokoje naudojamas atskiras failas, kad komandomis nebūtų galima keisti jūsų
kitų klasterių kontekstų, taip pat nustatoma `KUBECONFIG` kad kiekvienas įrankis jį rastų. Aplinkos kintamasis
galioja tik dabartiniame apvalkale, todėl visas šias komandas vykdykite vieno seanso metu.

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

vardų sričių sąraše ieškokite `foundry-system` ir savo projekto vardų srities. Paslauga
`foundry-router` turėtų turėti apkrovos balansavimo IP adresą, (o ne `<pending>`) ir jos podas turėtų būti
būsenos `Ready`. `.azure/` Aplankas ignoruojamas Git, todėl kubeconfig niekada nepateks į įrašą.

Perskaitykite paties agento žurnalus per Foundry, naudodami seanso ID, kurį išveda `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS aplinkoje stebimumas turi du sluoksnius. Foundry įrašo **paslaugos pusės iškvietimų pėdsakus** į
su projektu susietą Application Insights išteklių. **Jūs** esate atsakingi už mazgų,
Kubernetes, tinklo, registro ir saugyklos būklę, taip pat už visus jūsų naudojamus OpenTelemetry rinkiklius.

**Trikčių šalinimas**

| Požymis | Ką patikrinti |
|---|---|
| `azd provision` arba plėtinio diegimas baigiasi skirtojo laiko limitu | AKS plėtinio ir Microsoft Container Registry galinių punktų išeinančiojo srauto taisykles |
| `azd provision` nepavyksta dėl teisių klaidos | Jums reikia Owner arba Contributor ir Role Based Access Control Administrator vaidmenų. Kitu atveju paprašykite administratoriaus [paruošti išteklius rankiniu būdu](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Iškvietimas nepavyksta dėl modelio autorizavimo klaidos | Vaidmuo priskirtas **agento egzemplioriaus** pagrindinei tapatybei ir apibrėžtas **modelį priglobiančiai paskyrai**; palaukite, kol pakeitimai įsigalios |
| Dar nėra `instance_identity.principal_id` ? | Diegimas dar nebaigtas. Palaukite, tada vėl vykdykite `azd ai agent show --output json` ir `azd ai agent doctor` |
| Foundry negali pasiekti klasterio | `foundry-router` turi apkrovos balansavimo IP adresą, įeinančiojo srauto taisyklė jį atitinka, o regiono nėra žinomų problemų sąraše |
| AKS nustatymo neatpažįsta `azd` | Nustatėte `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` šiame **apvalkale ir jūsų** plėtinys palaiko BYO AKS `microsoft.foundry` oficialiajame pavyzdyje nurodoma, kad standartiniame pakete peržiūros funkcijos dar gali nebūti (?) |
| `kubectl` rodo netinkamą klasterį arba prašo prisijungti | `KUBECONFIG` nurodo į pamokos failą **šiame apvalkale**. Vykdykite `kubectl config current-context`, tada dar kartą vykdykite `kubelogin convert-kubeconfig -l azurecli` komandą |

Išsamesnės diagnostikos ieškokite oficialiame
[trikčių šalinimo vadove](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Jei norite sužinoti apie ištraukimo užklausų vertinimo vartus, dūmų testus ir laipsnišką agentų versijų diegimą, žr.
[13 pamoka: CI/ir agentų CD](../lesson-13-agent-cicd/README.md).

Jei norite sužinoti apie ištraukimo užklausų vertinimo vartus, dūmų testus ir laipsnišką agentų versijų diegimą, žr.
[13 pamoka: CI/ir agentų CD](../lesson-13-agent-cicd/README.md).

---

## 9. Išvalymas

AKS mazgai, registras, saugykla ir modelio diegimas toliau kainuoja, kol jų neištrinsite.
Baigę darbą, laikykitės organizacijos patvirtintos tvarkos, pavyzdžiui, ištrinkite
išteklių grupę, kurioje yra Foundry ištekliai:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Jei AKS klasterį sukūrėte šiai pamokai, ištrinkite jį atskirai ir pašalinkite vietinį
kubeconfig, kad neliktų klasterio kredencialų. Netryninkite jums nepriklausančių išteklių.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Išbandykite neprisijungus veikiančias dalis

Iš saugyklos šakninio aplanko:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testai tikrina visus išankstinius reikalavimus (ir tai, ar kiekvienas iš jų gali nepavykti), tiek Azure CLI, tiek
ARM REST ypatybių rašybą, tai, ar ataskaitoje niekada neišvedami išteklių ID, aprašo invariantiškumą,
(susieja AKS, įdiegia konteinerį, nėra `codeConfiguration`), taip pat tai, ar agentas paleidžiamas ir atsako
`/readiness` to paties proceso metu. CI taip pat vykdo `azd ai agent doctor --local-only` su aprašu.

---

## Praktinės užduotys

1. **Suraskite klaidą.** Išsaugokite `az aks show` išvestį bandomajam klasteriui ir atlikite išankstinę patikrą.
   Ištaisykite kiekvieną nepavykusią patikrą arba paaiškinkite, kodėl negalite pakeisti esamo klasterio.
2. **Pasirinkite prieglobos būdą.** Jei tai (a) hakatono demonstracija, (b) bankas, kurio politika reikalauja, kad visi skaičiavimo ištekliai būtų jo
   prenumeratos Kubernetes klasteryje, ir (c) komanda, neturinti Kubernetes patirties, nuspręskite, ar rinktis
   Foundry valdomą prieglobą, ar savo AKS klasterį, ir pagrįskite pasirinkimą.
3. **Perskaitykite aprašą.** Faile `azure.yaml`suraskite eilutę, nurodančią, kur vykdomas agentas. Kas
   nutinka tam pačiam `azure.yaml` elementui, jei jį ištrinate?
4. **Susiekite tapatybes.** Kiekvienam veiksmui (atvaizdo ištraukimui, seanso momentinei kopijai, modelio iškvietimui, Foundry plėtinio
   diegimui)įvardykite jį atliekantį tapatybės objektą.
5. **Konvertuokite 4 pamokos agentą.** Ką reikia pakeisti 4 pamokos `azure.yaml` faile, kad būtų įdiegtas
   jo agentas AKS aplinkoje, ir kokių 4 pamokos funkcijų netektumėte?

---

## Ištekliai

- [Priglobtas agentas nuosavame AKS klasteryje (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Trumpasis vadovas: priglobto agento diegimas AKS aplinkoje (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Būtinosios sąlygos ir AKS reikalavimai (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektūra ir ištekliai (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funkcijų prieinamumas ir apribojimai (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS tinklo ir užkardos taisyklių konfigūravimas (peržiūra)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Neautomatinis išteklių paruošimas priglobtiems agentams jūsų AKS klasteryje](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Priglobtų agentų nuosavame AKS klasteryje trikčių šalinimas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficialus pavyzdys: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Priglobti agentai Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service dokumentacija](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->