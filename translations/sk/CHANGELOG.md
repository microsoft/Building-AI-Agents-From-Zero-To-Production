# Záznam zmien

Všetky významné zmeny v kurze **Building AI Agents from Zero to Production** sú zdokumentované tu.

Formát vychádza z projektu [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tento kurz je priebežne sa rozvíjajúci učebný plán, nie softvérový balík s verziami, preto sú záznamy zoskupené
podľa dátumu vydania súboru zmien, nie podľa čísla sémantickej verzie.

## 11. decembra 2026

- Obnovili sme verejný základný obraz dev-container na
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, pričom sme zachovali
  Python 3.12 a explicitné pripnutie hlavnej verzie obrazu.
- Pridali sme testy CI, ktoré zostavia celý dev container, spustia jeho príkaz na nastavenie,
  skontrolujú závislosti a spustia koreňovú testovaciu sadu ako používateľ bez oprávnení root `vscode` .
  Offline test kontraktu zabraňuje tomu, aby sa pri aktualizáciách obrazu potichu zmenila verzia Pythonu
  bez aktualizácie matice CI kurzu.

## 10. decembra 2026

- Pridali sme [Lekciu 8: Hostované agenti vo vlastnom klastri AKS](./lesson-8-hosted-agents-on-aks/README.md)
  pre **ukážkovú** možnosť používať vlastný klaster AKS. Vysvetľuje, kedy ju zvoliť, spoločný prevádzkový
  model a identity, obmedzenia ukážkovej verzie (vrátane nemožnosti nasadiť zdrojový kód, preto je potrebný
  obraz kontajnera), sieťové nastavenia a povolenia, ako aj postup nasadenia, vyvolania a monitorovania
  návodu. Obsahuje ukážkového agenta založeného na kontajneri s `azure.yaml` ktorý používa
  `agentHosting`, a offline `aks_preflight.py` nástroj, ktorý overuje súlad klastra AKS s
  zdokumentovanými požiadavkami. Súčasťou je nová `aks-hosted-agents` zručnosť a offline testy. Ukážkový
  agent a jeho obraz kontajnera boli spustené v rámci živého `gpt-5.1` nasadenia mimo AKS.
  Zriaďovanie klastra, nasadenie do AKS a monitorovanie vychádzajú z Microsoft Learn a oficiálnej
  ukážky a neboli vykonané od začiatku do konca, pretože vyžadujú predplatné s povoleným náhľadom a
  platené uzly Kata.
- Pridali sme [laboratórne cvičenie s agentom s uloženým promptom a prostredím Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Študenti môžu porovnať verzovanú definíciu promptu, ukážkové prostredie s pracovným priestorom pre súbory pre každú konverzáciu
  a existujúce hostované prostredie Python. Ukážka prostredia povoľuje čítanie súborov/a zápis
  bez povolenia príkazov shellu, načítavania z webu ani podradených agentov.
- Spustiteľné ukážky sme aktualizovali na kompatibilné komponenty SDK s pripnutými verziami. Opravili sme registráciu DevUI,
  indexovanie vektorového úložiska, vstupy vyhodnocovania, hostované nasadenie, prehrávanie konverzácií ChatKit,
  overené zisťovanie Toolbox a spracovanie požiadaviek a/odpovedí A2A.
- Rozšírili sme [CI kurzu](./README.md#validate-the-samples) z kompilácie bajtového kódu a odkazov na zmenené dokumenty
  o testy kontraktov za behu, kontroly frontendu, zostavenia kontajnerov, ktoré spúšťajú hostovaného agenta z Lekcie 4
  a agenta AKS z Lekcie 8, kontroly definícií azd a všetky udržiavané súbory Markdown.
  Pull requesty a týždenné spustenia nevyžadujú poverenia Azure. Samostatný manuálny test dymu môže
  použiť existujúce nasadenie hostovaného agenta, predvoleného promptu alebo spravovaného prostredia. Pracovné postupy GitHub Actions
  sa kontrolujú pomocou actionlint vrátane šablón nasadenia a vyhodnocovania z Lekcie 13.
  Prvé spustenie na GitHub-hosted runneri odhalilo dve chyby, ktoré lokálne spustenia neodhalili: lychee 0.24 zmenilo spôsob balenia
  svojho archívu, preto sa kontrola odkazov aktualizovala na `lychee-action` 2.9.0, a testy kontajnera
  teraz opakujú pokus pri každej chybe pripojenia, pretože Docker v Linuxe obnovuje pripojenie k publikovanému portu
  kým nezačne počúvať server v kontajneri.
- Dependabot sme rozšírili za hranice GitHub Actions aj na sedem súborov pripnutých požiadaviek Pythonu, frontend ChatKit
  a základné obrazy kontajnerov. Aktualizácie sa zoskupujú do týždenných pull requestov po
  sedemdňovej čakacej lehote, aby ich pracovný postup overenia kurzu otestoval pred zlúčením.
- Overenú súpravu nástrojov sme aktualizovali na **azd 1.40.2** a rozšírenie **Foundry agents 1.3.1**
  (predtým `1.0.0-beta.22`). Pull requesty testujú tieto pripnuté verzie. Týždenné spustenie testuje aj
  najnovšiu verziu azd a `azd ext install microsoft.foundry`, teda spôsob inštalácie, ktorý lekcie
  učia, takže nová verzia z upstreamu sa objaví skôr, než sa dostane k študentom. Balík
  `microsoft.foundry` neobsahuje rozšírenie Beta evaluations
  (`azure.ai.evaluations`, ktoré používa `azd ai eval`) ani rozšírenie Beta dataset
  (`azure.ai.dataset`, ktoré používa `azd ai dataset`); lekcie, ktoré ich potrebujú, ich inštalujú explicitne.
  Čistá inštalácia ukázala, že príkazy na čistenie v Lekcii 9 neprešli kontrolou
  dokumentácie, kým nebolo toto rozšírenie pripnuté.
- Pridali sme offline testy kontraktov úložiska (`tests/test_repository_contracts.py`). Spustenie kontroly CI
  nad zámerne poškodeným manifestom ukázalo, že `azd ai agent doctor --local-only` neoveruje
  existenciu vstupného bodu nasadenia kódu, preto testy kontrolujú priečinok projektu, vstupný bod, Dockerfile a zdokumentované premenné každej definície azd.
  Zlyhajú aj vtedy, ak testovacia sada nie je zapojená do CI, a prehľadávajú zdrojový kód, či neobsahuje vyradené modely, zastarané klienty ani živé identifikátory či tajné údaje.
  Každé pravidlo sme overili tak, že pri vopred vloženom porušení zlyhalo bez vypísania zodpovedajúcej hodnoty.
  Pridali sme kontrolu dokumentácie,
- , ktorá vyhľadáva `.github/scripts/check_azd_docs.py`príkazy v `azd` ukážkach Markdown a blokoch GitHub Actions
  voči nainštalovanému CLI `run:` a zlyhá `--help`pri neznámom podpríkaze alebo príznaku. V CI sa spúšťa s verziami rozšírení pripnutými v
  , a každý týždeň s najnovším vydaním, aby sa premenovaný príznak zachytil
  `.github/azd-extensions.txt`skôr, než naň narazí študent. Záverečné lokálne spustenie v čistej konfigurácii azd obsahujúcej iba
  pripnuté rozšírenia skontrolovalo 337 príkazov
  a 64 rôznych (bez zastaraných príkazov. Pri skoršom skúšobnom spustení) dokumentu so šiestimi vopred vloženými chybami boli oznámené všetky.
  Zdokumentovali sme životný cyklus modelov a pridali týždennú kontrolu. Microsoft Learn uvádza, že
- sa prestane podporovať `gpt-5-codex` 17. marca 2027 a
  13. júla 2027, preto to teraz uvádza koreňový súbor README a `gpt-5.1` a vysvetľujú, ako prejsť na novší model. `AGENTS.md` číta plán
  vyradenia, vyhľadá všetky modely uvedené v zdrojových súboroch, upozorní 180 dní pred vyradením a `.github/scripts/check_model_lifecycle.py` zlyhá 60 dní pred ním. Spúšťa sa podľa týždenného plánu, nie pri pull requestoch. Samotné modely
  kurzu sa nemenia a aj naďalej si pred uvedenými dátumami vyžadujú rozhodnutie.
  Lekcie 1–7 sme spustili naživo v projekte Microsoft Foundry
  a opravili sme zistené problémy.
- Klient v Lekcii 7 teraz pred zavolaním servera načíta kartu agenta A2A a server už neopakuje (`gpt-5.1`) záverečnú odpoveď. Prvý živý test dymu hostovaného agenta z Lekcie 4 odpovedal na
  otázku mimo svojho zamerania, preto sú jeho pokyny k rozsahu prísnejšie a celá súprava testov dymu teraz prechádza. Jedna
  ukážka z Lekcie 2, ktorá vyžaduje osobný token GitHub, sa nespustila a kroky Lekcie 5 na používanie vlastného
  úložiska a hostiteľa schopností sa naživo nevykonali.
  Pridali sme
  Lekciu 9: Agent Optimizer
- ukážkovú [, ktorá obsahuje optimalizačný cyklus riadený vyhodnocovaním a kontrolu kandidátov. Víťaz pri živom teste zlepšil namerané](./lesson-9-agent-optimizer/README.md) (skóre, ale príliš sa prispôsobil malej množine údajov, preto lekcia vyžaduje pred použitím vyhodnotenie na oddelenej množine.)Pridali sme
  Lekciu 10: Routines
  ukážkovú
- , ktorá obsahuje plánované a [udalostiam spúšťané behy agentov, históriu behov, správu životného cyklu a čistenie. Jednorazové a päťminútové](./lesson-10-routines/README.md) (cron rutiny sme otestovali naživo; cesty spúšťané udalosťami sú zdokumentované, ale neoverené.)Pridali sme
  Lekciu 11: Hlasoví agenti
  , ktorá sa zaoberá spravovanou hlasovou cestou vo všeobecnej dostupnosti
- a hranicami ukážkovej verzie v oblasti realtime, telefonovania a súvisiacich funkcií. Klienti s textovým vstupom a WAV [boli otestovaní naživo; čistý](./lesson-11-voice-agents/README.md)a vstup z mikrofónu zostávajú neoverené.
  Pridali sme
  Lekciu 12: Monitorovanie v produkcii `azd deploy` , ktorá sa zaoberá
- trasami Application Insights, KQL a priebežným vyhodnocovaním. Záverečné filtrované dotazy na behy, objem a [chyby sme znova spustili naživo; počítajú serverové rozsahy agenta iba raz.](./lesson-12-production-monitoring/README.md)Pridali sme
  Lekciu 13: CI
  CD pre agentov
- , ktorá obsahuje šablóny GitHub Actions [na offline kontroly pull requestov, dymové testy prípravného prostredia, brány vyhodnocovania, povýšenie a návrat k predchádzajúcej verzii./Príkazy sme zopakovali na dočasnom projekte; nespustilo sa ani spustenie hostované na GitHube, ani](./lesson-13-agent-cicd/README.md)nebolo spustené.
  Pridali sme
  Lekciu 14: Pamäť a zručnosti
  `azd pipeline config` ukážkovú
- , ktorá sa zaoberá [pamäťou naprieč konverzáciami, izoláciou používateľov, odstraňovaním pamäte a verzovanými opakovane použiteľnými zručnosťami. Pracovné postupy](./lesson-14-memory-and-skills/README.md) (SDK sme otestovali naživo; operácie)CLI zostávajú neoverené.
  2. decembra 2026
  Pridali sme `azd ai skill` Výber typu agenta

## v Lekcii 1: Foundry prompt, hlasový prompt a hostovaní agenti;

### priame volania Responses API; deklaratívni agenti a agenti s vlastným modulom v Microsoft 365 Copilot; a
- **prostredie Microsoft Copilot ako voľbu prostredia, nie ako ďalší typ agenta.** Krátke vysvetlenia v Lekciách 4–7 objasňujú, prečo Developer Onboarding Agent používa hostovaného
  agenta, ako nástroje Toolbox pokrývajú rôzne typy agentov a ako sa vstavaní podriadení agenti líšia od sieťových partnerov A2A.
  Porovnanie pre produkčné prostredie, položka kontrolného zoznamu riadenia prostredia a cvičenie na klasifikáciu scenárov
- v Lekcii 5, ako aj aktuálne zdrojové odkazy v každej lekcii.
  Zmenili sme
- Overili sme aktualizáciu podľa dokumentácie Microsoftu z
  2. decembra 2026

### Prostredie Microsoft
- Copilot v Foundry zostáva **v ukážkovej verzii**. s výberom iba pri vytváraní, bez podpory
  vlastného modelu a bez odporúčania na použitie v produkcii. **(Rozlíšili sme ukážkovú verziu inovácie v Copilot Studio)**, ktorá vytvorí nového agenta prostredia z
  štandardného agenta, od voľby prostredia v Foundry dostupnej iba pri vytváraní.
- Opravili sme zastarané pokyny: **(Azure AI User → Foundry User)**, bezplatné
  nepretržité sledovanie →
- explicitne nakonfigurovaná telemetria s možnými poplatkami, prebiehajúca migrácia → už **migrovaná ukážka a tvrdenia o Code Interpreter → dodaná ukážka kódovania založená iba na modeli.**, Oddelili sme privátne siete od základnej voľby/štandardného úložiska: BYO virtuálne siete
  podporujú oboje. Zachovali sme rozlíšenie medzi Hosted Agent a Capability Host.
  Označili sme skoršie úryvky SDK Toolbox ako historické alebo ilustračné a pridali odkazy na aktuálne pokyny na správu
- bez zmeny ukážok kódu alebo pripnutých závislostí. Spresnili sme, že migračná príručka/zaznamenáva signatúry SDK z júla, nie aktuálne verzie závislostí.
  Nahradili sme zástupný text o budúcich možnostiach hostovania v koreňovom súbore README prehľadom typov agentov a
- pokyny o vyradení GitHub Models sme zmenili na minulý čas.
  Opravili sme presunuté odkazy na zdroje ChatKit a A2A, namiesto programového koncového bodu sme prepojili dokumentáciu Learn MCP
  a z Lekcie 4 odstránili neexistujúcu položku plánu implementácie.
- Zastarané
  Odstránené
- Deklaratívne pracovné postupy Foundry
  v ukážkovej verzii

### boli vyradené 1. decembra 2026 / Použite kódovo založenú
- **orchestráciu s Microsoft Agent Framework v hostovanom agentovi. Tým sa nerušia pracovné postupy Agent (Framework. Pozrite si) pokyny k migrácii služby.** zostáva referenciou k SDK z júla 2026, nie príručkou k zmene služby.
  13. júla 2026
  Pridali sme [Hygiena úložiska pri verejnom zdieľaní](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` — posilnili sme zabezpečenie

## vyhradenou sekciou

### Python
- **notebookov** tajomstiev `.gitignore` a operačných systémov
  varianty súborov env, pričom sme zachovali všetky / súbory sledované systémom verziovania. Pridali sme tento / , príručku pre agenta / pre prispievateľov (a súbory zručností kurzu. `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)Zmenili sme `*.env.example`
  Pripravili sme úložisko na verejné zdieľanie: zverejnené dokumenty sme očistili od osobných identifikátorov a identifikátorov živého prostredia `CHANGELOG.md`— názvov účtov, projektov, skupín prostriedkov a identít — `AGENTS.md` a internú správu o analýze nedostatkov/modernizácie
  sme presunuli mimo úložiska; jej súhrn určený študentom je uvedený v tomto

### zázname zmien
- Kompletná technická, terminologická a kurikulárna aktualizácia zosúlaďujúca kurz s platformou
  (Microsoft Foundry 2026) Pozrite si
  podrobnosti migrácie na úrovni kódu./Pridali sme (Lekciu 5 – Hostovaní agenti v produkcii
  : Hosted Agents a Capability Hosts, vlastné úložisko Cosmos DB).

## [2026 Foundry modernisation]

Storage
**AI Search, pamäť a uchovávanie vlákien konverzácie,** schvaľovacie pracovné postupy hostovaného MCP a kontrolný zoznam riadenia. `MIGRATION-GUIDE.md` Lekciu 6 – Microsoft Toolbox

### : definujte nástroje raz a spravujte ich
- **centrálne, spolu so spustiteľnou ukážkou použitia** (`lesson-5-hosted-agents-production/`)ktorá pristupuje k Toolbox prostredníctvom
  jediného koncového bodu MCP. / Lekciu 7 – Multi-Agent a A2A / : sprístupnite agenta cez otvorený protokol
  Agent-to-Agent
- **A2A** (`lesson-6-toolbox/`)a použite vzdialeného agenta ako partnera
  . Overené naživo od začiatku do konca. (`toolbox_agent.py`) Upravené
  Nová položka
- **Príručka agenta pre prispievateľov** (`lesson-7-multi-agent-a2a/`)a
  súbory (kurzových zručností) Nahradili sme (`a2a_server.py`) Niečo
  (`a2a_client.py`)nepodstatné
- **Agent na odporúčanie úloh** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje scenár 2 lekcie 1 pomocou vzdialeného servera GitHub MCP ako nástroja.
- **Skript na nastavenie vektorového úložiska** (`setup_vector_store.py`): vytvára a napĺňa vektorové úložisko
  od ktorého závisí agent na vyhľadávanie zamestnancov (spomenutý skôr, ale chýbajúci).
- **CI smoke test + statická kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): jedna `static` úloha spúšťa
  `py_compile` a markdown-link-check pri každom PR/pushi; jedna `smoke` úloha spúšťa akciu
  AI Smoke Test na nasadenom hostovanom agentovi (OIDC, `workflow_dispatch`).
- **Predpoklady a pokyny na nastavenie** doplnené do každej lekcie a do koreňového README
  (Python 3.12+, `az login`pokyny k modelom, náklady a čistenie).
- **Nový hlavný dokument**: `MIGRATION-GUIDE.md`.

### Zmeny
- **Zmena názvu**: *Azure AI Foundry* → **Microsoft Foundry** v celom kurze.
- **Migrácia SDK** na aktuálne rozhranie Microsoft Agent Frameworku — ukážky teraz používajú
  `agent-framework` `1.2.0` s `FoundryChatClient` a **Responses API**, ktoré nahrádza
  predchádzajúce `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzory.
- **Pripnuté závislosti**: `requirements.txt` teraz pripína `agent-framework`, `agent-framework-foundry`
  a súvisiace balíky namiesto inštalácie nepripnutých predbežných verzií, vďaka čomu sú ukážky reprodukovateľné.
- **Premenné prostredia** zosúladené naprieč `deploy.py`, `agent.yaml`, `main.py` a
  `.env.example` súbormi.
- Architektonické diagramy v README a agentov/katalóg scenárov prepísaný tak, aby zodpovedal dodanému kódu.

### Opravy
- Opravený nefunkčný odkaz v koreňovom README na lekciu 4 (`lesson-4-agentdeployment`).
- Doplnený predtým prázdny README lekcie 3 (vyhodnocovanie + observabilita).
- Nahradený zastaraný `asyncio.get_event_loop().run_until_complete` vzor v agentovi na
  odporúčanie učenia.

### Zastarané / Odstránené
- Odstránené všetky použitia vyradených modelov **GPT-4o / GPT-4.1** . Ukážky chatu a vyhodnocovania teraz používajú
  **gpt-5.1**; ukážky kódovania používajú **gpt-5-codex**.
- Zdokumentované, že **GitHub Models** bude vyradený (30. júla 2026); kurz poskytuje všetky modely
  prostredníctvom Microsoft Foundry a nezávisí od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->