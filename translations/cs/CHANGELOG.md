# Protokol změn

Všechny významné změny v kurzu **Tvorba agentů AI od nuly až po produkční nasazení** jsou zaznamenány zde&#46;

Formát vychází z projektu [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tento kurz je průběžně rozvíjené kurikulum, nikoli verzovaný softwarový balíček, proto jsou záznamy seskupeny
podle data, kdy byla daná sada změn začleněna, nikoli podle čísla sémantické verze&#46;

## 11&#46; prosince 2026

- Aktualizován základní obraz veřejného vývojového kontejneru na
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, přičemž zůstalo zachováno
  běhové prostředí Pythonu 3&#46;12 a výslovné připnutí hlavní verze obrazu&#46;
- Přidáno pokrytí CI, které sestaví celý vývojový kontejner, spustí jeho příkaz pro nastavení,
  ověří závislosti a spustí kořenovou testovací sadu jako uživatel bez oprávnění root `vscode` &#46;
  Offline test kontraktu zabraňuje tomu, aby aktualizace obrazu tiše změnily verzi Pythonu
  bez aktualizace matice CI kurzu&#46;

## 10&#46; prosince 2026

- Přidána [Lekce 8&#58; Hostovaní agenti ve vlastním clusteru AKS](./lesson-8-hosted-agents-on-aks/README.md)
  pro **verzní** možnost použití vlastního AKS&#46; Vysvětluje, kdy ji zvolit, sdílený provozní
  model a identity, omezení verze Preview (včetně nemožnosti nasadit zdrojový kód, takže je nutný obraz
  kontejneru), síťové prostředí a oprávnění a postup nasazení, vyvolání a monitorování
  ukázku&#46; Obsahuje ukázkového agenta v kontejneru s `azure.yaml` využívajícím
  `agentHosting`a offline `aks_preflight.py` nástrojem, který ověřuje cluster AKS podle
  zdokumentovaných požadavků&#46; Součástí je nová `aks-hosted-agents` dovednost a offline testy&#46; Spustili jsme
  ukázkového agenta a jeho obraz kontejneru v živém `gpt-5.1` nasazení mimo AKS&#46;
  Zřizování clusteru, nasazení do AKS a monitorování vycházejí z Microsoft Learn a oficiální
  ukázky&#46; Nebyly ověřeny od začátku do konce, protože vyžadují předplatné s povolenou verzí Preview a
  placené uzly Kata&#46;
- Přidána laboratoř pro [agenta s uloženou výzvou a testovací prostředí Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Studenti mohou porovnat verzovanou definici výzvy, testovací prostředí ve verzi Preview s pracovním prostorem
  pro soubory pro jednotlivé konverzace a stávající hostované běhové prostředí Pythonu&#46; Ukázka testovacího prostředí povoluje čtení/a zápis
  souborů, aniž by povolovala příkazy shellu, načítání z webu nebo podřízené agenty&#46;
- Spustitelné ukázky byly aktualizovány na kompatibilní, připnuté komponenty SDK&#46; Opravena registrace DevUI,
  indexování vektorového úložiště, vstupy pro vyhodnocování, hostované nasazení, přehrávání konverzací ChatKit,
  ověřování při zjišťování Toolbox a zpracování požadavků a/odpovědí A2A&#46;
- Rozšířeno [CI kurzu](./README.md#validate-the-samples) z kompilace bajtového kódu a odkazů v upravených dokumentech
  na testy kontraktů za běhu, kontroly frontendu a sestavení kontejnerů, které spouštějí hostovaného agenta z lekce 4
  a agenty AKS z lekce 8, kontroly definic azd a veškerého udržovaného Markdownu&#46;
  Pull requesty a týdenní běhy nevyžadují přihlašovací údaje Azure&#46; Samostatný ruční test smoke může
  cílit na existující hostované nasazení, nasazení výchozího agenta s výzvou nebo spravované testovací prostředí&#46; Pracovní postupy GitHub Actions
  se kontrolují pomocí actionlint, včetně šablon nasazení a vyhodnocování z lekce 13&#46;
  První běh na GitHubu odhalil dvě chyby, které se při místních bězích neprojevily&#58; lychee 0&#46;24 změnilo způsob zabalení
  archivu, takže se kontrola odkazů přesunula na `lychee-action` 2&#46;9&#46;0, a sondy kontejneru
  nyní opakují pokus při každé chybě připojení, protože Docker v Linuxu resetuje připojení k publikovanému portu,
  dokud uvnitř kontejneru nezačne naslouchat server&#46;
- Dependabot byl rozšířen z GitHub Actions také na sedm připnutých sad požadavků Pythonu, frontend ChatKit
  a základní obrazy kontejnerů&#46; Aktualizace se seskupují do týdenních pull requestů po
  sedmidenní čekací lhůtě, aby je pracovní postup ověřování kurzu otestoval před sloučením&#46;
- Ověřený řetězec nástrojů byl aktualizován na **azd 1.40.2** a rozšíření **Foundry agents 1&#46;3&#46;1**
  (dříve `1.0.0-beta.22`)&#46; Pull requesty tyto připnuté verze testují&#46; Týdenní běh také testuje
  nejnovější verzi azd a `azd ext install microsoft.foundry`, což je cesta instalace, kterou lekce
  učí, takže se zde objeví nové vydání ještě předtím, než se dostane ke studentům&#46; Balíček
  `microsoft.foundry` neobsahuje rozšíření Beta evaluations
  (`azure.ai.evaluations`, které používají `azd ai eval`) ani rozšíření Beta dataset
  (`azure.ai.dataset`, které používají `azd ai dataset`); lekce, které je potřebují, je instalují výslovně&#46;
  Čistá instalace ukázala, že příkazy pro datové sady v části úklidu lekce 9 neprošly
  kontrolou dokumentace, dokud nebylo toto rozšíření připnuto&#46;
- Přidány offline testy kontraktů úložiště (`tests/test_repository_contracts.py`)&#46; Spuštění kontroly CI
  s úmyslně poškozeným manifestem ukázalo, že `azd ai agent doctor --local-only` neověřuje
  existenci vstupního bodu pro nasazení kódu, proto testy kontrolují složku projektu, vstupní bod, Dockerfile a zdokumentované proměnné pro každou definici azd&#46;
  Selžou také v případě, že testovací sada není zapojena do CI, a prohledávají zdrojové soubory kvůli vyřazeným modelům, zastaralým klientům a živým identifikátorům či tajným údajům&#46;
  Každé pravidlo bylo ověřeno tak, že selhalo při vloženém porušení, aniž by vypsalo odpovídající hodnotu&#46;
  Přidána kontrola dokumentace,
- , která rozpoznává `.github/scripts/check_azd_docs.py`příkazy v `azd` ukázkách Markdownu a blocích GitHub Actions
  podle `run:` nainstalovaného rozhraní CLI a při neznámém podřízeném příkazu nebo příznaku selže&#46; `--help`Spouští se v CI s verzemi rozšíření připnutými v
  , a každý týden s nejnovějším vydáním, takže přejmenovaný příznak se zachytí
  `.github/azd-extensions.txt`dříve, než na něj narazí student&#46; Závěrečný místní běh v čisté konfiguraci azd obsahující pouze
  připnutá rozšíření ověřil 337 příkazů
  s 64 různými (a bez zastaralých příkazů&#46; Dřívější testovací) dokument se šesti vloženými chybami ohlásil všech šest&#46;
  Zdokumentován životní cyklus modelů a přidána týdenní ochranná kontrola&#46; Microsoft Learn uvádí, že model
- bude vyřazen `gpt-5-codex` 17&#46; března 2027 a model
  13&#46; července 2027, proto to nyní uvádí kořenový soubor README i `gpt-5.1` a `AGENTS.md` vysvětlují, jak přejít na novější model&#46;
  Čte `.github/scripts/check_model_lifecycle.py` plán vyřazování z Learn, vyhledá všechny modely uvedené ve zdrojových souborech a upozorní 180 dní před vyřazením a
  selže 60 dní před ním&#46; Spouští se podle týdenního plánu, nikoli při pull requestech&#46; Samotné modely kurzu
  zůstaly beze změny a před uvedenými daty je stále třeba rozhodnout, jak s nimi naložit&#46;
  Lekce 1–7 byly spuštěny na živém projektu Microsoft Foundry
- a opraveny byly zjištěné problémy&#46; (`gpt-5.1`) Klient v lekci 7 nyní před zavoláním serveru načítá kartu agenta A2A a server již neopakuje
  závěrečnou odpověď&#46; První živý test smoke hostovaného agenta z lekce 4 odpověděl na
  nesouvisející požadavek, proto jsou pokyny ohledně rozsahu přísnější a celá sada testů smoke nyní prochází&#46; Jedna
  ukázka z lekce 2, která vyžaduje osobní token GitHubu, nebyla spuštěna a kroky lekce 5 pro vlastní
  úložiště a hostitele schopností nebyly ověřeny za provozu&#46;
  Přidána
- Lekce 9&#58; Optimalizátor agentů [ve verzi Preview](./lesson-9-agent-optimizer/README.md) (s)cyklem optimalizace a kontroly kandidátů řízeným vyhodnocováním&#46; Vítězná varianta v živém testu zlepšila naměřené
  skóre, ale přeučila se na malé datové sadě, proto lekce před použitím vyžaduje vyhodnocení na oddělené testovací sadě&#46;
  Přidána
- Lekce 10&#58; Rutiny [ve verzi Preview](./lesson-10-routines/README.md) (s plánovanými a)událostmi spouštěnými běhy agentů, historií běhů, správou životního cyklu a úklidem&#46; Jednorázové a pětiminutové
  rutiny cron byly ověřeny za provozu; cesty spouštěné událostmi jsou zdokumentovány, ale neověřeny&#46;
  Přidána
- Lekce 11&#58; Hlasoví agenti [, která pokrývá obecně dostupnou spravovanou hlasovou](./lesson-11-voice-agents/README.md)cestu a hranice verze Preview v oblasti realtime, telefonie a souvisejících funkcí&#46; Klienti pro zadaný text a WAV
  byli ověřeni za provozu; čistá
  instalace a vstup z mikrofonu zůstávají neověřené&#46; `azd deploy` Přidána
- Lekce 12&#58; Monitorování v produkci [, která se věnuje](./lesson-12-production-monitoring/README.md)trasám Application Insights, KQL a průběžnému vyhodnocování&#46; Závěrečné filtrované dotazy na běhy, objem a
  chyby byly znovu spuštěny za provozu a počítají serverové rozsahy agenta právě jednou&#46;
  Přidána
- Lekce 13&#58; CI [a CD pro agenty/, se šablonami GitHub Actions](./lesson-13-agent-cicd/README.md)pro offline kontroly pull requestů, testy smoke v přípravném prostředí, brány vyhodnocování, povýšení a návrat k předchozí verzi&#46;
  Příkazy byly znovu spuštěny na dočasném projektu; nebyl spuštěn běh hostovaný na GitHubu ani
  bylo spuštěno&#46;
  `azd pipeline config` Přidána
- Lekce 14&#58; Paměť a dovednosti [ve verzi Preview](./lesson-14-memory-and-skills/README.md) (, která se věnuje)paměti napříč konverzacemi, izolaci uživatelů, mazání paměti a verzovaným opakovaně použitelným dovednostem&#46; Pracovní postupy
  SDK byly ověřeny za provozu;
  operace CLI zůstávají neověřené&#46; `azd ai skill` 2&#46; prosince 2026

## Přidáno

### Výběr typu agenta
- **v lekci 1&#58; agent s výzvou Foundry, agent s hlasovou výzvou a hostovaní agenti;** přímá volání rozhraní Responses API; deklarativní agenti a agenti s vlastním modulem pro Microsoft 365 Copilot; a
  testovací prostředí Microsoft Copilot jako volba běhového prostředí, nikoli další typ agenta&#46;
  Krátká vysvětlení v lekcích 4–7 objasňují, proč Developer Onboarding Agent používá hostovaného
- agenta, jak Toolbox funguje napříč typy agentů a jak se předdefinovaní podřízení agenti liší od síťových protějšků A2A&#46;
  V lekci 5 přibylo produkční srovnání, položka kontrolního seznamu správy běhového prostředí a cvičení klasifikace scénářů
- a aktuální odkazy na zdroje v každé lekci&#46;
  Změněno

### Aktualizace byla ověřena podle dokumentace Microsoftu z
- 2&#46; prosince 2026 **&#46; Testovací prostředí Microsoft**. Copilot ve Foundry zůstává
  ve verzi Preview **(s výběrem dostupným pouze při vytváření, bez podpory)**, vlastního modelu a bez doporučení pro produkční použití&#46;
  Byla rozlišena verze Preview aktualizace Copilot Studio
- ve verzi Preview **(, která vytváří nového agenta testovacího prostředí z)**, standardního agenta, od volby běhového prostředí ve Foundry, která je dostupná pouze při vytváření&#46;
  Opraveny zastaralé pokyny&#58;
- Azure AI User → Foundry User **bezplatné**, průběžné trasování →/výslovně nakonfigurovaná telemetrie s možnými poplatky, probíhající migrace → již
  migrovaná ukázka a tvrzení o Code Interpreter → dodaná ukázka kódování založená pouze na modelu&#46;
  Soukromé síťové prostředí bylo odděleno od základní volby
- standardního úložiště&#58; vlastní virtuální síť/podporuje obojí&#46; Zachováno rozlišení mezi hostovaným agentem a hostitelem schopností&#46;
  Starší ukázky SDK pro Toolbox byly označeny jako historické nebo ilustrativní a doplněny odkazy na aktuální pokyny ke správě
- bez změny ukázek kódu nebo připnutých závislostí&#46; Bylo upřesněno, že průvodce migrací
  zachycuje signatury SDK z července, nikoli aktuální verze závislostí&#46;
  Zástupný text kořenového souboru README o budoucích možnostech hostování byl nahrazen přehledem typů agentů a
- pokyny k vyřazení GitHub Models byly převedeny do minulého času&#46;
  Opraveny přesunuté odkazy na zdroje ChatKit a A2A, dokumentace Learn MCP byla propojena namísto jejího
- programového koncového bodu a z lekce 4 byla odstraněna neexistující položka plánu implementace&#46;
  Zastaralé

### Odebrány / Deklarativní pracovní postupy Foundry
- **ve verzi Preview (byly vyřazeny 1&#46; prosince 2026) &#46; Použijte kódově založenou.** orchestraci s Microsoft Agent Framework v hostovaném agentovi&#46; Tím se nevyřazují pracovní postupy Agent
  Framework&#46; Viz
  pokyny ke migraci služby [zůstává referencí k SDK z července 2026, nikoli průvodcem změnami služby&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 13&#46; července 2026

## Přidáno

### Uspořádání úložiště pro veřejné sdílení
- **— zabezpečeno** vyhrazenou částí pro `.gitignore` Python
  notebooky / tajné údaje / a operační systémy / a variantami souborů env, (přičemž všechny `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)zůstaly sledovány systémem správy verzí&#46; Přidány tento `*.env.example`
  , `CHANGELOG.md`průvodce agenta `AGENTS.md` pro přispěvatele a soubory/dovedností kurzu
  &#46;

### Změněno
- Úložiště bylo připraveno k veřejnému sdílení&#58; z publikované dokumentace byly odstraněny osobní údaje a identifikátory živého prostředí
  (názvy účtů, projektů, skupin prostředků a identit) a interní
  modernizační/analýza nedostatků byla přesunuta mimo úložiště; (její shrnutí pro studenty je v tomto
  protokolu změn).

## [2026 Foundry modernisation]

Kompletní technická, terminologická a kurikulární aktualizace uvádí kurz do souladu s platformou
**Microsoft Foundry 2026** &#46; Podrobnosti o migraci na úrovni kódu najdete `MIGRATION-GUIDE.md` &#46;

### Přidána
- **Lekce 5 – Hostovaní agenti v produkci** (`lesson-5-hosted-agents-production/`)&#58; hostovaní agenti vs&#46;
  hostitelé schopností, vlastní Cosmos DB / Storage / AI Search, paměť a trvalé ukládání vláken,
  pracovní postupy schvalování Hosted MCP a kontrolní seznam správy&#46;
- **Lekce 6 – Microsoft Toolbox** (`lesson-6-toolbox/`)&#58; jednorázová definice nástrojů a jejich centrální správa
  a spustitelná ukázka jejich použití (`toolbox_agent.py`) pro přístup k Toolbox přes
  jediný koncový bod MCP&#46;
- **Lekce 7 – Více agentů a A2A** (`lesson-7-multi-agent-a2a/`)&#58; zpřístupnění agenta prostřednictvím otevřeného protokolu
  Agent-to-Agent (A2A) a použití vzdáleného agenta jako protějšku (`a2a_server.py`) &#46; Ověřeno živě od začátku do konce&#46;
  (`a2a_client.py`)&#46;
- **Agent pro doporučování úloh** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje scénář 2 lekce 1 pomocí vzdáleného serveru MCP GitHub jako nástroje.
- **Skript pro nastavení vektorového úložiště** (`setup_vector_store.py`): vytváří a naplňuje vektorové úložiště
  závisí na něm agent pro vyhledávání zaměstnanců (dříve uvedené, ale chybějící).
- **CI smoke testy + statická kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): úloha `static` spouští
  `py_compile` a markdown-link-check při každém PR/pushi; úloha `smoke` spouští akci AI Smoke Test
  proti nasazenému hostovanému agentovi (OIDC, `workflow_dispatch`).
- **Požadavky a pokyny k nastavení** doplněné do každé lekce a do kořenového souboru README
  (Python 3.12+, `az login`, pokyny k modelům, náklady a úklid).
- **Nový hlavní dokument**: `MIGRATION-GUIDE.md`.

### Změny
- **Přejmenování**: *Azure AI Foundry* → **Microsoft Foundry** v celém kurzu.
- **Migrace SDK** na aktuální rozhraní Microsoft Agent Framework — ukázky nyní používají
  `agent-framework` `1.2.0` s `FoundryChatClient` a **API Responses**, které nahrazuje
  dřívější `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzory.
- **Připnuté závislosti**: `requirements.txt` nyní připínají `agent-framework`, `agent-framework-foundry`
  a související balíčky namísto instalace nepřipnutých předběžných verzí, díky čemuž jsou ukázky reprodukovatelné.
- **Proměnné prostředí** sjednocené napříč `deploy.py`, `agent.yaml`, `main.py` a
  `.env.example` soubory.
- Architektonická schémata v README a katalog/scénářů agentů přepsány tak, aby odpovídaly dodanému kódu.

### Opraveno
- Opraven nefunkční odkaz v kořenovém souboru README na lekci 4 (`lesson-4-agentdeployment`).
- Doplněn dříve prázdný soubor README lekce 3 (vyhodnocování + observabilita).
- Nahrazen zastaralý `asyncio.get_event_loop().run_until_complete` vzor v agentovi pro doporučování výukového obsahu.
  v agentovi pro doporučování výukového obsahu.

### Zastaralé / Odstraněno
- Odstraněno veškeré používání vyřazených **GPT-4o / GPT-4.1** modelů. Ukázky chatu a vyhodnocování nyní používají
  **gpt-5.1**; ukázky programování používají **gpt-5-codex**.
- Zdokumentováno, že **GitHub Models** bude vyřazeno (30. července 2026); kurz využívá všechny modely
  prostřednictvím Microsoft Foundry a není závislý na GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->