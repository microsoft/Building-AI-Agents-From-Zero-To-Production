# Protokol změn

Všechny významné změny v **Vytváření agentů AI od nuly do produkce** jsou zaznamenány zde.

Formát vychází z [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tento kurz je průběžně rozvíjené kurikulum, nikoli verzovaný softwarový balíček, proto jsou položky řazeny
podle data, kdy byla sada změn začleněna, nikoli podle čísla sémantické verze.

## 10. prosince 2026

- Přidána [Lekce 8: Hostovaní agenti ve vlastním clusteru AKS](./lesson-8-hosted-agents-on-aks/README.md)
  pro **verzní** možnost přinést si vlastní AKS. Vysvětluje, kdy ji zvolit, sdílený provozní
  model a identity, omezení verze Preview (včetně toho, že nelze nasazovat zdrojový kód, takže je vyžadován
  obraz kontejneru), síťové připojení a oprávnění a postup nasazení, vyvolání a monitorování
  průvodce. Obsahuje ukázkového agenta založeného na kontejneru s `azure.yaml` který používá
  `agentHosting`a offline `aks_preflight.py` nástroj, který ověřuje cluster AKS podle
  zdokumentovaných požadavků. Součástí jsou nová `aks-hosted-agents` dovednost a offline testy. Ukázkový
  agent a jeho obraz kontejneru byly spuštěny v živém `gpt-5.1` nasazení mimo AKS.
  Zřizování clusteru, nasazení do AKS a monitorování se řídí Microsoft Learn a oficiální ukázkou
  a nebyly provedeny end-to-end, protože vyžadují předplatné s povolenou verzí Preview a
  zpoplatněné uzly Kata.
- Přidána [laboratoř s agentem uložených promptů a prostředím Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Studenti mohou porovnat verzovanou definici promptu, prostředí Preview s pracovním prostorem souborů pro každou konverzaci
  a stávající hostované prostředí Python. Ukázka prostředí umožňuje čtení a zápis souborů/a zápis
  bez povolení příkazů shellu, načítání z webu nebo podřízených agentů.
- Spustitelné ukázky byly aktualizovány na kompatibilní, připnuté komponenty SDK. Opraveny registrace DevUI,
  indexování vektorového úložiště, vstupy pro vyhodnocování, hostované nasazení, přehrávání konverzací ChatKit,
  zjišťování ověřených Toolboxů a zpracování požadavků/a odpovědí A2A.
- Rozšířena [CI kurzu](./README.md#validate-the-samples) z kontroly kompilace bajtkódu a odkazů v změněných dokumentech
  na testy kontraktů za běhu, kontroly frontendu, sestavení kontejnerů, které spouštějí hostované agenty lekcí 4
  a 8 pro AKS, kontroly definic azd a veškerý udržovaný Markdown.
  Požadavky na začlenění změn a týdenní běhy nevyžadují přihlašovací údaje Azure. Samostatný ruční test
  může cílit na existující nasazení hostovaného agenta, výchozího promptu nebo spravovaného prostředí. Pracovní postupy GitHub Actions
  se kontrolují pomocí actionlint, včetně šablon nasazení a vyhodnocování lekce 13.
  První běh hostovaný službou GitHub odhalil dvě závady, které místní běhy nezachytily: lychee 0.24 znovu zabalil
  svůj archiv, proto byla kontrola odkazů převedena na `lychee-action` 2.9.0 a sondy kontejneru
  nyní opakují pokus při jakékoli chybě připojení, protože Docker v Linuxu resetuje připojení k publikovanému portu
  dokud nezačne naslouchat server uvnitř kontejneru.
- Dependabot byl rozšířen nad rámec GitHub Actions na sedm připnutých sad požadavků Python, frontend ChatKit
  a základní obrazy kontejnerů. Aktualizace se seskupují do týdenních požadavků na začlenění změn po
  sedmidenní prodlevě, aby je před sloučením otestoval ověřovací pracovní postup kurzu.
- Ověřený řetězec nástrojů byl aktualizován na **azd 1.40.2** a rozšíření Foundry agents **1.3.1**
  (dříve `1.0.0-beta.22`). Požadavky na začlenění změn testují tyto připnuté verze. Týdenní běh také testuje
  nejnovější azd a `azd ext install microsoft.foundry`, což je způsob instalace, který lekce
  učí, takže se nové vydání upstreamu projeví dříve, než se k němu dostanou studenti. Balíček
  `microsoft.foundry` neobsahuje rozšíření Beta evaluations
  (`azure.ai.evaluations`, které používá `azd ai eval`) ani rozšíření Beta dataset
  (`azure.ai.dataset`, které používá `azd ai dataset`); lekce, které je potřebují, je instalují výslovně.
  Čistá instalace ukázala, že příkazy pro datové sady v části úklidu lekce 9 neprošly
  kontrolou dokumentace, dokud nebylo toto rozšíření připnuto.
- Přidány offline testy kontraktů úložiště (`tests/test_repository_contracts.py`). Kontrola CI
  nad záměrně chybným manifestem ukázala, že `azd ai agent doctor --local-only` neověřuje
  existenci vstupního bodu nasazení kódu, proto testy kontrolují složku projektu, vstupní bod, Dockerfile a zdokumentované proměnné u každé definice azd.
  Ověřují také, že při nezapojení testovací sady do CI dojde k chybě, a prohledávají zdrojové kódy kvůli zastaralým modelům, starším klientům a aktivním identifikátorům či tajným údajům.
  Každé pravidlo bylo ověřeno tak, že při vloženém porušení skončilo chybou, aniž by vypsalo nalezenou hodnotu.
  Každé pravidlo bylo ověřeno tak, že při vloženém porušení skončilo chybou, aniž by vypsalo nalezenou hodnotu.
- Přidána kontrola dokumentace, `.github/scripts/check_azd_docs.py`, která rozpoznává `azd` příkazy v
  ukázkách Markdown a blocích GitHub Actions `run:` podle `--help`nainstalovaného rozhraní CLI a selže
  při neznámém podřízeném příkazu nebo příznaku. V CI se spouští s verzemi rozšíření připnutými v
  `.github/azd-extensions.txt`, a každý týden s nejnovějším vydáním, takže přejmenovaný příznak se zachytí
  dříve, než na něj narazí student. Závěrečný místní běh v čisté konfiguraci azd obsahující pouze
  připnutá rozšíření zkontroloval 337 příkazů (64 různých) bez zastaralých příkazů. Dřívější zkušební
  dokument se šesti vloženými chybami nahlásil všech šest.
- Zdokumentován životní cyklus modelů a přidána týdenní kontrola. Microsoft Learn uvádí, že `gpt-5-codex` modely budou vyřazeny
  17. března 2027 a `gpt-5.1` 13. července 2027, proto o tom nyní informují kořenový soubor README a `AGENTS.md` a
  vysvětlují, jak přejít na novější model. `.github/scripts/check_model_lifecycle.py` Čte
  plán vyřazování služby Learn, vyhledá všechny modely uvedené ve zdrojových souborech a upozorní 180 dní před vyřazením a
  selže 60 dní před ním. Spouští se podle týdenního plánu, nikoli při požadavcích na začlenění změn. Samotné modely kurzu
  zůstávají beze změny a před těmito daty je stále třeba rozhodnout, jak postupovat.
- Lekce 1–7 byly spuštěny proti živému projektu Microsoft Foundry (`gpt-5.1`) a byly opraveny zjištěné problémy.
  Klient lekce 7 nyní před voláním serveru načte kartu agenta A2A a server již neopakuje závěrečnou odpověď.
  První živý test hostovaného agenta z lekce 4 odpověděl na požadavek mimo téma, proto jsou jeho pokyny k rozsahu přísnější
  a nyní prochází celá sada testů. Jedna ukázka lekce 2, která vyžaduje osobní token GitHubu, nebyla spuštěna a kroky lekce 5 pro vlastní
  úložiště a hostitele schopností nebyly ověřeny v živém prostředí.
  Kroky lekce 5 pro vlastní úložiště a hostitele schopností nebyly ověřeny v živém prostředí.
- Přidána [Lekce 9: Optimalizátor agentů](./lesson-9-agent-optimizer/README.md) (verzi Preview), včetně
  optimalizace řízené vyhodnocováním a cyklu kontroly kandidátů. Vítězná varianta v živém prostředí zlepšila naměřené
  skóre, ale přeučila se na malé datové sadě, proto lekce před použitím vyžaduje vyhodnocení na oddělené validační sadě.
- Přidána [Lekce 10: Rutiny](./lesson-10-routines/README.md) (verzi Preview), zahrnující plánované a
  událostmi spouštěné běhy agentů, historii běhů, správu životního cyklu a úklid. Jednorázové a pětiminutové
  rutiny cron byly ověřeny v živém prostředí; cesty spouštěné událostmi jsou zdokumentované, ale neověřené.
- Přidána [Lekce 11: Hlasoví agenti](./lesson-11-voice-agents/README.md), která pokrývá obecně dostupnou spravovanou hlasovou
  cestu a hranice verze Preview pro funkce realtime, telefonii a související možnosti. Klienti pro psaný text a WAV
  byli ověřeni v živém prostředí; čisté `azd deploy` a vstup z mikrofonu zůstávají neověřené.
- Přidána [Lekce 12: Produkční monitorování](./lesson-12-production-monitoring/README.md), která se věnuje
  trasám Application Insights, KQL a průběžnému vyhodnocování. Závěrečné filtrované dotazy na běhy, objem a
  chyby byly znovu spuštěny v živém prostředí a počítají serverové rozsahy agenta pouze jednou.
- Přidána [Lekce 13: CI/CD pro agenty](./lesson-13-agent-cicd/README.md), obsahující šablony GitHub Actions
  pro offline kontroly požadavků na začlenění změn, testy stagingového prostředí, brány vyhodnocení, povýšení a vrácení změn.
  Příkazy byly znovu spuštěny proti dočasnému projektu; běh hostovaný GitHubem ani
  `azd pipeline config` nebyl spuštěn.
- Přidána [Lekce 14: Paměť a dovednosti](./lesson-14-memory-and-skills/README.md) (verzi Preview), která pokrývá
  paměť napříč konverzacemi, izolaci uživatelů, mazání paměti a verzované znovupoužitelné dovednosti. Pracovní postupy SDK
  byly ověřeny v živém prostředí; `azd ai skill` operace CLI zůstávají neověřené.

## 2. prosince 2026

### Přidáno
- **Výběr typu agenta** v lekci 1: Foundry prompt, hlasový agent založený na promptu a hostovaní agenti;
  přímá volání Responses API; deklarativní agenti a agenti s vlastním modulem v Microsoft 365 Copilot; a
  prostředí Microsoft Copilot jako volba běhového prostředí, nikoli další typ agenta.
- Stručné vysvětlující části v lekcích 4–7 objasňují, proč Developer Onboarding Agent používá hostovaného
  agenta, jak Toolboxy fungují napříč typy agentů a jak se vestavění podřízení agenti liší od síťových protějšků A2A.
- Srovnání pro produkční prostředí, položka kontrolního seznamu správy běhového prostředí a cvičení klasifikace scénářů
  v lekci 5 a aktuální zdrojové odkazy v každé lekci.

### Změněno
- Aktualizace byla ověřena podle dokumentace Microsoftu k **2. prosinci 2026**. Prostředí Microsoft
  Copilot v Foundry zůstává ve **(verzi Preview)**, s výběrem pouze při vytváření, bez podpory
  vlastního modelu a bez doporučení pro produkční prostředí.
- Odlišen upgrade v Copilot Studio ve **(verzi Preview)**, , který vytváří nového agenta prostředí z
  standardního agenta, od volby běhového prostředí v Foundry dostupné pouze při vytváření.
- Opraveny zastaralé pokyny: **Azure AI User → Foundry User**, bezplatné/neustálé trasování →
  výslovně nakonfigurovaná telemetrie s možnými poplatky, probíhající migrace → již
  migrovaná ukázka a tvrzení o Code Interpreter → dodávaná ukázka programování pouze pomocí modelu.
- Oddělena soukromá síťová komunikace od základní volby/standardního úložiště: BYO virtuální síť
  podporuje obojí. Zachováno rozlišení mezi Hosted Agent a Capability Host.
- Starší ukázky SDK pro Toolbox byly označeny jako historické nebo ilustrativní a byl přidán odkaz na aktuální pokyny ke správě
  bez změny ukázek kódu nebo připnutých závislostí. Bylo upřesněno, že průvodce migrací
  zaznamenává signatury SDK z července, nikoli aktuální verze závislostí.
- Budoucí zástupný text o možnostech hostování v kořenovém souboru README byl nahrazen přehledem typů agentů a
  pokyny k vyřazení GitHub Models byly převedeny do minulého času.
- Opraveny přesunuté odkazy na prostředky ChatKit a A2A, odkaz na dokumentaci Learn MCP namísto jejího
  programového koncového bodu a odstraněna neexistující položka plánu implementace z lekce 4.

### Zastaralé / Odebráno
- **Deklarativní pracovní postupy Foundry (verze Preview) byly vyřazeny 1. prosince 2026.** Používejte orchestraci založenou na kódu
  pomocí Microsoft Agent Framework v hostovaném agentovi. Tím se neukončuje podpora pracovních postupů Agent
  Framework. Viz [pokyny k migraci služby](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` zůstává referencí k SDK z července 2026, nikoli příručkou ke změnám služby.

## 13. července 2026

### Přidáno
- **Hygiena úložiště pro veřejné sdílení** — zabezpečení `.gitignore` pomocí vyhrazených oddílů
  Python / notebooky / tajné údaje / a operační systémy (varianty souborů prostředí, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), přičemž každý `*.env.example`
  zůstává sledován. Přidán tento `CHANGELOG.md`, průvodce `AGENTS.md` pro přispěvatele/a průvodce agentem kurzu
  a soubory dovedností.

### Změněno
- Úložiště bylo připraveno k veřejnému sdílení: byly odstraněny osobní údaje a identifikátory živých prostředí
  (— názvy účtů, projektů, skupin prostředků a identit —) z publikovaných dokumentů a interní
  modernizace/byla přesunuta mimo úložiště; (její shrnutí pro studenty je uvedeno v tomto
  protokolu změn).

## [2026 Foundry modernisation]

Kompletní technická, terminologická a kurikulární aktualizace, která kurz uvádí do souladu s platformou
**Microsoft Foundry 2026** . Viz `MIGRATION-GUIDE.md` podrobnosti o migraci na úrovni kódu.

### Přidána
- **Lekce 5 – Hostovaní agenti pro produkční prostředí** (`lesson-5-hosted-agents-production/`): Hostovaní agenti a
  Capability Hosts, vlastní Cosmos DB / Storage / AI Search, paměť a uchovávání vláken konverzace,
  pracovní postupy schvalování Hosted MCP a kontrolní seznam správy.
- **Lekce 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definujte nástroje jednou a spravujte je
  centrálně; součástí je také spustitelná ukázka jejich využití (`toolbox_agent.py`) která se k Toolboxu připojuje přes
  jediný koncový bod MCP.
- **Lekce 7 – Více agentů a A2A** (`lesson-7-multi-agent-a2a/`): zpřístupněte agenta prostřednictvím otevřeného
  protokolu Agent-to-Agent (A2A) a (`a2a_server.py`) využijte vzdáleného agenta jako rovnocenného partnera
  (`a2a_client.py`). Ověřeno živě od začátku do konce.
- **Agent pro doporučování úkolů** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje scénář 2 z lekce 1 a používá vzdálený server MCP GitHub jako nástroj.
- **Skript pro nastavení vektorového úložiště** (`setup_vector_store.py`): vytvoří a naplní vektorové úložiště,
  na kterém závisí agent pro vyhledávání zaměstnanců, (na nějž se dříve odkazovalo, ale chyběl.).
- **CI smoke test + statická kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): úloha `static` spouští
  `py_compile` a markdown-link-check při každém PR/pushi; úloha `smoke` spouští AI Smoke Test
  akci proti nasazenému hostovanému agentovi (OIDC, `workflow_dispatch`).
- **Požadavky a pokyny k nastavení** doplněny do každé lekce i do kořenového souboru README
  (Python 3.12+, `az login`, pokyny k modelům, náklady a úklid).
- **Nový hlavní dokument**: `MIGRATION-GUIDE.md`.

### Změněno
- **Přejmenování**: *Azure AI Foundry* → **Microsoft Foundry** v celém kurzu.
- **Migrace SDK** na aktuální rozhraní Microsoft Agent Framework — ukázky nyní používají
  `agent-framework` `1.2.0` s `FoundryChatClient` a **Responses API**, namísto
  dřívějších `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorů.
- **Připnuté závislosti**: `requirements.txt` nyní připíná `agent-framework`, `agent-framework-foundry`
  a související balíčky namísto instalace nepřipnutých předběžných verzí, takže jsou ukázky reprodukovatelné.
- **Proměnné prostředí** sjednoceny napříč `deploy.py`, `agent.yaml`, `main.py` a
  `.env.example` soubory.
- Architektonické diagramy v README a katalog scénářů agentů/byly přepsány tak, aby odpovídaly dodanému kódu.

### Opraveno
- Opraven nefunkční odkaz v kořenovém README na lekci 4 (`lesson-4-agentdeployment`).
- Doplněn dříve prázdný soubor README lekce 3 (vyhodnocování + observabilita).
- Nahrazen zastaralý `asyncio.get_event_loop().run_until_complete` vzor
  agenta pro doporučování učení.

### Zastaralé / Odstraněno
- Odstraněno veškeré používání vyřazených **GPT-4o / GPT-4.1** modely. Ukázky chatu a vyhodnocování nyní používají
  **gpt-5.1**; ukázky kódování používají **gpt-5-codex**.
- Zdokumentováno, že **GitHub Models** se vyřazuje (30. července 2026); kurz nabízí všechny modely
  prostřednictvím Microsoft Foundry a není závislý na GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->