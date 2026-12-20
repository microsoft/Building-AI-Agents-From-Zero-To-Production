# Oppitunti 8: Isännöidyt agentit omassa AKS-klusterissasi (Esikatselu)

Oppitunnissa [Oppitunti 4](../lesson-4-agentdeployment/README.md) otit käyttöön isännöidyn agentin, ja Microsoft
Foundry suoritti sen puolestasi. Oppitunnissa [Oppitunti 5](../lesson-5-hosted-agents-production/README.md) opit
hallitsemaan sitä. Monille tiimeille tämä on oikea kohta lopettaa.

Joillakin organisaatioilla on vielä yksi vaatimus: **agenttityökuormien on toimittava niiden jo käyttämän
Kubernetes-ympäristön sisällä**, omassa verkossaan, omien käytäntöjensä ja valvontansa piirissä sekä oman
kapasiteettisuunnittelunsa mukaisesti. Foundryn **omassa AKS-klusterissasi isännöity agentti** -ominaisuus, josta käytetään myös nimeä
**tuo oma AKS-klusterisi (BYO AKS)**, on tarkoitettu tähän tilanteeseen. Agenttisi toimii omistamassasi Azure
Kubernetes Service (AKS) -klusterissa, ja **Foundry Agent Service pysyy paikkana, jossa
otat sen käyttöön, hallitset sen versioita ja kutsut sitä**.

> **Esikatselu.** Omassa AKS-klusterissasi isännöity agentti on **julkisessa esikatselussa**. Käyttöön sovelletaan
> [Microsoft Azure -esikatseluiden lisäkäyttöehtoja](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; ominaisuusvalikoima voi muuttua, ja Microsoftin oma esimerkki kuvataan *ei* tuotantovalmiiksi malliksi. Lisäksi esikatselun käyttöön tarvitaan tilaus ja alue, joissa
> esikatseluominaisuus on käytössä. AKS-solmut, mallin käyttöönotto, säilörekisteri, tallennustila ja telemetria aiheuttavat kaikki
> Azure-kustannuksia
> **Kustannuksia**.

> **Mitä tässä repositoriossa on validoitu.** Esitarkistustyökalu, esimerkkiagentti,
> manifesti ja tämän oppitunnin testit kuuluvat offline-CI-tarkistusten piiriin, eivätkä ne vaadi Azure-tiliä.
> Säilökuva koottiin paikallisesti: `/readiness` palautti HTTP 200 -vastauksen, ja Dockerin kuntotarkistus
> onnistui. GitHub-hostattua työnkulkua ei ole vielä suoritettu. Käyttöönotto-,
> valmistelu- ja klusterinvarmennusvaiheet noudattavat Microsoft Learnin ja
> virallisen esimerkin ohjeita, mutta tällä kurssilla niitä ei ole **suoritettu alusta loppuun**: ne edellyttävät esikatselun käyttöön otettua
> tilausta ja maksullisia AKS-solmuja. Erityisesti `gpt-5.1` käyttöönotto komennolla
> `FoundryChatClient` on tämän kurssin valinta; virallisessa esimerkissä käytetään komentoa `gpt-oss-120b`. Tarkista
> [ominaisuuden saatavuusartikkelista](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ajantasainen tila ennen kuin suunnittelet ominaisuuden varaan.

## Oppimistavoitteet

Tämän oppitunnin päätteeksi osaat:

- päättää, milloin agentti kannattaa isännöidä **omassa AKS-klusterissasi** Foundryn hallinnoiman isännöinnin sijaan.
- Selittää, **kuka hallinnoi mitäkin** (Foundry, sinä ja Azure) ja mitä **identiteettejä** on mukana.
- Luetella esikatselun **rajoitukset** jotka vaikuttavat suunnitteluusi ennen toteutuksen aloittamista.
- **Tarkistaa AKS-klusterin** dokumentoitujen vaatimusten mukaisuuden suoritettavalla esitarkistustyökalulla.
- Tarkastella `azure.yaml` tiedostoa, joka yhdistää Foundry-projektin klusteriin ja ottaa käyttöön **säilöön pakatun**
  isännöidyn agentin.
- Ottaa agentin käyttöön, kutsua sitä ja valvoa sitä sekä tietää, mitkä osat sinun on valvottava itse.

---

## Edellytykset

1. Suoritettu [Oppitunti 4](../lesson-4-agentdeployment/README.md) (tunnet isännöidyn agentin käsitteen)
   ja olet lukenut [Oppitunnin 5](../lesson-5-hosted-agents-production/README.md).
2. Azure-tilaus ja alue, **joissa BYO AKS -esikatselu on käytössä**. Jotta Foundry voi luoda
   sen tarvitsemat identiteetit ja roolimääritykset, tililläsi on oltava **Owner**, tai
   **Contributor** sekä **Role Based Access Control Administrator**, tilauksessa.
   Järjestelmänvalvoja voi valmistella nämä etukäteen; katso
   [resurssien manuaalinen valmistelu](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kiintiö `gpt-5.1` Global Standard -käyttöönotolle ja AKS-agenttisolmupoolille.
4. Paikalliset työkalut: Azure CLI, **Azure Developer CLI (`azd`) versio 1.27.1 tai uudempi**, Python 3.13,
   `kubectl` ja Azure `kubelogin`.
5. Esikatselussa käytettävät laajennukset:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Tämän oppitunnin offline-osioita varten (esitarkistustyökalua ja testejä) tarvitset vain kurssin
riippuvuudet repositorion juuresta (`python -m pip install -r requirements.txt`).

---

## 1. Miksi agentteja kannattaa isännöidä omassa AKS-klusterissa?

Ajattele asiaa valintana **siitä, missä laskenta suoritetaan**. Agentin koodi, Responses-protokolla ja
tapa, jolla kutsut agenttia, pysyvät samoina. Vain niiden alla olevien koneiden omistaja vaihtuu.

| Valitse... | Milloin |
|---|---|
| **Foundryn hallinnoima isännöinti** (Oppitunnit 4 ja 5) | Haluat minimoida ylläpitotyön. Microsoft käyttää isännöinti-infrastruktuuria. Tämä on oletusvaihtoehto, jossa on eniten ominaisuuksia. |
| **Oma AKS-klusterisi** (tämä oppitunti) | Käytäntö edellyttää työkuormien suorittamista omassa Kubernetes-ympäristössäsi; sinulla on jo AKS-hallintamalli, verkkoyhteydet, valvonta ja kapasiteettikäytännöt; tai agentin laskentaympäristön verkon, identiteettien, tallennustilan ja rekisterin on oltava asiakkaan hallinnassa. |

Vastuu on **jaettu**:

| Microsoft hallinnoi | Sinä hallinnoit |
|---|---|
| Foundry Agent Serviceä ja sen ohjelmointirajapintoja | AKS-klusteria, solmupooleja, Kubernetes-versioita ja solmukuvia |
| Klusteriin asennettavien Foundry-komponenttien käyttöönottoa ja päivittämistä | Virtuaaliverkkoja, DNS:ää, reittejä, palomuureja ja yksityisiä päätepisteitä |
| Agenttien orkestrointia ja todennettuja kutsujen reitityksiä | Hallittuja identiteettejä, roolimäärityksiä, tallennustilaa ja Azure Container Registryä |
| Foundry-palvelun kuntoa | Agenttikoodia, säilökuvia, klusterin kapasiteettia ja omaa valvontaasi |

> **Tärkeä huomio:** BYO AKS siirtää **ylläpitovastuun** sinulle. Jos kukaan tiimissäsi ei halua korjata solmujen
> kuvia ja mitoittaa solmupooleja, käytä Foundryn hallinnoimaa isännöintiä.

---

## 2. Miten se toimii

Foundry pysyy **palvelun sisäänkäyntipisteenä**. Agentti toimii Kubernetes-työkuormana
klusterisi omassa eristetyssä solmupoolissa. Foundryn asentamat komponentit (AKS-laajennus)
muuntavat agenttien käyttöönotot Kubernetes-resursseiksi ja reitittävät pyynnöt niille.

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

Viisi identiteettiä pitää vastuut erillään. Kun tiedät, mikä niistä on mikä, säästät tuntikausia
vianmäärityksessä:

| Identiteetti | Käyttötarkoitus |
|---|---|
| **Sinä (ylläpitäjä)** | Luot isännöintimäärityksen ja otat agentteja käyttöön. Tätä identiteettiä ei käytä käynnissä oleva agentti. |
| **Isännöinnin hallittu identiteetti** | Foundry käyttää sitä Foundry-komponenttien asentamiseen ja hallintaan klusterissasi. |
| **Työkuorman hallittu identiteetti** | Agenttityökuormat käyttävät sitä istunnon tilannekuvien tallennustilaan pääsemiseen. |
| **AKS:n kubelet-identiteetti** | Todentaa solmun, kun se noutaa agenttikuvasi Azure Container Registrystä. Agenttisäilö ei nouda omaa kuvaansa. |
| **Agentti-instanssin identiteetti** | Käyttöön otetun agentin oma identiteetti. Se tarvitsee käyttöoikeuden **malliisi**. |

Agentti-istunnot keskeytetään ja palautetaan arkistoimalla kunkin istunnon kotihakemisto
tallennustilille, **jonka omistat**. Microsoft hallinnoi sen sisältöä, jota voidaan muuttaa tai poistaa
ilman ennakkoilmoitusta. Käsittele sitä alustan tilana, älä omien tietojesi säilytyspaikkana.

Lue koko [arkkitehtuuria käsittelevä artikkeli](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
verkkoliikenteen kulusta, sisäisestä TLS:stä ja varmenteiden käsittelystä.

---

## 3. Tarkista rajoitukset ennen toteutuksen aloittamista

Monet isännöityjen agenttien ominaisuudet toimivat samalla tavalla kummassakin isännöintivaihtoehdossa, mutta eivät kaikki. Suunnittele
näiden erojen perusteella (tila joulukuun 2026 esikatselun mukaan; tarkista aina uudelleen
[ominaisuuden saatavuusartikkelista](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Ei tuettu esikatselussa:**

- **Käyttöönotto lähdekoodista.** Oppitunnin 4 `azure.yaml` esimerkissä käytetään komentoa `codeConfiguration`. AKS:ssä sinun
  on annettava **säilökuva** sen sijaan, minkä vuoksi tällä oppitunnilla on oma
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Suora julkaisu Microsoft 365 Copilotiin ja Teamsiin.
- Istunnon laskentakomennot ja istunnon porttien avaaminen.
- Azure Policy -hallinta poistuvan liikenteen, käynnistyksen muistivedosten ja yksityisen taitoluettelon osalta.
- Microsoftin **Copilot-suoritinympäristö**. on promptiagenttien suoritusympäristö (katso
  [Oppitunti 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  joten se ei sovellu tähän.

**Käytettävissä, mutta eroja on:**

- Samanaikaisten istuntojen määrä riippuu **solmupoolisi kapasiteetista**, eikä alustan kiinteästä rajasta.
- Verkosta poistuvan liikenteen käytäntö on käytettävissä, paitsi salaisuuksien taustalla olevien otsakkeiden osalta.
- Terraform toimii **itsenäisenä** Terraformina, mutta ei seuraavan kautta: `azd`.
- Kolmannen osapuolen rekisterit (JFrog, Harbor) toimivat Kubernetes-tunnistetietojen tarjoajan kautta, jonka
  asennat solmuihin.

**Tunnettu ongelma:** Japan West-, Poland Central-, Switzerland West-, UK West- ja West Central US -alueilla
Foundryn ja klusterisi välinen liikenne kulkee **julkisen** verkon kautta mukautetustakin virtuaali-
verkosta huolimatta.

---

## 4. Vaihe 1: Tarkista klusterisi

Lähes oikein määritetty klusteri aiheuttaa ongelmia myöhään ja hitaasti. Esikatselu edellyttää tiettyjä asetuksia, joten
tarkista ne ensin. Tämä oppitunti sisältää [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)työkalun, joka
lukee komennon tulosteen `az aks show` ja ilmoittaa kunkin dokumentoidun vaatimuksen tilaksi **PASS**, **FAIL**
tai **WARN**.

| Osa-alue | Vaatimus |
|---|---|
| Klusteri | AKS **Standard** (ei Automatic), Kubernetes **1.31 tai uudempi**, hallittu identiteetti (ei palveluperiaate) |
| Verkko | **Azure CNI Overlay** tai **Azure CNI Pod Subnet**, sekä **verkkokäytäntö** käytössä (kubenet ja Azure CNI Node Subnet eivät kelpaa) |
| Identiteetti | **OIDC-issuer** ja **Workload Identity** käytössä |
| Agenttipooli | Oma **User** pooli, jossa on **Azure Linux** ja **`KataVmIsolation`**, vähintään yksi solmu, solmukuva `AKSAzureLinux-V3katagen2-202608.14.0` tai uudempi sekä tunniste `agents.ai.azure.com/sandbox-node=true` |
| Tila | Klusterin **ja** agenttipoolin tilana on kummankin kohdalla `Succeeded` |
| Alue | Klusteri sijaitsee **samalla alueella** kuin Foundry-tili, samassa tilauksessa |

Suorita työkalu klusteriasi vasten (vain luku -tilassa; se suorittaa ainoastaan `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Tai suorita se tallennettujen tulosteiden pohjalta ilman Azure-yhteyttä:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Tältä näyttää klusteri, jossa on muutama virhe (tämä on synteettinen esimerkki):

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

Palautuskoodi on `0` kun virheitä ei ole, `1` kun jokin vaatimus ei täyty, ja `2` kun klusteria
ei voida lukea, joten voit käyttää työkalua putkessa. Se ei koskaan tulosta tilauksen tai resurssien tunnisteita.

> **Hyväksytty tulos on välttämätön, mutta ei riittävä.** Työkalu ei tarkista verkko- ja
> palomuurisääntöjä, käyttöoikeuksia, kiintiöitä eikä esikatselun käyttöönottoa.

Eikö sinulla ole yhteensopivaa klusteria? Virallisessa esimerkkirepositoriossa
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
on `provision_aks` skripti, jolla sellainen luodaan (Azure CNI Overlay, OIDC, Workload Identity
ja Kata-eristyspooli). Suorita se kerran ilman komentoa `-Apply` tarkastellaksesi ensin suunnitelmaa ja suorita sitten
esitarkistus tulokselle.

---

## 5. Vaihe 2: Suunnittele verkko ja käyttöoikeudet

Foundryn on päästävä klusteriisi, ja agenttiesi on päästävä riippuvuuksiinsa. Käy läpi
[verkko- ja palomuurisäännöt](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ennen** kuin valmistelet resurssit. Useimmiten olennaiset seikat ovat seuraavat:

- **Saapuva liikenne.** Foundry muodostaa yhteyden klusterissa olevaan `foundry-router` palveluun. Yksityisessä
  verkossa salli TCP 443 Foundrylle delegoidusta aliverkosta (tai `/27` sitä suuremmasta aliverkosta
  joka on delegoitu `Microsoft.App/environments`) sen sisäiseen kuormantasaajaan. Jos Foundry-
  tili ei käytä yksityisen virtuaaliverkon injektointia (tai kyseessä on jokin alla mainituista tunnetun ongelman alueista,),
  Foundry käyttää sen sijaan **julkista** kuormantasaajaa: salli TCP 443 sen IP-osoitteeseen
  `AzureMachineLearning` palvelutunnisteesta (`AzureCloud` East US 2- ja Sweden Central -alueilla), äläkä
  sijoita TLS:n päättävää välityspalvelinta tai verkkosovelluspalomuuria sen eteen.
- **Lähtevä liikenne.** Salli AKS-laajennuksen, Microsoft Container Registryn, Microsoft Entra ID:n,
  oman rekisterisi, istunnon tilannekuvien tallennustilan, telemetrian ja Foundry-päätepisteiden liikenne. Älä ota
  TLS-tarkastusta käyttöön AKS-ohjaustasossa, Microsoft Container Registryssä tai Entra-kirjautumisessa.
- **Näiden päätepisteiden estäminen voi aiheuttaa valmistelun tai laajennuspäivitysten aikakatkaisun,**, joten
  jumiutunut `azd provision` tapahtuma johtuu usein palomuuriongelmasta.

---

## 6. Vaihe 3: Tutustu agenttiin ja manifestiin

Esimerkki on tarkoituksella pieni, jotta **isännöinti** on oppitunnin aihe, ei agentti.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** on tavallinen Microsoft Agent Framework -agentti, jota palvelee
`ResponsesHostServer`, aivan kuten Oppitunnissa 4. Ainoa lisäys on yksi työkalu,
`describe_runtime`, joka ilmoittaa kyselyihin vastaavan prosessin tiedot: (isäntänimen, Python-version
ja sen, ovatko Kubernetes-palvelumuuttujat käytettävissä). Ohjeissa mallia pyydetään kertomaan
vain sen, mitä työkalu palauttaa, joten agentti ei koskaan *väitä* toimivansa AKS:ssä ilman todisteita.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** rakentaa levykuvan. Isännöidyn agentin levykuvan on kuunneltava
portissa **8088** ja vastattava `/readiness`, kuten Lesson 4:n levykuva tekee.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** on kohta, jossa BYO AKS otetaan käyttöön. Kolme osaa ovat olennaisia:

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

- `agentHosting.clusterResourceId` määrittää `azd` mihin klusteriin Foundry-projekti yhdistetään.
  Ilman sitä `azd` ei luo tätä yhteyttä. (Jos luot Foundry-resurssin
  Azure-portaalissa ja valitset **Connected AKS cluster**, portaali muodostaa yhteyden, ja voit
  poistaa tämän lohkon.)
- `docker` komennolla `remoteBuild: true` otetaan käyttöön **säilö**. Tässä ei ole `codeConfiguration`,
  koska lähdekoodista käyttöönottoa ei tueta AKS:ssä.
- Mallin käyttöönotto on `gpt-5.1`, kurssin käytäntö. Microsoftin virallisessa esimerkissä käytetään
  `gpt-oss-120b` ja asiakaskirjastot vaihdetaan sitä varten; tässä esimerkissä käytetään samaa
  `FoundryChatClient` kuin kurssin muissa osissa.

> **Huomautus.** Foundry-tilin ja AKS-klusterin on oltava **samalla alueella** ja samassa
> tilauksessa. Aseta `AZURE_LOCATION` klusterin alueeksi.

---

## 7. Vaihe 4: Resurssien luonti ja käyttöönotto

Suorita nämä komennot hakemistosta `lesson-8-hosted-agents-on-aks`. Ne luovat maksullisia resursseja. Korvaa
paikkamerkit omilla arvoillasi äläkä **koskaan tallenna niitä versionhallintaan**; `azd` tallentaa ympäristöarvot hakemistoon
jonka git ohittaa `.azure/` .

**1. Ota esikatseluominaisuus käyttöön komentotulkissa, jossa suoritetaan `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Luo ympäristö ja määritä sen klusteriksi oma klusterisi:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Luo Foundry (-tili, projekti, malli ja AKS-yhteys), ja ota agentti käyttöön:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Jatka, kun JSON sisältää arvon `instance_identity.principal_id`. Se on **agentin instanssin
identiteetti** vaiheesta 2.

**4. Anna agentille oikeus käyttää mallia.** Laajennus ei määritä tätä roolia puolestasi. Käytä
agentin **instanssin** palveluperiaatetta, älä isännän tai kuormituksen identiteettiä, ja määritä laajuudeksi se
Foundry-tili, jossa mallin käyttöönotto sijaitsee:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Tarkista valmius ja keskustele agentin kanssa:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Toisen vastauksen pitäisi sisältää `ORCHID`, mikä osoittaa, että Foundry-istunto säilytti
keskustelun. `azd ai agent doctor` ei testaa mallikutsuja, joten kutsuminen on varsinainen testi.
Roolimääritysten leviäminen voi kestää muutaman minuutin. Jos ensimmäinen kutsu epäonnistuu
käyttöoikeusvirheeseen, odota ja yritä uudelleen.

---

## 8. Vaihe 5: Tarkistus ja käyttö

Käytä **vain luku -komentoja** nähdäksesi, miten Foundry sijoitti agenttisi. Foundry hallinnoi näitä
resursseja, joten tarkastele niitä mutta älä muuta niitä.

Kolmen Kubernetes-työkalun (`az aks get-credentials`, `kubelogin` ja `kubectl`) on kaikkien käytettävä
samaa **kubeconfig-tiedostoa**. . Tässä oppitunnissa käytetään erillistä tiedostoa, jotta komennot eivät voi muuttaa
muita klusterikontekstejasi, ja asetetaan `KUBECONFIG` , jotta kaikki työkalut löytävät sen. Ympäristömuuttuja
säilyy vain nykyisen komentotulkin ajan, joten suorita kaikki nämä komennot samassa istunnossa.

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

Etsi nimiavaruusluettelosta `foundry-system` ja projektisi nimiavaruus. Palvelulla
`foundry-router` pitäisi olla kuormantasaajan IP-osoite (ei `<pending>`) ja sen podin pitäisi
olla `Ready`. `.azure/` Hakemisto ohitetaan gitissä, joten kubeconfig ei päädy versionhallintaan.

Lue agentin omat lokit Foundryn kautta käyttämällä tulostettua istuntotunnusta `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS:ssä havainnoitavuudessa on kaksi kerrosta. Foundry tallentaa **palvelupuolen kutsujäljet** projektiisi liitettyyn
Application Insights -resurssiin. **Vastaat itse solmujen,** Kubernetesin, verkon, rekisterin ja tallennustilan kunnosta sekä mahdollisesti käyttämästäsi OpenTelemetry-kerääjästä.
Tarkkaile siis myös näitä.

**Vianmääritys**

| Oire | Tarkistettava asia |
|---|---|
| `azd provision` tai laajennuksen asennus aikakatkaistaan | AKS-laajennuksen ja Microsoft Container Registry -päätepisteiden lähtevän liikenteen säännöt |
| `azd provision` epäonnistuu käyttöoikeusvirheeseen | Tarvitset Owner-roolin tai Contributor-roolin sekä Role Based Access Control Administrator -roolin. Muussa tapauksessa pyydä järjestelmänvalvojaa [valmistelemaan resurssit manuaalisesti](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Kutsu epäonnistuu mallin käyttöoikeusvirheeseen | Rooli on määritetty **agentin instanssin** palveluperiaatteelle, ja sen laajuutena on **mallin isännöintiin käytettävä tili**; odota roolin leviämistä |
| Ei `instance_identity.principal_id` vielä | Käyttöönotto ei ole valmis. Odota ja suorita sitten uudelleen `azd ai agent show --output json` sekä `azd ai agent doctor` |
| Foundry ei saa yhteyttä klusteriin | `foundry-router` sillä on kuormantasaajan IP-osoite, saapuvan liikenteen sääntö vastaa sitä eikä alue ole tunnettujen ongelmien luettelossa |
| AKS-asetusta ei tunnisteta kohteessa `azd` | Asetit `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` arvon kohteessa **tässä** komentotulkissa, ja `microsoft.foundry` laajennuksesi tukee BYO AKS:ää (virallisessa esimerkissä huomautetaan, ettei vakiopaketti ehkä vielä sisällä esikatseluominaisuutta) |
| `kubectl` näyttää väärän klusterin tai pyytää kirjautumaan sisään | `KUBECONFIG` osoittaa oppitunnin tiedostoon **tässä komentotulkissa**. Suorita `kubectl config current-context`, ja suorita sitten `kubelogin convert-kubeconfig -l azurecli` uudelleen |

Katso virallisesta
[vianmääritysoppaasta](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
lisäohjeita diagnostiikkaan.

Pull requestien arviointiporteista, savutesteistä ja agenttiversioiden vaiheistetusta käyttöönotosta kerrotaan oppitunnissa
[Oppitunti 13: CI/CD agenteille](../lesson-13-agent-cicd/README.md).

Pull requestien arviointiporteista, savutesteistä ja agenttiversioiden vaiheistetusta käyttöönotosta kerrotaan oppitunnissa
[Oppitunti 13: CI/CD agenteille](../lesson-13-agent-cicd/README.md).

---

## 9. Siivoaminen

AKS-solmut, rekisteri, tallennustila ja mallin käyttöönotto aiheuttavat edelleen kustannuksia, kunnes poistat
ne. Kun olet valmis, noudata organisaatiosi hyväksyttyä menettelyä; voit esimerkiksi poistaa
Foundry-resurssit sisältävän resurssiryhmän:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Poista AKS-klusteri erikseen, jos loit sen tätä oppituntia varten, ja poista paikallinen
kubeconfig, jotta klusterin tunnistetietoja ei jää talteen. Älä poista resursseja, joita et omista.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testaa offline-osuudet

Suorita seuraavat komennot tietovaraston juuresta:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testit tarkistavat kaikki esitarkistusvaatimukset (ja sen, että jokainen niistä voi epäonnistua), sekä Azure CLI- ja
ARM REST -ominaisuuksien kirjoitusasut, ettei raportissa koskaan tulosteta resurssitunnuksia, manifestin invariantit
(yhdistää AKS:n, ottaa säilön käyttöön, ei `codeConfiguration`), sekä sen, että agentti käynnistyy ja vastaa
`/readiness` prosessin sisällä. CI suorittaa myös `azd ai agent doctor --local-only` manifestille.

---

## Käytännön harjoitukset

1. **Etsi virhe.** Tallenna komennon `az aks show` tuloste testiklusteria varten ja suorita esitarkistus.
   Korjaa kaikki epäonnistuneet tarkistukset tai selitä, miksi et voi muuttaa niitä olemassa olevassa klusterissa.
2. **Valitse isännöintitapa.** Valitse vaihtoehdoista (a) hackathon-esittelyyn, (b) pankille, jonka käytäntö edellyttää kaiken laskennan olevan
   sen oman tilauksen Kubernetesissä, ja (c) tiimille, jolla ei ole Kubernetes-asiantuntemusta. Päätä, käytätkö
   Foundryn hallinnoimaa isännöintiä vai omaa AKS-klusteria, ja perustele valintasi.
3. **Tutki manifestia.** Etsi tiedostosta `azure.yaml`rivi, joka määrittää, missä agentti suoritetaan. Mitä
   samalle `azure.yaml` tapahtuu, jos poistat sen?
4. **Selvitä identiteetit.** Nimeä jokaiselle vaiheelle (levykuvan nouto, istunnon tilannevedos, mallikutsu, Foundry-laajennuksen
   asennus)sen suorittava identiteetti.
5. **Muunna Lesson 4:n agentti.** Mitä Lesson 4:n `azure.yaml` tiedostossa on muutettava, jotta
   sen agentti voidaan ottaa käyttöön AKS:ssä, ja mitkä Lesson 4:n ominaisuudet menetetään?

---

## Resurssit

- [Isännöity agentti omassa AKS-klusterissasi (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Pika-aloitus: Isännöidyn agentin käyttöönotto AKS:ssä (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Edellytykset ja AKS-vaatimukset (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkkitehtuuri ja resurssit (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Ominaisuuksien saatavuus ja rajoitukset (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS:n verkko- ja palomuurisääntöjen määrittäminen (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Isännöityjen agenttien resurssien manuaalinen valmistelu omassa AKS-klusterissa](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Isännöityjen agenttien vianmääritys omassa AKS-klusterissa](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Virallinen esimerkki: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Isännöidyt agentit Foundry Agent Servicessä](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service -dokumentaatio](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->