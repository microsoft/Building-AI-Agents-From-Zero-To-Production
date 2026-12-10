# Protokol změn

Všechny významné změny v **Tvorba AI agentů od nuly až po produkční nasazení** jsou zaznamenány zde.

Formát vychází z [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tento kurz je průběžně rozvíjeným studijním plánem, nikoli verzovaným softwarovým balíčkem, proto jsou změny seskupeny
podle data, kdy byla jejich sada dokončena, nikoli podle čísla sémantické verze.

## 13. července 2026

### Přidáno
- **Úklid repozitáře pro veřejné sdílení** — zvýšena bezpečnost `.gitignore` pomocí samostatné sekce pro
  Python / notebooky / tajné údaje / operační systém (varianty souborů env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), přičemž všechny `*.env.example`
  zůstaly sledované. Přidán tento `CHANGELOG.md`, průvodce `AGENTS.md` přispěvatele/a dovednostní soubory kurzu
  .

### Změněno
- Připraven repozitář pro veřejné sdílení: z publikované dokumentace byly odstraněny osobní identifikátory a identifikátory živých prostředí
  (názvy účtů, projektů, skupin prostředků a identit) a interní
  modernizační/zpráva o analýze nedostatků byla přesunuta mimo repozitář (její shrnutí pro účastníky kurzu je v tomto
  protokolu změn).

## [2026 Foundry modernisation]

Kompletní technická, terminologická a kurikulární aktualizace, která uvádí kurz do souladu s platformou
**Microsoft Foundry 2026** . Podrobnosti `MIGRATION-GUIDE.md` o migraci na úrovni kódu najdete zde.

### Přidáno
- **Lekce 5 – hostovaní agenti v produkčním prostředí** (`lesson-5-hosted-agents-production/`): hostovaní agenti a
  Capability Hosts, vlastní úložiště Cosmos DB / Storage / AI Search, paměť a uchovávání vláken,
  schvalovací pracovní postupy Hosted MCP a kontrolní seznam správy.
- **Lekce 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): nástroje se definují jednou a spravují
  centrálně, navíc je k dispozici spustitelná ukázka jejich použití (`toolbox_agent.py`) která se připojuje k sadě nástrojů prostřednictvím
  jediného koncového bodu MCP.
- **Lekce 7 – více agentů a A2A** (`lesson-7-multi-agent-a2a/`): zpřístupnění agenta prostřednictvím otevřeného protokolu
  Agent-to-Agent (A2A) protokolu (`a2a_server.py`) a použití vzdáleného agenta jako rovnocenného partnera
  (`a2a_client.py`). Ověřeno živým testem od začátku do konce.
- **Agent pro doporučování úloh** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje scénář 2 lekce 1 s využitím vzdáleného serveru MCP GitHub jako nástroje.
- **Skript pro nastavení vektorového úložiště** (`setup_vector_store.py`): vytvoří a naplní vektorové úložiště
  na kterém závisí agent pro vyhledávání zaměstnanců (dříve zmiňované, ale chybějící).
- **CI smoke testy a statická kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): úloha `static` spouští
  `py_compile` a markdown-link-check při každém PR/a pushi; další úloha `smoke` spouští akci AI Smoke Test
  nad nasazeným hostovaným agentem (OIDC, `workflow_dispatch`).
- **Požadavky a pokyny k nastavení** doplněny do každé lekce i do kořenového souboru README
  (Python 3.12+, `az login`, pokyny k modelům, náklady a úklid).
- **Nový hlavní dokument**: `MIGRATION-GUIDE.md`.

### Změněno
- **Změna značky**: *Azure AI Foundry* → **Microsoft Foundry** v celém kurzu.
- **Migrace SDK** na aktuální rozhraní Microsoft Agent Framework — ukázky nyní používají
  `agent-framework` `1.2.0` spolu s `FoundryChatClient` a **Responses API**, namísto
  dřívějších `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` postupů.
- **Připnuté závislosti**: `requirements.txt` nyní připínají `agent-framework`, `agent-framework-foundry`
  a související balíčky namísto instalace verzí bez připnutého čísla, což zajišťuje reprodukovatelnost ukázek.
- **Proměnné prostředí** sjednoceny napříč `deploy.py`, `agent.yaml`, `main.py` a
  `.env.example` soubory.
- Architektonická schémata v README a katalog agentních/scénářů byly přepsány tak, aby odpovídaly dodanému kódu.

### Opraveno
- Opravena nefunkční odkazová položka z kořenového README na lekci 4 (`lesson-4-agentdeployment`).
- Vytvořen obsah dříve prázdného README lekce 3 (vyhodnocení a observabilita).
- Nahrazen zastaralý `asyncio.get_event_loop().run_until_complete` vzor v agentovi pro
  doporučování vzdělávacího obsahu.

### Zastaralé / Odstraněno
- Odstraněno veškeré používání vyřazených modelů **GPT-4o / GPT-4.1** . Ukázky chatu a vyhodnocování nyní používají
  **gpt-5.1**; ukázky kódování používají **gpt-5-codex**.
- Zdokumentováno, že **GitHub Models** bude vyřazena (30. července 2026); kurz zpřístupňuje všechny modely
  prostřednictvím Microsoft Foundry a není závislý na GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->