# Izrada AI agenata od nule do produkcije

![Izrada AI agenata od nule do produkcije](../../translated_images/hr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Podrška za više jezika

#### Prijevode održava [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arapski](../ar/README.md) | [Bengalski](../bn/README.md) | [Bugarski](../bg/README.md) | [Burmanski (Mjanmar)](../my/README.md) | [Kineski (Pojednostavljeni)](../zh-CN/README.md) | [Kineski (Tradicionalni, Hong Kong)](../zh-HK/README.md) | [Kineski (Tradicionalni, Makao)](../zh-MO/README.md) | [Kineski (Tradicionalni, Tajvan)](../zh-TW/README.md) | [Hrvatski](./README.md) | [Češki](../cs/README.md) | [Danski](../da/README.md) | [Nizozemski](../nl/README.md) | [Estonski](../et/README.md) | [Finski](../fi/README.md) | [Francuski](../fr/README.md) | [Njemački](../de/README.md) | [Grčki](../el/README.md) | [Hebrejski](../he/README.md) | [Hindski](../hi/README.md) | [Mađarski](../hu/README.md) | [Indonezijski](../id/README.md) | [Talijanski](../it/README.md) | [Japanski](../ja/README.md) | [Kannada](../kn/README.md) | [Kmerski](../km/README.md) | [Korejski](../ko/README.md) | [Litavski](../lt/README.md) | [Malajski](../ms/README.md) | [Malajalamski](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalski](../ne/README.md) | [Nigerijski pidžin](../pcm/README.md) | [Norveški](../no/README.md) | [Perzijski (Farsi)](../fa/README.md) | [Poljski](../pl/README.md) | [Portugalski (Brazil)](../pt-BR/README.md) | [Portugalski (Portugal)](../pt-PT/README.md) | [Pandžapski (Gurmukhi)](../pa/README.md) | [Rumunjski](../ro/README.md) | [Ruski](../ru/README.md) | [Srpski (Ćirilica)](../sr/README.md) | [Slovački](../sk/README.md) | [Slovenski](../sl/README.md) | [Španjolski](../es/README.md) | [Svahili](../sw/README.md) | [Švedski](../sv/README.md) | [Tagalog (Filipinski)](../tl/README.md) | [Tamilski](../ta/README.md) | [Telugu](../te/README.md) | [Tajlandski](../th/README.md) | [Turski](../tr/README.md) | [Ukrajinski](../uk/README.md) | [Urdu](../ur/README.md) | [Vijetnamski](../vi/README.md)

> **Želite li klonirati lokalno??**
>
> Ovo spremište sadrži prijevode na više od 50 jezika, što znatno povećava veličinu preuzimanja. Za kloniranje bez prijevoda upotrijebite djelomično dohvaćanje:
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
> Tako ćete dobiti sve što vam je potrebno za završetak tečaja, uz znatno brže preuzimanje.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Tečaj koji vas uči osnovama životnog ciklusa razvoja AI agenata

[![Licenca na GitHubu](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Suradnici na GitHubu](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemi na GitHubu](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Zahtjevi za uključivanje promjena na GitHubu](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Dobrodošli su zahtjevi za uključivanje promjena](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Početak

Ovaj tečaj sadrži lekcije o osnovama izrade i implementacije AI agenata.

Svaka se lekcija nadovezuje na prethodnu, pa preporučujemo da krenete od početka i prođete cijeli tečaj.

Ako želite saznati više o temama vezanima uz AI agente, pogledajte [Tečaj AI agenti za početnike](https://aka.ms/ai-agents-beginners).

### Upoznajte druge polaznike i dobijte odgovore na pitanja

Ako zapnete ili imate pitanja o izradi AI agenata, pridružite se našem namjenskom Discord kanalu na poslužitelju [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Što vam je potrebno

Lekcije 1 i 5 usredotočene su na odluke o dizajnu i produkciji. Ostale lekcije uključuju uzorke koje možete pokrenuti. Možete [izraditi vlastiti fork ovog spremišta](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) kako biste stvorili vlastitu kopiju.

Ovaj tečaj trenutačno upotrebljava sljedeće:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt s implementiranim modelom iz serije **GPT-5** modela (primjerice `gpt-5.1`). Nemojte **upotrebljavati** povučene modele GPT-4o / i GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — prijavite se pomoću `az login` prije pokretanja bilo kojeg uzorka
- **Python 3.12 ili noviji**

Prije početka provjerite imate li pristup tim uslugama.

**Životni ciklus modela:** Modeli u Foundryju povlače se prema objavljenom rasporedu. Od 10. prosinca 2026. Microsoft Learn navodi da će se model agenta za programiranje `gpt-5-codex` (povući) iz upotrebe **17. ožujka 2027.** a model `gpt-5.1` će se povući **13. srpnja 2027.**; Noviji modeli GPT-5 i GPT-6 općenito su dostupni. Većina uzoraka tekstualnih agenata čita naziv implementacije iz varijable okruženja kao što je `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ili `MODEL_DEPLOYMENT`; neki to zahtijevaju, dok drugi imaju zadanu vrijednost. Da biste prešli na noviji model, implementirajte ga i promijenite varijablu uzorka ili spremljenu konfiguraciju agenta. U nekoliko manifesta model je naveden izravno, uključujući manifest za lekciju 8: `azure.yaml`. Prije početka provjerite [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Tjedna provjera CI-ja upozorava kada se model naveden u ovom tečaju približi povlačenju.

### Razvoj u spremniku

Konfiguracija [devcontainera](../../.devcontainer/devcontainer.json) upotrebljava javno dostupnu
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` sliku te nudi Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI te proširenja za Python i Bicep
za VS Code. Radi i u GitHub Codespacesu. Prefiks `3-` zaključava glavnu verziju
slike; `3.12` zaključava verziju Pythona na onu koju upotrebljava CI tečaja.
Za postavljanje spremnika nisu potrebni privatni registar ni prijava u Azure.

1. Za lokalni razvoj instalirajte Docker Desktop (ili drugo okruženje kompatibilno s Dockerom) i proširenje za VS Code **Dev Containers** , a zatim pokrenite Docker.
2. Otvorite ovo spremište u VS Codeu i pokrenite **Dev Containers: Reopen in Container** iz palete naredbi ili izradite Codespace za ovo spremište.
3. Pričekajte da se tijekom postavljanja instaliraju Pythonovi zahtjevi iz korijenskog direktorija u `/home/vscode/.venvs/course`, koji se automatski odabire za Python i nove terminale. Nemojte aktivirati virtualno okruženje stvoreno na glavnom operacijskom sustavu.
4. U korijenskom direktoriju izradite datoteku `.env` iz predloška [`.env.example`](../../.env.example), sačuvajte sve postojeće vrijednosti i unesite postavke projekta Microsoft Foundry i modela.
5. U terminalu spremnika prijavite se pomoću `az login --use-device-code`. Za lekcije o implementaciji pokrenite i `azd auth login --use-device-code`.

Slijedite upute lekcije za pokretanje uzoraka. Prosljeđuju se priključci DevUI-ja **8090-8096**, za A2A
priključak poslužitelja **9000**, i priključci ChatKita **3000** i **8001** automatski.
Tijekom postavljanja spremnika ne pokreću se agenti niti se dodjeljuju resursi Azurea.

Lekcija 4 ima dodatne ovisnosti za pozadinski sustav, hostirane agente i sučelje. Slijedite njezine
[upute za postavljanje](./lesson-4-agentdeployment/README.md), koristeći zasebna
virtualna okruženja za njezine Pythonove komponente kako bi svaka upotrebljavala vlastite zahtjeve.
Instalirajte pakete za sučelje pomoću `npm ci`
iz njegova direktorija.

Python 3.12 u razvojnome spremniku može pokretati uzorke tečaja i ChatKit. Za samo
hostirano okruženje izvođenja upotrijebite njegovu datoteku Dockerfile za Python 3.13 ili izvorni kod lekcije `azd` za
implementaciju; oba zasebno odabiru okruženje izvođenja, neovisno o razvojnome spremniku.

Pri upotrebi GitHub Codespacesa u pregledniku pokrenite sučelje iz tog direktorija
uz izričito dopušteno proslijeđeno ime glavnog računala, tako da pokrenete
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Spremnik može pristupiti Dockerovu demonu glavnog računala radi izrade slika za lekciju 4. U njemu otvarajte samo
pouzdana spremišta jer pristup Dockeru omogućuje upravljanje demonom glavnog računala.
Vjerodajnice za Azure ne prenose se s glavnog računala; nakon ponovne izrade spremnika prijavite se
ponovno. Postojeće datoteke `.env` nikad se ne prepisuju tijekom postavljanja spremnika.

> **💰 Troškovi i čišćenje.** Praktične lekcije stvaraju stvarne resurse Azurea — projekt Microsoft Foundry,
> implementaciju modela, vektorsku pohranu te (u lekcijama 4–6) hostirane agente i okvire alata.
> Dok postoje, mogu stvarati troškove. Kada završite lekciju ili tečaj, izbrišite
> resurse koji vam više nisu potrebni. Najjednostavnije je sve smjestiti u namjensku grupu resursa
> i izbrisati cijelu grupu kada završite:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Pojedinačne agente, vektorske pohrane i okvire alata možete izbrisati i putem portala Foundry.

> **Napomena o modelima.** Ovaj tečaj poslužuje sve modele putem **Microsoft Foundryja**. i **ne**
> upotrebljava *GitHub Models*, , čiji je rad obustavljen **30. srpnja 2026.** — Microsoft Foundry službeni je način migracije. Ako imate stariji kod koji poziva GitHub Models, usmjerite ga na
> implementaciju modela u Foundryju
> umjesto toga.

Započnite s temom [Odabir vrste agenta](./lesson-1-agent-design/README.md#choosing-an-agent-type)
kako biste usporedili agente s promptom i hostirane agente u Foundryju, pregledni okvir Microsoft Copilota **(u pretpregledu)** u
Foundryju te agente Microsoft 365 Copilota. Logika agenta za uvođenje razvojnih inženjera u tečaju ostaje
u vašem kodu, dok Foundry upravlja njegovim hostiranjem u produkciji.

Da biste vidjeli razliku u kodu, pokrenite laboratorij za [spremljenog agenta s promptom i upravljani okvir](./lesson-2-agent-development/saved-agents/README.md). Zadani agent s promptom vraća kontrolni popis za uvođenje u posao. Primjer okvira sprema ga u radni prostor razgovora i dohvaća pri sljedećem potezu. Umjesto toga upotrijebite [lekciju 4](./lesson-4-agentdeployment/README.md) kada želite da Foundry pokrene vlastiti Pythonov proces. Prije odabira modela, alata ili okruženja izvođenja u pretpregledu provjerite [tablicu dostupnosti Foundryja](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) .

## 🗃️ Lekcije

| **Lekcija**         | **Opis**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Dizajn agenta](./lesson-1-agent-design/README.md)       | Uvod u naš slučaj upotrebe agenta za uvođenje razvojnih inženjera u posao i način dizajniranja učinkovitih agenata  |
| [Razvoj agenta](./lesson-2-agent-development/README.md)  | Upotrebom Microsoft Agent Frameworka (MAF-a)izradite skup specijaliziranih agenata koji će pomoći novim razvojnim inženjerima da se uključe u rad.       |
| [Vrednovanje agenata](./lesson-3-agent-evals/README.md)  | Upotrebom Microsoft Foundryja saznajte koliko dobro rade naši AI agenti i kako ih poboljšati. |
| [Implementacija agenta](./lesson-4-agentdeployment/README.md)   | S pomoću hostiranih agenata u Microsoft Foundryju i OpenAI ChatKita pogledajte kako implementirati AI agenta u produkciju.       |
| [Hostirani agenti u produkciji](./lesson-5-hosted-agents-production/README.md)   | Pripremite hostiranog agenta za poslovnu produkciju: hostirani agenti nasuprot hostovima mogućnosti, vlastita pohrana, memorija i upravljanje.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Jednom definirajte alate i upravljajte njima centralno: izradite skup alata, koristite ga iz agenta putem jedne MCP krajnje točke i sigurno verzionirajte alate.       |
| [Više agenata i A2A](./lesson-7-multi-agent-a2a/README.md)   | Sastavite agente kao umrežene usluge: izložite agenta putem otvorenog protokola Agent-to-Agent (A2A) i koristite udaljenog agenta kao ravnopravnog sudionika.       |
| [Ugošćeni agenti na vlastitom AKS-u (pretpregled)](./lesson-8-hosted-agents-on-aks/README.md)   | Pokrenite ugošćenog agenta na Kubernetes klasteru kojim upravljate: koristite vlastiti AKS, zajednički operativni model, provjeru preduvjeta klastera i vodič za implementaciju.       |
| [Agent Optimizer (pretpregled)](./lesson-9-agent-optimizer/README.md)   | Poboljšajte agenta pomoću petlje vođene evaluacijom: ocijenite početno stanje, prepustite alatu Agent Optimizer predlaganje kandidata, a zatim pregledajte i primijenite najboljeg.       |
| [Rutine (pretpregled)](./lesson-10-routines/README.md)   | Pokrenite agenta prema rasporedu ili kao odgovor na događaj, pregledajte povijest pokretanja i izbrišite rutine kako biste zaustavili trošenje tokena.       |
| [Glasovni agenti](./lesson-11-voice-agents/README.md)   | Omogućite agentu glas: izradite upravljanog glasovnog agenta, razgovarajte s njim iz Pythona bez mikrofona te obradite tijek događaja, latenciju i sigurnost.       |
| [Nadzor u produkciji](./lesson-12-production-monitoring/README.md)   | Upravljajte agentom nakon pokretanja: šaljite tragove u Application Insights, postavljajte upite pomoću KQL-a i ocjenjujte promet uživo kontinuiranom evaluacijom (pretpregled).       |
| [CI/CD za agente](./lesson-13-agent-cicd/README.md)   | Spriječite nazadovanje agenata: pokrenite evaluacije i testove osnovne funkcionalnosti u GitHub Actionsu i promičite testiranu verziju u produkciju.       |
| [Memorija i vještine (pretpregled)](./lesson-14-memory-and-skills/README.md)   | Omogućite agentu dugoročnu memoriju među razgovorima i zapakirajte višekratno upotrebljive, verzionirane vještine koje pridružujete agentima.       |


## Provjera oglednih primjera

Tijek [provjere tečaja](../../.github/workflows/smoke-test-hosted-agent.yml) pokreće se pri zahtjevima za povlačenje, slanju promjena na `main`i jednom tjedno. Tjedno pokretanje otkriva promjene izvan ovog repozitorija, uključujući ovisnosti, nova izdanja proširenja azd ili Foundry te premještenu dokumentaciju. Tim je zadacima potreban mrežni pristup za instaliranje paketa, ali **nije potreban Azure račun, implementacija modela, PAT ni stvarni `.env`**.

| Provjera | Lokalna ponovna reprodukcija |
| --- | --- |
| Ponašanje oglednih primjera Pythona i kompatibilnost SDK-a | Upotrijebite **zasebno virtualno okruženje** u korijenu repozitorija (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, u skladu s njegovim okruženjem izvođenja), a `lesson-4-agentdeployment/chatkit-server` (3.12). U svakom pokrenite `python -m pip install -r requirements.txt`, `python -m pip check`, a zatim `python -m unittest discover -v -s tests`. |
| Razvojni spremnik | CI izrađuje cijelu `.devcontainer` konfiguraciju, uključujući njezine značajke i `postCreateCommand`, a zatim pokreće `python -m pip check` i korijenski skup testova kao `vscode` u virtualnom okruženju tečaja. Da biste to ponovili, ponovno izradite razvojni spremnik u VS Codeu ili Codespacesu i pokrenite te provjere u njegovu terminalu. Testovi ugovora repozitorija također zahtijevaju da se njegova verzija Pythona podudara s matricom CI-ja tečaja. |
| Ugovori repozitorija | Dio korijenskog skupa (`tests/test_repository_contracts.py`). Ne prolazi ako definicija azd upućuje na nepostojeću ulaznu točku, Dockerfile ili mapu projekta, čita nedokumentiranu varijablu ili ima skup testova koji CI ne pokreće. Također pretražuje izvorni kod u potrazi za povučenim modelima, zastarjelim klijentima te aktivnim identifikatorima ili tajnama. |
| Sučelje ChatKit | U `lesson-4-agentdeployment/chatkit-server/frontend`, pokrenite `npm ci` i `npm run build` s Node.js 22. |
| Pakiranje za implementaciju | CI kompajlira neobavezni Bicep registra, izrađuje Docker slike agenata za ugošćivanje iz Lekcije 4 i AKS iz Lekcije 8 prema prikvačenim zahtjevima te provjerava `/readiness` u svakom od njih. Pokreće `azd ai agent doctor --local-only` s krajnjom točkom za testiranje koja se ne može usmjeravati pri svakom `azure.yaml` u tečaju (ugošćeni, upravljani testni okvir i [ugošćeni na AKS-u](./lesson-8-hosted-agents-on-aks/README.md) danas). Za zahtjeve za povlačenje koriste se prikvačene verzije azd-a i proširenja (`.github/azd-extensions.txt`); tjedno pokretanje instalira i najnovije verzije pomoću `azd ext install microsoft.foundry`. Ne implementira agenta. |
| Sintaksa tijeka rada | CI pokreće actionlint nad tijekovima rada tečaja i predlošcima za implementaciju i evaluaciju iz Lekcije 13. Lokalno pokrenite `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentirane naredbe azd | `python .github/scripts/check_azd_docs.py` provjeravaju primjere u Markdownu i `run:` blokove GitHub Actionsa te ne prolaze ako `azd` naredba, podnaredba ili zastavica ne postoji u instaliranom CLI-ju. Pokrenite ga nakon instaliranja proširenja navedenih u `.github/azd-extensions.txt`; nije potrebna prijava. |
| Životni ciklus modela | Tijekom tjednog pokretanja `python .github/scripts/check_model_lifecycle.py` uspoređuje svaki model naveden u izvorima s [rasporedom povlačenja modela na Learnu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Upozorava 180 dana prije povlačenja, a 60 dana prije ne prolazi. |
| Dokumentacija i sintaksa | CI kompajlira praćene Python datoteke i provjerava lokalne putanje, sidra i javne poveznice u izvornom Markdownu. Generirani prijevodi se ne uređuju. |

**Za što je potreban Azure:** lokalne provjere ne mogu utvrditi je li model dostupan u vašoj regiji, može li identitet čitati vaše podatke ni daje li agent koristan odgovor. Za test osnovne funkcionalnosti **postojeće** implementacije pokrenite **Foundry course validation → Run workflow** na `main`. Odaberite `hosted`, `prompt`, ili `harness` i navedite odgovarajući naziv agenta. Upit/testni okvir provjerava spremljeno okruženje izvođenja, šalje upit putem krajnje točke Responses ograničene na agenta, zahtijeva dovršen tekst koji nije prazan te čisti njegov razgovor. Test ugošćene verzije koristi [slučajeve za testiranje osnovne funkcionalnosti iz Lekcije 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nijedan od tih zadataka ne implementira agenta.

Konfigurirajte varijablu repozitorija `FOUNDRY_PROJECT_ENDPOINT`, a tajne `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` i `AZURE_SUBSCRIPTION_ID` za [GitHub identitet s federacijom OIDC-a](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) s **Foundry User** pristupom testnom projektu. Korištenje modela i alata može uzrokovati troškove. Upotrijebite [Lekciju 3](./lesson-3-agent-evals/README.md) za evaluaciju kvalitete; uspješan test osnovne funkcionalnosti nije ocjena kvalitete.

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
 
### Osnove učenja
[![Strojno učenje za početnike](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Znanost o podacima za početnike](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Umjetna inteligencija za početnike](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibernetička sigurnost za početnike](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Web-razvoj za početnike](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Internet stvari za početnike](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Razvoj proširene stvarnosti za početnike](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o Copilotu
[![Copilot za programiranje uz pomoć umjetne inteligencije](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot za C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Doprinosi

Ovaj projekt otvoren je za doprinose i prijedloge. Za većinu doprinosa potrebno je prihvatiti
Ugovor o licenciji za doprinositelje (CLA) kojim izjavljujete da imate pravo dodijeliti nam i da nam doista dodjeljujete
prava na korištenje vašeg doprinosa. Pojedinosti potražite na <https://cla.opensource.microsoft.com>.

Kada pošaljete zahtjev za povlačenje, bot za CLA automatski će utvrditi trebate li dostaviti
CLA i označiti zahtjev za povlačenje na odgovarajući način (npr. provjera statusa, komentar). Jednostavno slijedite upute
koje je dostavio bot. To ćete morati učiniti samo jednom za sve repozitorije koji koriste naš CLA.

Ovaj projekt prihvatio je [Microsoftov kodeks ponašanja za otvoreni izvorni kod](https://opensource.microsoft.com/codeofconduct/).
Dodatne informacije potražite u [čestim pitanjima o Kodeksu ponašanja](https://opensource.microsoft.com/codeofconduct/faq/) ili
obratite se na [opencode@microsoft.com](mailto:opencode@microsoft.com) ako imate dodatnih pitanja ili komentara.

## Zaštitni znakovi

Ovaj projekt može sadržavati zaštitne znakove ili logotipe projekata, proizvoda ili usluga. Ovlaštena upotreba Microsoftovih
zaštitnih znakova ili logotipa podliježe pravilima navedenima u
[Microsoftovim smjernicama za zaštitne znakove i robnu marku](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Upotreba Microsoftovih zaštitnih znakova ili logotipa u izmijenjenim verzijama ovog projekta ne smije dovesti do zabune niti implicirati Microsoftovo sponzorstvo.
Svaka upotreba zaštitnih znakova ili logotipa trećih strana podliježe pravilima tih trećih strana.

## Potražite pomoć

Ako zapnete ili imate pitanja o izradi aplikacija s umjetnom inteligencijom, pridružite se:

[Discord poslužitelju Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Ako imate povratne informacije o proizvodu ili naiđete na pogreške tijekom izrade, posjetite:

[![Forum za razvojne inženjere Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->