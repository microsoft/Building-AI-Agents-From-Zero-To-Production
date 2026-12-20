# Gradnja agentov UI od začetka do produkcije

![Gradnja agentov UI od začetka do produkcije](../../translated_images/sl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Podpora za več jezikov

#### Prevode vzdržuje [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabščina](../ar/README.md) | [Bengalščina](../bn/README.md) | [Bolgarščina](../bg/README.md) | [Burmanščina (Mjanmar)](../my/README.md) | [Kitajščina (poenostavljena)](../zh-CN/README.md) | [Kitajščina (tradicionalna, Hongkong)](../zh-HK/README.md) | [Kitajščina (tradicionalna, Makav)](../zh-MO/README.md) | [Kitajščina (tradicionalna, Tajvan)](../zh-TW/README.md) | [Hrvaščina](../hr/README.md) | [Češčina](../cs/README.md) | [Danščina](../da/README.md) | [Nizozemščina](../nl/README.md) | [Estonščina](../et/README.md) | [Finščina](../fi/README.md) | [Francoščina](../fr/README.md) | [Nemščina](../de/README.md) | [Grščina](../el/README.md) | [Hebrejščina](../he/README.md) | [Hindijščina](../hi/README.md) | [Madžarščina](../hu/README.md) | [Indonezijščina](../id/README.md) | [Italijanščina](../it/README.md) | [Japonščina](../ja/README.md) | [Kanada](../kn/README.md) | [Kmerščina](../km/README.md) | [Korejščina](../ko/README.md) | [Litovščina](../lt/README.md) | [Malajščina](../ms/README.md) | [Malajalščina](../ml/README.md) | [Maratščina](../mr/README.md) | [Nepalščina](../ne/README.md) | [Nigerijska pidžinščina](../pcm/README.md) | [Norveščina](../no/README.md) | [Perzijščina (farsi)](../fa/README.md) | [Poljščina](../pl/README.md) | [Portugalščina (Brazilija)](../pt-BR/README.md) | [Portugalščina (Portugalska)](../pt-PT/README.md) | [Pandžabščina (gurmukhijska pisava)](../pa/README.md) | [Romunščina](../ro/README.md) | [Ruščina](../ru/README.md) | [Srbščina (cirilica)](../sr/README.md) | [Slovaščina](../sk/README.md) | [Slovenščina](./README.md) | [Španščina](../es/README.md) | [Svahilščina](../sw/README.md) | [Švedščina](../sv/README.md) | [Tagalogščina (filipinščina)](../tl/README.md) | [Tamilščina](../ta/README.md) | [Telugu](../te/README.md) | [Tajščina](../th/README.md) | [Turščina](../tr/README.md) | [Ukrajinščina](../uk/README.md) | [Urdujščina](../ur/README.md) | [Vietnamščina](../vi/README.md)

> **Raje klonirate lokalno?**
>
> To skladišče vsebuje prevode v več kot 50 jezikov, kar znatno poveča velikost prenosa. Če želite klonirati brez prevodov, uporabite delno odjavo:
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
> Tako boste dobili vse, kar potrebujete za dokončanje tečaja, prenos pa bo precej hitrejši.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Tečaj o osnovah življenjskega cikla razvoja agentov UI

[![Licenca GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Sodelavci GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Težave GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Zahteve za združitev GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Prispevki dobrodošli](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Začetek

Ta tečaj vključuje lekcije o osnovah gradnje in uvajanja agentov UI.

Vsaka lekcija nadgrajuje prejšnjo, zato priporočamo, da začnete na začetku in se postopoma prebijete do konca.

Če želite izvedeti več o temah, povezanih z agenti UI, si oglejte [tečaj Agenti UI za začetnike](https://aka.ms/ai-agents-beginners).

### Spoznajte druge udeležence in dobite odgovore na vprašanja

Če se vam zatakne ali imate vprašanja o gradnji agentov UI, se pridružite našemu namenskem kanalu Discord v skupnosti [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Kaj potrebujete

Lekciji 1 in 5 se osredotočata na odločitve pri načrtovanju in produkciji. Druge lekcije vključujejo vzorce, ki jih lahko zaženete. Lahko [razcepate to skladišče](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) in ustvarite svojo kopijo.

Ta tečaj trenutno uporablja naslednje:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt z uvedenim modelom **serije GPT-5** model (na primer `gpt-5.1`). **Ne** uporabljajte zastarelih modelov GPT-4o / in GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — pred zagonom vzorcev se vpišite z ukazom `az login` pred zagonom vzorcev
- **Python 3.12 ali novejši**

Pred začetkom se prepričajte, da imate dostop do teh storitev.

**Življenjski cikel modela:** Modeli Foundry se umikajo po objavljenem urniku. Microsoft Learn je 10. decembra 2026 navedel, da se model `gpt-5-codex` (agenta za kodiranje) umika **17. marca 2027** in `gpt-5.1` 13. julija 2027 **novejši modeli GPT-5 in GPT-6 so splošno dostopni. Večina vzorcev besedilnih agentov prebere ime uvedbe iz okoljske spremenljivke, kot je**; ali `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ; nekateri jo zahtevajo, drugi pa uporabijo privzeto vrednost. Če želite preiti na novejši model, ga uvedite in spremenite spremenljivko v vzorcu ali shranjeno konfiguracijo agenta. Nekaj manifestov določa model neposredno, med drugim manifest za lekcijo 8 `MODEL_DEPLOYMENT`. Pred začetkom preverite `azure.yaml`urnik umika modelov [urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Tedensko preverjanje CI opozori, ko se model, naveden v tem tečaju, približuje umiku.

### Razvoj v vsebniku

Konfiguracija [devcontainer](../../.devcontainer/devcontainer.json) uporablja javno
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` sliko in vključuje Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI ter razširitvi Python in Bicep
za VS Code. Deluje tudi v GitHub Codespaces. Predpona `3-` določa glavno različico
slike; `3.12` določa različico Pythona, ki jo uporablja CI tečaja.
Za nastavitev vsebnika ne potrebujete zasebnega registra ali vpisa v Azure.

1. Za lokalni razvoj namestite Docker Desktop (ali drugo izvajalno okolje, združljivo z Dockerjem,) in razširitev VS Code **Dev Containers** , nato zaženite Docker.
2. Odprite to skladišče v VS Code in zaženite ukaz **Dev Containers: Reopen in Container** v ukazni paleti ali ustvarite Codespace za skladišče.
3. Počakajte, da se med nastavitvijo namestijo korenske zahteve za Python v `/home/vscode/.venvs/course`, ki se samodejno izbere za Python in nove terminale. Ne aktivirajte navideznega okolja, ustvarjenega v gostiteljskem operacijskem sistemu.
4. V korenski mapi ustvarite datoteko `.env` iz [`.env.example`](../../.env.example), pri tem ohranite vse obstoječe vrednosti ter izpolnite nastavitve projekta in modela Microsoft Foundry.
5. V terminalu vsebnika se vpišite z ukazom `az login --use-device-code`. Za lekcije o uvajanju zaženite tudi `azd auth login --use-device-code`.

Upoštevajte navodila v lekciji za zagon vzorcev. Vrata DevUI **8090-8096**, in vrata strežnika A2A
vrata strežnika **9000**, ter vrata ChatKit **3000** in **8001** so samodejno posredovana.
Med nastavitvijo vsebnika se agenti ne zaženejo in viri Azure niso omogočeni.

Lekcija 4 vključuje dodatne odvisnosti za zaledje, gostovane agente in sprednji del. Upoštevajte njena
[navodila za nastavitev](./lesson-4-agentdeployment/README.md), za njene komponente Python pa uporabite ločena
navidezna okolja, tako da vsako uporablja svoje zahteve.
Pakete za sprednji del namestite z ukazom `npm ci`
iz njegove mape.

Python 3.12 v vsebniku za razvoj lahko izvaja vzorce tečaja in ChatKit. Za
samo gostovano izvajalno okolje uporabite njegovo datoteko Dockerfile za Python 3.13 ali lekcijo `azd` izvorne kode
za uvajanje; v obeh primerih je izvajalno okolje izbrano neodvisno od razvojnega vsebnika.

Če uporabljate GitHub Codespaces v brskalniku, zaženite sprednji del iz te mape
in izrecno dovolite njegovo posredovano ime gostitelja tako, da zaženete
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Razvojni vsebnik lahko dostopa do gostiteljskega demona Docker za izdelavo slik lekcije 4. Odprite samo
zaupanja vredna skladišča, saj dostop do Dockerja omogoča nadzor nad gostiteljskim demonom.
Poverilnice za Azure niso priklopljene iz gostitelja; po ponovni gradnji vsebnika se znova
vpišite vanj. Obstoječe datoteke `.env` se med nastavitvijo vsebnika nikoli ne prepišejo.

> **💰 Stroški in čiščenje.** Pri praktičnih lekcijah se ustvarijo pravi viri Azure — projekt Microsoft Foundry,
> uvedba modela, vektorska shramba ter (v lekcijah 4–6) gostovani agenti in zbirke orodij.
> Dokler obstajajo, lahko povzročajo stroške. Ko končate lekcijo ali tečaj, izbrišite
> vire, ki jih ne potrebujete več. Najpreprosteje je vse umestiti v namensko skupino virov
> in po koncu izbrisati celotno skupino:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Posamezne agente, vektorske shrambe in zbirke orodij lahko izbrišete tudi na portalu Foundry.

> **Opomba o modelih.** Vsi modeli v tem tečaju so na voljo prek **Microsoft Foundry**. Tečaj **ne**
> uporablja *GitHub Models,*, ki je bil ukinjen **30. julija 2026** — Microsoft Foundry je uradna pot za prehod. Če imate starejšo kodo, ki uporablja GitHub Models, jo usmerite na uvedeni model Foundry
> namesto tega.
> Začnite z lekcijo

Izbira vrste agenta [Izbira vrste agenta](./lesson-1-agent-design/README.md#choosing-an-agent-type)
za primerjavo pozivnih in gostovanih agentov Foundry, predoglednega **(okolja)** Microsoft Copilot
v Foundry ter agentov Microsoft 365 Copilot. Logika agenta Developer Onboarding ostane v vaši kodi, medtem ko Foundry upravlja njegovo gostovanje v produkciji.
Če si želite ogledati razliko v kodi, zaženite laboratorijsko vajo za

shranjenega pozivnega agenta in upravljano okolje [. Privzeti pozivni agent vrne kontrolni seznam za uvajanje. Primer z upravljanim okoljem ga shrani v delovni prostor pogovora in ga prebere v naslednjem krogu. Uporabite](./lesson-2-agent-development/saved-agents/README.md)namesto tega lekcijo 4 [Lekcija 4](./lesson-4-agentdeployment/README.md) ko želite, da Foundry zažene vaš proces Python. Pred izbiro modela, orodja ali izvajalnega okolja v predogledni različici preverite [tabelo razpoložljivosti Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) preden izberete model, orodje ali izvajalno okolje v predogledni različici.

## 🗃️ Lekcije

| **Lekcija**         | **Opis**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Načrtovanje agenta](./lesson-1-agent-design/README.md)       | Uvod v naš primer uporabe agenta »Developer Onboarding« in načrtovanje učinkovitih agentov  |
| [Razvoj agenta](./lesson-2-agent-development/README.md)  | Z uporabo ogrodja Microsoft Agent Framework (MAF), sestavite skupino specializiranih agentov, ki bodo novim razvijalcem pomagali pri uvajanju.       |
| [Ocenjevanje agentov](./lesson-3-agent-evals/README.md)  | Z uporabo Microsoft Foundry ugotovite, kako uspešni so naši agenti UI in kako jih lahko izboljšamo. |
| [Uvajanje agenta](./lesson-4-agentdeployment/README.md)   | Z uporabo gostovanih agentov Microsoft Foundry in OpenAI ChatKit si oglejte, kako uvesti agenta UI v produkcijo.       |
| [Gostovani agenti v produkciji](./lesson-5-hosted-agents-production/README.md)   | Pripravite gostovanega agenta za uporabo v podjetju: gostovani agenti v primerjavi z gostitelji zmogljivosti, lastna shramba, pomnilnik in upravljanje.       |
| [Microsoftova zbirka orodij](./lesson-6-toolbox/README.md)   | Orodja določite enkrat in jih upravljajte centralno: sestavite zbirko orodij, uporabljajte jo iz agenta prek ene končne točke MCP in varno upravljajte različice orodij.       |
| [Več agentov in A2A](./lesson-7-multi-agent-a2a/README.md)   | Sestavljajte agente kot omrežne storitve: izpostavite agenta prek odprtega protokola Agent-to-Agent (A2A) in oddaljenega agenta uporabljajte kot enakovrednega partnerja.       |
| [Gostovani agenti v vašem sistemu AKS (Predogled)](./lesson-8-hosted-agents-on-aks/README.md)   | Zaženite gostovanega agenta v gruči Kubernetes, ki jo upravljate sami: uporabite svoj AKS, skupni operativni model, predhodno preverjanje gruče in vodič za uvajanje.       |
| [Optimizator agentov (Predogled)](./lesson-9-agent-optimizer/README.md)   | Izboljšajte agenta z zanko, ki temelji na vrednotenju: ocenite izhodiščno stanje, pustite, da Optimizator agentov predlaga možnosti, nato pa preglejte in uporabite najboljšo.       |
| [Rutine (Predogled)](./lesson-10-routines/README.md)   | Zaženite agenta po urniku ali kot odziv na dogodek, preglejte zgodovino izvajanj in izbrišite rutine, da ne bodo več porabljale žetonov.       |
| [Glasovni agenti](./lesson-11-voice-agents/README.md)   | Agentu dajte glas: ustvarite upravljanega glasovnega agenta, se z njim pogovarjajte iz Pythona brez mikrofona ter spoznajte potek dogodkov, zakasnitev in varnost.       |
| [Spremljanje produkcije](./lesson-12-production-monitoring/README.md)   | Upravljajte agenta po uvedbi: pošiljajte sledi v Application Insights, poizvedujte po njih z jezikom KQL in ocenjujte promet v živo z neprekinjenim vrednotenjem (predogled).       |
| [CI/CD za agente](./lesson-13-agent-cicd/README.md)   | Preprečite poslabšanje agentov: izvajajte vrednotenja in preskuse delovanja v GitHub Actions ter preizkušeno različico uvedite v produkcijo.       |
| [Pomnilnik in veščine (Predogled)](./lesson-14-memory-and-skills/README.md)   | Agentu zagotovite dolgoročni pomnilnik med pogovori ter pripravite ponovno uporabne veščine z različicami, ki jih lahko dodate agentom.       |


## Preverjanje vzorcev

Potek dela za preverjanje [tečaja](../../.github/workflows/smoke-test-hosted-agent.yml) se izvaja ob zahtevah za združitev sprememb, ob potiskih v `main`, in tedensko. Tedensko izvajanje zazna spremembe zunaj tega skladišča, vključno z odvisnostmi, novimi izdajami razširitev azd ali Foundry ter spremembami dokumentacije. Ta opravila potrebujejo omrežni dostop za namestitev paketov, vendar **ne potrebujejo računa Azure, uvedbe modela, PAT ali pravega `.env`**.

| Preverjanje | Lokalno ponovite |
| --- | --- |
| delovanje vzorcev Python in združljivost SDK-ja | Uporabite **ločeno navidezno okolje** v korenski mapi skladišča (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, ki ustreza njegovemu izvajalnemu okolju), in `lesson-4-agentdeployment/chatkit-server` (3.12). V vsakem zaženite `python -m pip install -r requirements.txt`, `python -m pip check`, nato pa `python -m unittest discover -v -s tests`. |
| Razvojno okolje v vsebniku | CI zgradi celotno `.devcontainer` konfiguracijo, vključno z njenimi funkcijami in `postCreateCommand`, nato pa zažene `python -m pip check` in korodni nabor testov kot `vscode` v navideznem okolju tečaja. Če želite to ponoviti, znova sestavite razvojni vsebnik v VS Code ali Codespaces in v njegovem terminalu zaženite ta preverjanja. Tudi pogodbeni testi skladišča zahtevajo, da se različica Pythona ujema z matriko CI tečaja. |
| Pogodbe skladišča | Del korenskega nabora testov (`tests/test_repository_contracts.py`). Preverjanje ne uspe, če definicija azd kaže na manjkajočo vstopno točko, datoteko Dockerfile ali mapo projekta, bere nedokumentirano spremenljivko ali ima nabor testov, ki ga CI ne zažene. Pregleda tudi izvorno kodo glede opuščenih modelov, zastarelih odjemalcev ter dejanskih identifikatorjev ali skrivnosti. |
| Uporabniški vmesnik ChatKit | V imeniku `lesson-4-agentdeployment/chatkit-server/frontend`zaženite `npm ci` in `npm run build` z Node.js 22. |
| Priprava paketov za uvajanje | CI prevede izbirni register Bicep, sestavi slike Docker za agenta iz Lekcije 4 (gostovani) in Lekcije 8 (AKS) z uporabo zaklenjenih zahtev ter preveri `/readiness` na vsakem. Zažene `azd ai agent doctor --local-only` z neroutabilno preskusno končno točko pri vsakem `azure.yaml` v okviru tečaja (gostovano, upravljano ogrodje in [gostovano v AKS](./lesson-8-hosted-agents-on-aks/README.md) trenutno). Zahteve za združitev sprememb uporabljajo zaklenjene različice azd in razširitev (`.github/azd-extensions.txt`); tedensko izvajanje namesti tudi najnovejše različice z `azd ext install microsoft.foundry`. Agenta ne uvede. |
| Sintaksa potekov dela | CI zažene actionlint za potek dela tečaja ter predloge za uvajanje in vrednotenje v Lekciji 13. Lokalno zaženite `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentirani ukazi azd | `python .github/scripts/check_azd_docs.py` preverjajo primere Markdown in `run:` bloke GitHub Actions ter javijo napako, če `azd` ukaz, podukaz ali zastavica ni na voljo v nameščenem vmesniku CLI. Zaženite ga po namestitvi razširitev, navedenih v `.github/azd-extensions.txt`; prijava ni potrebna. |
| Življenjski cikel modelov | Pri tedenskem izvajanju `python .github/scripts/check_model_lifecycle.py` primerja vsak model, naveden v virih, z [urnikom opuščanja storitve Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Opozori 180 dni pred opustitvijo, 60 dni pred njo pa preverjanje ne uspe. |
| Dokumentacija in sintaksa | CI prevede sledene datoteke Python ter preveri lokalne poti, sidra in javne povezave v izvornih datotekah Markdown. Ustvarjeni prevodi se ne urejajo. |

**Za kaj potrebujete Azure:** lokalna preverjanja ne morejo ugotoviti, ali je model na voljo v vaši regiji, ali lahko identiteta dostopa do vaših podatkov in ali agent poda uporaben odgovor. Če želite preskusiti delovanje **obstoječe** uvedbe, zaženite **Preverjanje tečaja Foundry → Zaženi potek dela** v `main`. Izberite `hosted`, `prompt`, ali `harness` in navedite ustrezno ime agenta. Poziv/preverjanja ogrodja potrdi shranjeno izvajalno okolje, pošlje poziv prek njegove končne točke Responses, vezane na agenta, zahteva dokončano besedilo, ki ni prazno, in počisti pogovor. Preverjanje gostovanega agenta uporabi [primere preskusov delovanja iz Lekcije 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nobeno od opravil ne uvede agenta.

Konfigurirajte spremenljivko skladišča `FOUNDRY_PROJECT_ENDPOINT`, skrivnosti pa `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` in `AZURE_SUBSCRIPTION_ID` za [identiteto GitHub, združeno z OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) z dostopom **Foundry User** do preskusnega projekta. Uporaba modelov in orodij lahko povzroči stroške. Uporabite [Lekcijo 3](./lesson-3-agent-evals/README.md) za vrednotenje kakovosti; uspešen preskus delovanja ne pomeni ocene kakovosti.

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
[![Agenti umetne inteligence za začetnike](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o generativni umetni inteligenci
[![Generativna umetna inteligenca za začetnike](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativna umetna inteligenca (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativna umetna inteligenca (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativna umetna inteligenca (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Temeljno učenje
[![Strojno učenje za začetnike](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Podatkovna znanost za začetnike](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Umetna inteligenca za začetnike](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibernetska varnost za začetnike](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Spletni razvoj za začetnike](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Internet stvari za začetnike](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Razvoj XR za začetnike](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o Copilotu
[![Copilot za programiranje v paru z umetno inteligenco](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot za C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilotova pustolovščina](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Prispevanje

Ta projekt pozdravlja prispevke in predloge. Za večino prispevkov se morate strinjati z
Pogodbo o licenciranju prispevkov ((CLA)) , s katero izjavljate, da imate pravico, da nam podelite, in nam dejansko podeljujete
pravice za uporabo svojega prispevka. Podrobnosti so na voljo na <https://cla.opensource.microsoft.com>.

Ko pošljete zahtevo za združitev sprememb, bo bot CLA samodejno ugotovil, ali morate predložiti
CLA, in ustrezno označil zahtevo za združitev sprememb ((npr. preverjanje stanja ali komentar)). Preprosto sledite navodilom,
ki jih poda bot. To morate storiti le enkrat za vsa skladišča, ki uporabljajo naš CLA.

Ta projekt je sprejel [Microsoftov kodeks ravnanja za odprtokodno programsko opremo](https://opensource.microsoft.com/codeofconduct/).
Za več informacij glejte [pogosta vprašanja o kodeksu ravnanja](https://opensource.microsoft.com/codeofconduct/faq/) ali
se obrnite na [opencode@microsoft.com](mailto:opencode@microsoft.com) z dodatnimi vprašanji ali pripombami.

## Blagovne znamke

Ta projekt lahko vsebuje blagovne znamke ali logotipe projektov, izdelkov ali storitev. Pooblaščena uporaba Microsoftovih
blagovnih znamk ali logotipov je predmet pravil in mora biti skladna z
[Microsoftovimi smernicami za blagovne znamke in identiteto znamke](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Uporaba Microsoftovih blagovnih znamk ali logotipov v spremenjenih različicah tega projekta ne sme povzročati zmede ali namigovati na Microsoftovo sponzorstvo.
Za vsako uporabo blagovnih znamk ali logotipov tretjih oseb veljajo pravila teh tretjih oseb.

## Pomoč

Če se vam zatakne ali imate vprašanja o ustvarjanju aplikacij z umetno inteligenco, se pridružite:

[strežniku Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Če želite posredovati povratne informacije o izdelku ali poročati o napakah med ustvarjanjem, obiščite:

[![forum za razvijalce Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->