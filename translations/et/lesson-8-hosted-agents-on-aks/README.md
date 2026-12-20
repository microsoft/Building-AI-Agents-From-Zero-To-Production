# 8. õppetund: majutatud agendid teie enda AKS-klastris (Eelvaade)

Õppetunnis [4. õppetund](../lesson-4-agentdeployment/README.md) juurutasite majutatud agendi ja Microsoft
Foundry käivitas selle teie eest. Õppetunnis [5. õppetund](../lesson-5-hosted-agents-production/README.md) õppisite, kuidas selle haldust korraldada. Paljude meeskondade jaoks on see õige koht peatumiseks.
Mõnel organisatsioonil on veel üks nõue:

Mõned organisatsioonid nõuavad lisaks järgmist: **agendi töökoormused peavad töötama juba kasutusel oleva
Kubernetes-keskkonna piirides**, oma võrgu, poliitikate, seire ja
võimsuse planeerimisega. Foundry funktsioon **majutatud agent teie enda AKS-klastris** mida nimetatakse ka
**kasuta enda AKS-i (BYO AKS)**, on mõeldud just selliseks olukorraks. Teie agent töötab teie omanduses olevas Azure'i
Kubernetes Service'i (AKS-i) klastris ning **Foundry Agent Service jääb kohaks, kus
seda juurutate, versioonite ja käivitate**.

> **Eelvaade.** Majutatud agent teie enda AKS-klastris on **avalikus eelvaates**. Kehtivad
> [Microsoft Azure'i eelvaadete täiendavad kasutustingimused](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; funktsioonide komplekt võib muutuda ja Microsofti enda näidist kirjeldatakse kui *mitte* ühte
> tootmiskõlblikku malli. Lisaks vajab see eelvaate jaoks lubatud
> tellimust ja piirkonda. AKS-i sõlmed, mudeli juurutus, konteineriregister, salvestusruum ja telemeetria
> **toovad kaasa Azure'i kulud**.

> **Mida selles hoidlas on valideeritud.** Eelkontrolli tööriist, näidisagent,
> manifest ja selle õppetunni testid on kaetud võrguühenduseta CI-kontrollidega, milleks pole Azure'i kontot vaja.
> Konteineripilt koostati kohapeal: `/readiness` tagastas HTTP 200 vastuse ja Dockeri tervisekontroll
> õnnestus. GitHubi majutatud töövoogu pole veel käivitatud. Järgnevad
> ettevalmistamise, juurutamise ja klastri kontrollimise juhised põhinevad Microsoft Learnil ja
> ametlikul näidisel, kuid sellel kursusel pole neid **algusest lõpuni läbi käidud**: sest selleks on vaja eelvaate jaoks lubatud
> tellimust ja tasulisi AKS-i sõlmi. Täpsemalt on `gpt-5.1` juurutus valikuga
> `FoundryChatClient` selle kursuse valik; ametlik näidis kasutab valikut `gpt-oss-120b`. Enne selle funktsiooni kasutamise kavandamist kontrollige
> [funktsioonide saadavuse artiklist](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> kehtivat olekut.

## Õpieesmärgid

Selle õppetunni lõpuks oskate:

- otsustada, millal majutada agenti **enda AKS-klastris** Foundry hallatava majutuse asemel.
- Selgitada, **kes mida haldab** (Foundry, teie ja Azure) ning millised **identiteedid** on kaasatud.
- Loetleda eelvaate **piirangud** mis mõjutavad teie lahendust enne selle loomist.
- **Kontrollida AKS-klastri** vastavust dokumenteeritud nõuetele käivitatava eelkontrolli tööriistaga.
- Lugeda `azure.yaml` faili, mis ühendab Foundry projekti klastriga ja juurutab **konteineris**
  majutatava agendi.
- Juurutada, käivitada ja seirata agenti ning teada, milliseid osi peate ise seirama.

---

## Eeltingimused

1. Läbitud [4. õppetund](../lesson-4-agentdeployment/README.md) (teate, mis on majutatud agent)
   ja olete lugenud [5. õppetundi](../lesson-5-hosted-agents-production/README.md).
2. Azure'i tellimus ja piirkond, **kus BYO AKS-i eelvaade on lubatud**. Selleks et Foundry saaks luua
   toetavad identiteedid ja rollimäärangud, vajab teie konto **omaniku**, või
   **kaastöötaja** rolli ning **rollipõhise juurdepääsu halduri**, rolli tellimuses.
   Administraator saab need ka ette luua; vt
   [ressursside käsitsi ettevalmistamist](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kvoot `gpt-5.1` Global Standardi juurutuse ja AKS-i agendisõlmede kogumi jaoks.
4. Kohalikud tööriistad: Azure CLI, **Azure Developer CLI (`azd`) versioon 1.27.1 või uuem**, Python 3.13,
   `kubectl` ja Azure `kubelogin`.
5. Eelvaates kasutatavad laiendused:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Selle õppetunni võrguühenduseta osade jaoks (eelkontrolli tööriista ja testide jaoks) vajate ainult kursuse
sõltuvusi hoidla juurkaustast (`python -m pip install -r requirements.txt`).

---

## 1. Miks majutada agente enda AKS-klastris?

Mõelge sellele kui otsusele, **kus arvutusressursid asuvad**. Agendi kood, Responses-protokoll ja
agendi käivitamise viis jäävad samaks. Muutub ainult aluseks olevate masinate omanik.

| Valige... | Millal |
|---|---|
| **Foundry hallatav majutus** (4. ja 5. õppetund) | Soovite võimalikult vähe haldustoiminguid. Microsoft käitab majutustaristut. See on vaikevalik ja pakub kõige rohkem funktsioone. |
| **Teie enda AKS-klaster** (see õppetund) | Poliitika nõuab, et töökoormused töötaksid teie Kubernetes-keskkonna piirides; teil on juba AKS-i haldus-, võrgu-, seire- ja võimsuse haldamise tavad; või vajate agendi arvutuskeskkonna jaoks kliendi hallatavat võrku, identiteete, salvestusruumi ja registrit. |

Vastutus on **jagatud**:

| Microsoft haldab | Teie haldate |
|---|---|
| Foundry Agent Service'i ja selle API-sid | AKS-klastrit, sõlmede kogumeid, Kubernetes-versioone ja sõlmede tõmmiseid |
| klastrisse installitud Foundry komponentide juurutamist ja värskendamist | virtuaalvõrke, DNS-i, marsruute, tulemüüre ja privaatseid lõpp-punkte |
| agendi orkestreerimist ja autentitud käivitamistaotluste suunamist | hallatavaid identiteete, rollimääranguid, salvestusruumi ja Azure Container Registryt |
| Foundry teenuse seisundit | agendi koodi, konteineripilte, klastri võimsust ja teie enda seiret |

> **Põhipunkt:** BYO AKS annab **haldamise** teie kätte. Kui keegi teie meeskonnast ei soovi sõlmede
> tõmmiseid paikata ega sõlmede kogumeid sobiva suurusega seadistada, kasutage Foundry hallatavat majutust.

---

## 2. Kuidas see töötab

Foundry jääb **teenuse sisenemispunktiks**. Agent töötab Kubernetes'e töökoormusena
teie klastri spetsiaalses, liivakastiga sõlmede kogumis. Foundry installitud komponendid (AKS-i laiendus)
teisendavad agentide juurutused Kubernetes'e ressurssideks ja suunavad päringud neile.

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

Viis identiteeti hoiavad vastutusalad lahus. Teadmine, milline neist on milline, säästab tunde
silumiseks:

| Identiteet | Eesmärk |
|---|---|
| **Teie (operaatorina)** | Loob majutuse konfiguratsiooni ja juurutab agente. Töötav agent seda ei kasuta. |
| **Majutuse hallatav identiteet** | Foundry kasutab seda Foundry komponentide klastrisse installimiseks ja haldamiseks. |
| **Töökoormuse hallatav identiteet** | Agendi töökoormused kasutavad seda seansside hetktõmmiste salvestusruumile juurdepääsuks. |
| **AKS-i kubeleti identiteet** | Autendib sõlme, kui see tõmbab teie agendi pildi Azure Container Registryst. Agendi konteiner ei tõmba ise enda pilti. |
| **Agendi eksemplari identiteet** | Juurutatud agendi enda identiteet. Sellel peab olema juurdepääs teie **mudelile**. |

Agendi seansid peatatakse ja jätkatakse, arhiveerides iga seansi kodukataloogi
salvestuskontole **mis kuulub teile**. Microsoft haldab selle sisu, mida võidakse muuta või kustutada
ette teatamata. Käsitlege seda platvormi olekuna, mitte enda andmete salvestuskohana.

Lugege täielikku [arhitektuuriartiklit](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
võrguliikluse, sisemise TLS-i ja sertifikaatide haldamise kohta.

---

## 3. Kontrollige piiranguid enne ehitamist

Paljud majutatud agentide funktsioonid toimivad mõlema majutusvalikuga ühtemoodi, kuid mitte kõik. Kavandage
neid erinevusi arvestades (2026. aasta detsembri eelvaate seisu põhjal; kontrollige alati uuesti
[funktsioonide saadavuse artiklit](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Eelvaates ei toetata:**

- **Juurutamist lähtekoodist.** 4. õppetunni `azure.yaml` kasutab valikut `codeConfiguration`. AKS-is peate
  esitama **konteineripildi** selle asemel, mistõttu on sellel õppetunnil oma
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Otse avaldamist Microsoft 365 Copiloti ja Teamsi.
- Seansi arvutuskäske ja seansi portide avalikustamist.
- Azure Policy haldust väljuva liikluse, käivitamisel loodavate mälutõmmiste ja privaatsete oskuste kataloogi jaoks.
- Funktsioon **Microsoft Copilot harness**. See on viipagentide käituskeskkond (vt
  [5. õppetundi](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  seega see siin ei kehti.

**Saadaval, kuid erinevustega:**

- Samaaegsete seansside arv sõltub **teie sõlmede kogumi võimsusest**, mitte platvormi kindlast piirangust.
- Võrgu väljuva liikluse poliitika on saadaval, välja arvatud saladustel põhinevad päised.
- Terraform töötab **iseseisva** Terraformina, kuid mitte lahenduse kaudu `azd`.
- Kolmandate osapoolte registrid (JFrog ja Harbor) töötavad Kubernetes'e mandaadipakkuja kaudu, mille
  installite sõlmedesse.

**Teadaolev probleem:** Jaapani lääneosas, Poola keskosas, Šveitsi lääneosas, Ühendkuningriigi lääneosas ja USA lääne-keskosas
kasutab liiklus Foundryst teie klastrisse **avalikku** võrku isegi kohandatud virtuaalvõrgu
korral.

---

## 4. samm: kontrollige klastrit

Peaaegu sobiv klaster põhjustab hiliseid ja aeglasi tõrkeid. Eelvaade nõuab kindlaid sätteid, seega
kontrollige neid esmalt. See õppetund sisaldab [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)tööriista, mis
loeb käsu väljundit `az aks show` ja esitab iga dokumenteeritud nõude kohta tulemuse **LÄBITUD**, **EBAÕNNESTUNUD**
või **HOIATUS**.

| Valdkond | Nõue |
|---|---|
| Klaster | AKS-i **Standard** (mitte Automatic), Kubernetes **1.31 või uuem**, hallatav identiteet (mitte teenuse põhinimi) |
| Võrk | **Azure CNI Overlay** või **Azure CNI Pod Subnet**, koos **võrgupoliitikaga** lubatud (kubenet ja Azure CNI Node Subnet ei sobi) |
| Identiteet | **OIDC väljastaja** ja **Workload Identity** lubatud |
| Agendikogum | Spetsiaalne **User** kogum, milles kasutatakse **Azure Linuxit** ja **`KataVmIsolation`**, vähemalt üht sõlme; sõlme tõmmis `AKSAzureLinux-V3katagen2-202608.14.0` või uuem ning silt `agents.ai.azure.com/sandbox-node=true` |
| Olek | Klastri **ja** agendikogumi olek on mõlemal `Succeeded` |
| Piirkond | Klaster asub **samas piirkonnas** mis Foundry konto, samas tellimuses |

Käivitage see oma klastri puhul (ainult lugemiseks, see teeb ainult päringuid `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Või käivitage see salvestatud väljundi põhjal, ilma Azure'ile juurdepääsuta:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Näide mõne veaga klastri kohta (see on sünteetiline näide):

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

Väljumiskood on `0` kui vigu pole, `1` kui mõni nõue ei ole täidetud, ja `2` kui klastrit
ei saa lugeda, nii et saate seda kasutada torujuhtmes. See ei väljasta kunagi tellimuse ega ressursi ID-sid.

> **Edukas tulemus on vajalik, kuid mitte piisav.** Tööriist ei kontrolli võrgu- ega
> tulemüürireegleid, õigusi, kvooti ega eelvaate lubatust.

Kas teil pole ühilduvat klastrit? Ametlik näidishoidla
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
sisaldab `provision_aks` skripti klastri loomiseks (Azure CNI Overlay, OIDC, Workload Identity
ja Kata liivakasti kogumi). Käivitage see esmalt ilma `-Apply` seda kasutamata, et plaan üle vaadata, ja seejärel käivitage
tulemuse põhjal eelkontroll.

---

## 5. samm: kavandage võrk ja õigused

Foundry peab teie klastri kätte saama ja teie agendid peavad pääsema juurde oma sõltuvustele. Vaadake läbi
[võrgu- ja tulemüürireeglid](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**enne** ressursside loomist. Kõige olulisemad punktid:

- **Sissetulev liiklus.** Foundry pääseb ligi klastri `foundry-router` teenusele. Privaatse
  võrgu korral lubage TCP 443 Foundry delegeeritud alamvõrgust, (mis on `/27` või suurem alamvõrk
  delegeeritud `Microsoft.App/environments`) selle sisemisele koormuse tasakaalustajale. Kui teie Foundry
  konto ei kasuta privaatse virtuaalvõrgu sisestamist (ega asu allpool loetletud teadaoleva probleemi piirkonnas,),
  kasutab Foundry **avalikku** koormuse tasakaalustajat: lubage TCP 443 selle IP-aadressile
  `AzureMachineLearning` teenusesildi (`AzureCloud` kaudu USA idaosa 2 ja Rootsi keskosa piirkonnas)ning ärge
  paigutage selle ette puhverserverit ega TLS-i lõpetavat veebirakenduse tulemüüri.
- **Väljaminev liiklus.** Lubage AKS-i laiendus, Microsoft Container Registry, Microsoft Entra ID,
  teie register, seansi hetktõmmiste salvestusruum, telemeetria ja Foundry lõpp-punktid. Ärge rakendage
  TLS-i kontrolli AKS-i juhtplaanile, Microsoft Container Registryle ega Entra sisselogimisele.
- **Nende lõpp-punktide blokeerimine võib põhjustada ettevalmistamise või laienduse värskenduste ajalõpu**, seega on
  seiskunud `azd provision` laiendus sageli tulemüüri probleem.

---

## 6. samm: lugege agendi ja manifesti kohta

Näidis on meelega väike, et **majutus** oleks õppetunni teema, mitte agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** on tavaline Microsoft Agent Frameworki agent, mida teenindab
`ResponsesHostServer`, täpselt nagu 4. õppetunnis. Ainus täiendus on üks tööriist,
`describe_runtime`, mis annab teada protsessi kohta, mis päringutele vastab (hosti nimi, Pythoni versioon
ja selle, kas Kubernetes'e teenusemuutujad on olemas). Juhised paluvad mudelil teatada
ainult seda, mida tööriist tagastab, seega agent ei *väida* et see töötab AKS-is ilma tõenditeta.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** koostab tõmmise. Hostitud agendi tõmmis peab kuulama
pordil **8088** vastama `/readiness`nagu 4. õppetunni oma.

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
  Ilma selleta `azd` ühendust ei looda. (Kui loote Foundry ressursi
  Azure'i portaalis ja valite **Ühendatud AKS-klastri**, portaal loob ühenduse ja te
  eemaldate selle ploki.)
- `docker` koos `remoteBuild: true` juurutab **konteineri**. Puudub `codeConfiguration`,
  sest lähtekoodi juurutamist AKS-is ei toetata.
- Mudeli juurutus on `gpt-5.1`kursuse standard. Microsofti ametlik näidis kasutab
  `gpt-oss-120b` ja vahetab selle jaoks klienditeeke; see näidis kasutab sama
  `FoundryChatClient` nagu ülejäänud kursusel.

> **Märkus.** Foundry konto ja AKS-klaster peavad olema **samas piirkonnas** ja samas
> tellimuses. Määrake `AZURE_LOCATION` klastri piirkonnaks.

---

## 7. 4. samm: ettevalmistamine ja juurutamine

Käivitage need käsud kataloogist `lesson-8-hosted-agents-on-aks`. Need loovad tasulisi ressursse. Asendage
kohatäited oma väärtustega ja **ärge kunagi lisage neid commit'i**; `azd` salvestab keskkonnamuutujate väärtused
gitis ignoreeritavasse `.azure/` kausta.

**1. Lubage eelvaade shellis, kus käivitate `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Looge keskkond ja suunake see oma klastrile:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Looge Foundry (konto, projekt, mudel ja AKS-ühendus)ning seejärel juurutage agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Jätkake, kui JSON sisaldab `instance_identity.principal_id`. See on **agendi eksemplari
identiteet** 2. sammust.

**4. Andke agendile mudelile juurdepääs.** Laiendus ei määra seda rolli teie eest. Kasutage
agendi **eksemplari** teenuseidentiteeti, mitte hostimise või töökoormuse identiteeti, ning määrake ulatuseks
Foundry konto, kus mudeli juurutus asub:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kontrollige valmisolekut ja vestelge agendiga:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Teine vastus peaks sisaldama `ORCHID`, mis näitab, et Foundry seanss säilitas
vestluse. `azd ai agent doctor` ei testi mudelikutseid, seega on käivitamine tegelik test.
Rollimäärangute levimiseks võib kuluda mõni minut; kui esimene kutse ebaõnnestub
autoriseerimisveaga, oodake ja proovige uuesti.

---

## 8. 5. samm: kontrollimine ja käitamine

Kasutage **kirjutuskaitstud** käske, et näha, kuidas Foundry teie agendi paigutas. Foundry haldab neid
ressursse, seega vaadake, kuid ärge muutke neid.

Kolm Kubernetese tööriista (`az aks get-credentials`, `kubelogin` ja `kubectl`) peavad kõik kasutama
sama **kubeconfig-faili**. Selles õppetunnis kasutatakse eraldi faili, et käsud ei saaks muuta teie
muid klastri kontekste, ja määratakse `KUBECONFIG` nii, et kõik tööriistad selle leiaksid. Keskkonnamuutuja
kehtib ainult praeguse shelli ajal, seega käivitage kõik need käsud samas seansis.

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

Nimeruumide loendist otsige `foundry-system` ja oma projekti nimeruumi. Teenusel
`foundry-router` peaks olema koormusejaoturi IP-aadress (mitte `<pending>`) ning selle pod peaks
olema `Ready`. Kaust `.azure/` on gitis ignoreeritav, nii et kubeconfig ei satu kunagi commit'i.

Lugege agendi enda logisid Foundry kaudu, kasutades seansi ID-d, mille väljastas `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS-is on jälgitavusel kaks kihti. Foundry salvestab **teenusepoolsete kutsete jäljed** teie projektiga ühendatud
Application Insightsi ressurssi. **Teie** vastutate sõlmede,
Kubernetese, võrgu, registri ja salvestusruumi seisundi ning kõigi teie käitatavate OpenTelemetry kogujate eest.

**Tõrkeotsing**

| Sümptom | Kontroll |
|---|---|
| `azd provision` või laienduse installimine aegub | AKS-i laienduse ja Microsoft Container Registry lõpp-punktide väljamineva liikluse reegleid |
| `azd provision` nurjub õiguste veaga | Teil on vaja rolli Owner või kombinatsiooni Contributor ja Role Based Access Control Administrator. Vastasel juhul paluge administraatoril [ressursid käsitsi ette valmistada](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Kutse nurjub mudeli autoriseerimise veaga | Roll on määratud **agendi eksemplari** teenuseidentiteedile ja selle ulatus on **mudelit majutav konto**; oodake levimist |
| Veel `instance_identity.principal_id` pole | Juurutamine pole lõppenud. Oodake ja käivitage seejärel uuesti `azd ai agent show --output json` ja `azd ai agent doctor` |
| Foundry ei pääse klastrile ligi | `foundry-router` sellel on koormusejaoturi IP-aadress, sissetuleva liikluse reegel vastab sellele ja piirkond pole teadaolevate probleemide loendis |
| AKS-i sätet ei tunta ära `azd` | Määrasite `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` väärtuse **selles** shellis ning teie `microsoft.foundry` laiendus toetab BYO AKS-i (ametlikus näidises märgitakse, et standardpakett ei pruugi veel eelvaatefunktsiooni sisaldada) |
| `kubectl` kuvab vale klastri või palub teil sisse logida | `KUBECONFIG` viitab selle õppetunni failile **selles shellis**. Käivitage `kubectl config current-context`, seejärel käivitage `kubelogin convert-kubeconfig -l azurecli` uuesti |

Vaadake ametlikku
[tõrkeotsingu juhendit](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
põhjalikuma diagnostika jaoks.

Tõmbetaotluste hindamisväravate, suitsutestide ja agendiversioonide etapiviisilise kasutuselevõtu kohta vt
[Õppetund 13: CI/CD agentidele](../lesson-13-agent-cicd/README.md).

Tõmbetaotluste hindamisväravate, suitsutestide ja agendiversioonide etapiviisilise kasutuselevõtu kohta vt
[Õppetund 13: CI/CD agentidele](../lesson-13-agent-cicd/README.md).

---

## 9. Puhastamine

AKS-i sõlmed, register, salvestusruum ja mudeli juurutus maksavad edasi
seni, kuni te need kustutate. Kui olete lõpetanud, järgige oma organisatsiooni kinnitatud protsessi, näiteks kustutage
Foundry ressursse sisaldav ressursirühm:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Kustutage AKS-klaster eraldi, kui lõite selle selle õppetunni jaoks, ja eemaldage kohalik
kubeconfig, et klastri mandaadid ei jääks alles. Ärge kustutage ressursse, mis teile ei kuulu.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Võrguühenduseta osade testimine

Hoidla juurkataloogist:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testid kontrollivad kõiki eeltingimusi (ja seda, et igaüks neist võib ebaõnnestuda), nii Azure CLI kui ka
ARM REST-i atribuutide kirjapilte, seda, et aruanne ei väljasta kunagi ressursi ID-sid, ning manifesti invariantsusi
(ühendab AKS-i, juurutab konteineri, märgendit pole `codeConfiguration`)ning agent käivitub ja vastab
`/readiness` protsessis. CI käivitab ka `azd ai agent doctor --local-only` manifesti kontrollid.

---

## Praktilised ülesanded

1. **Leia viga.** Salvestage väljund `az aks show` testklastri jaoks ja käivitage eelkontroll.
   Parandage iga ebaõnnestunud kontroll või selgitage, miks te ei saa seda olemasolevas klastris muuta.
2. **Valige majutuskeskkond.** Valige (a) häkatoni demo, (b) pank, mille poliitika nõuab, et kogu arvutus toimuks
   tema enda tellimuse Kuberneteses, ja (c) meeskond, kellel puudub Kubernetese kogemus; otsustage, kas kasutada
   Foundry hallatavat majutust või oma AKS-klastrit, ja põhjendage valikut.
3. **Lugege manifesti.** Failis `azure.yaml`leidke rida, mis määrab, kus agent töötab. Mis
   juhtub sama `azure.yaml` väärtusega, kui selle kustutate?
4. **Kaardistage identiteedid.** Iga sammu puhul (tõmmise allalaadimine, seansi hetktõmmis, mudelikutse, Foundry laienduse
   installimine)nimetage seda tegevust teostav identiteet.
5. **Teisendage 4. õppetunni agent.** Mida peate muutma 4. õppetunni `azure.yaml` failis, et juurutada
   selle agent AKS-i, ja millistest 4. õppetunni funktsioonidest ilma jääksite?

---

## Ressursid

- [Hostitud agent teie enda AKS-klastris (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Kiirstart: hostitud agendi juurutamine AKS-i (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Eeltingimused ja AKS-i nõuded (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arhitektuur ja ressursid (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funktsioonide saadavus ja piirangud (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Võrgu ja tulemüürireeglite konfigureerimine BYO-AKS-i jaoks (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ressursside käsitsi ettevalmistamine hostitud agentide jaoks teie AKS-klastris](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Hostitud agentide tõrkeotsing teie enda AKS-klastris](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Ametlik näidis: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostitud agendid Foundry Agent Service'is](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service'i dokumentatsioon](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->