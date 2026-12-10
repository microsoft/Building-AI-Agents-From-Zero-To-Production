# Záznam zmien

Všetky významné zmeny v **Building AI Agents from Zero to Production** sú zdokumentované tu.

Formát vychádza z [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tento kurz je priebežne aktualizovaným učebným plánom, nie verzovaným softvérovým balíkom, preto sú položky zoskupené
podľa dátumu zapracovania zmien, nie podľa čísla sémantickej verzie.

## 13. júla 2026

### Pridané
- **Hygiena repozitára pre verejné zdieľanie** — zabezpečená `.gitignore` pomocou samostatnej
  Python / zošitov / tajomstiev / sekcie OS (varianty súborov env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), pričom všetky zostali `*.env.example`
  sledované. Pridaný tento `CHANGELOG.md`, `AGENTS.md` sprievodca pre prispievateľov/a agentov a súbory zručností kurzu
  .

### Zmenené
- Repozitár pripravený na verejné zdieľanie: odstránené osobné údaje a identifikátory živého prostredia
  (názvy účtov, projektov, skupín prostriedkov a identít) z publikovanej dokumentácie a presunutá interná
  modernizácie/správa o analýze nedostatkov mimo repozitára (jej zhrnutie určené študentom je uvedené v tomto
  zozname zmien).

## [2026 Foundry modernisation]

Kompletná technická, terminologická a kurikulárna aktualizácia, ktorá zosúlaďuje kurz s platformou
**Microsoft Foundry 2026** platformou. Pozrite si `MIGRATION-GUIDE.md` podrobnosti o migrácii na úrovni kódu.

### Pridané
- **Lekcia 5 – Hostovaní agenti v produkcii** (`lesson-5-hosted-agents-production/`): hostovaní agenti oproti
  Capability Hosts, vlastné úložisko Cosmos DB, / úložisko / AI Search, pamäť a uchovávanie vlákien,
  schvaľovacie pracovné postupy Hosted MCP a kontrolný zoznam správy.
- **Lekcia 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definovanie nástrojov raz a ich centrálna
  správa, plus spustiteľná ukážka ich používania (`toolbox_agent.py`) na prístup k toolboxu cez
  jeden koncový bod MCP.
- **Lekcia 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): sprístupnenie agenta prostredníctvom otvoreného
  Agent-to-Agent (A2A) protokolu (`a2a_server.py`) a používanie vzdialeného agenta ako rovnocenného partnera
  (`a2a_client.py`). Overené naživo od začiatku až do konca.
- **Agent odporúčania úloh** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje scenár 2 z lekcie 1 a ako nástroj používa vzdialený server MCP GitHub.
- **Skript na nastavenie vektorového úložiska** (`setup_vector_store.py`): vytvára a napĺňa vektorové úložisko
  potrebné pre agenta na vyhľadávanie zamestnancov (na ktoré sa predtým odkazovalo, ale chýbalo).
- **Kontrola CI a statická kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): úloha `static` spúšťa
  `py_compile` a markdown-link-check pri každom PR/a pushnutí; úloha `smoke` spúšťa akciu AI Smoke Test
  na nasadenom hostovanom agentovi (OIDC, `workflow_dispatch`).
- **Požiadavky a pokyny na nastavenie** pridané ku každej lekcii a do koreňového README
  (Python 3.12+, `az login`pokyny k modelom, náklady a čistenie).
- **Nový kľúčový dokument**: `MIGRATION-GUIDE.md`.

### Zmenené
- **Zmena značky**: *Azure AI Foundry* → **Microsoft Foundry** v celom kurze.
- **Migrácia SDK** na aktuálne rozhranie Microsoft Agent Frameworku — ukážky teraz používajú
  `agent-framework` `1.2.0` spolu s `FoundryChatClient` a **Responses API**, namiesto
  predchádzajúcich `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorov.
- **Pripnuté závislosti**: `requirements.txt` teraz pripínajú verzie `agent-framework`, `agent-framework-foundry`
  a súvisiacich balíkov namiesto inštalácie nepripnutých predbežných vydaní, vďaka čomu sú ukážky reprodukovateľné.
- **Premenné prostredia** zosúladené naprieč `deploy.py`, `agent.yaml`, `main.py` a
  `.env.example` súbormi.
- Diagramy architektúry v README a katalóg scenárov agentov/prepísané tak, aby zodpovedali dodanému kódu.

### Opravené
- Opravený nefunkčný odkaz v koreňovom README na lekciu 4 (`lesson-4-agentdeployment`).
- Vytvorený predtým prázdny súbor README lekcie 3 (hodnotenia a pozorovateľnosť).
- Nahradený zastaraný `asyncio.get_event_loop().run_until_complete` vzor v agentovi
  na odporúčanie vzdelávacieho obsahu.

### Zastarané / Odstránené
- Odstránené všetky použitia vyradených modelov **GPT-4o / GPT-4.1** . Ukážky chatu a hodnotenia teraz používajú
  **gpt-5.1**; ukážky kódovania používajú **gpt-5-codex**.
- Zdokumentované, že **GitHub Models** sa prestane používať (30. júla 2026); kurz poskytuje všetky modely
  prostredníctvom Microsoft Foundry a nezávisí od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->