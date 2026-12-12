# Gradnja agentov UI od začetka do produkcije

![Gradnja agentov UI od začetka do produkcije](../../translated_images/sl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Podpora za več jezikov

#### Prevode vzdržuje [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabščina](../ar/README.md) | [Bengalščina](../bn/README.md) | [Bolgarščina](../bg/README.md) | [Burmščina (Mjanmar)](../my/README.md) | [Kitajščina (poenostavljena)](../zh-CN/README.md) | [Kitajščina (tradicionalna, Hongkong)](../zh-HK/README.md) | [Kitajščina (tradicionalna, Macao)](../zh-MO/README.md) | [Kitajščina (tradicionalna, Tajvan)](../zh-TW/README.md) | [Hrvaščina](../hr/README.md) | [Češčina](../cs/README.md) | [Danščina](../da/README.md) | [Nizozemščina](../nl/README.md) | [Estonščina](../et/README.md) | [Finščina](../fi/README.md) | [Francoščina](../fr/README.md) | [Nemščina](../de/README.md) | [Grščina](../el/README.md) | [Hebrejščina](../he/README.md) | [Hindijščina](../hi/README.md) | [Madžarščina](../hu/README.md) | [Indonezijščina](../id/README.md) | [Italijanščina](../it/README.md) | [Japonščina](../ja/README.md) | [Kanadščina](../kn/README.md) | [Kmerščina](../km/README.md) | [Korejščina](../ko/README.md) | [Litovščina](../lt/README.md) | [Malajščina](../ms/README.md) | [Malajalamščina](../ml/README.md) | [Maratščina](../mr/README.md) | [Nepalščina](../ne/README.md) | [Nigerijska pidžinščina](../pcm/README.md) | [Norveščina](../no/README.md) | [Perzijščina (Farsi)](../fa/README.md) | [Poljščina](../pl/README.md) | [Portugalščina (Brazilija)](../pt-BR/README.md) | [Portugalščina (Portugalska)](../pt-PT/README.md) | [Pandžabščina (Gurmukhi)](../pa/README.md) | [Romunščina](../ro/README.md) | [Ruščina](../ru/README.md) | [Srbščina (cirilica)](../sr/README.md) | [Slovaščina](../sk/README.md) | [Slovenščina](./README.md) | [Španščina](../es/README.md) | [Svahilščina](../sw/README.md) | [Švedščina](../sv/README.md) | [Tagaloščina (Filipinščina)](../tl/README.md) | [Tamilščina](../ta/README.md) | [Telugu](../te/README.md) | [Tajščina](../th/README.md) | [Turščina](../tr/README.md) | [Ukrajinščina](../uk/README.md) | [Urdujščina](../ur/README.md) | [Vietnamščina](../vi/README.md)

> **Raje klonirate lokalno?**
>
> To skladišče vsebuje prevode v več kot 50 jezikov, kar znatno poveča velikost prenosa. Če želite klonirati brez prevodov, uporabite redki prevzem:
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
> Tako dobite vse, kar potrebujete za dokončanje tečaja, prenos pa je precej hitrejši.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Tečaj, ki vas uči osnov življenjskega cikla razvoja agentov UI

[![Licenca GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Sodelavci na GitHubu](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Težave na GitHubu](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Zahtevki za združitev na GitHubu](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Prispevki dobrodošli](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Začetek

Ta tečaj vsebuje lekcije o osnovah gradnje in uvajanja agentov UI.

Vsaka lekcija nadgrajuje prejšnjo, zato priporočamo, da začnete na začetku in se prebijete vse do konca.

Če želite izvedeti več o temah, povezanih z agenti UI, si oglejte [tečaj Agenti UI za začetnike](https://aka.ms/ai-agents-beginners).

### Spoznajte druge udeležence in dobite odgovore na svoja vprašanja

Če se vam zatakne ali imate vprašanja o gradnji agentov UI, se pridružite našemu namensko ustvarjenemu kanalu Discord na [Discordu Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Kaj potrebujete

Lekciji 1 in 5 obravnavata odločitve pri načrtovanju in produkciji. Druge lekcije vključujejo vzorce, ki jih lahko zaženete. Lahko [ustvarite razcep tega skladišča](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) in tako ustvarite svojo kopijo.

Ta tečaj trenutno uporablja naslednje:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt z uvedenim modelom **serije GPT-5** modelom (na primer `gpt-5.1`). **Ne** uporabljajte umaknjenih modelov GPT-4o / in GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — prijavite se z ukazom `az login` pred zagonom katerega koli vzorca
- **Python 3.12 ali novejši**

Pred začetkom preverite, ali imate dostop do teh storitev.

**Življenjski cikel modela:** Modeli Foundry se umikajo po objavljenem urniku. Na dan 10. decembra 2026 Microsoft Learn navaja, da se bo model `gpt-5-codex` (agenta za programiranje) umaknil **17. marca 2027** in `gpt-5.1` 13. julija 2027 **Novejša modela GPT-5 in GPT-6 sta splošno dostopna. Večina vzorcev besedilnih agentov prebere ime uvedbe iz spremenljivke okolja, kot je**; ali `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ; nekateri jo zahtevajo, drugi pa imajo privzeto vrednost. Če želite preiti na novejši model, ga uvedite in spremenite spremenljivko vzorca ali shranjeno konfiguracijo agenta. Nekaj manifestov neposredno določa model, tudi manifest lekcije 8: `MODEL_DEPLOYMENT`. Pred začetkom preverite `azure.yaml`urnik umika modelov [. Tedensko preverjanje CI vas opozori, ko se model, naveden v tem tečaju, približuje umiku.](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) pred začetkom. Tedensko preverjanje CI vas opozori, ko se model, naveden v tem tečaju, približuje umiku.

### Razvoj v vsebniku

Konfiguracija [devcontainer](../../.devcontainer/devcontainer.json) zagotavlja Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI ter razširitve za Python in Bicep
za VS Code. Deluje tudi v GitHub Codespaces.

1. Za lokalni razvoj namestite Docker Desktop (ali drugo okolje, združljivo z Dockerjem,) in razširitev VS Code **Dev Containers** , nato zaženite Docker.
2. Odprite to skladišče v VS Code in zaženite **Dev Containers: Reopen in Container** v paleti ukazov ali ustvarite Codespace za skladišče.
3. Počakajte, da namestitev v korenski imenik namesti zahteve za Python `/home/vscode/.venvs/course`, ki je samodejno izbran za Python in nove terminale. Ne aktivirajte navideznega okolja, ustvarjenega v gostiteljskem operacijskem sistemu.
4. Ustvarite korensko datoteko `.env` iz [`.env.example`](../../.env.example), pri čemer ohranite vse obstoječe vrednosti, ter izpolnite nastavitve projekta in modela Microsoft Foundry.
5. V terminalu vsebnika se prijavite z ukazom `az login --use-device-code`. Pri lekcijah o uvajanju zaženite tudi `azd auth login --use-device-code`.

Za zagon vzorcev upoštevajte navodila v lekciji. Vrata DevUI **8090-8096**, vrata A2A
strežnikova vrata **9000**, in vrata ChatKit **3000** ter **8001** so samodejno posredovana.
Med nastavitvijo vsebnika se ne zaženejo nobeni agenti in ne omogoči nobenih virov Azure.

Lekcija 4 vključuje dodatne odvisnosti za zaledni sistem, gostujočega agenta in sprednji sistem. Upoštevajte njena
[navodila za nastavitev](./lesson-4-agentdeployment/README.md), pri čemer uporabite ločena
navidezna okolja za njene komponente Python, tako da vsaka uporablja svoje zahteve.
Namestite pakete sprednjega sistema z ukazom `npm ci`
iz njegovega imenika.

Python 3.12 v razvojnem vsebniku lahko zažene vzorce tečaja in ChatKit. Za
samo gostovano izvajalno okolje uporabite njegovo datoteko Dockerfile za Python 3.13 ali datoteko lekcije `azd` source
za uvedbo; obe izbereta izvajalno okolje neodvisno od razvojnega vsebnika.

Če uporabljate GitHub Codespaces v brskalniku, zaženite sprednji sistem iz tega imenika
in izrecno dovolite njegovo posredovano ime gostitelja, tako da zaženete
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Vsebnik lahko dostopa do gostiteljevega demona Docker za gradnjo slik lekcije 4. Odprite samo
zaupanja vredna skladišča, saj dostop do Dockerja omogoča nadzor nad gostiteljevim demonom.
Poverilnice Azure niso priklopljene iz gostitelja; po ponovni gradnji vsebnika se
znova prijavite vanj. Obstoječe datoteke `.env` se med nastavitvijo vsebnika nikoli ne prepišejo.

> **💰 Stroški in čiščenje.** Pri praktičnih lekcijah se ustvarijo pravi viri Azure — projekt Microsoft Foundry
> , uvedba modela, shramba vektorjev ter (v lekcijah 4–6) gostovani agenti in zbirke orodij.
> Ti viri lahko povzročajo stroške, dokler obstajajo. Ko končate lekcijo ali tečaj, izbrišite
> vire, ki jih ne potrebujete več. Najpreprosteje je, da vse ustvarite v namenski skupini virov
> in jo po končanem delu v celoti izbrišete:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Posamezne agente, shrambe vektorjev in zbirke orodij lahko izbrišete tudi na portalu Foundry.

> **Opomba o modelih.** V tem tečaju so vsi modeli na voljo prek **Microsoft Foundry**. in se **ne**
> uporablja *GitHub Models,*, ki je bil umaknjen **30. julija 2026** — Microsoft Foundry je uradna pot za prehod. Če imate starejšo kodo, ki kliče GitHub Models, jo usmerite na
> uvedeni model Foundry.
> namesto tega.

Začnite z lekcijo [Izbira vrste agenta](./lesson-1-agent-design/README.md#choosing-an-agent-type)
za primerjavo pozivnih in gostovanih agentov Foundry, izvajalnika Microsoft Copilot **(v predogledu)** v
Foundry ter agentov Microsoft 365 Copilot. Tečaj ohranja logiko agenta za uvajanje razvijalcev
v vaši kodi, medtem ko Foundry upravlja njegovo gostovanje v produkciji.

Če si želite ogledati razliko v kodi, zaženite laboratorijsko vajo [s shranjenim pozivnim agentom in upravljanim izvajalnikom](./lesson-2-agent-development/saved-agents/README.md). Privzeti pozivni agent vrne kontrolni seznam za uvajanje. Primer z izvajalnikom ga shrani v delovni prostor pogovora in ga prebere ob naslednjem koraku. Uporabite [lekcijo 4](./lesson-4-agentdeployment/README.md) namesto tega, kadar želite, da Foundry zažene vaš lastni proces Python. Pred izbiro modela, orodja ali izvajalnega okolja v predogledu preverite [tabelo razpoložljivosti Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) .

## 🗃️ Lekcije

| **Lekcija**         | **Opis**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Načrtovanje agenta](./lesson-1-agent-design/README.md)       | Predstavitev primera uporabe agenta »Developer Onboarding« in načrtovanje učinkovitih agentov  |
| [Razvoj agenta](./lesson-2-agent-development/README.md)  | Z uporabo ogrodja Microsoft Agent Framework (MAF)izdelajte skupino specializiranih agentov za pomoč novim razvijalcem pri uvajanju.       |
| [Vrednotenje agentov](./lesson-3-agent-evals/README.md)  | Z Microsoft Foundry ugotovite, kako dobro delujejo naši agenti UI in kako jih izboljšati. |
| [Uvajanje agenta](./lesson-4-agentdeployment/README.md)   | Z gostovanimi agenti Microsoft Foundry in OpenAI ChatKit si oglejte, kako uvesti agenta UI v produkcijo.       |
| [Gostovani agenti za produkcijo](./lesson-5-hosted-agents-production/README.md)   | Pripravite gostovanega agenta za produkcijo v podjetju: gostovani agenti v primerjavi z gostitelji zmogljivosti, lastna shramba, pomnilnik in upravljanje.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Orodja določite enkrat in jih upravljajte centralno: izdelajte zbirko orodij, uporabljajte jo iz agenta prek ene končne točke MCP ter varno upravljajte različice orodij.       |
| [Večagentni sistemi in A2A](./lesson-7-multi-agent-a2a/README.md)   | Sestavljajte agente kot omrežne storitve: izpostavite agenta prek odprtega protokola Agent-to-Agent (A2A) in oddaljenega agenta uporabljajte kot enakovrednega.       |
| [Gostovani agenti v lastnem AKS (Predogled)](./lesson-8-hosted-agents-on-aks/README.md)   | Zaženite gostovanega agenta v gruči Kubernetes, ki jo upravljate: uporabite lasten AKS, skupni model upravljanja, predhodno preverjanje gruče in vodnik za uvedbo.       |
| [Optimizator agentov (Predogled)](./lesson-9-agent-optimizer/README.md)   | Izboljšajte agenta s ciklom, ki ga vodi vrednotenje: ocenite izhodiščno stanje, pustite Optimizatorju agentov predlagati kandidate, nato pa preglejte in uporabite najboljšega.       |
| [Rutine (Predogled)](./lesson-10-routines/README.md)   | Zaženite agenta po urniku ali kot odziv na dogodek, preglejte zgodovino izvajanj in izbrišite rutine, da ne bodo več porabljale žetonov.       |
| [Glasovni agenti](./lesson-11-voice-agents/README.md)   | Omogočite agentu glas: ustvarite upravljanega glasovnega agenta, se z njim pogovarjajte iz Pythona brez mikrofona ter spoznajte tok dogodkov, zakasnitev in varnost.       |
| [Spremljanje produkcije](./lesson-12-production-monitoring/README.md)   | Upravljajte agenta po uvedbi: pošiljajte sledi v Application Insights, poizvedujte po njih z jezikom KQL in ocenjujte promet v živo z neprekinjenim vrednotenjem (predogled).       |
| [CI/CD za agente](./lesson-13-agent-cicd/README.md)   | Preprečite poslabšanje agentov: izvajajte vrednotenja in teste delovanja v storitvi GitHub Actions ter preverjeno različico promovirajte v produkcijo.       |
| [Pomnilnik in veščine (Predogled)](./lesson-14-memory-and-skills/README.md)   | Omogočite agentu dolgoročni pomnilnik med pogovori in pripravite pakete ponovno uporabnih, različiciranih veščin, ki jih lahko pripnete agentom.       |


## Preverjanje vzorcev

Potek dela za preverjanje [tečaja](../../.github/workflows/smoke-test-hosted-agent.yml) se izvaja ob zahtevah za združitev, potiskih v `main`in tedensko. Tedensko izvajanje zazna spremembe zunaj tega repozitorija, vključno z odvisnostmi, novimi izdajami razširitev azd ali Foundry in spremenjeno dokumentacijo. Ta opravila potrebujejo dostop do omrežja za namestitev paketov, vendar ne potrebujejo **računa Azure, uvedbe modela, PAT ali pravega `.env`**.

| Preverjanje | Lokalna ponovitev |
| --- | --- |
| delovanja vzorcev Python in združljivosti SDK | Uporabite **ločeno navidezno okolje** v korenski mapi repozitorija (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, da bo ustrezalo njegovemu izvajalnemu okolju), in `lesson-4-agentdeployment/chatkit-server` (3.12). V vsakem zaženite `python -m pip install -r requirements.txt`, `python -m pip check`, nato pa `python -m unittest discover -v -s tests`. |
| Pogodbe repozitorija | Del korenskega nabora (`tests/test_repository_contracts.py`). Izvajanje spodleti, če definicija azd kaže na manjkajočo vstopno točko, datoteko Dockerfile ali mapo projekta, bere nedokumentirano spremenljivko ali vsebuje zbirko testov, ki je CI ne zažene. Pregleda tudi izvorno kodo in išče zastarele modele, podedovane odjemalce ter aktivne identifikatorje ali skrivnosti. |
| Zaledni del ChatKit | V imeniku `lesson-4-agentdeployment/chatkit-server/frontend`zaženite `npm ci` in `npm run build` z Node.js 22. |
| Pakiranje uvedbe | CI prevede izbirni Bicep registra, izdela slike Docker za gostovanega agenta iz lekcije 4 in agenta AKS iz lekcije 8 na podlagi pripetih zahtev ter preveri `/readiness` pri vsakem. Zažene `azd ai agent doctor --local-only` z nedosegljivo testno končno točko pri vsakem `azure.yaml` v tečaju (gostovani, upravljani testni okvir in [gostovani v AKS](./lesson-8-hosted-agents-on-aks/README.md) trenutno). Zahteve za združitev uporabljajo pripete različice azd in razširitev (`.github/azd-extensions.txt`); tedensko izvajanje namesti tudi najnovejše različice z `azd ext install microsoft.foundry`. Agenta ne uvede. |
| Sintaksa poteka dela | CI zažene actionlint za potek dela tečaja ter predloge za uvedbo in vrednotenje iz lekcije 13. Lokalno zaženite `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentirani ukazi azd | `python .github/scripts/check_azd_docs.py` preveri primere v Markdownu in bloke GitHub Actions ter spodleti, če `run:` ukaz, podukaz ali zastavica `azd` ni na voljo v nameščenem vmesniku CLI. Zaženite ga po namestitvi razširitev, navedenih v `.github/azd-extensions.txt`; prijava ni potrebna. |
| Življenjski cikel modela | Pri tedenskem izvajanju `python .github/scripts/check_model_lifecycle.py` primerja vsak model, naveden v izvornih datotekah, z [urnikom upokojitve v Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Opozori 180 dni pred upokojitvijo, 60 dni pred njo pa izvajanje spodleti. |
| Dokumentacija in sintaksa | CI prevede sledene datoteke Python ter v izvornih datotekah Markdown preveri lokalne poti, sidra in javne povezave. Ustvarjeni prevodi se ne urejajo. |

**Kaj zahteva Azure:** Lokalna preverjanja ne morejo ugotoviti, ali je model na voljo v vaši regiji, ali lahko identiteta bere vaše podatke oziroma ali agent poda uporaben odgovor. Če želite preveriti delovanje **obstoječe** uvedbe, zaženite **Foundry course validation → Run workflow** na `main`. Izberite `hosted`, `prompt`, ali `harness` in navedite ustrezno ime agenta. Preverjanje poziva/v testnem okviru preveri shranjeno izvajalno okolje, pošlje poziv prek končne točke Responses, vezane na agenta, zahteva neprazno besedilo s stanjem completed in počisti njegov pogovor. Preverjanje gostovanega agenta uporablja [primere za preverjanje delovanja iz lekcije 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nobeno od opravil ne uvede agenta.

Konfigurirajte spremenljivko repozitorija `FOUNDRY_PROJECT_ENDPOINT`, skrivnosti pa `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` in `AZURE_SUBSCRIPTION_ID` za [identiteto GitHub, federirano prek OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) z dostopom **Foundry User** do testnega projekta. Klici modelov in orodij lahko povzročijo stroške. Za [lekcijo 3](./lesson-3-agent-evals/README.md) za ocenjevanje kakovosti; uspešen preskus delovanja ne pomeni ocene kakovosti.

## 🎒 Drugi tečaji

Naša ekipa pripravlja tudi druge tečaje! Oglejte si:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j za začetnike](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js za začetnike](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain za začetnike](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenti
[![AZD za začetnike](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI za začetnike](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP za začetnike](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI agenti za začetnike](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o generativni UI
[![Generativna UI za začetnike](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativna UI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativna UI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativna UI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Temeljno učenje
[![Strojno učenje za začetnike](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Podatkovna znanost za začetnike](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![UI za začetnike](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibernetska varnost za začetnike](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Spletni razvoj za začetnike](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Internet stvari za začetnike](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Razvoj XR za začetnike](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o Copilotu
[![Copilot za programiranje v paru z UI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot za C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Pustolovščina s Copilotom](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Prispevanje

Ta projekt sprejema prispevke in predloge. Za večino prispevkov se morate strinjati z
pogodbo o licenciranju prispevkov ((CLA),) s katero izjavljate, da imate pravico, da nam podelite, in nam dejansko podeljujete
pravice za uporabo svojega prispevka. Podrobnosti so na voljo na <https://cla.opensource.microsoft.com>.

Ko pošljete zahtevo za združitev, bo bot CLA samodejno ugotovil, ali morate predložiti
CLA, in ustrezno označil zahtevo za združitev ((npr. s preverjanjem stanja ali komentarjem)). Preprosto sledite navodilom,
ki jih poda bot. To boste morali storiti samo enkrat za vse repozitorije, ki uporabljajo naš CLA.

Ta projekt je sprejel [Microsoftov kodeks ravnanja za odprto kodo](https://opensource.microsoft.com/codeofconduct/).
Več informacij najdete v [pogostih vprašanjih o kodeksu ravnanja](https://opensource.microsoft.com/codeofconduct/faq/) ali
pa se obrnite na [opencode@microsoft.com](mailto:opencode@microsoft.com) z dodatnimi vprašanji ali komentarji.

## Blagovne znamke

Ta projekt lahko vsebuje blagovne znamke ali logotipe projektov, izdelkov ali storitev. Pooblaščena uporaba Microsoftovih
blagovnih znamk ali logotipov je predmet določil in mora biti skladna z
[Microsoftovimi smernicami za blagovne znamke in identiteto](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Uporaba Microsoftovih blagovnih znamk ali logotipov v spremenjenih različicah tega projekta ne sme povzročati zmede ali namigovati na Microsoftovo sponzorstvo.
Za uporabo blagovnih znamk ali logotipov tretjih oseb veljajo njihove politike.

## Pomoč

Če se zatakne ali imate vprašanja o razvoju aplikacij UI, se pridružite:

[strežniku Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Če želite podati povratne informacije o izdelku ali prijaviti napake med razvojem, obiščite:

[![forum za razvijalce Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->