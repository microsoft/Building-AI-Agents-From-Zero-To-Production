# Záznam zmien

Všetky významné zmeny v kurze **Building AI Agents from Zero to Production** sú zdokumentované tu&#46;

Formát vychádza z projektu [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tento kurz je priebežne sa vyvíjajúci učebný plán, nie verzovaný softvérový balík, preto sú položky usporiadané
podľa dátumu nasadenia zmien, nie podľa čísla sémantickej verzie&#46;

## 10&#46; decembra 2026

- Pridaná [Lekcia 8&#58; Hostovaní agenti vo vlastnom klastri AKS](./lesson-8-hosted-agents-on-aks/README.md)
  pre **verejnú ukážku** možnosti použitia vlastného klastra AKS&#46; Vysvetľuje, kedy ju zvoliť, spoločný prevádzkový
  model a identity, obmedzenia verzie Preview (vrátane nemožnosti nasadenia zdrojového kódu, takže je potrebný
  obraz kontajnera), sieťové pripojenie a povolenia, ako aj postup nasadenia, volania a monitorovania&#46;
  Súčasťou je ukážkový agent založený na kontajneri, ktorý používa `azure.yaml` a používa
  `agentHosting`, ako aj offline `aks_preflight.py` nástroj, ktorý kontroluje klaster AKS podľa
  zdokumentovaných požiadaviek&#46; Pridaná je nová `aks-hosted-agents` zručnosť a offline testy&#46; Ukážkový
  agent a jeho obraz kontajnera boli spustené v živom `gpt-5.1` nasadení mimo AKS&#46;
  Zriaďovanie klastra, nasadenie do AKS a monitorovanie vychádzajú z Microsoft Learn a oficiálnej
  ukážky a neboli vykonané od začiatku do konca, pretože vyžadujú predplatné s povolenou verziou Preview a
  fakturované uzly Kata&#46;
- Pridané laboratórium pre [agenta s uloženou výzvou a testovacie prostredie Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Účastníci môžu porovnať verzovanú definíciu výzvy, testovacie prostredie Preview s pracovným priestorom
  pre súbory pre každú konverzáciu a existujúce hostované prostredie Python&#46; Ukážka testovacieho prostredia povoľuje čítanie súborov/a zápis
  bez povolenia príkazov shellu, načítavania z webu ani podagentov&#46;
- Spustiteľné ukážky boli aktualizované na kompatibilné verzie SDK s pevne určenými verziami&#46; Opravená bola registrácia DevUI,
  indexovanie vektorového úložiska, vstupy na vyhodnotenie, hostované nasadenie, prehrávanie konverzácií ChatKit,
  autentifikované zisťovanie Toolbox a spracovanie požiadaviek A2A/a odpovedí&#46;
- Rozšírené [CI kurzu](./README.md#validate-the-samples) z kompilácie bajtového kódu a odkazov v zmenených dokumentoch na testy zmlúv za behu, kontroly frontendu, zostavenia kontajnerov, ktoré spúšťajú hostovaného agenta z lekcie 4
  a agenta AKS z lekcie 8, kontroly definícií azd a všetkých udržiavaných súborov Markdown&#46;
  Žiadosti o zlúčenie a týždenné spustenia nevyžadujú poverenia Azure&#46; Samostatný manuálny test možno
  nasmerovať na existujúce hostované nasadenie, predvoleného agenta s výzvou alebo nasadenie spravovaného testovacieho prostredia&#46; Pracovné postupy GitHub Actions
  sa kontrolujú pomocou actionlint vrátane šablón nasadenia a vyhodnocovania z lekcie 13&#46;
  Prvé spustenie na GitHub&#45;hosted runneri odhalilo dve chyby, ktoré lokálne spustenia neodhalili&#58; lychee 0&#46;24 zmenil zabalenie
  svojho archívu, preto sa kontrola odkazov presunula na verziu
  2&#46;9&#46;0 a sondy kontajnera `lychee-action` teraz opakujú pokus pri každej chybe pripojenia, pretože Docker v Linuxe obnovuje pripojenie k zverejnenému portu
  dovtedy, kým nezačne počúvať server v kontajneri&#46;
  Rozšírený Dependabot okrem GitHub Actions aj na sedem súborov požiadaviek Pythonu s pevne určenými verziami, frontend ChatKit
- a základné obrazy kontajnerov&#46; Aktualizácie sa združujú do týždenných žiadostí o zlúčenie, po
  sedemdňovom odklade, aby ich pracovný postup validácie kurzu otestoval pred zlúčením&#46;
  Overená sada nástrojov bola aktualizovaná na verzie
- azd 1&#46;40&#46;2 **a rozšírenia Foundry Agents** 1&#46;3&#46;1 **predtým**
  (&#46; Žiadosti o zlúčenie testujú tieto verzie s pevne určenými číslami&#46; Týždenné spustenie testuje aj `1.0.0-beta.22`)najnovšiu verziu azd a
  , čo je spôsob inštalácie, ktorý lekcie `azd ext install microsoft.foundry`učia, takže sa v ňom nové vydanie upstreamu objaví skôr, než sa dostane k účastníkom&#46; Balík
  neobsahuje rozšírenie Beta evaluations
  `microsoft.foundry` , ktoré používa
  (`azure.ai.evaluations`rozšírenie Beta dataset `azd ai eval`) , ktoré používa
  (`azure.ai.dataset`; lekcie, ktoré ich potrebujú, ich inštalujú výslovne&#46; `azd ai dataset`)Spustenie čistej inštalácie ukázalo, že príkazy na vyčistenie v lekcii 9 neprešli kontrolou dokumentácie, kým nebolo toto rozšírenie pripnuté na konkrétnu verziu&#46;
  Pridané offline testy zmlúv repozitára
  &#46; Kontrola CI
- vykonaná s úmyselne poškodeným manifestom ukázala, že (`tests/test_repository_contracts.py`)neoveruje existenciu vstupného bodu nasadenia kódu, preto testy kontrolujú priečinok projektu,
  vstupný bod, Dockerfile a zdokumentované premenné pre každú definíciu azd&#46; Zlyhajú aj vtedy, keď testovacia sada nie je `azd ai agent doctor --local-only` zapojená do CI, a prehľadávajú zdrojové súbory, či neobsahujú vyradené modely, zastaraných klientov ani živé identifikátory či tajné údaje&#46;
  Každé pravidlo sa overilo tak, že zlyhalo pri vloženom porušení bez vypísania zodpovedajúcej hodnoty&#46;
  Pridaná kontrola dokumentácie,
  , ktorá rozpoznáva
  príkazy v
- ukážkach Markdown a blokoch GitHub Actions `.github/scripts/check_azd_docs.py`podľa nainštalovaného rozhrania CLI `azd` a zlyhá
  pri neznámem podpríkaze alebo príznaku&#46; V CI sa spúšťa s verziami rozšírení pripnutými v `run:` , a týždenne s najnovším vydaním, takže premenovaný príznak sa zachytí `--help`skôr, než naň narazí účastník&#46; Záverečné lokálne spustenie v čistej konfigurácii azd obsahujúcej iba
  pripnuté rozšírenia skontrolovalo 337 príkazov
  `.github/azd-extensions.txt`64 rôznych
  bez zastaraných príkazov&#46; Pri skoršej sonde
  dokument s šiestimi vloženými chybami nahlásil všetkých šesť&#46; (Zdokumentovaný životný cyklus modelov a pridaná týždenná ochranná kontrola&#46; Microsoft Learn uvádza, že modely) budú vyradené
  17&#46; marca 2027 a
- 13&#46; júla 2027, preto o tom teraz informujú koreňový súbor README a `gpt-5-codex` a vysvetľujú, ako prejsť na novší model&#46;
  načíta plán vyradenia z Learn, vyhľadá každý model uvedený v zdrojových súboroch a upozorní 180 dní pred vyradením; `gpt-5.1` zlyhá 60 dní pred ním&#46; Spúšťa sa podľa týždenného plánu, nie pri žiadostiach o zlúčenie&#46; Samotné modely kurzu `AGENTS.md` sa nezmenili a pred uvedenými dátumami je stále potrebné rozhodnúť, čo s nimi&#46;
  Lekcie 1–7 boli spustené v živom projekte Microsoft Foundry `.github/scripts/check_model_lifecycle.py` a na základe zistení boli vykonané opravy&#46;
  Klient v lekcii 7 teraz pred zavolaním servera načíta kartu agenta A2A a server už neopakuje
  záverečnú odpoveď&#46; Pri prvom živom testovaní agenta hostovaného v lekcii 4 sa odpovedalo na
  nesúvisiacu požiadavku, preto sú pokyny k rozsahu prísnejšie a celá testovacia sada teraz prechádza&#46; Jedna
- ukážka v lekcii 2, ktorá vyžaduje osobný token GitHub, nebola spustená a kroky lekcie 5 na použitie vlastného (`gpt-5.1`) úložiska a hostiteľa schopností neboli testované naživo&#46;
  Pridaná
  Lekcia 9&#58; Agent Optimizer
  vo verzii Preview
  , s cyklom optimalizácie a kontroly kandidátov riadeným vyhodnocovaním&#46; Víťaz dosiahol vyššie namerané
  skóre, ale príliš sa prispôsobil malej množine údajov, preto lekcia pred použitím vyžaduje vyhodnotenie na odloženej množine&#46;
- Pridaná [Lekcia 10&#58; Routines](./lesson-9-agent-optimizer/README.md) (vo verzii Preview), s plánovanými a
  udalosťami spúšťanými behmi agentov, históriou spustení, správou životného cyklu a čistením&#46; Jednorazové a päťminútové
  rutiny cron boli otestované naživo; cesty spúšťané udalosťami sú zdokumentované, ale neoverené&#46;
- Pridaná [Lekcia 11&#58; Hlasoví agenti](./lesson-10-routines/README.md) (pokrytie všeobecne dostupnej cesty spravovaného hlasu)a hraníc verzie Preview pre funkcie realtime, telephony a súvisiace možnosti&#46; Klienti s textovým vstupom a WAV
  boli otestovaní naživo; čistý
  a vstup z mikrofónu zostávajú neoverené&#46;
- Pridaná [Lekcia 12&#58; Monitorovanie v produkcii](./lesson-11-voice-agents/README.md)pokrytie
  trasovaní Application Insights, KQL a priebežného vyhodnocovania&#46; Záverečné filtrované dotazy na behy, objem a
  chyby boli znovu spustené naživo a počítajú serverové rozsahy agenta iba raz&#46; `azd deploy` Pridaná
- Lekcia 13&#58; CI [CD pre agentov](./lesson-12-production-monitoring/README.md)so šablónami GitHub Actions
  na offline kontroly žiadostí o zlúčenie, dymové testy v prípravnom prostredí, brány vyhodnocovania, nasadenie a návrat k predchádzajúcej verzii&#46;
  Príkazy sa prehrali v dočasnom projekte; nespustilo sa ani vykonanie na GitHub&#45;hosted runneri, ani
- nebolo spustené&#46; [Pridaná/Lekcia 14&#58; Pamäť a zručnosti](./lesson-13-agent-cicd/README.md)vo verzii Preview
  pokrytie
  pamäte medzi konverzáciami, izolácie používateľov, odstránenia pamäte a verzovaných opakovane použiteľných zručností&#46; Pracovné postupy
  `azd pipeline config` SDK boli otestované naživo;
- operácie CLI zostávajú neoverené&#46; [2&#46; decembra 2026](./lesson-14-memory-and-skills/README.md) (Pridané)Výber typu agenta
  v lekcii 1&#58; agent Foundry prompt, hlasový agent prompt a hostovaní agenti;
  priame volania rozhrania Responses API; deklaratívni agenti a agenti s vlastným modulom v Microsoft 365 Copilot; a `azd ai skill` testovacie prostredie Microsoft Copilot ako možnosť behového prostredia, nie ďalší typ agenta&#46;

## Stručné prepojenia v lekciách 4–7 vysvetľujú, prečo agent Developer Onboarding používa hostovaného

### agenta, ako Toolbox prepája rôzne typy agentov a čím sa vstavaní podagenti líšia od sieťových partnerov A2A&#46;
- **Porovnanie pre produkciu, položka kontrolného zoznamu správy behového prostredia a cvičenie na klasifikáciu scenárov** v lekcii 5 a aktuálne odkazy na zdroje v každej lekcii&#46;
  Zmenené
  Obnovenie bolo overené podľa dokumentácie Microsoftu z
- 2&#46; decembra 2026
  Testovacie prostredie Microsoft
- Copilot vo Foundry zostáva vo verzii
  Preview

### s výberom iba pri vytváraní, bez podpory vlastných
- modelov a bez odporúčania na produkčné použitie&#46; **Rozlíšený proces inovácie v Copilot Studio vo verzii**. Preview
  ktorý vytvorí nového agenta testovacieho prostredia zo **(štandardného agenta, od výberu behového prostredia vo Foundry, ktorý je dostupný iba pri vytváraní&#46;)**, Opravené zastarané pokyny&#58;
  Azure AI User → Foundry User
- bezplatné **(nepretržité trasovanie →)**, výslovne nakonfigurovaná telemetria s možnými poplatkami, migrácia prebieha → už
  migrovaná ukážka a tvrdenia o Code Interpreter → dodaná ukážka kódovania založená iba na modeli&#46;
- Oddelené súkromné sieťové pripojenie od základnej **možnosti štandardného úložiska&#58; vlastné virtuálne sieťové pripojenie**, podporuje oboje&#46; Zachované rozlíšenie medzi hostovaným agentom a hostiteľom schopností&#46;/Staršie úryvky SDK pre Toolbox sú označené ako historické alebo ilustračné a doplnené o odkazy na aktuálne pokyny
  na správu bez zmeny ukážok kódu alebo pripnutých závislostí&#46; Spresnené je, že migračná príručka
  uvádza signatúry SDK z júla, nie aktuálne verzie závislostí&#46;
- Zástupný text o budúcich možnostiach hostovania v koreňovom súbore README bol nahradený prehľadom typov agentov a/pokyny k vyradeniu GitHub Models boli prepísané do minulého času&#46;
  Opravené odkazy na presunuté zdroje ChatKit a A2A, pridaný odkaz na dokumentáciu Learn MCP namiesto jej
- programového koncového bodu a z lekcie 4 odstránená neexistujúca položka plánu implementácie&#46;
  Zastarané
  Odstránené
- Deklaratívne pracovné postupy Foundry
  vo verzii Preview
- vyradené 1&#46; decembra 2026
  Používajte orchestrace založené na kóde

### s Microsoft Agent Framework v hostovanom agentovi&#46; Toto neznamená vyradenie pracovných postupov Agent / Framework&#46; Pozrite si
- **pokyny k migrácii služby (zostávajú referenciou SDK z júla 2026, nie príručkou zmien služby&#46;) 13&#46; júla 2026.** Pridané
  Hygiena repozitára pri verejnom zdieľaní
  — zabezpečený [pomocou vyhradených sekcií pre](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` Python

## notebooky

### tajné údaje
- **a operačné systémy** varianty súborov env, pričom všetky `.gitignore` zostali sledované&#46; Pridané toto
  , / príručka pre prispievateľov / pre agenta a súbory zručností kurzu&#46; / Zmenené (Repozitár pripravený na verejné zdieľanie&#58; z publikovanej dokumentácie boli odstránené osobné identifikátory a identifikátory živých prostredí `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)&#40;názvy účtov, projektov, skupín prostriedkov a identít&#41; `*.env.example`
  a interná `CHANGELOG.md`modernizácia `AGENTS.md` správy o analýze nedostatkov bola presunutá mimo repozitára/jej súhrn určený účastníkom je v tomto
  zázname zmien

### Kompletná technická, terminologická a učebná aktualizácia zosúlaďujúca kurz s platformou
- Microsoft Foundry 2026
  (&#46; Podrobnosti o migrácii na úrovni kódu nájdete v) Pridaná
  Lekcia 5 – Hostovaní agenti v produkcii/&#58; hostovaní agenti a hostitelia schopností, vlastná databáza Cosmos DB (Storage
  AI Search, pamäť a uchovávanie vlákien,).

## [2026 Foundry modernisation]

pracovné postupy schvaľovania hostovaného MCP a kontrolný zoznam správy&#46;
**Lekcia 6 – Microsoft Toolbox** &#58; definovanie nástrojov raz a ich centrálna správa `MIGRATION-GUIDE.md` a spustiteľná ukážka použitia

### prístupu k nástrojovej súprave cez
- **jeden koncový bod MCP&#46;** (`lesson-5-hosted-agents-production/`)Lekcia 7 – Multi&#45;Agent a A2A
  &#58; sprístupnenie agenta prostredníctvom otvoreného protokolu / Agent&#45;to&#45;Agent / A2A
  a použitie vzdialeného agenta ako partnera
- **&#46; Overené naživo od začiatku do konca&#46;** (`lesson-6-toolbox/`)Agent na odporúčanie úloh
  implementuje scenár 2 z lekcie 1 s použitím vzdialeného servera MCP GitHub ako nástroja&#46; (`toolbox_agent.py`) Skript na nastavenie vektorového úložiska
  &#58; vytvorí a naplní vektorové úložisko
- **od ktorého závisí agent na vyhľadávanie zamestnancov** (`lesson-7-multi-agent-a2a/`)a ktoré bolo predtým uvedené, ale chýbalo&#46;
  Nástroj (na kontrolu) požiadaviek (`a2a_server.py`) klastra
  (`a2a_client.py`)AKS
- **je** (`lesson-2-agent-development/task-recommendation-agent.py`):
  súčasťou ukážky
- **súboru** (`setup_vector_store.py`)README
  v koreňovom priečinku (repozitára&#46;).
- **CI smoke test + statická kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): `static` úloha spúšťa
  `py_compile` kontrolu markdown-link-check pri každom PR/pushnutí; úloha `smoke` spúšťa test AI Smoke Test
  akciu voči nasadenému hostovanému agentovi (OIDC, `workflow_dispatch`).
- **Predpoklady a pokyny na nastavenie** pridané do každej lekcie aj do koreňového README
  (Python 3.12+, `az login`, pokyny k modelom, náklady a vyčistenie).
- **Nový hlavný dokument**: `MIGRATION-GUIDE.md`.

### Zmenené
- **Premenovanie značky**: *Azure AI Foundry* → **Microsoft Foundry** v celom kurze.
- **Migrácia SDK** na aktuálne rozhranie Microsoft Agent Frameworku — ukážky teraz používajú
  `agent-framework` `1.2.0` s `FoundryChatClient` a **Responses API**, namiesto
  starších `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorov.
- **Uzamknuté závislosti**: `requirements.txt` teraz uzamyká `agent-framework`, `agent-framework-foundry`
  a súvisiace balíky namiesto inštalovania predbežných verzií bez pevne určenej verzie, vďaka čomu sú ukážky reprodukovateľné.
- **Premenné prostredia** zosúladené naprieč `deploy.py`, `agent.yaml`, `main.py` a
  `.env.example` súbormi.
- Diagramy architektúry v README a katalóg scenárov agentov/prepísaný tak, aby zodpovedal dodanému kódu.

### Opravené
- Opravený nefunkčný odkaz v koreňovom README na lekciu 4 (`lesson-4-agentdeployment`).
- Vytvorené predtým prázdne README lekcie 3 (hodnotenia + observabilita).
- Nahradený zastaraný `asyncio.get_event_loop().run_until_complete` vzor v
  agentovi learning-recommendation.

### Zastarané / Odstránené
- Odstránené všetko používanie vyradených **GPT-4o / GPT-4.1** modelov. Ukážky chatu a hodnotenia teraz používajú
  **gpt-5.1**; ukážky programovania používajú **gpt-5-codex**.
- Zdokumentované, že **GitHub Models** sa vyraďuje (30. júla 2026); kurz poskytuje všetky modely
  prostredníctvom Microsoft Foundry a nezávisí od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->