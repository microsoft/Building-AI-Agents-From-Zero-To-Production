# Tekoälyagenttien rakentaminen nollasta tuotantoon

![Tekoälyagenttien rakentaminen nollasta tuotantoon](../../translated_images/fi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Monikielinen tuki

#### Käännöksiä ylläpitää [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[arabia](../ar/README.md) | [bengali](../bn/README.md) | [bulgaria](../bg/README.md) | [burma (Myanmar)](../my/README.md) | [kiina (yksinkertaistettu)](../zh-CN/README.md) | [kiina (perinteinen, Hongkong)](../zh-HK/README.md) | [kiina (perinteinen, Macao)](../zh-MO/README.md) | [kiina (perinteinen, Taiwan)](../zh-TW/README.md) | [kroatia](../hr/README.md) | [tšekki](../cs/README.md) | [tanska](../da/README.md) | [hollanti](../nl/README.md) | [viro](../et/README.md) | [suomi](./README.md) | [ranska](../fr/README.md) | [saksa](../de/README.md) | [kreikka](../el/README.md) | [heprea](../he/README.md) | [hindi](../hi/README.md) | [unkari](../hu/README.md) | [indonesia](../id/README.md) | [italia](../it/README.md) | [japani](../ja/README.md) | [kannada](../kn/README.md) | [khmer](../km/README.md) | [korea](../ko/README.md) | [liettua](../lt/README.md) | [malaiji](../ms/README.md) | [malajalam](../ml/README.md) | [marathi](../mr/README.md) | [nepali](../ne/README.md) | [nigerialainen pidgin](../pcm/README.md) | [norja](../no/README.md) | [persia (farsi)](../fa/README.md) | [puola](../pl/README.md) | [portugali (Brasilia)](../pt-BR/README.md) | [portugali (Portugali)](../pt-PT/README.md) | [punjabi (gurmukhi)](../pa/README.md) | [romania](../ro/README.md) | [venäjä](../ru/README.md) | [serbia (kyrillinen)](../sr/README.md) | [slovakki](../sk/README.md) | [sloveeni](../sl/README.md) | [espanja](../es/README.md) | [swahili](../sw/README.md) | [ruotsi](../sv/README.md) | [tagalog (filipino)](../tl/README.md) | [tamili](../ta/README.md) | [telugu](../te/README.md) | [thai](../th/README.md) | [turkki](../tr/README.md) | [ukraina](../uk/README.md) | [urdu](../ur/README.md) | [vietnam](../vi/README.md)

> **Kloonaa mieluummin paikallisesti?**
>
> Tässä repositoriossa on yli 50 käännöstä, mikä kasvattaa latauskokoa huomattavasti. Voit kloonata repositorion ilman käännöksiä käyttämällä osittaista uloskuittausta:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Näin saat kaiken, mitä tarvitset kurssin suorittamiseen, ja lataus on paljon nopeampi.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurssi tekoälyagenttien kehityksen elinkaaren perusteista

[![GitHub-lisenssi](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](../../LICENSE)
[![GitHub-avustajat](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-ongelmat](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull-pyynnöt](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Pull-pyynnöt tervetulleita](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Aloittaminen

Kurssi sisältää oppitunteja tekoälyagenttien rakentamisen ja käyttöönoton perusteista.

Jokainen oppitunti rakentuu edellisen päälle, joten suosittelemme aloittamaan alusta ja etenemään kurssin loppuun.

Jos haluat tutustua tekoälyagentteihin liittyviin aiheisiin tarkemmin, voit katsoa [Tekoälyagentit aloittelijoille -kurssin](https://aka.ms/ai-agents-beginners).

### Tutustu muihin oppijoihin ja saat vastauksia kysymyksiisi

Jos jäät jumiin tai sinulla on kysyttävää tekoälyagenttien rakentamisesta, liity tätä varten perustettuun Discord-kanavaamme osoitteessa [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

<a id="what-you-need"></a>

### Tarvittavat välineet

Oppitunnit 1 ja 5 käsittelevät suunnitteluun ja tuotantoon liittyviä päätöksiä. Muissa oppitunneissa on suoritettavia esimerkkejä. Voit [tehdä tästä repositoriosta haaran](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) luodaksesi oman kopiosi.

Tällä kurssilla käytetään tällä hetkellä seuraavia:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekti, johon on otettu käyttöön **GPT-5-sarjan** malli (esimerkiksi `gpt-5.1`). Älä **käytä** käytöstä poistettuja GPT-4o- tai / GPT-4.1-malleja.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — kirjaudu sisään komennolla `az login` ennen esimerkkien suorittamista
- **Python 3.12 tai uudempi**

Varmista ennen aloittamista, että sinulla on pääsy näihin palveluihin.

**Mallien elinkaari:** Foundry-mallien käytöstä poistamisesta ilmoitetaan julkaistun aikataulun mukaisesti. Microsoft Learnin 10. joulukuuta 2026 tilanteen mukaan `gpt-5-codex` (koodausagentin malli) poistuu käytöstä **17. maaliskuuta 2027** ja `gpt-5.1` 13. heinäkuuta 2027 **mennessä**; uudemmat GPT-5- ja GPT-6-mallit ovat yleisesti saatavilla. Useimmat tekstipohjaisten agenttien esimerkit lukevat käyttöönoton nimen ympäristömuuttujasta, kuten `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` tai `MODEL_DEPLOYMENT`; joissakin se on pakollinen, kun taas toisissa on oletusarvo. Jos haluat siirtyä uudempaan malliin, ota se käyttöön ja muuta esimerkin muuttujaa tai tallennettua agenttimääritystä. Joissakin luettelotiedostoissa malli määritetään suoraan, esimerkiksi oppitunnin 8 tiedostossa `azure.yaml`. Tarkista [mallien käytöstäpoiston aikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ennen aloittamista. Viikoittainen CI-tarkistus varoittaa, kun tällä kurssilla mainittu malli lähestyy käytöstäpoistoa.

### Kehitä säilössä

Säilön [devcontainer-määritys](../../.devcontainer/devcontainer.json) käyttää julkista
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` näköistiedostoa ja sisältää Python 3.12:n,
Node.js 22:n, Azure CLI:n, Azure Developer CLI:n (`azd`), Docker CLI:n sekä Python- ja Bicep-
laajennukset VS Codea varten. Se toimii myös GitHub Codespacesissa. Etuliite `3-` kiinnittää
näköistiedoston pääversion; `3.12` kiinnittää Pythonin kurssin CI:ssä käytettyyn versioon.
Säilön käyttöönotto ei edellytä yksityistä rekisteriä tai Azureen kirjautumista.

1. Paikallista kehitystä varten asenna Docker Desktop (tai muu Docker-yhteensopiva suoritusalusta) sekä VS Coden **Dev Containers -** laajennus ja käynnistä sitten Docker.
2. Avaa tämä repositorio VS Codessa ja suorita komento **Dev Containers: Reopen in Container** komentovalikosta tai luo repositoriolle Codespace.
3. Odota, että asetukset asentavat juurihakemiston Python-riippuvuudet tiedostosta `/home/vscode/.venvs/course`, joka valitaan automaattisesti Pythonia ja uusia päätteitä varten. Älä aktivoi isäntäkäyttöjärjestelmässä luotua virtuaaliympäristöä.
4. Luo juurihakemistoon `.env` tiedostosta [`.env.example`](../../.env.example)säilyttäen olemassa olevat arvot, ja täytä Microsoft Foundry -projektisi ja mallisi asetukset.
5. Kirjaudu säilön päätteessä sisään komennolla `az login --use-device-code`. Suorita käyttöönottoa käsitteleviä oppitunteja varten myös `azd auth login --use-device-code`.

Suorita esimerkit oppituntien ohjeiden mukaisesti. DevUI:n portit **8090-8096**, A2A:n
palvelimen portti **9000**, ja ChatKitin portit **3000** sekä **8001** välitetään automaattisesti.
Säilön asetusten aikana ei käynnistetä agentteja eikä luoda Azure-resursseja.

Oppitunti 4 edellyttää lisäksi taustajärjestelmän, isännöidyn agentin ja käyttöliittymän riippuvuuksia. Noudata sen
[asennusohjeita](./lesson-4-agentdeployment/README.md)käyttäen erillisiä
virtuaaliympäristöjä sen Python-komponenteille, jotta kukin käyttää omia riippuvuuksiaan.
Asenna käyttöliittymän paketit komennolla `npm ci`
sen käyttöliittymähakemistosta.

Kehityssäilön Python 3.12:lla voi suorittaa kurssin esimerkkejä ja ChatKitia. Itse
isännöityyn suoritusympäristöön tarvitaan sen Python 3.13 -Dockerfile tai oppitunnin `azd` lähdekoodin
käyttöönotto; molemmissa suoritusympäristö määritetään kehityssäilöstä riippumatta.

Kun käytät selainpohjaista GitHub Codespacesia, käynnistä käyttöliittymä kyseisestä hakemistosta
ja salli välitetty isäntänimi nimenomaisesti komennolla
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Säilö voi käyttää isännän Docker-daemonia oppitunnin 4 näköistiedostojen muodostamiseen. Avaa vain
luotettuja repositorioita, sillä Docker-käyttöoikeus antaa hallinnan isännän daemonia koskien.
Azure-tunnistetietoja ei liitetä isännästä säilöön; kirjaudu uudelleen sisään säilössä
sen uudelleenluomisen `.env` jälkeen. Säilön asetukset eivät koskaan korvaa olemassa olevia tiedostoja.

> **💰 💰 Kustannukset ja siivous.** Käytännön oppitunnit luovat oikeita Azure-resursseja — Microsoft Foundry -
> projektin, mallin käyttöönoton, vektorisäilön sekä (oppitunneilla 4–6) isännöityjä agentteja ja työkalupaketteja.
> Näistä voi aiheutua kustannuksia niin kauan kuin ne ovat olemassa. Kun olet suorittanut oppitunnin tai kurssin, poista
> resurssit, joita et enää tarvitse. Helpoin tapa on sijoittaa kaikki omaan resurssi-
> ryhmään ja poistaa koko ryhmä, kun olet valmis:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Voit myös poistaa yksittäisiä agentteja, vektorisäilöjä ja työkalupaketteja Foundry-portaalista.

> **Huomautus malleista.** Tällä kurssilla kaikkia malleja käytetään palvelun kautta **Microsoft Foundry**. Se ei **käytä**
> palvelua *GitHub Models,*, jonka käyttö päättyi **30. heinäkuuta 2026** — Microsoft Foundry on virallinen siirtymäpolku. Jos sinulla on vanhempaa koodia, joka kutsuu GitHub Modelsia, ohjaa se Foundryn
> mallin käyttöönottoon
> sen sijaan.

Aloita osiosta [Agenttityypin valitseminen](./lesson-1-agent-design/README.md#choosing-an-agent-type)
vertaillaksesi Foundryn kehote- ja isännöityjä agentteja, Microsoft Copilot -harnessin **(esiversiota)** Foundryssa
sekä Microsoft 365 Copilot -agentteja. Kurssilla Developer Onboarding Agentin
logiikka säilyy koodissasi, kun taas Foundry hallinnoi sen isännöintiä tuotantoympäristössä.

Jos haluat nähdä eron koodissa, suorita [tallennetun kehotteen agentin ja hallitun harnessin harjoitus](./lesson-2-agent-development/saved-agents/README.md). Oletusarvoinen kehoteagentti palauttaa perehdytyksen tarkistuslistan. Harness-esimerkki tallentaa sen keskustelutyötilaan ja lukee sen seuraavalla vuorolla. Käytä [oppituntia 4](./lesson-4-agentdeployment/README.md) sen sijaan, kun haluat Foundryn suorittavan omaa Python-prosessiasi. Tarkista [Foundryn saatavuustaulukko](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) ennen mallin, työkalun tai esiversion suoritusympäristön valintaa.

## 🗃️ Oppitunnit

| **Oppitunti**         | **Kuvaus**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentin suunnittelu](./lesson-1-agent-design/README.md)       | Johdanto Developer Onboarding -agentin käyttötapaukseen ja tehokkaiden agenttien suunnitteluun  |
| [Agentin kehittäminen](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworkia käyttämällä (MAF)rakenna joukko erikoistuneita agentteja uusien kehittäjien perehdyttämisen tueksi.       |
| [Agenttien arviointi](./lesson-3-agent-evals/README.md)  | Selvitä Microsoft Foundryn avulla, miten tekoälyagenttimme suoriutuvat ja miten niitä voidaan parantaa. |
| [Agentin käyttöönotto](./lesson-4-agentdeployment/README.md)   | Katso, miten tekoälyagentti otetaan tuotantokäyttöön Microsoft Foundryn isännöityjen agenttien ja OpenAI ChatKitin avulla.       |
| [Tuotantokäyttöön tarkoitetut isännöidyt agentit](./lesson-5-hosted-agents-production/README.md)   | Vie isännöity agentti yritystason tuotantoon: isännöidyt agentit ja ominaisuusisännät, oma tallennustila, muisti ja hallintamalli.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Määritä työkalut kerran ja hallinnoi niitä keskitetysti: kokoa työkalupakki, käytä sitä agentista yhden MCP-päätepisteen kautta ja versioi työkalut turvallisesti.       |
| [Moniagenttijärjestelmät ja A2A](./lesson-7-multi-agent-a2a/README.md)   | Koosta agenteista verkon palveluita: tarjoa agentti avoimen Agent-to-Agent- (A2A) protokollan kautta ja käytä etäagenttia vertaisena.       |
| [Isännöidyt agentit omassa AKS-ympäristössäsi (Esikatselu)](./lesson-8-hosted-agents-on-aks/README.md)   | Suorita isännöity agentti hallinnoimassasi Kubernetes-klusterissa: käytä omaa AKS-klusteriasi, jaettua toimintamallia, klusterin ennakkotarkistusta ja käyttöönotto-opasta.       |
| [Agent Optimizer (Esikatselu)](./lesson-9-agent-optimizer/README.md)   | Paranna agenttia arviointiin perustuvalla kierrolla: pisteytä lähtötilanne, anna Agent Optimizerin ehdottaa vaihtoehtoja ja tarkista sekä ota käyttöön paras vaihtoehto.       |
| [Rutiinit (Esikatselu)](./lesson-10-routines/README.md)   | Suorita agentti aikataulun mukaan tai tapahtuman seurauksena, tarkastele suoritushistoriaa ja poista rutiinit, jotta ne eivät enää kuluta tokeneita.       |
| [Ääniagentit](./lesson-11-voice-agents/README.md)   | Anna agentille ääni: luo hallittu ääniagentti, keskustele sen kanssa Pythonista ilman mikrofonia ja käsittele tapahtumavirtaa, viivettä ja tietoturvaa.       |
| [Tuotannon valvonta](./lesson-12-production-monitoring/README.md)   | Hallinnoi agenttia käyttöönoton jälkeen: lähetä jäljitystiedot Application Insightsiin, tee niistä kyselyitä KQL:llä ja pisteytä reaaliaikainen liikenne jatkuvalla arvioinnilla (esikatselu).       |
| [Agenttien CI/CD/Käyttöönotto](./lesson-13-agent-cicd/README.md)   | Estä agenttien taantuminen: suorita arviointeja ja savutestejä GitHub Actionsissa ja siirrä testattu versio tuotantoon.       |
| [Muisti ja taidot (Esikatselu)](./lesson-14-memory-and-skills/README.md)   | Anna agentille pitkäkestoinen keskustelujen välinen muisti ja kokoa uudelleenkäytettäviä, versioituja taitoja, joita voit liittää agentteihin.       |


<a id="validate-the-samples"></a>

## Esimerkkien validointi

Kurssin [validointityönkulku](../../.github/workflows/smoke-test-hosted-agent.yml) suoritetaan pull requestien, pushien ja viikoittain. Viikoittainen suoritus havaitsee tämän repositorion ulkopuoliset muutokset, kuten riippuvuudet, uudet azd- tai Foundry-laajennusjulkaisut sekä siirtyneet dokumentaatiosivut. Nämä työt tarvitsevat verkkoyhteyden pakettien asentamiseen, mutta ne eivät tarvitse `main`todellista **Azure-tiliä, mallin käyttöönottoa, PAT-tunnusta tai `.env`**.

| Tarkistus | Suorita paikallisesti |
| --- | --- |
| Python-esimerkkien toiminta ja SDK-yhteensopivuus | Käytä **erillistä virtuaaliympäristöä** repositorion juuressa (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13:a, jotka vastaavat sen ajonaikaista ympäristöä), ja `lesson-4-agentdeployment/chatkit-server` (3.12). Suorita kussakin `python -m pip install -r requirements.txt`, `python -m pip check`ja sen jälkeen `python -m unittest discover -v -s tests`. |
| Kehityssäilö | CI kokoaa koko `.devcontainer` määrityksen ominaisuuksineen ja `postCreateCommand`, minkä jälkeen suorittaa `python -m pip check` ja juuritason testikokonaisuuden `vscode` kurssin virtuaaliympäristössä. Toista tämä kokoamalla kehityssäilö uudelleen VS Codessa tai Codespacesissa ja suorittamalla nämä tarkistukset sen terminaalissa. Repositorion sopimustestit edellyttävät myös, että sen Python-versio vastaa kurssin CI-matriisia. |
| Repositorion sopimukset | Osa juuritason testikokonaisuutta (`tests/test_repository_contracts.py`). Testi epäonnistuu, jos azd-määritys viittaa puuttuvaan aloituspisteeseen, Dockerfile-tiedostoon tai projektikansioon, lukee dokumentoimattoman muuttujan tai sisältää testikokonaisuuden, jota CI ei suorita. Se etsii lähdekoodista myös käytöstä poistettuja malleja, vanhoja asiakasohjelmia sekä todellisia tunnisteita tai salaisuuksia. |
| ChatKit-käyttöliittymä | Suorita komento `lesson-4-agentdeployment/chatkit-server/frontend`, aja `npm ci` ja `npm run build` Node.js 22:lla. |
| Käyttöönoton paketointi | CI kääntää valinnaisen rekisterin Bicep-koodin, kokoaa Lesson 4:n isännöidyn agentin ja Lesson 8:n AKS-agentin Docker-kuvat lukituista riippuvuuksista ja testaa `/readiness` kummankin. Se suorittaa `azd ai agent doctor --local-only` jokaisessa `azure.yaml` kurssin (isännöidyn, hallitun testikehyksen ja [AKS:ssä isännöidyn](./lesson-8-hosted-agents-on-aks/README.md) nykyään). Pull requestit käyttävät lukittuja azd- ja laajennusversioita (`.github/azd-extensions.txt`); viikoittainen ajo asentaa myös uusimmat versiot komennolla `azd ext install microsoft.foundry`. Se ei ota agenttia käyttöön. |
| Työnkulun syntaksi | CI suorittaa actionlintin kurssin työnkululle sekä Lesson 13:n käyttöönotto- ja arviointimalleille. Suorita paikallisesti `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentoidut azd-komennot | `python .github/scripts/check_azd_docs.py` tarkistaa Markdown-esimerkit ja GitHub Actions - `run:` lohkoista ja epäonnistuu, jos asennettuun CLI:hin ei sisälly `azd` komentoa, alikomentoa tai valitsinta. Suorita se, kun olet asentanut kohteessa `.github/azd-extensions.txt`luetellut laajennukset; kirjautumista ei tarvita. |
| Mallien elinkaari | Viikoittaisessa ajossa `python .github/scripts/check_model_lifecycle.py` vertaa lähteissä mainittuja malleja kaikkia [Learnin käytöstäpoistoaikatauluun](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Se antaa varoituksen 180 päivää ennen käytöstäpoistoa ja epäonnistuu 60 päivää ennen sitä. |
| Dokumentaatio ja syntaksi | CI kääntää seuratut Python-tiedostot ja tarkistaa paikalliset polut, ankkurit ja julkiset linkit lähteen Markdown-tiedostoista. Luotuja käännöksiä ei muokata. |

**Mihin Azurea tarvitaan:** paikallisilla tarkistuksilla ei voida varmistaa, onko malli käytettävissä alueellasi, voiko identiteetti lukea tietojasi tai antaako agentti hyödyllisen vastauksen. Voit savutestata **olemassa olevan** käyttöönoton suorittamalla **Foundry-kurssin validointi → Suorita työnkulku** kohteessa `main`. Valitse `hosted`, `prompt`tai `harness` ja anna vastaavan agentin nimi. Kehote-/testikehys tarkistaa tallennetun ajonaikaisen ympäristön, lähettää kehotteen agenttikohtaisen Responses-päätepisteen kautta, edellyttää valmista ja ei-tyhjää tekstiä sekä siivoaa keskustelun. Isännöity tarkistus käyttää [Lesson 4:n savutestitapauksia](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Kumpikaan työ ei ota agenttia käyttöön.

Määritä repositorion muuttuja `FOUNDRY_PROJECT_ENDPOINT`ja salaisuudet `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` ja `AZURE_SUBSCRIPTION_ID` käyttöä varten [GitHub-identiteettiä, johon on yhdistetty OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ja jolla on **Foundry User** käyttöoikeus testiprojektiin. Malli- ja työkalukutsut voivat aiheuttaa kuluja. Käytä [Lesson 3:a](./lesson-3-agent-evals/README.md) laadun arviointiin; onnistunut savutesti ei ole laatupisteytys.

## 🎒 Muita kursseja

Tiimimme tuottaa muitakin kursseja! Tutustu:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j aloittelijoille](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js aloittelijoille](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain aloittelijoille](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agentit
[![AZD aloittelijoille](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge-tekoäly aloittelijoille](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP aloittelijoille](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Tekoälyagentit aloittelijoille](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatiivisen tekoälyn sarja
[![Generatiivinen tekoäly aloittelijoille](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatiivinen tekoäly (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatiivinen tekoäly (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatiivinen tekoäly (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Keskeiset oppimiskokonaisuudet
[![Koneoppiminen aloittelijoille](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datatiede aloittelijoille](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Tekoäly aloittelijoille](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kyberturvallisuus aloittelijoille](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Verkkokehitys aloittelijoille](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT aloittelijoille](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-kehitys aloittelijoille](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-sarja
[![Copilot tekoälyavusteiseen pariohjelmointiin](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-seikkailu](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Osallistuminen

Tämä projekti toivottaa tervetulleiksi osallistumispyynnöt ja ehdotukset. Useimmat osallistumistavat edellyttävät, että hyväksyt
osallistujan lisenssisopimuksen (CLA-sopimuksen) ja vakuutat, että sinulla on oikeus myöntää meille oikeudet osallistumiseesi ja että tosiasiallisesti myönnät ne
. Lisätietoja on osoitteessa <https://cla.opensource.microsoft.com>.

Kun lähetät pull requestin, CLA-botti selvittää automaattisesti, tarvitseeko sinun toimittaa
CLA-sopimus, ja merkitsee pull requestin asianmukaisesti (esimerkiksi tilatarkistuksella tai kommentilla). Noudata vain
botin antamia ohjeita. Tämä tarvitsee tehdä vain kerran kaikissa repositorioissa, joissa CLA on käytössä.

Tässä projektissa noudatetaan [Microsoftin avoimen lähdekoodin käytännesääntöjä](https://opensource.microsoft.com/codeofconduct/).
Lisätietoja saat lukemalla [käytännesääntöjen usein kysytyt kysymykset](https://opensource.microsoft.com/codeofconduct/faq/) tai
ottamalla yhteyttä osoitteeseen [opencode@microsoft.com](mailto:opencode@microsoft.com) jos sinulla on lisäkysymyksiä tai kommentteja.

## Tavaramerkit

Tämä projekti voi sisältää projektien, tuotteiden tai palvelujen tavaramerkkejä tai logoja. Microsoftin
tavaramerkkien tai logojen sallittuun käyttöön sovelletaan
[Microsoftin tavaramerkki- ja brändiohjeita](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Microsoftin tavaramerkkien tai logojen käyttö tämän projektin muokatuissa versioissa ei saa aiheuttaa sekaannusta eikä antaa ymmärtää, että Microsoft tukee projektia.
Kolmansien osapuolten tavaramerkkien tai logojen käyttöön sovelletaan kyseisten kolmansien osapuolten käytäntöjä.

<a id="getting-help"></a>

## Ohjeen saaminen

Jos jäät jumiin tai sinulla on kysyttävää tekoälysovellusten rakentamisesta, liity:

[Microsoft Foundry Discordiin](https://discord.gg/Kuaw3ktsu6)

Jos haluat antaa tuotepalautetta tai ilmoittaa virheistä sovelluksia rakentaessasi, käy täällä:

[![Microsoft Foundryn kehittäjäfoorumi](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->