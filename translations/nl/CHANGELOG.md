# Wijzigingslogboek

Alle opmerkelijke wijzigingen in **Building AI Agents from Zero to Production** worden hier gedocumenteerd.

Het formaat is gebaseerd op [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Deze cursus is een doorlopend curriculum en geen softwarepakket met versies, dus de vermeldingen zijn gegroepeerd
op de datum waarop een reeks wijzigingen is doorgevoerd, en niet op basis van een semantisch versienummer.

## 10 december 2026

- Toegevoegd [Les 8: Gehoste agents op uw eigen AKS-cluster](./lesson-8-hosted-agents-on-aks/README.md)
  voor de **previewversie** bring-your-own-AKS-optie. De les behandelt wanneer u hiervoor kiest, het gedeelde bedrijfsmodel
  en de identiteiten, de beperkingen van de previewversie (waaronder het ontbreken van implementatie van broncode, dus een
  containerimage is vereist), netwerken en machtigingen, en een rondleiding voor implementatie, aanroepen en bewaking
  door de stappen. De les bevat een voorbeeldagent op basis van een container met een `azure.yaml` die gebruikmaakt van
  `agentHosting`, en een offline `aks_preflight.py` hulpprogramma dat een AKS-cluster toetst aan de
  gedocumenteerde vereisten. Er zijn een nieuwe `aks-hosted-agents` skill en offline tests inbegrepen. De
  voorbeeldagent en de bijbehorende containerimage zijn getest met een live `gpt-5.1` implementatie buiten AKS.
  Het inrichten van het cluster, de implementatie op AKS en de bewaking volgen Microsoft Learn en het officiële
  voorbeeld; ze zijn niet van begin tot eind uitgevoerd, omdat hiervoor een abonnement met previewtoegang en
  betaalde Kata-knooppunten nodig zijn.
- Toegevoegd: een [lab voor een agent met opgeslagen prompts en een Microsoft Copilot-harnas](./lesson-2-agent-development/saved-agents/README.md).
  Cursisten kunnen een versiebeheerdefinitie van prompts vergelijken met een previewharnas met een
  bestandswerkruimte per gesprek en de bestaande gehoste Python-runtime. Het voorbeeld van het harnas staat lezen en schrijven van bestanden toe/schrijven
  zonder shellopdrachten, webopvragingen of subagents toe te staan.
- De uitvoerbare voorbeelden bijgewerkt met compatibele, vastgezette SDK-onderdelen. De registratie van DevUI,
  indexering van de vectorstore, evaluatie-invoer, gehoste implementatie, het opnieuw afspelen van ChatKit-gesprekken,
  de geauthenticeerde detectie van Toolbox en de verwerking van A2A-verzoeken/en -antwoorden gecorrigeerd.
- Uitgebreid [de CI van de cursus](./README.md#validate-the-samples) van bytecompilatie en koppelingen naar gewijzigde documenten
  naar runtimecontracttests, frontendcontroles, containerbuilds die de gehoste agents van les 4
  en les 8 voor AKS starten, controles van azd-definities en alle onderhouden Markdown-bestanden.
  Voor pull-aanvragen en wekelijkse uitvoeringen zijn geen Azure-referenties nodig. Een afzonderlijke handmatige rooktest kan
  zich richten op een bestaande gehoste implementatie met standaardprompts of een beheerd harnas. De GitHub Actions-
  workflows worden gecontroleerd met actionlint, inclusief de implementatie- en evaluatiesjablonen van les 13.
  Bij de eerste uitvoering op GitHub-hosted runners werden twee fouten ontdekt die lokale uitvoeringen niet konden vinden: lychee 0.24 heeft het archief opnieuw verpakt,
  dus is de linkchecker overgezet naar `lychee-action` 2.9.0; de containerprobes
  proberen nu opnieuw bij elke verbindingsfout, omdat Docker op Linux de verbinding met een gepubliceerde poort verbreekt
  totdat de server in de container luistert.
- Dependabot uitgebreid van GitHub Actions naar de zeven vastgezette Python-requirementsets, de ChatKit-
  frontend en de basisimages van containers. Updates worden gebundeld in wekelijkse pull-aanvragen, na een
  wachttijd van zeven dagen, zodat de validatieworkflow van de cursus ze test voordat ze worden samengevoegd.
- De gevalideerde toolchain bijgewerkt naar **azd 1.40.2** en de **Foundry agents-extensie 1.3.1**
  (voorheen `1.0.0-beta.22`). Pull-aanvragen testen deze vastgezette versies. De wekelijkse uitvoering test ook
  de nieuwste azd-versie en `azd ext install microsoft.foundry`, het installatiepad dat de lessen
  aanleren, zodat een nieuwe upstreamrelease daar wordt opgemerkt voordat die cursisten bereikt. De
  `microsoft.foundry` bundel bevat niet de Beta-evaluatie-extensie
  (`azure.ai.evaluations`, gebruikt door `azd ai eval`) of de Beta-datasetextensie
  (`azure.ai.dataset`, gebruikt door `azd ai dataset`); lessen die deze nodig hebben, installeren ze expliciet.
  Bij een schone installatie bleek dat de datasetopdrachten in de opschoonstappen van les 9 de
  documentatiecontrole niet doorstonden totdat die extensie was vastgezet.
- Offline repositorycontracttests toegevoegd (`tests/test_repository_contracts.py`). Door de CI-
  controle uit te voeren met een opzettelijk defect manifest bleek dat `azd ai agent doctor --local-only` niet
  controleert of er een ingangspunt voor code-implementatie bestaat, dus controleren de tests voor elke azd-definitie de projectmap,
  het ingangspunt, het Dockerfile en de gedocumenteerde variabelen. Ook mislukken ze wanneer een testsuite niet
  aan CI is gekoppeld en scannen ze bronnen op verouderde modellen, verouderde clients en live-id's of geheimen.
  Er is gecontroleerd dat elke regel mislukt bij een vooraf aangebrachte overtreding, zonder de overeenkomstige waarde af te drukken.
- Een documentatiecontrole toegevoegd, `.github/scripts/check_azd_docs.py`, die `azd` opdrachten in
  Markdown-voorbeelden en GitHub Actions- `run:` blokken controleert aan de hand van de geïnstalleerde CLI- `--help`, en faalt
  bij een onbekende subopdracht of vlag. De controle wordt in CI uitgevoerd met de extensieversies die zijn vastgezet in
  `.github/azd-extensions.txt`, en wekelijks met de nieuwste release, zodat een hernoemde vlag wordt opgemerkt
  voordat een cursist ermee te maken krijgt. De laatste lokale uitvoering, met een schone azd-configuratie die alleen de
  vastgezette extensies bevatte, controleerde 337 opdrachten (64 verschillende) zonder verouderde opdrachten. Een eerdere test met een
  document met zes vooraf aangebrachte fouten meldde ze alle zes.
- De levenscyclus van modellen gedocumenteerd en een wekelijkse controle toegevoegd. Microsoft Learn vermeldt dat `gpt-5-codex` wordt uitgefaseerd
  op 17 maart 2027 en `gpt-5.1` op 13 juli 2027, dus het hoofdbestand README en `AGENTS.md` vermelden dit nu en
  leggen uit hoe u overstapt op een nieuwer model. `.github/scripts/check_model_lifecycle.py` leest het
  uitfaseringsschema van Learn, zoekt elk model dat in de bronnen wordt genoemd en waarschuwt 180 dagen voor uitfasering;
  60 dagen ervoor faalt de controle. Deze wordt volgens het wekelijkse schema uitgevoerd en niet bij pull-aanvragen. De cursusmodellen
  zelf zijn niet gewijzigd en vereisen nog steeds een beslissing vóór die datums.
- Lessen 1–7 uitgevoerd met een live Microsoft Foundry-project (`gpt-5.1`) en de gevonden problemen verholpen.
  De client van les 7 leest nu de A2A Agent Card voordat deze de server aanroept, en de server herhaalt het
  eindantwoord niet meer. Tijdens de eerste live rooktest beantwoordde de gehoste agent van les 4 een verzoek
  dat buiten het onderwerp viel. Daarom zijn de instructies voor de reikwijdte strikter en slaagt de volledige rooktestset nu. Eén
  voorbeeld in les 2 waarvoor een persoonlijk GitHub-token nodig is, is niet uitgevoerd; ook de stappen voor de eigen
  opslag en capabilityhost van les 5 zijn niet live uitgevoerd.
- Toegevoegd [Les 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (previewversie), met een
  optimalisatie- en kandidaatbeoordelingscyclus op basis van evaluaties. De live winnaar verbeterde de gemeten
  score, maar was te sterk afgestemd op de kleine dataset. Daarom vereist de les een evaluatie met achtergehouden gegevens voordat u de kandidaat gebruikt.
- Toegevoegd [Les 10: Routines](./lesson-10-routines/README.md) (previewversie), met geplande en
  door gebeurtenissen geactiveerde agentuitvoeringen, uitvoeringsgeschiedenis, levenscyclusbeheer en opschoning. Eenmalige en vijfminuten-
  cronroutines zijn live getest; paden die door gebeurtenissen worden geactiveerd, zijn gedocumenteerd maar niet geverifieerd.
- Toegevoegd [Les 11: Spraakagents](./lesson-11-voice-agents/README.md), met het GA-pad voor beheerde spraak
  en de grenzen van de preview rond realtime, telefonie en verwante functies. Clients voor getypte tekst en WAV
  zijn live getest; een schone `azd deploy` en microfooningang zijn nog niet geverifieerd.
- Toegevoegd [Les 12: Productiebewaking](./lesson-12-production-monitoring/README.md), met
  Application Insights-traces, KQL en doorlopende evaluatie. De uiteindelijke gefilterde query's voor uitvoeringen, volume en
  fouten zijn opnieuw live uitgevoerd en tellen server-side agenttraces één keer.
- Toegevoegd [Les 13: CI/CD voor agents](./lesson-13-agent-cicd/README.md), met GitHub Actions-sjablonen
  voor offline controles van pull-aanvragen, rooktests in staging, evaluatiepoorten, promotie en terugdraaien.
  De opdrachten zijn opnieuw uitgevoerd op een wegwerpproject; er is geen GitHub-hosted uitvoering
  `azd pipeline config` uitgevoerd.
- Toegevoegd [Les 14: Geheugen en skills](./lesson-14-memory-and-skills/README.md) (previewversie), over
  geheugen tussen gesprekken, gebruikersisolatie, het verwijderen van geheugen en herbruikbare skills met versiebeheer. De
  SDK-workflows zijn live getest; `azd ai skill` CLI-bewerkingen zijn nog niet geverifieerd.

## 2 december 2026

### Toegevoegd
- **Een agenttype kiezen** in les 1: Foundry-prompt-, spraakprompt- en gehoste agents;
  rechtstreekse aanroepen van de Responses API; declaratieve agents en agents met een aangepaste engine voor Microsoft 365 Copilot; en
  het Microsoft Copilot-harnas als runtimekeuze, niet als een ander agenttype.
- Korte toelichtingen in lessen 4–7 over waarom de Developer Onboarding Agent een gehoste
  agent gebruikt, hoe toolboxes verschillende agenttypen omvatten en hoe ingebouwde subagents verschillen van via het netwerk verbonden A2A-peers.
- Een productievergelijking, een controlepunt voor runtimebeheer en een oefening voor scenarioclassificatie
  in les 5, plus actuele bronverwijzingen in elke les.

### Gewijzigd
- De bijgewerkte informatie gevalideerd aan de hand van Microsoft-documentatie van **2 december 2026**. Het Microsoft
  Copilot-harnas in Foundry blijft **(in preview)**, met alleen selectie bij het aanmaken, zonder ondersteuning voor
  een eigen model en zonder aanbeveling voor productiegebruik.
- De upgrade van Copilot Studio onderscheiden **(in preview)**, waarmee een nieuwe harnasagent wordt gemaakt op basis van een
  standaardagent, van Foundry's runtimekeuze die alleen bij het aanmaken beschikbaar is.
- Verouderde richtlijnen gecorrigeerd: **Azure AI User → Foundry User**, gratis/altijd beschikbare tracering →
  expliciet geconfigureerde telemetrie met mogelijke kosten, migratie bezig → het reeds
  gemigreerde voorbeeld en beweringen over Code Interpreter → het meegeleverde codeervoorbeeld dat alleen het model gebruikt.
- Privénetwerken gescheiden van de basiskeuze voor/standaardopslag: BYO virtuele netwerken
  ondersteunt beide. Het onderscheid tussen Hosted Agent en Capability Host behouden.
- Eerdere fragmenten met Toolbox SDK-richtlijnen gemarkeerd als historisch of illustratief en actuele beheerrichtlijnen
  gekoppeld zonder codevoorbeelden of vastgezette afhankelijkheden te wijzigen. Verduidelijkt dat de migratiehandleiding
  de SDK-signatures van juli beschrijft en niet de huidige afhankelijkheidsversies.
- De tijdelijke aanduiding voor toekomstige hostingopties in de hoofd-README vervangen door het overzicht van agenttypen en
  de richtlijnen over het uitfaseren van GitHub Models in de verleden tijd gezet.
- Verplaatste ChatKit- en A2A-bronkoppelingen hersteld, Learn MCP-documentatie gekoppeld in plaats van het programmatische eindpunt
  en een niet-bestaande vermelding in het implementatieplan verwijderd uit les 4.

### Verouderd / Verwijderd
- **Declaratieve Foundry-workflows (previewversie) uitgefaseerd op 1 december 2026.** Gebruik op code gebaseerde
  orkestratie met Microsoft Agent Framework in een gehoste agent. Dit betekent niet dat Agent
  Framework-workflows worden uitgefaseerd. Zie de [migratierichtlijnen voor de service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` is nog steeds een SDK-verwijzing van juli 2026, geen handleiding voor wijzigingen in de service.

## 13 juli 2026

### Toegevoegd
- **Hygiëne van de repository voor openbaar delen** — beveiligd `.gitignore` met een speciaal daarvoor bestemde
  Python- / notebooks- / geheimen- / OS-sectie (varianten van env-bestanden, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), met behoud van alle `*.env.example`
  bestanden onder versiebeheer. Dit `CHANGELOG.md`bestand toegevoegd, een `AGENTS.md` bijdragers-/agenthandleiding en skillbestanden voor de cursus
  .

### Gewijzigd
- De repository voorbereid op openbaar delen: persoonlijke gegevens en id's van live-omgevingen verwijderd
  (zoals account-, project-, resourcegroep- en identiteitsnamen) uit gepubliceerde documenten, en het interne
  moderniserings-/gap-analysrapport uit de repository verplaatst (waarvan de samenvatting voor cursisten in dit
  wijzigingslogboek staat).

## [2026 Foundry modernisation]

Een volledige technische, terminologische en curriculaire vernieuwing, waarmee de cursus is afgestemd op het
**Microsoft Foundry-platform van 2026** . Zie `MIGRATION-GUIDE.md` voor de migratiedetails op codeniveau.

### Toegevoegd
- **Les 5 – Gehoste agents voor productie** (`lesson-5-hosted-agents-production/`): Hosted Agents versus
  Capability Hosts, uw eigen Cosmos DB / Storage / AI Search, geheugen en threadpersistentie,
  goedkeuringsworkflows voor gehoste MCP en een checklist voor governance.
- **Les 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definieer hulpprogramma's één keer en beheer ze
  centraal, plus een uitvoerbaar voorbeeld van het gebruik (`toolbox_agent.py`) dat via één
  MCP-eindpunt verbinding maakt met een toolbox.
- **Les 7 – Multi-Agent en A2A** (`lesson-7-multi-agent-a2a/`): stel een agent beschikbaar via het open
  Agent-to-Agent- (A2A-) protocol (`a2a_server.py`) en gebruik een externe agent als peer
  (`a2a_client.py`). Live van begin tot eind gevalideerd.
- **Taakaanbevelingsagent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementeert scenario 2 van les 1 met de externe GitHub MCP-server als hulpprogramma.
- **Installatiescript voor de vectorstore** (`setup_vector_store.py`): maakt de vectorstore aan en vult deze
  waarvan de agent voor het zoeken naar medewerkers afhankelijk is (waarnaar eerder werd verwezen, maar die ontbrak).
- **CI-smoketest + statische controle** (`.github/workflows/smoke-test-hosted-agent.yml`): een `static` taak wordt uitgevoerd
  `py_compile` en markdown-link-check bij elke PR/push; een `smoke` taak voert de AI Smoke Test uit
  actie voor een geïmplementeerde gehoste agent (OIDC, `workflow_dispatch`).
- **Vereisten en installatie-instructies** toegevoegd aan elke les en aan de README in de hoofdmap
  (Python 3.12+, `az login`, modelrichtlijnen, kosten en opschonen).
- **Nieuw kernstuk documentatie**: `MIGRATION-GUIDE.md`.

### Gewijzigd
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** in de hele cursus.
- **SDK-migratie** naar de huidige Microsoft Agent Framework-interface — voorbeelden gebruiken nu
  `agent-framework` `1.2.0` met `FoundryChatClient` en de **Responses API**, ter vervanging van de
  eerdere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patronen.
- **Vastgezette afhankelijkheden**: `requirements.txt` zet nu `agent-framework`, `agent-framework-foundry`
  en gerelateerde pakketten vast in plaats van niet-vastgezette pre-releases te installeren, zodat voorbeelden reproduceerbaar zijn.
- **Omgevingsvariabelen** afgestemd in `deploy.py`, `agent.yaml`, `main.py` en de
  `.env.example` bestanden.
- README-architectuurdiagrammen en de agent/scenariocatalogus herschreven zodat deze overeenkomt met de geleverde code.

### Opgelost
- De verbroken link in de README in de hoofdmap naar les 4 hersteld (`lesson-4-agentdeployment`).
- De eerder lege README van les 3 geschreven (evaluaties + observeerbaarheid).
- Het verouderde `asyncio.get_event_loop().run_until_complete` patroon in de
  agent voor leeradviezen vervangen.

### Verouderd / Verwijderd
- Alle gebruik van de uitgefaseerde **GPT-4o / GPT-4.1** modellen verwijderd. Chat- en evaluatievoorbeelden gebruiken nu
  **gpt-5.1**; codeervoorbeelden gebruiken **gpt-5-codex**.
- Gedocumenteerd dat **GitHub Models** wordt uitgefaseerd op (30 juli 2026); de cursus biedt alle modellen aan
  via Microsoft Foundry en is niet afhankelijk van GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->