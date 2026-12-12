# Tekoälyagenttien rakentaminen nollasta tuotantoon

![Tekoälyagenttien rakentaminen nollasta tuotantoon](../../translated_images/fi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Monikielinen tuki

#### Käännöksiä ylläpitää [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabia](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgaria](../bg/README.md) | [Burma (Myanmar)](../my/README.md) | [Kiina (Yksinkertaistettu)](../zh-CN/README.md) | [Kiina (Perinteinen, Hongkong)](../zh-HK/README.md) | [Kiina (Perinteinen, Macao)](../zh-MO/README.md) | [Kiina (Perinteinen, Taiwan)](../zh-TW/README.md) | [Kroatia](../hr/README.md) | [Tšekki](../cs/README.md) | [Tanska](../da/README.md) | [Hollanti](../nl/README.md) | [Viro](../et/README.md) | [Suomi](./README.md) | [Ranska](../fr/README.md) | [Saksa](../de/README.md) | [Kreikka](../el/README.md) | [Heprea](../he/README.md) | [Hindi](../hi/README.md) | [Unkari](../hu/README.md) | [Indonesia](../id/README.md) | [Italia](../it/README.md) | [Japani](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Korea](../ko/README.md) | [Liettua](../lt/README.md) | [Malaiji](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigerian pidgin](../pcm/README.md) | [Norja](../no/README.md) | [Persia (Farsi)](../fa/README.md) | [Puola](../pl/README.md) | [Portugali (Brasilia)](../pt-BR/README.md) | [Portugali (Portugali)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romania](../ro/README.md) | [Venäjä](../ru/README.md) | [Serbia (Kyrillinen)](../sr/README.md) | [Slovakia](../sk/README.md) | [Slovenia](../sl/README.md) | [Espanja](../es/README.md) | [Swahili](../sw/README.md) | [Ruotsi](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamili](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turkki](../tr/README.md) | [Ukraina](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnam](../vi/README.md)

> **Kloonaa paikallisesti?**
>
> Tämä tietovarasto sisältää yli 50 kielikäännöstä, mikä kasvattaa latauskokoa huomattavasti. Jos haluat kloonata tietovaraston ilman käännöksiä, käytä sparse checkoutia:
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
> Näin saat kaiken kurssin suorittamiseen tarvittavan huomattavasti nopeammalla latauksella.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurssi tekoälyagenttien kehityksen elinkaaren perusteista

[![GitHub-lisenssi](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-avustajat](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-ongelmat](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHubin pull-pyynnöt](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR:t tervetulleita](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Aloittaminen

Kurssi sisältää oppitunteja tekoälyagenttien rakentamisen ja käyttöönoton perusteista.

Jokainen oppitunti rakentuu edellisen pohjalle, joten suosittelemme aloittamaan alusta ja etenemään loppuun asti.

Jos haluat tutustua tekoälyagentteihin liittyviin aiheisiin tarkemmin, tutustu [AI Agents For Beginners -kurssiin](https://aka.ms/ai-agents-beginners).

### Tutustu muihin oppijoihin ja saat vastauksia kysymyksiisi

Jos jäät jumiin tai sinulla on kysyttävää tekoälyagenttien rakentamisesta, liity tätä varten perustettuun Discord-kanavaamme palvelimella [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Mitä tarvitset

Oppitunneilla 1 ja 5 keskitytään suunnitteluun ja tuotantoon liittyviin päätöksiin. Muissa oppitunneissa on suoritettavia esimerkkejä. Voit [tehdä tästä tietovarastosta haaran](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) luodaksesi oman kopiosi.

Tällä kurssilla käytetään tällä hetkellä seuraavia:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekti, jossa on käyttöönotettu **GPT-5-sarjan** malli (esimerkiksi `gpt-5.1`). Älä **missään tapauksessa** käytä käytöstä poistettua GPT-4o- tai / GPT-4.1-mallia.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — kirjaudu sisään komennolla `az login` ennen minkään esimerkin suorittamista
- **Python 3.12 tai uudempi**

Varmista ennen aloittamista, että sinulla on näiden palveluiden käyttöoikeus.

**Mallien elinkaari:** Foundry-mallien käytöstäpoisto noudattaa julkaistua aikataulua. Microsoft Learnin 10. joulukuuta 2026 julkaisemien tietojen mukaan `gpt-5-codex` (koodausagentin mallin) poistuvan käytöstä **17. maaliskuuta 2027** ja `gpt-5.1` myös **13. heinäkuuta 2027**; uudemmat GPT-5- ja GPT-6-mallit ovat yleisesti saatavilla. Useimmat tekstipohjaisten agenttien esimerkit lukevat käyttöönoton nimen ympäristömuuttujasta, kuten `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` tai `MODEL_DEPLOYMENT`; jotkin edellyttävät sitä, kun taas toisissa on oletusarvo. Jos haluat siirtyä uudempaan malliin, ota se käyttöön ja muuta esimerkin muuttujaa tai tallennetun agentin määritystä. Joissakin manifesteissa malli määritetään suoraan, kuten oppitunnin 8 `azure.yaml`. Tarkista [mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ennen aloittamista. Viikoittainen CI-tarkistus varoittaa, kun jokin tällä kurssilla mainittu malli lähestyy käytöstäpoistoa.

### Kehitä kontissa

Tämä [devcontainer-määritys](../../.devcontainer/devcontainer.json) tarjoaa Python 3.12:n,
Node.js 22:n, Azure CLI:n ja Azure Developer CLI:n (`azd`)sekä Docker CLI:n ja Python- ja Bicep-
laajennukset VS Codeen. Se toimii myös GitHub Codespacesissa.

1. Asenna paikallista kehitystä varten Docker Desktop (tai muu Docker-yhteensopiva suoritusympäristö) sekä VS Coden **Dev Containers** -laajennus ja käynnistä sitten Docker.
2. Avaa tämä tietovarasto VS Codessa ja suorita **Dev Containers: Reopen in Container** komentopaletista tai luo tietovarastolle Codespace.
3. Odota, että määritys asentaa juurihakemiston Python-riippuvuudet tiedostoon `/home/vscode/.venvs/course`, joka valitaan automaattisesti Pythonille ja uusille terminaaleille. Älä aktivoi isäntäkäyttöjärjestelmääsi luotua virtuaaliympäristöä.
4. Luo juureen `.env` tiedostosta [`.env.example`](../../.env.example)säilyttäen mahdolliset olemassa olevat arvot, ja täytä Microsoft Foundry -projektisi ja mallisi asetukset.
5. Kirjaudu konttiterminaalissa sisään komennolla `az login --use-device-code`. Käyttöönottoa käsittelevillä oppitunneilla suorita myös `azd auth login --use-device-code`.

Suorita esimerkit oppitunnin ohjeiden mukaisesti. DevUI:n portit **8090-8096**, A2A:n
palvelimen portti **9000**, sekä ChatKitin portit **3000** ja **8001** välitetään automaattisesti.
Kontin määrityksen aikana ei käynnistetä agentteja eikä luoda Azure-resursseja.

Oppitunti 4 vaatii lisäksi backend-, isännöityjen agenttien ja frontendin riippuvuuksia. Noudata sen
[määritysohjeita](./lesson-4-agentdeployment/README.md)ja käytä erillisiä
virtuaaliympäristöjä sen Python-komponenteille, jotta kukin käyttää omia riippuvuuksiaan.
Asenna frontend-paketit komennolla `npm ci`
sen frontend-hakemistosta.

Kehityskontin Python 3.12:lla voi suorittaa kurssin esimerkit ja ChatKitin. Itse
isännöityä suoritusympäristöä varten käytä sen Python 3.13 -Dockerfilea tai oppitunnin `azd` lähdekoodin
käyttöönottoa; molemmissa suoritusympäristö valitaan kehityskontista riippumatta.

Kun käytät selainpohjaista GitHub Codespacesia, käynnistä frontend kyseisestä hakemistosta
sallimalla sen välitetty isäntänimi nimenomaisesti suorittamalla
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Kontti voi käyttää isännän Docker-daemonia oppitunnin 4 kuvien rakentamiseen. Avaa siinä vain
luotettuja tietovarastoja, sillä Docker-käyttöoikeus antaa hallinnan isännän daemonin toimintaan.
Azure-tunnistetietoja ei liitetä isännältä; kirjaudu kontissa uudelleen sisään
sen uudelleenrakentamisen jälkeen. Olemassa olevia `.env` tiedostoja ei koskaan ylikirjoiteta kontin määrityksen aikana.

> **💰 Kustannukset ja siivous.** Käytännön oppitunneilla luodaan oikeita Azure-resursseja — Microsoft Foundry
> -projekti, mallin käyttöönotto, vektoritietovarasto sekä (oppitunneilla 4–6) isännöidyt agentit ja työkalupakit.
> Näistä voi aiheutua kustannuksia niin kauan kuin ne ovat olemassa. Kun saat oppitunnin — tai kurssin — valmiiksi, poista
> resurssit, joita et enää tarvitse. Helpoin tapa on sijoittaa kaikki erilliseen resurssi-
> ryhmään ja poistaa koko ryhmä, kun olet valmis:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Voit myös poistaa yksittäisiä agentteja, vektoritietovarastoja ja työkalupakkeja Foundry-portaalista.

> **Huomautus malleista.** Tämä kurssi käyttää kaikkien mallien tarjoamiseen **Microsoft Foundrya**. Se ei **käytä**
> palvelua *GitHub Models*, joka poistui käytöstä **30. heinäkuuta 2026** — Microsoft Foundry on
> virallinen siirtymäpolku. Jos sinulla on vanhempaa koodia, joka kutsuu GitHub Modelsia, osoita se sen sijaan Foundry-
> mallin käyttöönottoon.

Aloita osiosta [Agenttityypin valinta](./lesson-1-agent-design/README.md#choosing-an-agent-type)
vertaillaksesi Foundryn prompt- ja isännöityjä agentteja, Microsoft Copilot -harnessia **((esiversio))** Foundryssa
sekä Microsoft 365 Copilot -agentteja. Kurssilla Developer Onboarding Agentin
logiikka säilyy koodissasi, kun Foundry huolehtii sen tuotantokäytöstä.

Näet eron koodissa suorittamalla [tallennetun prompt-agentin ja hallitun harnessin harjoituksen](./lesson-2-agent-development/saved-agents/README.md). Oletusarvoinen prompt-agentti palauttaa perehdytyksen tarkistuslistan. Harness-esimerkki tallentaa sen keskustelun työtilaan ja lukee sen takaisin seuraavalla vuorolla. Käytä sen sijaan [oppituntia 4](./lesson-4-agentdeployment/README.md) , kun haluat Foundryn suorittavan oman Python-prosessisi. Tarkista [Foundryn saatavuustaulukko](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) ennen mallin, työkalun tai esiversion suoritusympäristön valitsemista.

## 🗃️ Oppitunnit

| **Oppitunti**         | **Kuvaus**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agenttien suunnittelu](./lesson-1-agent-design/README.md)       | Johdatus Developer Onboarding -agentin käyttötapaukseen ja tehokkaiden agenttien suunnitteluun  |
| [Agenttien kehittäminen](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworkin avulla (MAF)rakennetaan joukko erikoistuneita agentteja auttamaan uusia kehittäjiä perehtymään.       |
| [Agenttien arviointi](./lesson-3-agent-evals/README.md)  | Selvitä Microsoft Foundryn avulla, miten hyvin tekoälyagenttimme toimivat ja miten niitä voi parantaa. |
| [Agenttien käyttöönotto](./lesson-4-agentdeployment/README.md)   | Tutustu Microsoft Foundryn isännöityjen agenttien ja OpenAI ChatKitin avulla tekoälyagentin tuotantoon viemiseen.       |
| [Isännöidyt agentit tuotannossa](./lesson-5-hosted-agents-production/README.md)   | Vie isännöity agentti yritystason tuotantoon: isännöidyt agentit ja ominaisuusisännät, oma tallennustila, muisti ja hallinta.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Määritä työkalut kerran ja hallinnoi niitä keskitetysti: luo työkalupakki, käytä sitä agentista yhden MCP-päätepisteen kautta ja versioi työkaluja turvallisesti.       |
| [Multiagentti- ja A2A](./lesson-7-multi-agent-a2a/README.md)   | Koosta agenteista verkotettuja palveluita: tarjoa agentti avoimen Agent-to-Agent (A2A) -protokollan kautta ja käytä etäagenttia vertaisena.       |
| [Isännöidyt agentit omassa AKS-ympäristössäsi (Esiversio)](./lesson-8-hosted-agents-on-aks/README.md)   | Suorita isännöity agentti hallinnoimassasi Kubernetes-klusterissa: käytä omaa AKS-ympäristöäsi, yhteistä toimintamallia, klusterin ennakkotarkistusta ja käyttöönoton vaiheittaista opasta.       |
| [Agentin optimointi (Esiversio)](./lesson-9-agent-optimizer/README.md)   | Paranna agenttia arviointiin perustuvalla työnkululla: pisteytä lähtötaso, anna Agent Optimizerin ehdottaa vaihtoehtoja ja tarkista sekä ota käyttöön paras niistä.       |
| [Rutiinit (Esiversio)](./lesson-10-routines/README.md)   | Suorita agentti aikataulun mukaan tai tapahtuman seurauksena, tarkastele suoritushistoriaa ja poista rutiineja, jotta ne lakkaavat kuluttamasta tokeneita.       |
| [Puheagentit](./lesson-11-voice-agents/README.md)   | Anna agentille ääni: luo hallinnoitu puheagentti, keskustele sen kanssa Pythonista ilman mikrofonia ja tutustu tapahtumavirtaan, viiveeseen ja tietoturvaan.       |
| [Tuotannon valvonta](./lesson-12-production-monitoring/README.md)   | Ylläpidä agenttia käyttöönoton jälkeen: lähetä jäljitystiedot Application Insightsiin, tee niistä kyselyjä KQL:llä ja pisteytä reaaliaikaista liikennettä jatkuvalla arvioinnilla (esiversio).       |
| [CI/Agenttien CD](./lesson-13-agent-cicd/README.md)   | Estä agenttien laadun heikkeneminen: suorita arvioinnit ja savutestit GitHub Actionsissa ja vie testattu versio tuotantoon.       |
| [Muisti ja taidot (Esiversio)](./lesson-14-memory-and-skills/README.md)   | Anna agentille pitkäaikainen muisti keskustelujen välillä ja paketoi uudelleenkäytettäviä, versioituja taitoja, jotka liität agentteihin.       |


## Esimerkkien validointi

Kurssin [validointityönkulku](../../.github/workflows/smoke-test-hosted-agent.yml) suoritetaan pull-pyyntöjen ja push-tapahtumien yhteydessä kohteeseen `main`, sekä viikoittain. Viikoittainen ajo havaitsee tämän repositorion ulkopuoliset muutokset, kuten riippuvuudet, azd:n tai Foundry-laajennusten uudet julkaisut sekä dokumentaation siirtymät. Nämä työt tarvitsevat verkkoyhteyden pakettien asentamista varten, mutta **Azure-tiliä, mallin käyttöönottoa, PAT-tunnusta tai oikeaa `.env`**.

| Tarkistus | Suorita paikallisesti |
| --- | --- |
| Python-esimerkkien toiminta ja SDK-yhteensopivuus | Käytä **erillistä virtuaaliympäristöä** repositoriojuuressa (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13:a, vastaamaan sen suoritusympäristöä), ja `lesson-4-agentdeployment/chatkit-server` (3.12). Suorita kummassakin `python -m pip install -r requirements.txt`, `python -m pip check`, sitten `python -m unittest discover -v -s tests`. |
| Repositorion sopimukset | Osa juuritason testikokonaisuutta (`tests/test_repository_contracts.py`). Se epäonnistuu, jos azd-määritys osoittaa puuttuvaan aloituspisteeseen, Dockerfileen tai projektikansioon, lukee dokumentoimattoman muuttujan tai sisältää testikokonaisuuden, jota CI ei suorita. Se etsii myös lähdekoodista käytöstä poistettuja malleja, vanhoja asiakasohjelmia sekä oikeita tunnisteita tai salaisuuksia. |
| ChatKit-käyttöliittymä | Suorita `lesson-4-agentdeployment/chatkit-server/frontend`, sitten `npm ci` ja `npm run build` Node.js 22:lla. |
| Käyttöönoton paketointi | CI kääntää valinnaisen rekisterin Bicep-koodin, rakentaa Lesson 4:n isännöidyt ja Lesson 8:n AKS-agenttien Docker-kuvat lukituista vaatimuksista ja testaa `/readiness` kummankin. Se suorittaa `azd ai agent doctor --local-only` jokaisessa `azure.yaml` kurssin (isännöidyssä, hallinnoidussa testiympäristössä ja [AKS:ssä isännöidyn](./lesson-8-hosted-agents-on-aks/README.md) nykyään). Pull-pyynnöt käyttävät lukittuja azd- ja laajennusversioita (`.github/azd-extensions.txt`); viikoittainen ajo asentaa lisäksi uusimmat versiot komennolla `azd ext install microsoft.foundry`. Agenttia ei oteta käyttöön. |
| Työnkulun syntaksi | CI suorittaa actionlintin kurssin työnkululle sekä Lesson 13:n käyttöönotto- ja arviointimalleille. Suorita paikallisesti `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentoidut azd-komennot | `python .github/scripts/check_azd_docs.py` tarkistaa Markdown-esimerkit ja GitHub Actionsin `run:` lohkoja ja epäonnistuu, jos jokin `azd` komento, alikomento tai valitsin puuttuu asennetusta CLI:stä. Suorita se asennettuasi kohdassa `.github/azd-extensions.txt`luetellut laajennukset; kirjautumista ei tarvita. |
| Mallien elinkaari | Viikoittaisen ajon yhteydessä `python .github/scripts/check_model_lifecycle.py` vertaa kaikkia lähteissä mainittuja malleja [Learnin käytöstäpoistoaikatauluun](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Se antaa varoituksen 180 päivää ennen käytöstäpoistoa ja epäonnistuu 60 päivää ennen sitä. |
| Dokumentaatio ja syntaksi | CI kääntää seurattavat Python-tiedostot ja tarkistaa lähde-Markdownin paikalliset polut, ankkurit ja julkiset linkit. Luotuja käännöksiä ei muokata. |

**Mitä Azure edellyttää:** Paikallisilla tarkistuksilla ei voida varmistaa, että malli on saatavilla alueellasi, että identiteetti voi lukea tietojasi tai että agentti antaa hyödyllisen vastauksen. Voit tehdä savutestin **olemassa olevalle** käyttöönotolle suorittamalla **Foundry-kurssin validointi → Suorita työnkulku** kohteessa `main`. Valitse `hosted`, `prompt`, tai `harness` ja anna vastaavan agentin nimi. Kehotteen/testiympäristön tarkistus varmistaa tallennetun suoritusympäristön, lähettää kehotteen agenttikohtaiseen Responses-päätepisteeseen, edellyttää suorituksen valmistumista ja ei-tyhjää tekstiä sekä siivoaa keskustelun. Isännöity tarkistus käyttää [Lesson 4:n savutestitapauksia](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Kumpikaan työ ei ota agenttia käyttöön.

Määritä repositorion muuttuja `FOUNDRY_PROJECT_ENDPOINT`, ja salaisuudet `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` sekä `AZURE_SUBSCRIPTION_ID` GitHub-identiteettiä varten, joka käyttää [OIDC-yhdistettyä](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ja jolla on **Foundry User** -käyttöoikeus testiprojektiin. Malli- ja työkalukutsut voivat aiheuttaa kustannuksia. Käytä laadun arviointiin [Lesson 3:a](./lesson-3-agent-evals/README.md) ; onnistunut savutesti ei ole laatupisteytys.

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
[![Esineiden internet aloittelijoille](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-kehitys aloittelijoille](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-sarja
[![Copilot tekoälyavusteiseen pariohjelmointiin](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-seikkailu](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Osallistuminen

Tämä projekti toivottaa tervetulleiksi osallistujien tekemät muutokset ja ehdotukset. Useimmat muutokset edellyttävät, että hyväksyt
Contributor License Agreement -sopimuksen (CLA:n) ja vakuutat, että sinulla on oikeus myöntää meille ja todella myönnät meille
oikeudet käyttää tekemääsi muutosta. Lisätietoja on osoitteessa <https://cla.opensource.microsoft.com>.

Kun lähetät pull-pyynnön, CLA-botti selvittää automaattisesti, tarvitseeko sinun toimittaa
CLA, ja merkitsee pull-pyynnön asianmukaisesti (esimerkiksi tilantarkistuksella tai kommentilla). Noudata vain
botin antamia ohjeita. Tämä tarvitsee tehdä vain kerran kaikissa CLA:ta käyttävissä repositorioissa.

Tässä projektissa noudatetaan [Microsoftin avoimen lähdekoodin käytännesääntöjä](https://opensource.microsoft.com/codeofconduct/).
Lisätietoja saat [käytännesääntöjen usein kysytyistä kysymyksistä](https://opensource.microsoft.com/codeofconduct/faq/) tai
ottamalla yhteyttä osoitteeseen [opencode@microsoft.com](mailto:opencode@microsoft.com) jos sinulla on kysyttävää tai kommentoitavaa.

## Tavaramerkit

Tämä projekti voi sisältää projekteihin, tuotteisiin tai palveluihin liittyviä tavaramerkkejä tai logoja. Microsoftin tavaramerkkien
tai logojen sallittuun käyttöön sovelletaan
[Microsoftin tavaramerkki- ja brändiohjeita](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Microsoftin tavaramerkkien tai logojen käyttö tämän projektin muokatuissa versioissa ei saa aiheuttaa sekaannusta eikä antaa ymmärtää, että Microsoft tukee niitä.
Kolmansien osapuolten tavaramerkkien tai logojen käyttöön sovelletaan kyseisten kolmansien osapuolten käytäntöjä.

## Ohjeen saaminen

Jos jäät jumiin tai sinulla on kysyttävää tekoälysovellusten rakentamisesta, liity mukaan:

[Microsoft Foundry Discordiin](https://discord.gg/Kuaw3ktsu6)

Jos haluat antaa palautetta tuotteesta tai ilmoittaa virheistä sovellusten rakentamisen aikana, käy täällä:

[![Microsoft Foundry -kehittäjäfoorumi](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->