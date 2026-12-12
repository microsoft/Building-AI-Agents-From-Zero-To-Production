# Oppitunti 8: Isännöidyt agentit omassa AKS-klusterissasi (Esikatselu)

Oppitunnilla [Oppitunnilla 4](../lesson-4-agentdeployment/README.md) otit käyttöön isännöidyn agentin, ja Microsoft
Foundry suoritti sen puolestasi. Oppitunnilla [Oppitunnilla 5](../lesson-5-hosted-agents-production/README.md) opit
hallitsemaan sitä. Monille tiimeille tämä on oikea paikka lopettaa.

Joillakin organisaatioilla on vielä yksi vaatimus: **agenttien työkuormien on toimittava
niiden jo käyttämän Kubernetes-ympäristön rajojen sisällä**, niiden omalla verkkoinfrastruktuurilla, käytännöillä, valvonnalla ja
kapasiteetin suunnittelulla. Foundryn ominaisuus **isännöity agentti omassa AKS-klusterissasi** jota kutsutaan myös nimellä
**bring your own AKS (BYO AKS)**, on tarkoitettu tähän tarpeeseen. Agenttisi toimii omistamassasi Azure
Kubernetes Service -palvelun (AKS) klusterissa, ja **Foundry Agent Service pysyy paikkana, jossa
otat sen käyttöön, hallitset sen versioita ja käynnistät sen**.

> **Esikatselu.** Isännöity agentti omassa AKS-klusterissasi on **julkisessa esikatselussa**. Siihen sovelletaan
> [Microsoft Azure -esikatselujen lisäkäyttöehtoja](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ominaisuudet voivat muuttua, ja Microsoftin oma esimerkki on kuvattu *ei* olevaksi
> tuotantovalmiiksi malliksi. Lisäksi tarvitset esikatselua varten käyttöön otetun
> esikatselun. AKS-solmut, mallin käyttöönotto, säilörekisteri, tallennustila ja telemetria aiheuttavat kaikki
> **Azure-kustannuksia**.

> **Mitä tässä repositoriossa on validoitu.** Esitarkistustyökalu, esimerkkiagentti,
> manifesti ja tämän oppitunnin testit käydään läpi offline-CI-tarkistuksilla ilman Azure-tiliä.
> Säilökuva muodostettiin paikallisesti: `/readiness` palautti HTTP 200 -vastauksen ja Dockerin kuntotarkistus
> onnistui. GitHubissa isännöityä työnkulkua ei ole vielä suoritettu. Käyttöönotto-,
> käyttöönotto- ja klusterin varmennusvaiheet noudattavat Microsoft Learnin ja
> virallisen esimerkin ohjeita, mutta tällä kurssilla niitä **ei ole suoritettu päästä päähän**: niihin tarvitaan esikatselun käyttöön ottanut
> tilaus ja maksulliset AKS-solmut. Erityisesti `gpt-5.1` käyttöönotto komennolla
> `FoundryChatClient` on tämän kurssin valinta; virallisessa esimerkissä käytetään komentoa `gpt-oss-120b`. Tarkista
> [ominaisuuden saatavuusartikkelista](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ajantasainen tila, ennen kuin suunnittelet ominaisuuden varaan.

## Oppimistavoitteet

Tämän oppitunnin lopussa osaat:

- päättää, milloin agentti kannattaa isännöidä **omassa AKS-klusterissasi** Foundryn hallitseman isännöinnin sijaan.
- Selittää, **kuka hallinnoi mitäkin** (Foundry, sinä ja Azure) ja mitkä **identiteetit** ovat mukana.
- Luetella esikatselun **rajoitukset** jotka vaikuttavat suunnitteluusi ennen rakentamisen aloittamista.
- **Tarkistaa AKS-klusterin** dokumentoitujen vaatimusten mukaisuuden suoritettavalla esitarkistustyökalulla.
- Lukea `azure.yaml` tiedoston, joka yhdistää Foundry-projektin klusteriin ja ottaa käyttöön **säilössä toimivan**
  isännöidyn agentin.
- Ottaa agentin käyttöön, käynnistää sen ja valvoa sitä sekä tietää, mitä osia sinun on valvottava itse.

---

## Edellytykset

1. Suoritettu [Oppitunti 4](../lesson-4-agentdeployment/README.md) (tunnet isännöidyn agentin käsitteen)
   ja olet lukenut [Oppitunnin 5](../lesson-5-hosted-agents-production/README.md).
2. Azure-tilaus ja alue, **joissa BYO AKS -esikatselu on käytössä**. Jotta Foundry voi luoda
   sen tarvitsemat tukevat identiteetit ja roolimääritykset, tililläsi on oltava **Owner**, tai
   **Contributor** sekä **Role Based Access Control Administrator**, tilauksessa.
   Järjestelmänvalvoja voi valmistella nämä etukäteen; katso ohjeet kohdasta
   [resurssien valmistelu manuaalisesti](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kiintiö `gpt-5.1` Global Standard -käyttöönotolle ja AKS-agenttisolmujen varantoon.
4. Paikalliset työkalut: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 tai uudempi**, Python 3.13,
   `kubectl` ja Azure `kubelogin`.
5. Esikatselun käyttämät laajennukset:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Tämän oppitunnin offline-osuuksiin (esitarkistustyökaluun ja testeihin) tarvitset vain kurssin
riippuvuudet repositorion juuresta (`python -m pip install -r requirements.txt`).

---

## 1. Miksi agentit kannattaa isännöidä omassa AKS-klusterissa?

Ajattele asiaa valintana, **missä laskenta suoritetaan**. Agentin koodi, Responses-protokolla ja
tapa, jolla kutsut agenttia, pysyvät samoina. Vain niiden alla olevien koneiden omistaja vaihtuu.

| Valitse... | Milloin |
|---|---|
| **Foundryn hallitsema isännöinti** (Oppitunnit 4 ja 5) | Haluat minimoida operatiivisen työn. Microsoft käyttää isännöintiin tarvittavaa infrastruktuuria. Tämä on oletusvaihtoehto, jossa on eniten ominaisuuksia. |
| **Oma AKS-klusterisi** (tämä oppitunti) | Käytäntö edellyttää, että työkuormat toimivat Kubernetes-ympäristösi rajojen sisällä; käytössäsi on jo AKS-hallintakäytännöt, verkkoratkaisut, valvonta ja kapasiteettikäytännöt; tai tarvitset agentin laskentaan asiakkaan hallitseman verkon, identiteetit, tallennustilan ja säilörekisterin. |

Vastuu on **jaettu**:

| Microsoft hallinnoi | Sinä hallinnoit |
|---|---|
| Foundry Agent Serviceä ja sen ohjelmointirajapintoja | AKS-klusteria, solmuvarantoja, Kubernetes-versioita ja solmukuvia |
| klusteriin asennettujen Foundry-komponenttien käyttöönottoa ja päivittämistä | virtuaaliverkkoja, DNS:ää, reittejä, palomuureja ja yksityisiä päätepisteitä |
| agenttien orkestrointia ja todennettua kutsujen reititystä | hallittuja identiteettejä, roolimäärityksiä, tallennustilaa ja Azure Container Registryä |
| Foundry-palvelun kuntoa | agentin koodia, säilökuvia, klusterin kapasiteettia ja omaa valvontaasi |

> **Tärkeä huomio:** BYO AKS siirtää **operatiivisen vastuun** sinulle. Jos kukaan tiimissäsi ei halua päivittää solmu
> kuvia ja mitoittaa solmuvarantoja, käytä Foundryn hallitsemaa isännöintiä.

---

## 2. Näin se toimii

Foundry pysyy **palvelun sisääntulopisteenä**. Agentti toimii Kubernetes-työkuormana
klusterisi erillisessä, eristetyssä solmuvarannossa. Foundryn asentamat komponentit (AKS-laajennus)
muuntaa agenttien käyttöönotot Kubernetes-resursseiksi ja reitittää pyynnöt niille.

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

Viisi identiteettiä pitää vastuut erillään. Kun tiedät, mikä identiteetti on mikä, säästät tunteja
vianmäärityksessä:

| Identiteetti | Käyttötarkoitus |
|---|---|
| **Sinä (ylläpitäjä)** | Luot isännöintimäärityksen ja otat agentit käyttöön. Sitä ei käytä käynnissä oleva agentti. |
| **Isännöinnin hallittu identiteetti** | Foundry käyttää sitä Foundry-komponenttien asentamiseen ja hallintaan klusterissasi. |
| **Työkuorman hallittu identiteetti** | Agenttien työkuormat käyttävät sitä istunnon tilannevedosten tallennustilaan pääsemiseen. |
| **AKS:n kubelet-identiteetti** | Todentaa solmun, kun se noutaa agenttisi kuvan Azure Container Registrystä. Agentin säilö ei nouda omaa kuvaansa. |
| **Agentti-instanssin identiteetti** | Käyttöön otetun agentin oma identiteetti. Se tarvitsee pääsyn **malliisi**. |

Agentti-istunnot keskeytetään ja palautetaan arkistoimalla kunkin istunnon kotihakemisto
tallennustilille, **jonka omistat**. Microsoft hallinnoi sen sisältöä, jota voidaan muuttaa tai poistaa
ilman ilmoitusta. Käsittele sitä alustan tilana, älä omien tietojesi tallennuspaikkana.

Lue koko [arkkitehtuuria käsittelevä artikkeli](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
verkkoliikenteestä, sisäisestä TLS:stä ja varmenteiden käsittelystä.

---

## 3. Tarkista rajoitukset ennen rakentamisen aloittamista

Monet isännöityjen agenttien ominaisuudet toimivat samalla tavalla molemmissa isännöintivaihtoehdoissa, mutta eivät kaikki. Suunnittele
näiden erojen pohjalta (tilanne joulukuun 2026 esikatselun mukaan; tarkista aina uudelleen
[ominaisuuden saatavuusartikkelista](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Esikatselussa ei tueta:**

- **käyttöönottoa lähdekoodista.** Oppitunnilla 4 käytettävä `azure.yaml` hyödyntää `codeConfiguration`. AKS:ssä
  sinun on toimitettava **säilökuva** sen sijaan, minkä vuoksi tällä oppitunnilla on oma
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- suora julkaisu Microsoft 365 Copilotiin ja Teamsiin.
- istunnon laskentakomennot ja istunnon porttien avaaminen.
- Azure Policy -hallinta ulospäin suuntautuvalle liikenteelle, käynnistyksen muistivedokset ja yksityinen taitoluettelo.
- Microsoftin **Copilot-ajonaikainen ympäristö**. on prompt-agenttien ajonaikainen ympäristö (katso
  [Oppitunti 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  joten se ei koske tätä.

**Käytettävissä, mutta eroja on:**

- Samanaikaisten istuntojen määrä riippuu **solmuvarantosi kapasiteetista,**, ei alustan kiinteästä rajoituksesta.
- Verkon ulospäin suuntautuvan liikenteen käytäntö on käytettävissä, paitsi salaisuuksiin perustuvien otsakkeiden osalta.
- Terraform toimii **itsenäisenä** Terraformina, mutta ei seuraavan kautta: `azd`.
- Kolmannen osapuolen rekisterit (JFrog ja Harbor) toimivat Kubernetes-tunnistetietojen tarjoajan kautta, jonka
  asennat solmuihin.

**Tunnettu ongelma:** Japan Westissä, Poland Centralissa, Switzerland Westissä, UK Westissä ja West Central US:ssä
Foundrystä klusteriisi suuntautuva liikenne käyttää **julkista** verkkoa myös mukautetun virtuaali
verkon kanssa.

---

## 4. Vaihe 1: Tarkista klusterisi

Melkein oikein oleva klusteri voi epäonnistua myöhään ja hitaasti. Esikatselu edellyttää tiettyjä asetuksia, joten
tarkista ne ensin. Tämä oppitunti sisältää [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), pienen työkalun, joka
lukee tulosteen komennosta `az aks show` ja ilmoittaa kunkin dokumentoidun vaatimuksen tilana **PASS**, **FAIL**
tai **WARN**.

| Osa-alue | Vaatimus |
|---|---|
| Klusteri | AKS **Standard** (ei Automatic), Kubernetes **1.31 tai uudempi**, hallittu identiteetti (ei palvelun päänimi) |
| Verkko | **Azure CNI Overlay** tai **Azure CNI Pod Subnet**, ja **verkkokäytäntö** käytössä (kubenet ja Azure CNI Node Subnet eivät kelpaa) |
| Identiteetti | **OIDC-issueri** ja **Workload Identity** käytössä |
| Agenttipooli | Erillinen **User** pool, jossa on käytössä **Azure Linux** ja **`KataVmIsolation`**, vähintään yksi solmu, solmukuva `AKSAzureLinux-V3katagen2-202608.14.0` tai uudempi sekä tunniste `agents.ai.azure.com/sandbox-node=true` |
| Tila | Klusterin **ja** agenttipoolin tila on molemmissa `Succeeded` |
| Alue | Klusteri sijaitsee **samalla alueella** Foundry-tilin kanssa samassa tilauksessa |

Suorita se klusteriasi vasten (vain luku -tilassa; se tekee ainoastaan kutsuja `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Tai suorita se tallennetun tulosteen pohjalta ilman Azure-yhteyttä:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Tältä näyttää klusteri, jossa on muutamia virheitä (tämä on keinotekoinen esimerkki):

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

Palautuskoodi on `0` kun virheitä ei ole, `1` kun jokin vaatimus ei täyty ja `2` kun klusteria
ei voi lukea, joten voit käyttää työkalua putkessa. Se ei koskaan tulosta tilauksen tai resurssien tunnuksia.

> **Hyväksytty tulos on välttämätön, mutta ei riittävä.** Työkalu ei tarkista verkkoyhteyksiä eikä
> palomuurisääntöjä, käyttöoikeuksia, kiintiötä tai esikatselun käyttöönottoa.

Eikö sinulla ole yhteensopivaa klusteria? Virallisessa esimerkkirepositoriossa
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
on mukana `provision_aks` klusterin luova komentosarja (Azure CNI Overlay, OIDC, Workload Identity
ja Kata-eristyspooli). Suorita se ensin ilman valitsinta `-Apply` tarkistaaksesi suunnitelman, ja suorita sitten
esitarkistus tulokselle.

---

## 5. Vaihe 2: Suunnittele verkko ja käyttöoikeudet

Foundryn on päästävä klusteriisi, ja agenttien on päästävä niiden tarvitsemiin riippuvuuksiin. Käy läpi
[verkko- ja palomuurisäännöt](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ennen** resurssien käyttöönottoa. Useimmiten merkityksellisiä ovat seuraavat asiat:

- **Saapuva liikenne.** Foundry ottaa yhteyden klusterissa olevaan `foundry-router` palveluun. Yksityisessä
  verkossa salli TCP 443 Foundryn delegoidusta aliverkosta (eli `/27` vähintään tämän kokoisesta aliverkosta
  delegoidulle `Microsoft.App/environments`) sisäiselle kuormantasaajalle. Jos Foundry-
  tili ei käytä yksityisen virtuaaliverkon injektointia (eikä sijaitse alla mainituilla tunnettujen ongelmien alueilla,),
  Foundry käyttää sen sijaan **julkista** kuormantasaajaa: salli TCP 443 sen IP-osoitteeseen
  `AzureMachineLearning` palvelutunnisteesta (`AzureCloud` alueilla East US 2 ja Sweden Central), äläkä
  aseta sen eteen TLS:n päättävää välityspalvelinta tai verkkosovelluspalomuuria.
- **Lähtevä liikenne.** Salli AKS-laajennus, Microsoft Container Registry, Microsoft Entra ID,
  oma rekisterisi, istunnon tilannevedosten tallennustila, telemetria ja Foundry-päätepisteesi. Älä ota käyttöön
  TLS-tarkastusta AKS-ohjaustasolle, Microsoft Container Registrylle tai Entra-kirjautumiselle.
- **Näiden päätepisteiden estäminen voi aiheuttaa käyttöönoton tai laajennuksen päivitysten aikakatkaisun,**, joten
  jumiutunut `azd provision` on usein merkki palomuuriongelmasta.

---

## 6. Vaihe 3: Tutustu agenttiin ja manifestiin

Esimerkki on tarkoituksella pieni, jotta **isännöinti** on oppitunnin aihe, ei agentti.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** on tavallinen Microsoft Agent Framework -agentti, jota palvelee
`ResponsesHostServer`, aivan kuten Oppitunnilla 4. Ainoa lisäys on yksi työkalu,
`describe_runtime`, joka ilmoittaa prosessista tietoja vastaamalla (isäntänimen, Python-version
ja sen, ovatko Kubernetes-palvelumuuttujat käytettävissä). Ohjeissa mallia pyydetään ilmoittamaan
vain sen, mitä työkalu palauttaa, joten agentti ei koskaan *väitä* toimivansa AKS:ssä ilman näyttöä.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** luo näköistiedoston. Isännöidyn agentin näköistiedoston on kuunneltava
portissa **8088** ja vastattava `/readiness`, kuten oppitunnilla 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** on kohta, jossa BYO AKS tulee mukaan. Kolme asiaa ovat tärkeitä:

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
  Azure-portaalissa ja valitset **Yhdistetty AKS-klusteri**, portaali muodostaa yhteyden, ja voit
  poistaa tämän lohkon.)
- `docker` ja `remoteBuild: true` ottaa käyttöön **säilön**. Käytössä ei ole `codeConfiguration`,
  koska lähdekoodista käyttöönottoa ei tueta AKS:ssä.
- Mallin käyttöönotto on `gpt-5.1`, kurssin vakiokäytäntö. Microsoftin virallisessa esimerkissä käytetään
  `gpt-oss-120b` ja asiakaskirjastot vaihdetaan sitä varten; tässä esimerkissä käytetään samaa
  `FoundryChatClient` kuin kurssin muissa osissa.

> **Huomautus.** Foundry-tilin ja AKS-klusterin on oltava **samalla alueella** ja samassa
> tilauksessa. Määritä `AZURE_LOCATION` klusterin alueeksi.

---

## 7. Vaihe 4: Resurssien valmistelu ja käyttöönotto

Suorita nämä komennot hakemistosta `lesson-8-hosted-agents-on-aks`. Ne luovat maksullisia resursseja. Korvaa
paikkamerkit omilla arvoillasi äläkä **koskaan tallenna niitä versionhallintaan**; `azd` tallentaa ympäristömuuttujien arvot
versionhallinnan ulkopuolelle jätettyyn `.azure/` hakemistoon.

**1. Ota esiversio käyttöön komentotulkissa, jossa suoritat `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Luo ympäristö ja määritä se käyttämään klusteriasi:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Valmistele Foundry (tili, projekti, malli ja AKS-yhteys), ja ota sitten agentti käyttöön:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Jatka, kun JSON sisältää `instance_identity.principal_id`. Tämä on **agentin instanssin
identiteetti** vaiheesta 2.

**4. Anna agentille käyttöoikeus malliin.** Laajennus ei määritä tätä roolia puolestasi. Käytä
agentin **instanssin** palveluperiaatetta, älä isännöinnin tai työkuorman identiteettiä, ja rajaa käyttöoikeus siihen
Foundry-tiliin, jossa mallin käyttöönotto sijaitsee:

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
keskustelun. `azd ai agent doctor` ei testaa mallikutsuja, joten kutsun suorittaminen on varsinainen testi.
Roolimääritysten välittyminen voi kestää muutaman minuutin. Jos ensimmäinen kutsu epäonnistuu
käyttöoikeusvirheen vuoksi, odota ja yritä uudelleen.

---

## 8. Vaihe 5: Vahvistaminen ja käyttö

Käytä **vain luku -** komentoja nähdäksesi, miten Foundry sijoitti agenttisi. Foundry hallinnoi näitä
resursseja, joten tarkastele niitä, mutta älä muuta niitä.

Kaikkien kolmen Kubernetes-työkalun (`az aks get-credentials`, `kubelogin` ja `kubectl`) on käytettävä
samaa **kubeconfig-tiedostoa**. Tässä oppitunnissa käytetään erillistä tiedostoa, jotta komennot eivät voi muuttaa
muiden klustereiden konteksteja, ja asetetaan `KUBECONFIG` , jotta jokainen työkalu löytää sen. Ympäristömuuttuja
on voimassa vain nykyisessä komentotulkissa, joten suorita kaikki nämä komennot samassa istunnossa.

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
`foundry-router` pitäisi olla kuormantasaajan IP-osoite (eikä `<pending>`) sen podin pitäisi
olla `Ready`. `.azure/` hakemisto jätetään versionhallinnan ulkopuolelle, joten kubeconfig ei päädy koskaan commit-merkintään.

Lue agentin omat lokit Foundryn kautta käyttämällä istuntotunnusta, jonka `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS:ssä havainnoitavuudessa on kaksi tasoa. Foundry tallentaa **palvelupuolen kutsujen jäljitystiedot** siihen
Application Insights -resurssiin, joka on yhdistetty projektiisi. **Vastaat itse** solmujen,
Kubernetesin, verkon, rekisterin ja tallennustilan kunnosta sekä mahdollisesta käyttämästäsi OpenTelemetry-keräimestä.

**Vianmääritys**

| Oire | Tarkista |
|---|---|
| `azd provision` tai laajennuksen asennus aikakatkaistaan | AKS-laajennuksen ja Microsoft Container Registryn päätepisteiden lähtevän liikenteen säännöt |
| `azd provision` epäonnistuu käyttöoikeusvirheen vuoksi | Tarvitset Owner-roolin tai Contributor-roolin ja Role Based Access Control Administrator -roolin. Muussa tapauksessa pyydä järjestelmänvalvojaa [valmistelemaan resurssit manuaalisesti](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Kutsu epäonnistuu mallin käyttöoikeusvirheen vuoksi | Rooli on määritetty **agentin instanssin** palveluperiaatteelle, ja sen laajuudeksi on rajattu **mallia isännöivä tili**; odota oikeuksien välittymistä |
| Ei `instance_identity.principal_id` vieläkään | Käyttöönotto ei ole vielä valmis. Odota ja suorita sitten uudelleen `azd ai agent show --output json` ja `azd ai agent doctor` |
| Foundry ei saa yhteyttä klusteriin | `foundry-router` sillä on kuormantasaajan IP-osoite, saapuvan liikenteen sääntö vastaa sitä eikä alue ole tunnettujen ongelmien luettelossa |
| AKS-asetusta ei tunnisteta kohteessa `azd` | Asetit `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` muuttujan arvoksi **tässä** komentotulkissa, ja `microsoft.foundry` laajennuksesi tukee BYO AKS:ää (virallisessa esimerkissä huomautetaan, ettei vakiopaketti välttämättä vielä sisällä esiversion ominaisuutta) |
| `kubectl` näyttää väärän klusterin tai pyytää kirjautumaan sisään | `KUBECONFIG` osoittaa oppitunnin tiedostoon **tässä komentotulkissa**. Suorita `kubectl config current-context`, ja suorita sitten `kubelogin convert-kubeconfig -l azurecli` uudelleen |

Lisätietoja on virallisessa
[vianmääritysoppaassa](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Katso pull request -arvioinnin porteista, savutesteistä ja agenttiversioiden vaiheittaisesta käyttöönotosta
[Oppitunti 13: CI/CD agenteille](../lesson-13-agent-cicd/README.md).

Katso pull request -arvioinnin porteista, savutesteistä ja agenttiversioiden vaiheittaisesta käyttöönotosta
[Oppitunti 13: CI/CD agenteille](../lesson-13-agent-cicd/README.md).

---

## 9. Siivoaminen

AKS-solmut, rekisteri, tallennustila ja mallin käyttöönotto aiheuttavat edelleen kustannuksia, kunnes poistat
ne. Kun olet valmis, noudata organisaatiosi hyväksyttyä käytäntöä, esimerkiksi poista
Foundry-resurssit sisältävä resurssiryhmä:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Poista AKS-klusteri erikseen, jos loit sen tätä oppituntia varten, ja poista paikallinen
kubeconfig, jotta jäljelle ei jää klusterin tunnistetietoja. Älä poista resursseja, joita et omista.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Offline-osien testaaminen

Suorita seuraava komento repositorion juurihakemistosta:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testit tarkistavat kaikki ennakkovaatimukset (ja varmistavat, että jokainen niistä voi epäonnistua), sekä Azure CLI- ja
ARM REST -ominaisuuksien kirjoitusasut, ettei raportissa koskaan tulosteta resurssitunnuksia ja manifestin invarianssit
(yhdistää AKS:n, ottaa käyttöön säilön, ei `codeConfiguration`), ja että agentti käynnistyy ja vastaa
`/readiness` prosessin sisällä. CI suorittaa myös `azd ai agent doctor --local-only` manifestille.

---

## Käytännön harjoitukset

1. **Etsi virhe.** Tallenna tuloste kohteesta `az aks show` testiklusteria varten ja suorita ennakkotarkistus.
   Korjaa jokainen epäonnistuva tarkistus tai selitä, miksi et voi muuttaa sitä olemassa olevassa klusterissa.
2. **Valitse isännöintitapa.** Päätä, kumpi sopii paremmin: (a)) hackathon-esittelyyn, (b)) pankille, jonka käytäntö edellyttää, että kaikki laskenta tapahtuu
   sen oman tilauksen Kubernetes-klusterissa, ja (c)) tiimille, jolla ei ole Kubernetes-osaamista:
   Foundryn hallinnoima isännöinti vai oma AKS-klusteri. Perustele valintasi.
3. **Tutki manifestia.** Etsi tiedostosta `azure.yaml`rivi, joka määrittää, missä agentti suoritetaan. Mitä
   samalle `azure.yaml` tapahtuu, jos poistat sen?
4. **Yhdistä identiteetit vaiheisiin.** Nimeä kussakin vaiheessa (näköistiedoston nouto, istunnon tilannevedos, mallikutsu ja Foundry-laajennuksen
   asentaminen), toiminnon suorittava identiteetti.
5. **Muunna oppitunnin 4 agentti.** Mitä oppitunnin 4 `azure.yaml` tiedostossa on muutettava, jotta voit ottaa
   sen agentin käyttöön AKS:ssä, ja mitkä oppitunnin 4 ominaisuudet menetät?

---

## Resurssit

- [Isännöity agentti omassa AKS-klusterissasi (esiversio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Pika-aloitus: Isännöidyn agentin käyttöönotto AKS:ssä (esiversio)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Edellytykset ja AKS-vaatimukset (esiversio)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkkitehtuuri ja resurssit (esiversio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Ominaisuuksien saatavuus ja rajoitukset (esiversio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS:n verkko- ja palomuurisääntöjen määrittäminen (esiversio)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Isännöityjen agenttien resurssien manuaalinen valmistelu omassa AKS-klusterissasi](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Omassa AKS-klusterissasi isännöityjen agenttien vianmääritys](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Virallinen esimerkki: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Isännöidyt agentit Foundry Agent Servicessä](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service -dokumentaatio](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->