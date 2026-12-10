# Wijzigingslog

Alle opmerkelijke wijzigingen in **AI-agents bouwen van nul tot productie** worden hier gedocumenteerd.

De indeling is gebaseerd op [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Deze cursus is een doorlopend leerprogramma en geen softwarepakket met versies, dus de vermeldingen zijn gegroepeerd
op de datum waarop een reeks wijzigingen is doorgevoerd, en niet op basis van een semantisch versienummer.

## 13 juli 2026

### Toegevoegd
- **Opschoning van de repository voor openbare publicatie** — aangescherpt `.gitignore` met een speciale sectie voor
  Python / notebooks / geheimen / besturingssystemen (varianten van omgevingsbestanden, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), waarbij alles `*.env.example`
  bijgehouden blijft. Dit `CHANGELOG.md`, een `AGENTS.md` bijdragers-/agenthandleiding en skillbestanden voor de cursus
  .

### Gewijzigd
- De repository voorbereid op openbare publicatie: persoonlijke gegevens en identificatiegegevens van live omgevingen verwijderd
  (namen van accounts, projecten, resourcegroepen en identiteiten) uit gepubliceerde documentatie, en het interne rapport over de
  moderniserings-/gap-analyse buiten de repository geplaatst (de samenvatting voor cursisten staat in dit
  wijzigingslogboek).

## [2026 Foundry modernisation]

Een volledige technische, terminologische en curriculaire vernieuwing die de cursus afstemt op het
**Microsoft Foundry 2026** platform. Bekijk `MIGRATION-GUIDE.md` voor de migratiedetails op codeniveau.

### Toegevoegd
- **Les 5 – Gehoste productieagents** (`lesson-5-hosted-agents-production/`): gehoste agents versus
  Capability Hosts, Cosmos DB-opslag waarvoor je je eigen exemplaar meebrengt, / AI Search / , geheugen en persistentie van threads,
  goedkeuringsworkflows voor gehoste MCP en een controlelijst voor governance.
- **Les 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): tools één keer definiëren en centraal beheren
  plus een uitvoerbaar voorbeeld van een verbruiker (`toolbox_agent.py`) dat een toolbox bereikt via één
  MCP-eindpunt.
- **Les 7 – Multi-agent en A2A** (`lesson-7-multi-agent-a2a/`): een agent beschikbaar stellen via het open
  Agent-to-Agent- (A2A-) protocol (`a2a_server.py`) en een externe agent gebruiken als gelijkwaardige peer
  (`a2a_client.py`). End-to-end live gevalideerd.
- **Taakaanbevelingsagent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementeert scenario 2 van les 1 met de externe GitHub MCP-server als tool.
- **Instelscript voor vectorstore** (`setup_vector_store.py`): maakt de vectorstore aan en vult deze
  waarvan de agent voor het zoeken naar medewerkers afhankelijk is (eerder vermeld, maar ontbrak).
- **CI-smoketest en statische controle** (`.github/workflows/smoke-test-hosted-agent.yml`): een `static` job voert
  `py_compile` en markdown-link-check uit bij elke PR/en push; een `smoke` job voert de actie AI Smoke Test uit
  tegen een geïmplementeerde gehoste agent (OIDC, `workflow_dispatch`).
- **Vereisten en installatie-instructies** toegevoegd aan elke les en aan de hoofd-README
  (Python 3.12+, `az login`, modeladvies, kosten en opschoning).
- **Nieuw kernstuk documentatie**: `MIGRATION-GUIDE.md`.

### Gewijzigd
- **Hernoeming**: *Azure AI Foundry* → **Microsoft Foundry** in de hele cursus.
- **SDK-migratie** naar de huidige Microsoft Agent Framework-interface — voorbeelden gebruiken nu
  `agent-framework` `1.2.0` met `FoundryChatClient` en de **Responses API**, in plaats van de
  eerdere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patronen.
- **Vastgepinde afhankelijkheden**: `requirements.txt` pinnen nu `agent-framework`, `agent-framework-foundry`
  en gerelateerde pakketten in plaats van niet-vastgepinde pre-releases te installeren, zodat voorbeelden reproduceerbaar zijn.
- **Omgevingsvariabelen** afgestemd op `deploy.py`, `agent.yaml`, `main.py` en de
  `.env.example` bestanden.
- Architectuurdiagrammen in de README en de agent-/scenariocatalogus herschreven zodat ze overeenkomen met de geleverde code.

### Opgelost
- De onjuiste koppeling in de hoofd-README naar les 4 hersteld (`lesson-4-agentdeployment`).
- De voorheen lege README van les 3 geschreven (evaluaties en observability).
- Het verouderde `asyncio.get_event_loop().run_until_complete` patroon in de
  agent voor leeradvies vervangen.

### Verouderd / Verwijderd
- Alle verwijzingen naar de uitgefaseerde modellen **GPT-4o / GPT-4.1** verwijderd. Chat- en evaluatievoorbeelden gebruiken nu
  **gpt-5.1**; codeervoorbeelden gebruiken **gpt-5-codex**.
- Gedocumenteerd dat **GitHub Models** wordt uitgefaseerd (op 30 juli 2026); de cursus biedt alle modellen aan
  via Microsoft Foundry en is niet afhankelijk van GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->