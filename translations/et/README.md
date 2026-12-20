# Tehisintellekti agentide loomine nullist tootmiskeskkonnani

![Tehisintellekti agentide loomine nullist tootmiskeskkonnani](../../translated_images/et/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Mitmekeelne tugi

#### Tõlkeid haldab [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[araabia](../ar/README.md) | [bengali](../bn/README.md) | [bulgaaria](../bg/README.md) | [birma (Myanmar)](../my/README.md) | [hiina (lihtsustatud)](../zh-CN/README.md) | [hiina (traditsiooniline, Hongkong)](../zh-HK/README.md) | [hiina (traditsiooniline, Macau)](../zh-MO/README.md) | [hiina (traditsiooniline, Taiwan)](../zh-TW/README.md) | [horvaatia](../hr/README.md) | [tšehhi](../cs/README.md) | [taani](../da/README.md) | [hollandi](../nl/README.md) | [eesti](./README.md) | [soome](../fi/README.md) | [prantsuse](../fr/README.md) | [saksa](../de/README.md) | [kreeka](../el/README.md) | [heebrea](../he/README.md) | [hindi](../hi/README.md) | [ungari](../hu/README.md) | [indoneesia](../id/README.md) | [itaalia](../it/README.md) | [jaapani](../ja/README.md) | [kannada](../kn/README.md) | [khmeeri](../km/README.md) | [korea](../ko/README.md) | [leedu](../lt/README.md) | [malai](../ms/README.md) | [malajalami](../ml/README.md) | [marathi](../mr/README.md) | [nepali](../ne/README.md) | [Nigeeria pidžin](../pcm/README.md) | [norra](../no/README.md) | [pärsia (farsi)](../fa/README.md) | [poola](../pl/README.md) | [portugali (Brasiilia)](../pt-BR/README.md) | [portugali (Portugal)](../pt-PT/README.md) | [pandžabi (gurmukhi)](../pa/README.md) | [rumeenia](../ro/README.md) | [vene](../ru/README.md) | [serbia (kirillitsa)](../sr/README.md) | [slovaki](../sk/README.md) | [sloveeni](../sl/README.md) | [hispaania](../es/README.md) | [suahiili](../sw/README.md) | [rootsi](../sv/README.md) | [tagalogi (filipino)](../tl/README.md) | [tamili](../ta/README.md) | [telugu](../te/README.md) | [tai](../th/README.md) | [türgi](../tr/README.md) | [ukraina](../uk/README.md) | [urdu](../ur/README.md) | [vietnami](../vi/README.md)

> **Eelista kloonimist kohalikku masinasse?**
>
> See hoidla sisaldab tõlkeid enam kui 50 keeles, mis suurendab allalaaditava sisu mahtu märkimisväärselt&#46; Tõlgeteta kloonimiseks kasuta hõredat väljavõtet&#58;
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
> Nii saad kursuse läbimiseks kõik vajaliku ja allalaadimine on palju kiirem&#46;
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursus, mis õpetab tehisintellekti agentide arendamise elutsükli põhialuseid

[![GitHubi litsents](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHubi kaasautorid](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHubi probleemid](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHubi tõmbetaotlused](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Ootame tõmbetaotlusi](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Alustamine

Kursuse õppetundides käsitletakse tehisintellekti agentide loomise ja juurutamise põhialuseid&#46;

Iga õppetund põhineb eelmisel, seega soovitame alustada algusest ja liikuda järjest lõpuni&#46;

Kui soovid tehisintellekti agentide teemade kohta rohkem teada saada, vaata ka kursust [Tehisintellekti agendid algajatele](https://aka.ms/ai-agents-beginners).

### Tutvu teiste õppijatega ja saa vastused oma küsimustele

Kui jääd hätta või sul tekib tehisintellekti agentide loomise kohta küsimusi, liitu meie spetsiaalse Discordi kanaliga serveris [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Vajalikud eeldused

Õppetundides 1 ja 5 keskendutakse disaini&#45; ja tootmisotsustele&#46; Ülejäänud õppetundides on käivitatavad näited&#46; Saad [sellest hoidlast haru teha](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ja luua endale koopia&#46;

Selles kursuses kasutatakse praegu järgmist&#58;

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt, kuhu on juurutatud **GPT&#45;5 seeria** mudel (näiteks `gpt-5.1`)&#46; Ära **kasuta** kasutuselt kõrvaldatud GPT&#45;4o / ega GPT&#45;4&#46;1 mudeleid&#46;
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — logi sisse käsuga `az login` enne mis tahes näite käivitamist
- **Python 3&#46;12 või uuem**

Veendu enne alustamist, et sul oleks neile teenustele juurdepääs&#46;

**Mudeli elutsükkel:** Foundry mudelite kasutuselt kõrvaldamine toimub avaldatud ajakava järgi&#46; 10&#46; detsembri 2026&#46; aasta seisuga märgib Microsoft Learn `gpt-5-codex` (kodeerimisagendi mudeli) kasutamise lõppkuupäevaks **17&#46; märtsi 2027** ning `gpt-5.1` kuupäevaks **13&#46; juuli 2027**; Uuemad GPT&#45;5 ja GPT&#45;6 mudelid on üldiselt saadaval&#46; Enamik tekstipõhiste agentide näiteid loeb juurutuse nime keskkonnamuutujast, näiteks `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` või `MODEL_DEPLOYMENT`; mõned näited nõuavad seda, teised aga kasutavad vaikeväärtust&#46; Uuemale mudelile üleminekuks juuruta see ja muuda näite muutujat või salvestatud agendi konfiguratsiooni&#46; Mõnes manifestis on mudel otse määratud, sealhulgas 8&#46; õppetunnis `azure.yaml`&#46; Enne alustamist vaata [mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) &#46; Iganädalane CI&#45;kontroll annab märku, kui mõni kursusel nimetatud mudel on kasutuselt kõrvaldamisele lähenemas&#46;

### Arenda konteineris

Konteineri arenduskeskkonna [konfiguratsioon](../../.devcontainer/devcontainer.json) kasutab avalikku
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` tõmmist ning sisaldab Python 3&#46;12,
Node&#46;js 22, Azure CLI&#45;d, Azure Developer CLI&#45;d (`azd`), Docker CLI&#45;d ning VS Code&#39;i Pythoni ja Bicepi
laiendusi&#46; See töötab ka GitHub Codespacesis&#46; Eesliide `3-` fikseerib
tõmmise põhiversiooni; `3.12` fikseerib Pythoni kursuse CI&#45;s kasutatavale versioonile&#46;
Konteineri häälestamiseks pole vaja privaatset registrit ega Azure&#39;isse sisse logida&#46;

1. Kohalikuks arenduseks installi Docker Desktop (või mõni muu Dockeriga ühilduv käituskeskkond) ja VS Code&#39;i **Dev Containersi** laiendus ning käivita seejärel Docker&#46;
2. Ava see hoidla VS Code&#39;is ja käivita käsk **Dev Containers: Reopen in Container** käsupaletist või loo hoidla jaoks Codespace&#46;
3. Oota, kuni häälestus installib juurkausta Pythoni nõuded faili `/home/vscode/.venvs/course`põhjal&#46; See valitakse Pythoni ja uute terminalide jaoks automaatselt&#46; Ära aktiveeri hosti operatsioonisüsteemis loodud virtuaalkeskkonda&#46;
4. Loo juurkausta fail `.env` faili [`.env.example`](../../.env.example)põhjal, säilita kõik olemasolevad väärtused ning lisa oma Microsoft Foundry projekti ja mudeli sätted&#46;
5. Logi konteineri terminalis sisse käsuga `az login --use-device-code`&#46; Juurutamist käsitlevate õppetundide jaoks käivita ka `azd auth login --use-device-code`.

Järgi näidete käivitamiseks õppetunni juhiseid&#46; DevUI pordid **8090-8096**, A2A
serveri port **9000**, ja ChatKiti pordid **3000** ning **8001** suunatakse automaatselt edasi&#46;
Konteineri häälestamise ajal agente ei käivitata ega Azure&#39;i ressursse ette valmistata&#46;

4&#46; õppetund vajab täiendavaid taustateenuse, majutatud agendi ja kasutajaliidese sõltuvusi&#46; Järgi selle
[häälestusjuhiseid](./lesson-4-agentdeployment/README.md), kasutades Pythoni komponentide jaoks eraldi
virtuaalkeskkondi, et igaüks kasutaks oma sõltuvusi&#46;
Installi kasutajaliidese paketid käsuga `npm ci`
selle kasutajaliidese kataloogis&#46;

Arenduskonteineri Python 3&#46;12 saab käivitada kursuse näiteid ja ChatKiti&#46; Kuid
majutatud käituskeskkonna enda jaoks kasuta selle Python 3&#46;13 Dockerfile&#39;i või õppetunni `azd` lähtekoodi
juurutust; mõlema käituskeskkonna valik tehakse arenduskonteinerist sõltumatult&#46;

Kui kasutad brauseripõhist GitHub Codespacesi, käivita kasutajaliides sellest kataloogist
ning luba sõnaselgelt selle edastatud hostinimi, käivitades
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Konteiner pääseb ligi hosti Docker&#45;daemonile, et luua 4&#46; õppetunni tõmmiseid&#46; Ava ainult
usaldusväärseid hoidlaid, sest Dockerile juurdepääs annab kontrolli hosti deemoni üle&#46;
Azure&#39;i mandaate hostist konteinerisse ei ühendata; logi pärast konteineri ümberehitamist
uuesti sisse&#46; Olemasolevaid `.env` faile konteineri häälestamise käigus kunagi üle ei kirjutata&#46;

> **💰 Kulud ja koristamine.** Praktilistes õppetundides luuakse tegelikke Azure&#39;i ressursse — Microsoft Foundry
> projekti, mudeli juurutuse, vektorihoidla ning (õppetundides 4–6) majutatud agente ja tööriistakaste&#46;
> Nende olemasolu võib kaasa tuua kulusid&#46; Kui oled õppetunni või kursuse lõpetanud, kustuta
> ressursid, mida sa enam ei vaja&#46; Lihtsaim viis on paigutada kõik eraldi ressursirühma
> ja kustutada kogu rühm, kui oled lõpetanud&#58;
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Samuti saad Foundry portaalist kustutada üksikuid agente, vektorihoidlaid ja tööriistakaste&#46;

> **Märkus mudelite kohta.** Selles kursuses kasutatakse kõigi mudelite teenindamiseks **Microsoft Foundryt**. See **ei**
> kasuta *GitHub Modelsi*, mille kasutamine lõpetati **30&#46; juulil 2026** — Microsoft Foundry on
> ametlik üleminekutee&#46; Kui sul on vanem kood, mis kasutab GitHub Modelsi, suuna see hoopis Foundry
> mudeli juurutusele&#46;

Alusta juhendist [Agendi tüübi valimine](./lesson-1-agent-design/README.md#choosing-an-agent-type)
et võrrelda Foundry viipagente ja majutatud agente, Microsoft Copiloti käitusraamistikku **(&#40;eelvaade&#41;)** Foundrys
ning Microsoft 365 Copiloti agente&#46; Kursus hoiab arendajate sisseelamisagendi loogika
sinu koodis, samal ajal kui Foundry haldab selle majutamist tootmiskeskkonnas&#46;

Koodi erinevuse nägemiseks käivita labor [salvestatud viibaagendi ja hallatud käitusraamistiku kohta](./lesson-2-agent-development/saved-agents/README.md)&#46; Vaikimisi viibaagent tagastab sisseelamise kontrollnimekirja&#46; Käitusraamistiku näide salvestab selle vestluse tööruumi ja loeb selle järgmisel käigul tagasi&#46; Kasuta selle asemel [4&#46; õppetundi](./lesson-4-agentdeployment/README.md) kui soovid, et Foundry käivitaks sinu Pythoni protsessi&#46; Enne mudeli, tööriista või eelvaatekäituskeskkonna valimist vaata [Foundry saadavuse tabelit](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) &#46;

## 🗃️ Õppetunnid

| **Õppetund**         | **Kirjeldus**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentide disain](./lesson-1-agent-design/README.md)       | Tutvustus meie arendajate sisseelamisagendi kasutusjuhtumiga ja tõhusate agentide disainimisega  |
| [Agentide arendamine](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworki kasutades (MAF&#45;i)abil loo uute arendajate sisseelamise toetamiseks spetsialiseeritud agentide komplekt&#46;       |
| [Agentide hindamine](./lesson-3-agent-evals/README.md)  | Uuri Microsoft Foundry abil, kui hästi meie tehisintellekti agendid toimivad ja kuidas neid täiustada&#46; |
| [Agentide juurutamine](./lesson-4-agentdeployment/README.md)   | Vaata Microsoft Foundry majutatud agentide ja OpenAI ChatKiti abil, kuidas tehisintellekti agent tootmiskeskkonda juurutada&#46;       |
| [Tootmiskeskkonna majutatud agendid](./lesson-5-hosted-agents-production/README.md)   | Vii majutatud agent ettevõtte tootmiskeskkonda&#58; majutatud agendid ja võimekushostid, oma salvestusruumi kasutamine, mälu ja juhtimine&#46;       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Määra tööriistad üks kord ja halda neid keskselt: koosta tööriistakast, kasuta seda agendi kaudu ühe MCP-lõpp-punkti abil ning versiooni tööriistu turvaliselt.       |
| [Mitme agendi ja A2A tugi](./lesson-7-multi-agent-a2a/README.md)   | Koosta agentidest võrguteenused: ava agent avatud Agent-to-Agent (A2A) protokolli kaudu ja kasuta kaugagenti partnerina.       |
| [Majutatud agendid sinu enda AKS-is (Eelversioon)](./lesson-8-hosted-agents-on-aks/README.md)   | Käivita majutatud agent enda hallatavas Kubernetes-klastris: kasuta enda AKS-i, ühist käitamismudelit, klastri eelkontrolli ja juurutamise juhendit.       |
| [Agent Optimizer (Eelversioon)](./lesson-9-agent-optimizer/README.md)   | Täiusta agenti hindamisel põhineva tsükli abil: hinda lähtetaset, lase Agent Optimizeril kandidaate pakkuda ning seejärel vaata parim üle ja rakenda.       |
| [Rutiinid (Eelversioon)](./lesson-10-routines/README.md)   | Käivita agent ajakava alusel või sündmuse korral, vaata käitamisajalugu ja kustuta rutiine, et need enam tokeneid ei kulutaks.       |
| [Hääleagendid](./lesson-11-voice-agents/README.md)   | Anna agendile hääl: loo hallatav hääleagent, suhtle sellega Pythonist ilma mikrofonita ning käsitle sündmuste voogu, latentsust ja turvalisust.       |
| [Tootmiskeskkonna seire](./lesson-12-production-monitoring/README.md)   | Halda agenti pärast käivitamist: saada jäljed Application Insightsi, tee nende kohta päringuid KQL-iga ja hinda reaalajas liiklust pideva hindamise abil (eelversioon).       |
| [Agentide CI/CD/Agentide CI/CD](./lesson-13-agent-cicd/README.md)   | Väldi agentide kvaliteedi halvenemist: käivita GitHub Actionsis hindamised ja suitsutestid ning vii testitud versioon tootmiskeskkonda.       |
| [Mälu ja oskused (Eelversioon)](./lesson-14-memory-and-skills/README.md)   | Anna agendile vestlusteülene pikaajaline mälu ja paki korduvkasutatavad, versioonitud oskused, mida saad agentidele lisada.       |


## Näidiste valideerimine

Kursuse [valideerimise töövoog](../../.github/workflows/smoke-test-hosted-agent.yml) käivitub tõmbetaotlustel ja koodihoidlasse saatmisel `main`ning kord nädalas. Iganädalane käivitus tuvastab muudatused väljaspool seda hoidlat, sealhulgas sõltuvustes, uutes azd-i või Foundry laienduste väljalasetes ja teisaldatud dokumentatsioonis. Paketid vajavad installimiseks võrguühendust, kuid **Azure’i kontot, mudeli juurutust, PAT-i ega päris `.env`**.

| Kontroll | Taasesitamine kohalikus keskkonnas |
| --- | --- |
| Pythoni näidiste käitumine ja SDK-ga ühilduvus | Kasuta **eraldi virtuaalkeskkonda** hoidla juurkaustas (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, mis vastab selle käituskeskkonnale)ja `lesson-4-agentdeployment/chatkit-server` (3.12). Käivita kummaski `python -m pip install -r requirements.txt`, `python -m pip check`ning seejärel `python -m unittest discover -v -s tests`. |
| Arenduskonteiner | CI koostab kogu `.devcontainer` konfiguratsiooni, sealhulgas selle funktsioonid ja `postCreateCommand`, seejärel käivitab `python -m pip check` ning juurkausta testikomplekti kui `vscode` kursuse virtuaalkeskkonnas. Kontrollide kordamiseks loo arenduskonteiner VS Code’is või Codespacesis uuesti ja käivita need terminalis. Hoidla lepingu testid nõuavad samuti, et selle Pythoni versioon vastaks kursuse CI-maatriksile. |
| Hoidla lepingud | Osa juurkausta testikomplektist (`tests/test_repository_contracts.py`). See nurjub, kui azd-i määratlus viitab puuduvale sisenemispunktile, Dockerfile’ile või projektikaustale, kasutab dokumenteerimata muutujat või sisaldab testikomplekti, mida CI ei käivita. Samuti otsib see lähtekoodist aegunud mudeleid, pärandkliente ning aktiivseid identifikaatoreid või saladusi. |
| ChatKiti kasutajaliides | Käivita `lesson-4-agentdeployment/chatkit-server/frontend`käsk `npm ci` ja `npm run build` Node.js 22-ga. |
| Juurutuspaketid | CI kompileerib valikulise registri Bicepi, koostab 4. õppetunni majutatud agendi ja 8. õppetunni AKS-agendi Docker-pildid fikseeritud sõltuvuste põhjal ning kontrollib `/readiness` igas. See käivitab `azd ai agent doctor --local-only` iga `azure.yaml` kursuse (majutatud, hallatavasse testkeskkonda ja [AKS-is majutatud](./lesson-8-hosted-agents-on-aks/README.md) täna). Tõmbetaotlused kasutavad fikseeritud azd-i ja laienduste versioone (`.github/azd-extensions.txt`); iganädalane käivitus installib ka uusimad versioonid, kasutades `azd ext install microsoft.foundry`. See ei juuruta agenti. |
| Töövoo süntaks | CI käivitab actionlinti kursuse töövoo ning 13. õppetunni juurutus- ja hindamismallide suhtes. Kohalikult käivita `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumenteeritud azd-i käsud | `python .github/scripts/check_azd_docs.py` kontrollib Markdowni näiteid ja GitHub Actionsi `run:` plokke ning nurjub, kui mõni `azd` käsk, alamkäsk või lipp puudub installitud CLI-st. Käivita see pärast jaotises loetletud laienduste installimist `.github/azd-extensions.txt`; sisselogimist pole vaja. |
| Mudeli elutsükkel | Iganädalase käivituse ajal `python .github/scripts/check_model_lifecycle.py` võrdleb kõiki lähtekoodis nimetatud mudeleid [Learnis avaldatud aegumiskavaga](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). See annab hoiatuse 180 päeva enne aegumist ja nurjub 60 päeva enne seda. |
| Dokumentatsioon ja süntaks | CI kompileerib jälgitavad Pythoni failid ning kontrollib lähte-Markdownis kohalikke teid, ankruid ja avalikke linke. Genereeritud tõlkeid ei muudeta. |

**Mida Azure’i kasutamine nõuab:** kohalikud kontrollid ei saa kindlaks teha, kas mudel on sinu piirkonnas saadaval, kas identiteet pääseb sinu andmetele ligi või kas agent annab kasuliku vastuse. Olemasoleva **olemasoleva** juurutuse suitsutestimiseks käivita **Foundry kursuse valideerimine → Käivita töövoog** jaotises `main`Vali `hosted`, `prompt`või `harness` ning sisesta vastava agendi nimi. Päringu/test kontrollib salvestatud käituskeskkonda, saadab päringu agendipõhise Responses-lõpp-punkti kaudu, nõuab lõpetatud ja mittetühja teksti ning kustutab vestluse. Majutatud keskkonna kontroll kasutab [4. õppetunni suitsutesti juhtumeid](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Kumbki töö ei juuruta agenti.

Määra hoidla muutuja `FOUNDRY_PROJECT_ENDPOINT`ja saladused `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` ning `AZURE_SUBSCRIPTION_ID` GitHubi OIDC-liitidentiteedi jaoks [OIDC-liitidentiteet](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) millel on **Foundry Useri** juurdepääs testprojektile. Mudeli- ja tööriistakutsed võivad olla tasulised. Kasuta kvaliteedi hindamiseks [3. õppetundi](./lesson-3-agent-evals/README.md) ; edukas suitsutest ei ole kvaliteedihinnang.

## 🎒 Muud kursused

Meie tiim koostab ka teisi kursusi! Tutvu:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j algajatele](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js algajatele](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain algajatele](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / agendid
[![AZD algajatele](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI algajatele](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP algajatele](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-agendid algajatele](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatiivse tehisintellekti sari
[![Generatiivne tehisintellekt algajatele](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatiivne tehisintellekt (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatiivne tehisintellekt (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatiivne tehisintellekt (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Põhiõpe
[![Masinõpe algajatele](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Andmeteadus algajatele](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Tehisintellekt algajatele](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Küberturvalisus algajatele](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Veebiarendus algajatele](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Asjade internet algajatele](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-arendus algajatele](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copiloti sari
[![Copilot tehisintellekti abil paarisprogrammeerimiseks](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot C#/.NET-i jaoks](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copiloti seiklus](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Kaasautorlus

See projekt ootab kaastöid ja ettepanekuid. Enamiku kaastööde puhul peate nõustuma
kaasautori litsentsilepinguga (CLA-ga) , mis kinnitab, et teil on õigus anda ja te tegelikult annategi meile
õigused oma kaastöö kasutamiseks. Lisateavet leiate aadressilt <https://cla.opensource.microsoft.com>.

Tõmbetaotluse esitamisel teeb CLA-bot automaatselt kindlaks, kas peate esitama
CLA ja märgib tõmbetaotluse vastavalt (näiteks olekukontrolli või kommentaariga). Järgige lihtsalt
boti antud juhiseid. Seda tuleb teha vaid üks kord kõigis meie CLA-d kasutavates hoidlates.

See projekt järgib [Microsofti avatud lähtekoodi käitumiskoodeksit](https://opensource.microsoft.com/codeofconduct/).
Lisateavet leiate [käitumiskoodeksi korduma kippuvate küsimuste lehelt](https://opensource.microsoft.com/codeofconduct/faq/) või
võtke ühendust [aadressil opencode@microsoft.com](mailto:opencode@microsoft.com) kui teil on lisaküsimusi või kommentaare.

## Kaubamärgid

See projekt võib sisaldada projektide, toodete või teenuste kaubamärke või logosid. Microsofti
kaubamärkide või logode volitatud kasutamine peab järgima
[Microsofti kaubamärgi- ja brändijuhiseid](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Microsofti kaubamärkide või logode kasutamine selle projekti muudetud versioonides ei tohi tekitada segadust ega jätta muljet Microsofti toetusest.
Kolmandate isikute kaubamärkide või logode kasutamisel tuleb järgida nende kolmandate isikute eeskirju.

## Abi saamine

Kui jääd hätta või sul on tehisintellektirakenduste loomise kohta küsimusi, liitu:

[Microsoft Foundry Discordiga](https://discord.gg/Kuaw3ktsu6)

Kui soovid anda toote kohta tagasisidet või teatada probleemidest, külasta:

[![Microsoft Foundry arendajate foorumit](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->