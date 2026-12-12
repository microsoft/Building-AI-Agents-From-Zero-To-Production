# Izgradnja AI agenata od nule do produkcije

![Izgradnja AI agenata od nule do produkcije](../../translated_images/hr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Višejezična podrška

#### Prijevode održava [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arapski](../ar/README.md) | [Bengalski](../bn/README.md) | [Bugarski](../bg/README.md) | [Burmanski (Mjanmar)](../my/README.md) | [Kineski (Pojednostavljeni)](../zh-CN/README.md) | [Kineski (Tradicionalni, Hong Kong)](../zh-HK/README.md) | [Kineski (Tradicionalni, Makao)](../zh-MO/README.md) | [Kineski (Tradicionalni, Tajvan)](../zh-TW/README.md) | [Hrvatski](./README.md) | [Češki](../cs/README.md) | [Danski](../da/README.md) | [Nizozemski](../nl/README.md) | [Estonski](../et/README.md) | [Finski](../fi/README.md) | [Francuski](../fr/README.md) | [Njemački](../de/README.md) | [Grčki](../el/README.md) | [Hebrejski](../he/README.md) | [Hindi](../hi/README.md) | [Mađarski](../hu/README.md) | [Indonezijski](../id/README.md) | [Talijanski](../it/README.md) | [Japanski](../ja/README.md) | [Kannada](../kn/README.md) | [Kmerski](../km/README.md) | [Korejski](../ko/README.md) | [Litavski](../lt/README.md) | [Malajski](../ms/README.md) | [Malajalamski](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalski](../ne/README.md) | [Nigerijski pidžin](../pcm/README.md) | [Norveški](../no/README.md) | [Perzijski (Farsi)](../fa/README.md) | [Poljski](../pl/README.md) | [Portugalski (Brazil)](../pt-BR/README.md) | [Portugalski (Portugal)](../pt-PT/README.md) | [Pandžapski (Gurmukhi)](../pa/README.md) | [Rumunjski](../ro/README.md) | [Ruski](../ru/README.md) | [Srpski (Ćirilica)](../sr/README.md) | [Slovački](../sk/README.md) | [Slovenski](../sl/README.md) | [Španjolski](../es/README.md) | [Svahili](../sw/README.md) | [Švedski](../sv/README.md) | [Tagalog (Filipinski)](../tl/README.md) | [Tamilski](../ta/README.md) | [Telugu](../te/README.md) | [Tajlandski](../th/README.md) | [Turski](../tr/README.md) | [Ukrajinski](../uk/README.md) | [Urdu](../ur/README.md) | [Vijetnamski](../vi/README.md)

> **Radije klonirate lokalno??**
>
> Ovo spremište sadrži prijevode na više od 50 jezika, što znatno povećava veličinu preuzimanja. Za kloniranje bez prijevoda upotrijebite djelomičnu naplatu:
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
> Tako ćete dobiti sve što vam je potrebno za završetak tečaja, uz mnogo brže preuzimanje.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Tečaj koji vas uči osnovama životnog ciklusa razvoja AI agenata

[![Licenca za GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Suradnici na GitHubu](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemi na GitHubu](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Zahtjevi za povlačenje na GitHubu](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Dobrodošli su zahtjevi za povlačenje](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Početak

Ovaj tečaj obuhvaća lekcije koje podučavaju osnovama izrade i implementacije AI agenata.

Svaka se lekcija nadovezuje na prethodnu, stoga preporučujemo da počnete od početka i nastavite redom do kraja.

Ako želite istražiti dodatne teme o AI agentima, pogledajte [Tečaj AI agenti za početnike](https://aka.ms/ai-agents-beginners).

### Upoznajte druge polaznike i dobijte odgovore na svoja pitanja

Ako zapnete ili imate pitanja o izradi AI agenata, pridružite se našem namjenskom kanalu na Discordu na poslužitelju [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Što vam je potrebno

Lekcije 1 i 5 bave se odlukama o dizajnu i produkciji. Ostale lekcije uključuju primjere koje možete pokrenuti. Možete [izraditi vlastitu kopiju ovog spremišta](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) kako biste izradili vlastitu kopiju.

Ovaj tečaj trenutačno upotrebljava sljedeće:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt s implementiranim modelom iz serije **GPT-5** model (primjerice `gpt-5.1`). Nemojte **upotrebljavati** povučene modele GPT-4o / GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — prijavite se pomoću `az login` prije pokretanja bilo kojeg primjera
- **Python 3.12 ili noviji**

Prije početka provjerite imate li pristup tim uslugama.

**Životni ciklus modela:** Modeli u Foundryju povlače se prema objavljenom rasporedu. Na dan 10. prosinca 2026. Microsoft Learn navodi da se model agenta za kodiranje `gpt-5-codex` (model agenta za kodiranje) povlači **17. ožujka 2027.** a `gpt-5.1` 13. srpnja 2027. **13. srpnja 2027.**; noviji modeli GPT-5 i GPT-6 općenito su dostupni. Većina primjera tekstualnih agenata čita naziv implementacije iz varijable okruženja kao što je `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ili `MODEL_DEPLOYMENT`; neki zahtijevaju tu varijablu, dok drugi imaju zadanu vrijednost. Za prelazak na noviji model implementirajte ga i promijenite varijablu u primjeru ili spremljenu konfiguraciju agenta. Nekoliko manifesta izravno postavlja model, uključujući manifest za lekciju 8, `azure.yaml`. Prije početka provjerite [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Tjedna CI provjera upozorava kada se približi povlačenje modela navedenog u ovom tečaju.

### Razvoj u spremniku

Konfiguracija za [devcontainer](../../.devcontainer/devcontainer.json) omogućuje Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI te proširenja za Python i Bicep
za VS Code. Radi i u GitHub Codespacesu.

1. Za lokalni razvoj instalirajte Docker Desktop (ili drugo okruženje kompatibilno s Dockerom) i proširenje za VS Code **Dev Containers** , a zatim pokrenite Docker.
2. Otvorite ovo spremište u VS Codeu i pokrenite **Dev Containers: Reopen in Container** iz palete naredbi ili izradite Codespace za spremište.
3. Pričekajte da postavljanje instalira osnovne Pythonove zahtjeve u `/home/vscode/.venvs/course`, koji se automatski odabire za Python i nove terminale. Nemojte aktivirati virtualno okruženje izrađeno na glavnom operacijskom sustavu.
4. Izradite korijensku datoteku `.env` iz [`.env.example`](../../.env.example), sačuvajte sve postojeće vrijednosti i unesite postavke projekta i modela za Microsoft Foundry.
5. U terminalu spremnika prijavite se pomoću `az login --use-device-code`. Za lekcije o implementaciji pokrenite i `azd auth login --use-device-code`.

Slijedite upute u lekciji za pokretanje primjera. Portovi za DevUI **8090-8096**, A2A
poslužiteljski port **9000**, i portovi za ChatKit **3000** i **8001** prosljeđuju se automatski.
Tijekom postavljanja spremnika ne pokreću se agenti niti se dodjeljuju resursi Azurea.

Lekcija 4 zahtijeva dodatne ovisnosti za pozadinsku uslugu, hostiranog agenta i sučelje. Slijedite njezine
[upute za postavljanje](./lesson-4-agentdeployment/README.md), koristeći odvojena
virtualna okruženja za njezine Pythonove komponente kako bi svaka upotrebljavala vlastite zahtjeve.
Instalirajte pakete za sučelje pomoću `npm ci`
iz njegova direktorija.

Python 3.12 u razvojnom spremniku može pokretati primjere tečaja i ChatKit. Za
samo hostirano okruženje upotrijebite njegovu Dockerfile datoteku za Python 3.13 ili datoteku `azd` izvornog koda
za lekciju; obje zasebno odabiru okruženje, neovisno o razvojnom spremniku.

Kada upotrebljavate GitHub Codespaces u pregledniku, pokrenite sučelje iz tog direktorija
uz izričito dopušteno proslijeđeno ime glavnog računala tako da pokrenete
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Spremnik može pristupiti Dockerovu demonu glavnog računala radi izrade slika za lekciju 4. U njemu otvarajte samo
pouzdana spremišta jer pristup Dockeru omogućuje upravljanje demonom glavnog računala.
Vjerodajnice za Azure ne montiraju se s glavnog računala; ponovno se prijavite unutar spremnika
nakon njegove ponovne izrade. Postojeće `.env` datoteke nikad se ne prepisuju tijekom postavljanja spremnika.

> **💰 Troškovi i čišćenje.** Praktične lekcije stvaraju stvarne resurse Azurea — projekt Microsoft Foundry
> , implementaciju modela, vektorsko spremište i (u lekcijama 4–6) hostirane agente i kutije s alatima.
> Dok postoje, ti resursi mogu stvarati troškove. Kada završite lekciju — ili tečaj — izbrišite
> resurse koji vam više nisu potrebni. Najjednostavnije je sve smjestiti u namjensku grupu resursa
> i izbrisati cijelu grupu kada završite:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Pojedinačne agente, vektorska spremišta i kutije s alatima možete izbrisati i na portalu Foundry.

> **Napomena o modelima.** Ovaj tečaj poslužuje sve modele putem **Microsoft Foundry**. . Ne **upotrebljava**
> uslugu *GitHub Models*, , koja je povučena **30. srpnja 2026.** — Microsoft Foundry službeni je put za migraciju. Ako imate stariji kod koji poziva GitHub Models, usmjerite ga na
> službeni put za migraciju. Ako imate stariji kod koji poziva GitHub Models, usmjerite ga na implementaciju modela u Foundryju
> umjesto toga.

Započnite s vodičem [Odabir vrste agenta](./lesson-1-agent-design/README.md#choosing-an-agent-type)
za usporedbu agenata s upitima i hostiranih agenata u Foundryju, okvira Microsoft Copilot **(u pretpregledu)** u
Foundryju te agenata Microsoft 365 Copilot. Logika agenta za uvođenje razvojnih inženjera ostaje
u vašem kodu, dok Foundry upravlja njegovim hostiranjem u produkciji.

Da biste vidjeli razliku u kodu, pokrenite laboratorij za [spremljenog agenta s upitima i upravljani okvir](./lesson-2-agent-development/saved-agents/README.md). Zadani agent s upitima vraća kontrolni popis za uvođenje. Primjer okvira sprema ga u radni prostor razgovora i čita pri sljedećem potezu. Upotrijebite [lekciju 4](./lesson-4-agentdeployment/README.md) umjesto toga kada želite da Foundry pokreće vlastiti Pythonov proces. Prije odabira modela, alata ili okruženja za izvršavanje u pretpregledu provjerite [tablicu dostupnosti za Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) .

## 🗃️ Lekcije

| **Lekcija**         | **Opis**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Dizajn agenta](./lesson-1-agent-design/README.md)       | Uvod u naš slučaj upotrebe agenta „Developer Onboarding” i način dizajniranja učinkovitih agenata  |
| [Razvoj agenta](./lesson-2-agent-development/README.md)  | Pomoću Microsoft Agent Frameworka (MAF)izradite skup specijaliziranih agenata koji će pomoći novim razvojnim inženjerima pri uvođenju.       |
| [Evaluacija agenata](./lesson-3-agent-evals/README.md)  | Pomoću Microsoft Foundryja saznajte koliko su naši AI agenti učinkoviti i kako ih poboljšati. |
| [Implementacija agenta](./lesson-4-agentdeployment/README.md)   | Pomoću hostiranih agenata u Microsoft Foundryju i OpenAI ChatKita pogledajte kako implementirati AI agenta u produkciju.       |
| [Hostirani agenti za produkciju](./lesson-5-hosted-agents-production/README.md)   | Pripremite hostiranog agenta za produkciju u poduzeću: hostirani agenti nasuprot hostovima mogućnosti, vlastito spremište, memorija i upravljanje.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definirajte alate jednom i upravljajte njima središnje: izradite kutiju s alatima, koristite ih iz agenta putem jedne MCP krajnje točke i sigurno upravljajte verzijama alata.       |
| [Više agenata i A2A](./lesson-7-multi-agent-a2a/README.md)   | Sastavite agente kao umrežene usluge: izložite agenta putem otvorenog protokola Agent-to-Agent (A2A) protokola i koristite udaljenog agenta kao ravnopravnog sudionika.       |
| [Hostani agenti na vlastitom AKS-u (Pretpregled)](./lesson-8-hosted-agents-on-aks/README.md)   | Pokrenite hostanog agenta na Kubernetes klasteru kojim upravljate: vlastiti AKS, zajednički operativni model, prethodna provjera klastera i vodič za implementaciju.       |
| [Agent Optimizer (Pretpregled)](./lesson-9-agent-optimizer/README.md)   | Poboljšajte agenta kroz ciklus vođen evaluacijom: ocijenite početno stanje, prepustite Agent Optimizeru predlaganje kandidata, a zatim pregledajte i primijenite najboljeg.       |
| [Rutine (Pretpregled)](./lesson-10-routines/README.md)   | Pokrenite agenta prema rasporedu ili kao odgovor na događaj, pregledajte povijest pokretanja i izbrišite rutine kako biste zaustavili njihovu potrošnju tokena.       |
| [Glasovni agenti](./lesson-11-voice-agents/README.md)   | Dajte agentu glas: izradite upravljanog glasovnog agenta, razgovarajte s njim iz Pythona bez mikrofona te obradite tijek događaja, latenciju i sigurnost.       |
| [Praćenje u produkciji](./lesson-12-production-monitoring/README.md)   | Upravljajte agentom nakon pokretanja: šaljite tragove u Application Insights, upitima ih dohvaćajte pomoću KQL-a i ocjenjujte promet uživo kontinuiranom evaluacijom (pretpregled).       |
| [CI/CD za agente](./lesson-13-agent-cicd/README.md)   | Spriječite regresije agenata: pokrećite evaluacije i testove ispravnosti u GitHub Actionsu te promovirajte testiranu verziju u produkciju.       |
| [Memorija i vještine (Pretpregled)](./lesson-14-memory-and-skills/README.md)   | Omogućite agentu dugoročnu memoriju u više razgovora i zapakirajte ponovno upotrebljive vještine s verzijama koje ćete pridružiti agentima.       |


## Provjera valjanosti primjera

Tijek [provjere valjanosti tečaja](../../.github/workflows/smoke-test-hosted-agent.yml) pokreće se pri zahtjevima za povlačenje, prijenosima na `main`i jednom tjedno. Tjedno pokretanje otkriva promjene izvan ovog repozitorija, uključujući ovisnosti, nova izdanja azd-a ili proširenja Foundryja te premještenu dokumentaciju. Ovim je zadacima potreban mrežni pristup za instalaciju paketa, ali **nije potreban Azure račun, implementacija modela, PAT ni stvarni `.env`**.

| Provjera | Lokalno reproduciranje |
| --- | --- |
| Ponašanje Python primjera i kompatibilnost SDK-a | Upotrijebite **zasebno virtualno okruženje** u korijenskom direktoriju repozitorija (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, u skladu s njegovim okruženjem izvođenja)i `lesson-4-agentdeployment/chatkit-server` (3.12)U svakom pokrenite `python -m pip install -r requirements.txt`, `python -m pip check`, a zatim `python -m unittest discover -v -s tests`. |
| Ugovori repozitorija | Dio osnovnog skupa testova (`tests/test_repository_contracts.py`). Test ne prolazi ako definicija azd-a upućuje na nepostojeću ulaznu točku, Dockerfile ili mapu projekta, čita nedokumentiranu varijablu ili ima testni skup koji CI ne pokreće. Također pretražuje izvore u potrazi za zastarjelim modelima, naslijeđenim klijentima te aktivnim identifikatorima ili tajnama. |
| Sučelje ChatKit | Iz `lesson-4-agentdeployment/chatkit-server/frontend`pokrenite `npm ci` i `npm run build` uz Node.js 22. |
| Pakiranje za implementaciju | CI kompajlira neobavezni Bicep registra, izrađuje Docker slike hostanog agenta za lekciju 4 i agenta za AKS za lekciju 8 iz njihovih fiksnih zahtjeva te provjerava `/readiness` u svakom od njih. Pokreće `azd ai agent doctor --local-only` s nedostupnom testnom krajnjom točkom pri svakom `azure.yaml` u tečaju (hostani, upravljani testni sklop i [hostani na AKS-u](./lesson-8-hosted-agents-on-aks/README.md) trenutačno). Zahtjevi za povlačenje koriste fiksne verzije azd-a i proširenja (`.github/azd-extensions.txt`); tjedno pokretanje instalira i najnovije verzije pomoću `azd ext install microsoft.foundry`. Ne implementira agenta. |
| Sintaksa tijekova rada | CI pokreće actionlint na tijeku rada tečaja i predlošcima za implementaciju i evaluaciju iz lekcije 13. Lokalno pokrenite `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentirane naredbe azd-a | `python .github/scripts/check_azd_docs.py` provjerava primjere u Markdownu i blokove GitHub Actionsa `run:` te ne prolazi ako `azd` naredba, podnaredba ili zastavica ne postoji u instaliranom CLI-ju. Pokrenite ga nakon instalacije proširenja navedenih u `.github/azd-extensions.txt`; nije potrebna prijava. |
| Životni ciklus modela | Pri tjednom pokretanju `python .github/scripts/check_model_lifecycle.py` uspoređuje svaki model naveden u izvorima s [rasporedom povlačenja modela na Learnu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Upozorava 180 dana prije povlačenja, a ne prolazi 60 dana prije. |
| Dokumentacija i sintaksa | CI kompajlira praćene Python datoteke te provjerava lokalne putanje, sidra i javne poveznice u izvornom Markdownu. Generirani prijevodi se ne uređuju. |

**Što zahtijeva Azure:** lokalne provjere ne mogu utvrditi je li model dostupan u vašoj regiji, može li identitet čitati vaše podatke ni daje li agent koristan odgovor. Da biste proveli test ispravnosti na **postojećoj** implementaciji, pokrenite **Provjera valjanosti tečaja Foundry → Pokreni tijek rada** na `main`Odaberite `hosted`, `prompt`, ili `harness` i navedite odgovarajući naziv agenta. Upit/provjera testnog sklopa provjerava spremljeno okruženje izvođenja, šalje upit putem krajnje točke Responses namijenjene agentu, zahtijeva dovršen odgovor koji nije prazan te čisti njegov razgovor. Provjera hostanog agenta koristi [testne slučajeve ispravnosti iz lekcije 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nijedan od tih zadataka ne implementira agenta.

Konfigurirajte varijablu repozitorija `FOUNDRY_PROJECT_ENDPOINT`i tajne `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` i `AZURE_SUBSCRIPTION_ID` za [GitHub identitet povezan s OIDC federacijom](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) s pristupom **Foundry User** testnom projektu. Pozivi modela i alata mogu se naplaćivati. Upotrijebite [lekciju 3](./lesson-3-agent-evals/README.md) za evaluaciju kvalitete; uspješan test ispravnosti nije ocjena kvalitete.

## 🎒 Ostali tečajevi

Naš tim izrađuje i druge tečajeve! Pogledajte:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j za početnike](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js za početnike](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain za početnike](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenti
[![AZD za početnike](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI za početnike](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP za početnike](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI agenti za početnike](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o generativnoj umjetnoj inteligenciji
[![Generativna umjetna inteligencija za početnike](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativna umjetna inteligencija (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativna umjetna inteligencija (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativna umjetna inteligencija (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Temeljno učenje
[![Strojno učenje za početnike](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Znanost o podacima za početnike](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Umjetna inteligencija za početnike](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibernetička sigurnost za početnike](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Web-razvoj za početnike](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT za početnike](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Razvoj XR-a za početnike](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija Copilot
[![Copilot za programiranje u paru s umjetnom inteligencijom](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot za C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Doprinosi

Ovaj projekt pozdravlja doprinose i prijedloge. Za većinu doprinosa potrebno je prihvatiti
Ugovor o licenciji za doprinositelje (CLA) kojim izjavljujete da imate pravo dodijeliti nam, i da nam doista dodjeljujete
prava na korištenje vašeg doprinosa. Pojedinosti potražite na <https://cla.opensource.microsoft.com>.

Kad pošaljete zahtjev za povlačenje, bot za CLA automatski će utvrditi trebate li dostaviti
CLA i na odgovarajući način označiti zahtjev za povlačenje (npr. provjerom statusa ili komentarom). Samo slijedite upute
koje bot pruži. To ćete morati učiniti samo jednom za sve repozitorije koji koriste naš CLA.

Ovaj je projekt usvojio [Microsoftov kodeks ponašanja za otvoreni kod](https://opensource.microsoft.com/codeofconduct/).
Dodatne informacije potražite u dokumentu [Česta pitanja o kodeksu ponašanja](https://opensource.microsoft.com/codeofconduct/faq/) ili
se obratite na [opencode@microsoft.com](mailto:opencode@microsoft.com) ako imate dodatnih pitanja ili komentara.

## Zaštitni znakovi

Ovaj projekt može sadržavati zaštitne znakove ili logotipe projekata, proizvoda ili usluga. Ovlaštena upotreba Microsoftovih
zaštitnih znakova ili logotipa podliježe pravilima navedenima u
[Microsoftovim smjernicama za zaštitne znakove i robnu marku](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Upotreba Microsoftovih zaštitnih znakova ili logotipa u izmijenjenim verzijama ovog projekta ne smije izazvati zabunu niti implicirati Microsoftovo sponzorstvo.
Svaka upotreba zaštitnih znakova ili logotipa trećih strana podliježe pravilima tih trećih strana.

## Potražite pomoć

Ako zapnete ili imate pitanja o izradi aplikacija s umjetnom inteligencijom, pridružite se:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Ako imate povratne informacije o proizvodu ili naiđete na pogreške tijekom izrade, posjetite:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->