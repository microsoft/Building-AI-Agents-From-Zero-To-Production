# Tekoälyagenttien rakentaminen nollasta tuotantoon

![Tekoälyagenttien rakentaminen nollasta tuotantoon](../../translated_images/fi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Monikielinen tuki

#### Käännöksistä vastaa [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[arabia](../ar/README.md) | [bengali](../bn/README.md) | [bulgaria](../bg/README.md) | [burma (Myanmar)](../my/README.md) | [kiina (yksinkertaistettu)](../zh-CN/README.md) | [kiina (perinteinen, Hongkong)](../zh-HK/README.md) | [kiina (perinteinen, Macao)](../zh-MO/README.md) | [kiina (perinteinen, Taiwan)](../zh-TW/README.md) | [kroatia](../hr/README.md) | [tšekki](../cs/README.md) | [tanska](../da/README.md) | [hollanti](../nl/README.md) | [viro](../et/README.md) | [suomi](./README.md) | [ranska](../fr/README.md) | [saksa](../de/README.md) | [kreikka](../el/README.md) | [heprea](../he/README.md) | [hindi](../hi/README.md) | [unkari](../hu/README.md) | [indonesia](../id/README.md) | [italia](../it/README.md) | [japani](../ja/README.md) | [kannada](../kn/README.md) | [khmer](../km/README.md) | [korea](../ko/README.md) | [liettua](../lt/README.md) | [malaiji](../ms/README.md) | [malajalam](../ml/README.md) | [marathi](../mr/README.md) | [nepali](../ne/README.md) | [nigerialainen pidgin](../pcm/README.md) | [norja](../no/README.md) | [persia (farsi)](../fa/README.md) | [puola](../pl/README.md) | [portugali (Brasilia)](../pt-BR/README.md) | [portugali (Portugali)](../pt-PT/README.md) | [punjabi (gurmukhi)](../pa/README.md) | [romania](../ro/README.md) | [venäjä](../ru/README.md) | [serbia (kyrillinen)](../sr/README.md) | [slovakki](../sk/README.md) | [sloveeni](../sl/README.md) | [espanja](../es/README.md) | [swahili](../sw/README.md) | [ruotsi](../sv/README.md) | [tagalog (filipino)](../tl/README.md) | [tamili](../ta/README.md) | [telugu](../te/README.md) | [thai](../th/README.md) | [turkki](../tr/README.md) | [ukraina](../uk/README.md) | [urdu](../ur/README.md) | [vietnam](../vi/README.md)

> **Haluatko kloonata paikallisesti??**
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
> Näin saat kaiken kurssin suorittamiseen tarvittavan huomattavasti nopeammalla latauksella.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurssi, joka opettaa tekoälyagenttien kehityksen elinkaaren perusteet

[![GitHub-lisenssi](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub-avustajat](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-ongelmat](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHubin pull-pyynnöt](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Pull-pyynnöt tervetulleita](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry -Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Aloittaminen

Kurssi sisältää oppitunteja tekoälyagenttien rakentamisen ja käyttöönoton perusteista.

Jokainen oppitunti rakentuu edellisen varaan, joten suosittelemme aloittamaan alusta ja etenemään loppuun asti.

Jos haluat tutustua tekoälyagentteihin liittyviin aiheisiin tarkemmin, tutustu [Tekoälyagentit aloittelijoille -kurssiin](https://aka.ms/ai-agents-beginners).

### Tutustu muihin oppijoihin ja saat vastauksia kysymyksiisi

Jos jäät jumiin tai sinulla on kysyttävää tekoälyagenttien rakentamisesta, liity tätä varten perustettuun Discord-kanavaamme palvelimella [Microsoft Foundry -Discord](https://discord.gg/Kuaw3ktsu6).

### Mitä tarvitset

Jokaisella oppitunnilla on oma koodiesimerkkinsä, jonka voit suorittaa paikallisesti. Voit [luoda tästä repositoriosta oman haaran](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ja tehdä siitä oman kopiosi.

Tällä kurssilla käytetään tällä hetkellä seuraavia:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — projekti, johon on otettu käyttöön **GPT-5-sarjan** malli (esimerkiksi `gpt-5.1`). Älä **käytä** käytöstä poistettua GPT-4o- tai / GPT-4.1-mallia.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — kirjaudu sisään komennolla `az login` ennen esimerkin suorittamista
- **Python 3.12 tai uudempi**

Varmista ennen aloittamista, että sinulla on näiden palvelujen käyttöoikeus.

> **💰 Kustannukset ja siivous.** Käytännön oppitunneilla luodaan oikeita Azure-resursseja — Microsoft Foundry
> -projekti, mallin käyttöönotto, vektoritietovarasto sekä (oppitunneilla 4–6) isännöidyt agentit ja työkalupakit.
> Näistä voi aiheutua kustannuksia niin kauan kuin ne ovat olemassa. Kun olet suorittanut oppitunnin tai koko kurssin, poista
> resurssit, joita et enää tarvitse. Helpoin tapa on sijoittaa kaikki erilliseen resurssi
> ryhmään ja poistaa koko ryhmä, kun olet valmis:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Voit myös poistaa yksittäisiä agentteja, vektoritietovarastoja ja työkalupakkeja Foundry-portaalista.

> **Huomautus malleista.** Tällä kurssilla kaikki mallit tarjotaan palvelun **Microsoft Foundry**. kautta. Se ei **käytä**
> palvelua *GitHub Models*, , jonka käyttö lopetetaan **30. heinäkuuta 2026** — Microsoft Foundry on
> virallinen siirtymäpolku. Jos vanha koodisi käyttää GitHub Modelsia, vaihda sen osoittamaan Foundryn
> mallin käyttöönottoon.

Lisää mallien isännöintiin ja palveluihin liittyviä vaihtoehtoja tulossa pian. 

## 🗃️ Oppitunnit

| **Oppitunti**         | **Kuvaus**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agenttien suunnittelu](./lesson-1-agent-design/README.md)       | Johdanto ”kehittäjien perehdytys” -agentin käyttötapaukseen ja tehokkaiden agenttien suunnitteluun  |
| [Agenttien kehittäminen](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworkin käyttö (MAF:n)avulla rakennetaan joukko erikoistuneita agentteja uusien kehittäjien perehdyttämiseen.       |
| [Agenttien arviointi](./lesson-3-agent-evals/README.md)  | Selvitä Microsoft Foundryn avulla, miten tekoälyagenttimme suoriutuvat ja miten niiden toimintaa voi parantaa. |
| [Agenttien käyttöönotto](./lesson-4-agentdeployment/README.md)   | Tutustu Microsoft Foundryn isännöityjen agenttien ja OpenAI ChatKitin avulla tekoälyagentin käyttöönottoon tuotantoympäristössä.       |
| [Tuotantokäyttöön tarkoitetut isännöidyt agentit](./lesson-5-hosted-agents-production/README.md)   | Vie isännöity agentti yritystason tuotantokäyttöön: isännöidyt agentit ja kyvykkyysisännät, oma tallennustila, muisti ja hallinta.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Määritä työkalut kerran ja hallitse niitä keskitetysti: rakenna työkalupakki, käytä sitä agentista yhden MCP-päätepisteen kautta ja versioi työkaluja turvallisesti.       |
| [Moniagenttijärjestelmät ja A2A](./lesson-7-multi-agent-a2a/README.md)   | Koosta agenteista verkotettuja palveluita: tuo agentti käytettäväksi avoimen Agent-to-Agent- (A2A) protokollan kautta ja käytä etäagenttia vertaisagenttina.       |


## 🎒 Muita kursseja

Tiimimme tuottaa muitakin kursseja! Tutustu:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j aloittelijoille](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js aloittelijoille](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain aloittelijoille](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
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
 
### Perusopinnot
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

Tämä projekti toivottaa tervetulleiksi osallistumiset ja ehdotukset. Useimpiin osallistumistapoihin liittyy velvollisuus hyväksyä
Osallistujan lisenssisopimus (CLA) jossa ilmoitat, että sinulla on oikeus myöntää meille oikeudet osallistumiseesi ja että todella myönnät ne
osallistumisesi käyttöön. Lisätietoja on osoitteessa <https://cla.opensource.microsoft.com>.

Kun lähetät pull-pyynnön, CLA-botti selvittää automaattisesti, pitääkö sinun toimittaa
CLA, ja merkitsee pull-pyynnön asianmukaisesti (esimerkiksi tilantarkistuksen tai kommentin avulla). Noudata botin antamia ohjeita
. Tämä tarvitsee tehdä vain kerran kaikissa repositorioissa, joissa CLA on käytössä.

Tässä projektissa noudatetaan [Microsoftin avoimen lähdekoodin käytännesääntöjä](https://opensource.microsoft.com/codeofconduct/).
Lisätietoja on [käytännesääntöjen usein kysytyissä kysymyksissä](https://opensource.microsoft.com/codeofconduct/faq/) tai voit
ottaa yhteyttä osoitteeseen [opencode@microsoft.com](mailto:opencode@microsoft.com) jos sinulla on muita kysymyksiä tai kommentteja.

## Tavaramerkit

Tämä projekti saattaa sisältää projektien, tuotteiden tai palveluiden tavaramerkkejä tai logoja. Microsoftin tavaramerkkien
tai logojen luvalliseen käyttöön sovelletaan
[Microsoftin tavaramerkki- ja brändiohjeita](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Microsoftin tavaramerkkien tai logojen käyttö tämän projektin muokatuissa versioissa ei saa aiheuttaa sekaannusta tai antaa ymmärtää, että Microsoft tukee projektia.
Kolmansien osapuolten tavaramerkkien tai logojen käyttöön sovelletaan kyseisten kolmansien osapuolten käytäntöjä.

## Avun saaminen

Jos jäät jumiin tai sinulla on kysyttävää tekoälysovellusten rakentamisesta, liity:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Jos haluat antaa palautetta tuotteesta tai ilmoittaa rakentamisen aikana ilmenneistä virheistä, käy osoitteessa:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->