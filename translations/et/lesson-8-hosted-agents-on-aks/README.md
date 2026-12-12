# 8&#46; õppetund&#58; majutatud agendid teie enda AKS&#45;klastris (eelversioon)

4&#46; õppetunnis [4&#46; õppetund](../lesson-4-agentdeployment/README.md) juurutasite majutatud agendi ja Microsoft
Foundry käivitas selle teie eest&#46; 5&#46; õppetunnis [5&#46; õppetund](../lesson-5-hosted-agents-production/README.md) te
õppisite, kuidas seda hallata&#46; Paljude meeskondade jaoks on see õige koht peatumiseks&#46;

Mõnel organisatsioonil on veel üks nõue&#58; **agendi töökoormused peavad töötama nende
Kubernetese keskkonnas, mida nad juba haldavad**, oma võrkude, poliitikate, seire ja
võimsuse planeerimisega&#46; Foundry **oma AKS&#45;klastris majutatava agendi** funktsioon, mida nimetatakse ka
**too kaasa oma AKS (BYO AKS)**, on selleks loodud&#46; Teie agent töötab Azure&#39;i
Kubernetese teenuse (AKS&#45;i) klastris, mis kuulub teile, ning **Foundry Agent Service jääb kohaks, kus
te selle juurutate, versioonite ja käivitate**.

> **Eelversioon.** Oma AKS&#45;klastris majutatav agent on **avalikus eelversioonis**. Kehtivad
> [Microsoft Azure&#39;i eelversioonide lisakasutustingimused](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; funktsioonide valik võib muutuda ja Microsofti enda näidist kirjeldatakse kui *mitte* üht
> tootmiskõlblikku malli&#46; Lisaks on vaja eelversiooni jaoks lubatud
> tellimust ja piirkonda&#46; AKS&#45;i sõlmede, mudeli juurutuse, konteineriregistri, salvestusruumi ja telemeetria eest tuleb samuti
> **Azure&#39;ile tasuda**.

> **Mida selles hoidlas valideeritakse.** Eelkontrolli tööriist, näidisagent,
> manifest ja selle õppetunni testid on kaetud võrguühenduseta CI&#45;kontrollidega, milleks pole Azure&#39;i kontot vaja&#46;
> Konteineri tõmmis loodi kohalikult&#58; `/readiness` tagastas HTTP 200 ja Dockeri seisundikontroll
> õnnestus&#46; GitHubis majutatavat töövoogu pole veel käivitatud&#46; Järgnevad
> taristu ettevalmistamise, juurutamise ja klastri kontrollimise toimingud järgivad Microsoft Learni ja
> ametlikku näidist, kuid see kursus pole neid **algusest lõpuni läbi teinud**: nende jaoks on vaja eelversiooni jaoks lubatud
> tellimust ja tasulisi AKS&#45;i sõlmi&#46; Eelkõige on `gpt-5.1` juurutus koos
> `FoundryChatClient` selle kursuse valik; ametlik näidis kasutab `gpt-oss-120b`&#46; Enne funktsioonile toetuvate plaanide tegemist vaadake
> [funktsiooni saadavuse artiklist](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> selle praegust olekut&#46;

## Õpieesmärgid

Selle õppetunni lõpuks oskate&#58;

- otsustada, millal majutada agenti **oma AKS&#45;klastris** Foundry hallatava majutuse asemel&#46;
- Selgitada, **kes mida haldab** (Foundry, teie ja Azure) ning millised **identiteedid** on kaasatud&#46;
- Loetleda eelversiooni **piirangud** mis mõjutavad teie kavandust enne ehitamise alustamist&#46;
- **Kontrollida AKS&#45;i klastrit** dokumenteeritud nõuete põhjal käivitatava eelkontrolli tööriistaga&#46;
- Lugeda `azure.yaml` mis ühendab Foundry projekti klastriga ja juurutab **konteineris**
  majuta­tava agendi&#46;
- Juurutada agent, käivitada see ja seda jälgida ning teada, milliseid osi peate ise jälgima&#46;

---

## Eeltingimused

1. Läbitud [4&#46; õppetunni](../lesson-4-agentdeployment/README.md) (järel teate, mis on majutatud agent)
   ning olete lugenud [5&#46; õppetundi](../lesson-5-hosted-agents-production/README.md).
2. Azure&#39;i tellimus ja piirkond, mis on **lubatud BYO AKS&#45;i eelversiooni jaoks**. Et Foundry saaks luua
   selle toetavad identiteedid ja rollimäärangud, vajab teie konto **omaniku**, või
   **kaastöötaja** õigusi ning **rollipõhise juurdepääsu kontrolli administraatori õigusi**, tellimuse tasemel&#46;
   Administraator võib need eelnevalt ette valmistada; vt
   [ressursside käsitsi ettevalmistamist](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvoot `gpt-5.1` Global Standardi juurutuse ja AKS&#45;i agendisõlmede kogumi jaoks&#46;
4. Kohalikud tööriistad&#58; Azure CLI, **Azure Developer CLI (`azd`) 1&#46;27&#46;1 või uuem,**, Python 3.13,
   `kubectl` ja Azure `kubelogin`.
5. Eelversioonis kasutatavad laiendused&#58;

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Selle õppetunni võrguühenduseta osade jaoks (eelkontrolli tööriista ja testide jaoks) vajate ainult kursuse
sõltuvusi hoidla juurkataloogist (`python -m pip install -r requirements.txt`).

---

## 1&#46; Miks majutada agente oma AKS&#45;klastris?

Mõelge sellele kui valikule, **kus arvutusressursid asuvad**. Agendi kood, Responses&#45;protokoll ja
agendi kutsumise viis jäävad samaks&#46; Muutub ainult see, kellele kuuluvad nende all olevad masinad&#46;

| Valige&#46;&#46;&#46; | Millal |
|---|---|
| **Foundry hallatav majutus** (4&#46; ja 5&#46; õppetund) | Soovite minimeerida haldustööd&#46; Microsoft käitab majutuse taristut&#46; See on vaikevalik ja pakub kõige rohkem funktsioone&#46; |
| **Teie enda AKS&#45;klaster** (see õppetund) | Poliitika nõuab töökoormuste käitamist teie Kubernetese keskkonnas; teil on juba AKS&#45;i haldus&#45;, võrgu&#45;, seire&#45; ja võimsuse haldamise tavad või vajate agendi arvutusressursside jaoks kliendi hallatavat võrku, identiteete, salvestusruumi ja registrit&#46; |

Vastutus on **jagatud**:

| Microsoft haldab | Teie haldate |
|---|---|
| Foundry Agent Service&#39;i ja selle API&#45;sid | AKS&#45;i klastrit, sõlmede kogumeid, Kubernetese versioone ja sõlmede tõmmiseid |
| Foundry komponentide juurutamist ja värskendamist teie klastris | Virtuaalvõrke, DNS&#45;i, marsruute, tulemüüre ja privaatseid lõpp&#45;punkte |
| Agendi orkestreerimist ja autentitud kutsete suunamist | Hallatavaid identiteete, rollimääranguid, salvestusruumi ja Azure Container Registryt |
| Foundry teenuse seisundit | Agendi koodi, konteineritõmmiseid, klastri mahtu ja teie enda seiret |

> **Põhipunkt:** BYO AKS annab **haldamise** teie hooleks&#46; Kui keegi teie meeskonnast ei soovi sõlmede
> tõmmiseid paigata ega sõlmede kogumeid suuruse järgi kohandada, kasutage Foundry hallatavat majutust&#46;

---

## 2&#46; Kuidas see töötab

Foundry jääb **teenuse sisenemispunktiks**. Agent töötab teie klastris Kubernetese töökoormusena
eraldi, liivakastiga sõlmede kogumis&#46; Foundry installitud komponendid (AKS&#45;i laiendus)
teisendavad agendi juurutused Kubernetese ressurssideks ja suunavad päringud neile&#46;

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

Viis identiteeti hoiavad vastutusalad lahus&#46; Õige identiteedi teadmine säästab tunde
silumistööd&#58;

| Identiteet | Eesmärk |
|---|---|
| **Teie (operaatorina)** | Loob majutuse konfiguratsiooni ja juurutab agente&#46; Töötav agent seda ei kasuta&#46; |
| **Majutuse hallatav identiteet** | Foundry kasutab seda Foundry komponentide installimiseks ja haldamiseks teie klastris&#46; |
| **Töökoormuse hallatav identiteet** | Agendi töökoormused kasutavad seda seansi hetktõmmise salvestusruumile juurdepääsemiseks&#46; |
| **AKS&#45;i kubelet&#45;identiteet** | Autendib sõlme, kui see hangib teie agendi tõmmise Azure Container Registryst&#46; Agendi konteiner ei hangi enda tõmmist&#46; |
| **Agendi eksemplari identiteet** | Juurutatud agendi enda identiteet&#46; Sellel peab olema juurdepääs teie **mudelile**. |

Agendi seansid peatatakse ja taastatakse, arhiveerides iga seansi kodukataloogi
salvestuskontole **mis kuulub teile**. Microsoft haldab selle sisu, mida võidakse muuta või kustutada
etteteatamata&#46; Käsitlege seda platvormi olekuna, mitte enda andmete asukohana&#46;

Lugege täielikku [arhitektuuriartiklit](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
võrguliikluse, sisemise TLS&#45;i ja sertifikaatide halduse kohta&#46;

---

## 3&#46; Kontrollige piiranguid enne ehitamise alustamist

Paljud majutatud agentide funktsioonid töötavad mõlema majutusvalikuga ühtemoodi, kuid mitte kõik&#46; Arvestage
nende erinevustega (2026&#46; aasta detsembri eelversiooni seisuga; kontrollige alati uuesti
[funktsiooni saadavuse artiklit](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Eelversioonis ei toetata:**

- **Lähtekoodist juurutamist.** 4&#46; õppetunni `azure.yaml` kasutab `codeConfiguration`&#46; AKS&#45;is
  peate ise esitama **konteineritõmmise** — seepärast on selles õppetunnis eraldi
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Otse Microsoft 365 Copiloti ja Teamsi avaldamine&#46;
- Seansi arvutuskäsud ja avatud seansipordid&#46;
- Azure Policy haldus egress&#45;liikluse, käivitusaegsete mälutõmmiste ja privaatsete oskuste kataloogi jaoks&#46;
- Funktsioon **Microsoft Copiloti käituskeskkond**. See on prompt&#45;agentide käituskeskkond (vt
  [5&#46; õppetundi](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  seega see siin ei kehti&#46;

**Saadaval, kuid erinevustega:**

- Samaaegsete seansside arv sõltub **teie sõlmede kogumi mahust**, mitte platvormi fikseeritud piirangust&#46;
- Võrgu egress&#45;poliitika on saadaval, välja arvatud saladustel põhinevad päised&#46;
- Terraform töötab **iseseisva** Terraformina, kuid mitte `azd`.
- kolmandate osapoolte registrite kaudu (JFrog, Harbor) toimivad Kubernetese mandaadipakkuja kaudu, mille
  sõlmedesse installite&#46;

**Teadaolev probleem:** Japan Westis, Poland Centralis, Switzerland Westis, UK Westis ja West Central US&#45;is
kasutab Foundry ja teie klastri vaheline liiklus **avalikku** võrku isegi kohandatud virtuaalvõrgu
korral&#46;

---

## 4&#46; samm&#58; kontrollige oma klastrit

Peaaegu sobiv klaster põhjustab tõrke hilja ja aeglaselt&#46; Eelversioon nõuab kindlaid sätteid, seega
kontrollige neid kõigepealt&#46; See õppetund sisaldab [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), väikest tööriista, mis
loeb väljundi käsust `az aks show` ja annab iga dokumenteeritud nõude kohta oleku **LÄBITUD**, **EBAÕNNESTUNUD**
või **HOIATUS**.

| Valdkond | Nõue |
|---|---|
| Klaster | AKS&#45;i **Standard** (mitte Automatic)Kubernetes **1&#46;31 või uuem**, hallatav identiteet (mitte teenuse põhisubjekt) |
| Võrgundus | **Azure CNI Overlay** või **Azure CNI Pod Subnet**, koos **võrgupoliitikaga** lubatud (kubenet ja Azure CNI Node Subnet ei sobi) |
| Identiteet | **OIDC&#45;väljastaja** ja **Workload Identity** lubatud |
| Agendikogum | spetsiaalne **User** kogum, mis kasutab **Azure Linuxit** ja milles on **`KataVmIsolation`**, vähemalt üks sõlm ning sõlme tõmmise versioon `AKSAzureLinux-V3katagen2-202608.14.0` või uuem, ja silt `agents.ai.azure.com/sandbox-node=true` |
| Olek | Klastri **ja** agendikogumi olek on mõlemad `Succeeded` |
| Piirkond | Klaster asub **samas piirkonnas** Foundry kontoga ja samas tellimuses |

Käivitage see oma klastri suhtes (kirjutuskaitstud, see kutsub ainult `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Või käivitage see salvestatud väljundi põhjal, ilma igasuguse Azure&#39;i juurdepääsuta&#58;

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Selline näeb välja mõne veaga klaster (see on sünteetiline näide):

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

Väljumiskood on `0` kui tõrkeid pole, `1` kui nõue ei ole täidetud ja `2` kui klastrit
ei saa lugeda, seega saate seda kasutada töövoos&#46; See ei väljasta kunagi tellimuse ega ressursi ID&#45;sid&#46;

> **Edukas tulemus on vajalik, kuid mitte piisav.** Tööriist ei kontrolli võrgunduse ega
> tulemüürireegleid, õigusi, kvooti ega eelversiooni lubatust&#46;

Teil pole ühilduvat klastrit? Ametlik näidishoidla
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
sisaldab `provision_aks` skripti klastri loomiseks (Azure CNI Overlay, OIDC, Workload Identity
ja Kata liivakastikogumi)&#46; Käivitage see kõigepealt ilma `-Apply` plaani ülevaatamiseks ja seejärel käivitage
loodud klastri eelkontroll&#46;

---

## 5&#46; samm&#58; kavandage võrgundus ja õigused

Foundry peab saama teie klastriga ühenduse luua ja teie agendid peavad pääsema juurde oma sõltuvustele&#46; Vaadake üle
[võrgu&#45; ja tulemüürireeglid](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**enne** ressursside ettevalmistamist&#46; Kõige olulisemad punktid&#58;

- **Sissetulev liiklus.** Foundry pääseb klastris oleva `foundry-router` teenuseni&#46; Privaatse
  võrgu puhul lubage TCP 443 Foundry delegeeritud alamvõrgust (— `/27` või suuremast alamvõrgust,
  mis on delegeeritud `Microsoft.App/environments`) selle sisemise koormuse tasakaalustajani&#46; Kui teie Foundry
  konto ei kasuta privaatse virtuaalvõrgu sisestamist (või on tegu allpool loetletud teadaoleva probleemiga piirkonnaga,),
  kasutab Foundry selle asemel **avalikku** koormuse tasakaalustajat&#58; lubage TCP 443 selle IP&#45;aadressini
  `AzureMachineLearning` teenusesildi (`AzureCloud` kaudu East US 2 ja Sweden Centrali piirkondades)ning ärge
  paigutage selle ette TLS&#45;i lõpetavat puhverserverit ega veebirakenduse tulemüüri&#46;
- **Väljaminev liiklus.** Lubage AKS&#45;i laiendus, Microsoft Container Registry, Microsoft Entra ID,
  oma register, seansi hetktõmmiste salvestusruum, telemeetria ja Foundry lõpp&#45;punktid&#46; Ärge rakendage
  TLS&#45;i kontrolli AKS&#45;i juhtimistasandile, Microsoft Container Registryle ega Entra sisselogimisele&#46;
- **Nende lõpp&#45;punktide blokeerimine võib põhjustada ettevalmistamise või laienduse värskenduste aegumise,**, seega on
  seiskunud `azd provision` sageli tulemüüriprobleem&#46;

---

## 6&#46; samm&#58; lugege agenti ja manifesti

Näidis on tahtlikult väike, et **majutus** oleks õppetunni teema, mitte agent&#46;

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** on tavaline Microsoft Agent Frameworki agent, mida teenindab
`ResponsesHostServer`, täpselt nagu 4&#46; õppetunnis&#46; Ainus lisandus on üks tööriist,
`describe_runtime`, mis annab teavet protsessi kohta, mis vastab (hostinimi, Pythoni versioon
ja selle kohta, kas Kubernetese teenuse muutujad on olemas)&#46; Juhised ütlevad mudelile, et see teataks
ainult seda, mida tööriist tagastab, seega agent ei *väida* et töötab AKS-is ilma tõenditeta.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** koostab image'i. Hostitud agendi image peab kuulama
pordil **8088** ja vastama `/readiness`, nagu 4. õppetunnis.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** on koht, kus BYO AKS kasutusele tuleb. Olulised on kolm osa:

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

- `agentHosting.clusterResourceId` määrab `azd` millise klastriga Foundry projekt ühendada.
  Ilma selleta `azd` ei loo seda ühendust. (Kui lood Foundry ressursi
  Azure'i portaalis ja valid **Connected AKS cluster**, loob portaal ühenduse ja sa
  eemaldad selle ploki.)
- `docker` koos `remoteBuild: true` juurutab **konteineri**. Puudub `codeConfiguration`,
  sest lähtekoodi põhjal juurutamist AKS-is ei toetata.
- Mudeli juurutus on `gpt-5.1`, kursuse standard. Microsofti ametlik näidis kasutab
  `gpt-oss-120b` ja vahetab selle jaoks klienditeeke; see näidis kasutab sama
  `FoundryChatClient` mis ülejäänud kursuselgi.

> **Märkus.** Foundry konto ja AKS-i klaster peavad asuma **samas piirkonnas** ja samas
> tellimuses. Määra `AZURE_LOCATION` klastri piirkonnaks.

---

## 7. Samm 4: ettevalmistamine ja juurutamine

Käivita need käsud asukohast `lesson-8-hosted-agents-on-aks`. Need loovad tasulisi ressursse. Asenda
kohatäited enda väärtustega ja **ära kunagi lisa neid commit'i.**; `azd` salvestab keskkonnaväärtused
git-i eiratavasse `.azure/` kausta.

**1. Luba eelvaatefunktsioon kestas, kus käivitatakse `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Loo keskkond ja suuna see oma klastrisse:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Varusta Foundry (konto, projekt, mudel ja AKS-i ühendus)ning seejärel juuruta agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Jätka, kui JSON sisaldab `instance_identity.principal_id`. See on **agendi eksemplari
identiteet** 2. sammust.

**4. Anna agendile juurdepääs mudelile.** Laiendus ei määra seda rolli sinu eest. Kasuta
agendi eksemplari **teenusepõhimõtet** mitte hostimise ega töökoormuse identiteeti, ja määra ulatuseks
Foundry konto, kus mudel on juurutatud:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kontrolli valmisolekut ja suhtle agendiga:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Teine vastus peaks sisaldama `ORCHID`, mis näitab, et Foundry seanss säilitas
vestluse. `azd ai agent doctor` ei testi mudelikutseid, seega on väljakutse tegelik test.
Rollimäärangute levimiseks võib kuluda mõni minut; kui esimene kutse ebaõnnestub
autoriseerimisvea tõttu, oota ja proovi uuesti.

---

## 8. Samm 5: kontrollimine ja käitamine

Kasuta **kirjutuskaitstud** käske, et näha, kuidas Foundry sinu agendi paigutas. Foundry haldab neid
ressursse, seega vaata neid, kuid ära muuda.

Kõik kolm Kubernetesega seotud tööriista (`az aks get-credentials`, `kubelogin` ja `kubectl`) peavad kasutama
sama **kubeconfig-faili.**. Selles õppetunnis kasutatakse spetsiaalset faili, et käsud ei saaks muuta sinu
teisi klastrikontekste, ja määratakse `KUBECONFIG` nii et kõik tööriistad selle leiaksid. Keskkonnamuutuja
kehtib ainult praeguses kestas, seega käivita kõik need käsud samas seansis.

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

Nimeruumide loendis otsi `foundry-system` ja oma projekti nimeruumi. Teenusel
`foundry-router` peaks olema koormuse tasakaalustaja IP-aadress (mitte `<pending>`) ja selle pod peaks olema
olekus `Ready`. `.azure/` Kaust on git-i eiratav, seega ei satu kubeconfig kunagi commit'i.

Loe agendi enda logisid Foundry kaudu, kasutades seansi ID-d, mida kuvab `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS-is on jälgitavusel kaks kihti. Foundry salvestab **teenusepoolsed väljakutsejäljed** sinu
projektiga ühendatud Application Insightsi ressurssi. **Sina** vastutad sõlmede,
Kubernetese, võrgu, registri ja salvestusruumi seisundi ning kõigi sinu käitatavate OpenTelemetry kogujate eest.

**Tõrkeotsing**

| Sümptom | Kontroll |
|---|---|
| `azd provision` või laienduse installimine aegub | AKS-i laienduse ja Microsoft Container Registry lõpp-punktide väljamineva liikluse reegleid |
| `azd provision` ebaõnnestub õiguste veaga | Vaja on omanikku (Owner) või kaastöötajat (Contributor) koos rollipõhise juurdepääsu kontrolli administraatori (Role Based Access Control Administrator) rolliga. Vastasel juhul palu administraatoril [ressursid käsitsi ette valmistada](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Väljakutse ebaõnnestub mudeli autoriseerimisveaga | Roll on määratud **agendi eksemplari** teenusepõhimõttele ja selle ulatus on **mudelit majutav konto**; oota levimist |
| Veel pole `instance_identity.principal_id` olemas | Juurutamine pole veel lõppenud. Oota ja käivita siis uuesti `azd ai agent show --output json` ja `azd ai agent doctor` |
| Foundry ei pääse klastrile ligi | `foundry-router` on koormuse tasakaalustaja IP-aadress, sissetuleva liikluse reegel vastab sellele ning piirkonda pole teadaolevate probleemide loendis |
| AKS-i seadet ei tunne ära `azd` | Määrasid `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` selles **kestas ning sinu** laiendus toetab BYO AKS-i `microsoft.foundry` ametlik näidis märgib, et standardpakett ei pruugi veel eelvaatefunktsiooni sisaldada (ametlikus näidises märgitakse, et standardpakett ei pruugi veel eelvaatefunktsiooni sisaldada) |
| `kubectl` näitab vale klastrit või palub sul sisse logida | `KUBECONFIG` osutab selle õppetunni failile **selles kestas**. Käivita `kubectl config current-context`, seejärel käivita `kubelogin convert-kubeconfig -l azurecli` uuesti |

Täpsemat diagnostikat leiad ametlikust
[tõrkeotsingu juhendist](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Tõmbetaotluste hindamisväravate, suitsutestide ja agendiversioonide etapiviisilise juurutamise kohta vaata
[13. õppetund: agentide/CI/CD](../lesson-13-agent-cicd/README.md).

Tõmbetaotluste hindamisväravate, suitsutestide ja agendiversioonide etapiviisilise juurutamise kohta vaata
[13. õppetund: agentide/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. Puhastamine

AKS-i sõlmed, register, salvestusruum ja mudeli juurutus on tasulised seni, kuni need kustutad
Kui oled lõpetanud, järgi oma organisatsiooni heakskiidetud protsessi, näiteks kustuta
Foundry ressursse sisaldav ressursirühm:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Kui lõid klastri selle õppetunni jaoks, kustuta AKS-i klaster eraldi ja eemalda kohalik
kubeconfig, et alles ei jääks ühtegi klastri mandaati. Ära kustuta ressursse, mis ei kuulu sulle.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testi võrguühenduseta osi

Käivita hoidla juurkaustast:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testid kontrollivad kõiki eeltingimusi (ja seda, et iga kontroll võib ebaõnnestuda), nii Azure CLI kui ka
ARM REST-i atribuutide kirjapilte, seda, et aruanne ei väljasta kunagi ressursi ID-sid, ning manifesti invariantsusi
(ühendab AKS-i, juurutab konteineri, ilma `codeConfiguration`)-ta, ja seda, et agent käivitub ning vastab
`/readiness` protsessisiseselt. CI käivitab ka `azd ai agent doctor --local-only` manifesti põhjal.

---

## Praktilised harjutused

1. **Leia viga.** Salvesta testi jaoks loodud klastri `az aks show` väljund ja käivita eelkontroll.
   Paranda kõik ebaõnnestunud kontrollid või selgita, miks sa ei saa olemasolevas klastris muudatusi teha.
2. **Vali majutuskeskkond.** Olukorras (a) häkatoni demo jaoks, (b) pangas, mille eeskirjad nõuavad, et kogu arvutus toimuks
   selle enda tellimuse Kuberneteses, ja (c) Kubernetese oskusteta meeskonnas otsusta, kas valida
   Foundry hallatav majutus või enda AKS-i klaster, ning põhjenda valikut.
3. **Uuri manifesti.** Failis `azure.yaml`leia rida, mis määrab, kus agent töötab. Mis
   saab samast `azure.yaml` kui selle kustutad?
4. **Kaardista identiteedid.** Nimeta iga sammu puhul (image'i tõmbamine, seansi hetktõmmis, mudelikutse, Foundry laienduse
   installimine), milline identiteet selle teostab.
5. **Teisenda 4. õppetunni agent.** Mida pead 4. õppetunni `azure.yaml` muutma, et juurutada
   selle agent AKS-i, ja millistest 4. õppetunni funktsioonidest peaksid loobuma?

---

## Ressursid

- [Hostitud agent sinu enda AKS-i klastris (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Kiirstart: hostitud agendi juurutamine AKS-i (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Eeltingimused ja AKS-i nõuded (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arhitektuur ja ressursid (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funktsioonide saadavus ja piirangud (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Võrgu- ja tulemüürireeglite konfigureerimine BYO-AKS-i jaoks (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Hostitud agentide jaoks ressursside käsitsi ettevalmistamine sinu AKS-i klastris](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Hostitud agentide tõrkeotsing sinu enda AKS-i klastris](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Ametlik näidis: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostitud agendid Foundry Agent Service'is](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service'i dokumentatsioon](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->