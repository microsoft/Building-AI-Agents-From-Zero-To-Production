# DI agentų kūrimas nuo nulio iki gamybinės aplinkos

![DI agentų kūrimas nuo nulio iki gamybinės aplinkos](../../translated_images/lt/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Palaikomos kelios kalbos

#### Vertimai prižiūrimi naudojant [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabų](../ar/README.md) | [Bengalų](../bn/README.md) | [Bulgarų](../bg/README.md) | [Birmiečių (Mianmaro)](../my/README.md) | [Kinų (supaprastintoji)](../zh-CN/README.md) | [Kinų (tradicinė, Honkongas)](../zh-HK/README.md) | [Kinų (tradicinė, Makao)](../zh-MO/README.md) | [Kinų (tradicinė, Taivanas)](../zh-TW/README.md) | [Kroatų](../hr/README.md) | [Čekų](../cs/README.md) | [Danų](../da/README.md) | [Olandų](../nl/README.md) | [Estų](../et/README.md) | [Suomių](../fi/README.md) | [Prancūzų](../fr/README.md) | [Vokiečių](../de/README.md) | [Graikų](../el/README.md) | [Hebrajų](../he/README.md) | [Hindi](../hi/README.md) | [Vengrų](../hu/README.md) | [Indoneziečių](../id/README.md) | [Italų](../it/README.md) | [Japonų](../ja/README.md) | [Kanadų](../kn/README.md) | [Khmerų](../km/README.md) | [Korėjiečių](../ko/README.md) | [Lietuvių](./README.md) | [Malajų](../ms/README.md) | [Malajalių](../ml/README.md) | [Marathų](../mr/README.md) | [Nepalų](../ne/README.md) | [Nigerijos pidžinų](../pcm/README.md) | [Norvegų](../no/README.md) | [Persų (farsi)](../fa/README.md) | [Lenkų](../pl/README.md) | [Portugalų (Brazilija)](../pt-BR/README.md) | [Portugalų (Portugalija)](../pt-PT/README.md) | [Pandžabų (gurmukhi)](../pa/README.md) | [Rumunų](../ro/README.md) | [Rusų](../ru/README.md) | [Serbų (kirilica)](../sr/README.md) | [Slovakų](../sk/README.md) | [Slovėnų](../sl/README.md) | [Ispanų](../es/README.md) | [Svahilių](../sw/README.md) | [Švedų](../sv/README.md) | [Tagalų (filipiniečių)](../tl/README.md) | [Tamilų](../ta/README.md) | [Telugų](../te/README.md) | [Tajų](../th/README.md) | [Turkų](../tr/README.md) | [Ukrainiečių](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamiečių](../vi/README.md)

> **Norite klonuoti vietoje?**
>
> Šioje saugykloje yra daugiau nei 50 vertimų į įvairias kalbas, todėl atsisiunčiamų duomenų dydis gerokai padidėja. Norėdami klonuoti be vertimų, naudokite dalinį išsiregistravimą:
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
> Taip gausite viską, ko reikia kursui užbaigti, ir atsisiuntimas bus daug spartesnis.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursas apie DI agentų kūrimo ciklo pagrindus

[![GitHub licencija](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub bendradarbiai](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub problemos](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub užklausos įtraukti pakeitimus](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Kviečiame teikti užklausas įtraukti pakeitimus](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Pradžia

Šiame kurse pateikiamos pamokos apie DI agentų kūrimo ir diegimo pagrindus.

Kiekviena pamoka remiasi ankstesne, todėl rekomenduojame pradėti nuo pradžių ir nuosekliai pereiti visą kursą.

Jei norite daugiau sužinoti apie DI agentų temas, peržiūrėkite [DI agentai pradedantiesiems kursą](https://aka.ms/ai-agents-beginners).

### Susipažinkite su kitais besimokančiaisiais ir gaukite atsakymus į klausimus

Jei užstrigote arba turite klausimų apie DI agentų kūrimą, prisijunkite prie specialaus Discord kanalo [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Ko jums reikės

Kiekvienoje pamokoje yra kodo pavyzdys, kurį galite paleisti vietoje. Galite [išsišakoti šią saugyklą](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ir susikurti savo kopiją.

Šiame kurse šiuo metu naudojama:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — projektas su įdiegtu **GPT-5 serijos** modeliu (pavyzdžiui, `gpt-5.1`). **Nenaudokite** nebepalaikomų GPT-4o / GPT-4.1 modelių.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — prieš paleisdami bet kurį pavyzdį prisijunkite naudodami `az login`
- **Python 3.12 arba naujesnė versija**

Prieš pradėdami įsitikinkite, kad turite prieigą prie šių paslaugų.

> **💰 Išlaidos ir išteklių išvalymas.** Praktinių užsiėmimų metu sukuriami tikri Azure ištekliai — Microsoft Foundry
> projektas, modelio diegimas, vektorių saugykla ir (4–6 pamokose) nuomojami agentai bei įrankių rinkiniai.
> Kol jie veikia, gali būti patiriama išlaidų. Baigę pamoką ar kursą, panaikinkite išteklius,
> kurių jums nebereikia. Paprasčiausia viską sudėti į atskirą išteklių grupę ir, baigus darbą,
> panaikinti visą grupę:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Taip pat galite atskirai panaikinti agentus, vektorių saugyklas ir įrankių rinkinius Foundry portale.

> **Pastaba apie modelius.** Šiame kurse visi modeliai pasiekiami per **Microsoft Foundry**. Nenaudojami
> *GitHub Models*, kurių palaikymas nutraukiamas **2026 m. liepos 30 d.** — oficialus perėjimo kelias yra Microsoft Foundry.
> Jei turite senesnio kodo, kuris naudoja GitHub Models, vietoj jų nurodykite Foundry
> modelio diegimą.

Daugiau modelių prieglobos ir paslaugų galimybių netrukus. 

## 🗃️ Pamokos

| **Pamoka**         | **Aprašymas**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentų projektavimas](./lesson-1-agent-design/README.md)       | Įvadas į mūsų naudojimo atvejį „Kūrėjų įvedimas į darbą“ ir veiksmingų agentų projektavimą  |
| [Agentų kūrimas](./lesson-2-agent-development/README.md)  | Naudodami Microsoft Agent Framework (MAF), sukurkite specializuotų agentų rinkinį, padedantį naujiems kūrėjams įsilieti į darbą.       |
| [Agentų vertinimas](./lesson-3-agent-evals/README.md)  | Naudodami Microsoft Foundry išsiaiškinkite, kaip veikia mūsų DI agentai ir kaip juos patobulinti. |
| [Agentų diegimas](./lesson-4-agentdeployment/README.md)   | Naudodami Microsoft Foundry nuomojamus agentus ir OpenAI ChatKit, sužinokite, kaip įdiegti DI agentą gamybinėje aplinkoje.       |
| [Gamybinės aplinkos nuomojami agentai](./lesson-5-hosted-agents-production/README.md)   | Perkelkite nuomojamą agentą į įmonės gamybinę aplinką: nuomojami agentai ir galimybių prieglobos, nuosava saugykla, atmintis ir valdymas.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Apibrėžkite įrankius vieną kartą ir valdykite juos centralizuotai: sukurkite įrankių rinkinį, naudokite jį iš agento per vieną MCP galinį punktą ir saugiai versijuokite įrankius.       |
| [Keli agentai ir A2A](./lesson-7-multi-agent-a2a/README.md)   | Kurkite agentus kaip tinkle veikiančias paslaugas: teikite agentą naudodami atvirą Agent-to-Agent (A2A) protokolą ir naudokite nuotolinį agentą kaip lygiavertį.       |


## 🎒 Kiti kursai

Mūsų komanda rengia ir kitus kursus! Peržiūrėkite:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j pradedantiesiems](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js pradedantiesiems](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain pradedantiesiems](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / agentai
[![AZD pradedantiesiems](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI pradedantiesiems](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pradedantiesiems](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![DI agentai pradedantiesiems](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatyvinio DI serija
[![Generatyvinis DI pradedantiesiems](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatyvinis DI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatyvinis DI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatyvinis DI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Pagrindinės mokymosi sritys
[![Mašininis mokymasis pradedantiesiems](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Duomenų mokslas pradedantiesiems](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![DI pradedantiesiems](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibernetinis saugumas pradedantiesiems](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Žiniatinklio kūrimas pradedantiesiems](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Daiktų internetas pradedantiesiems](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR kūrimas pradedantiesiems](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot serija
[![Copilot poriniam programavimui naudojant DI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot, skirtas C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Nuotykiai su Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Prisidėjimas

Šis projektas laukia jūsų pasiūlymų ir indėlio. Norint prisidėti, dažniausiai reikia sutikti su
Bendraautorių licencijos sutartimi (CLA), kurioje patvirtinama, kad turite teisę suteikti ir iš tiesų suteikiate mums
teises naudoti jūsų indėlį. Daugiau informacijos rasite adresu <https://cla.opensource.microsoft.com>.

Kai pateiksite užklausą įtraukti pakeitimus, CLA robotas automatiškai nustatys, ar turite pateikti
CLA, ir atitinkamai pažymės užklausą (pvz., būsenos patikra, komentaras). Tiesiog vykdykite roboto
pateiktas instrukcijas. Tai reikės atlikti tik vieną kartą visose saugyklose, kuriose naudojama mūsų CLA.

Šiame projekte taikomas [Microsoft atvirojo kodo elgesio kodeksas](https://opensource.microsoft.com/codeofconduct/).
Daugiau informacijos rasite [elgesio kodekso DUK](https://opensource.microsoft.com/codeofconduct/faq/) arba
susisiekite adresu [opencode@microsoft.com](mailto:opencode@microsoft.com), jei turite papildomų klausimų ar pastabų.

## Prekių ženklai

Šiame projekte gali būti projektų, produktų ar paslaugų prekių ženklų arba logotipų. Įgaliotas Microsoft
prekių ženklų ar logotipų naudojimas turi atitikti
[Microsoft prekių ženklų ir prekės ženklo gaires](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Microsoft prekių ženklų ar logotipų naudojimas modifikuotose šio projekto versijose neturi klaidinti ar sudaryti įspūdžio, kad projektą remia Microsoft.
Bet koks trečiųjų šalių prekių ženklų ar logotipų naudojimas reglamentuojamas tų trečiųjų šalių politikos.

## Pagalbos gavimas

Jei įstrigote arba turite klausimų apie DI programų kūrimą, prisijunkite:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Jei turite atsiliepimų apie produktą arba kurdami susidūrėte su klaidomis, apsilankykite:

[![Microsoft Foundry kūrėjų forumas](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->