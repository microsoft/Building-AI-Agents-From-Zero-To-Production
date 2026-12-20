# Wijzigingslogboek

Alle noemenswaardige wijzigingen in **Building AI Agents from Zero to Production** worden hier vastgelegd.

De indeling is gebaseerd op [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Deze cursus is een doorlopend curriculum en geen softwarepakket met versies, dus de vermeldingen zijn gegroepeerd
op de datum waarop een reeks wijzigingen is doorgevoerd, en niet op basis van een semantisch versienummer.

## 11 december 2026

- De openbare basisimage voor de dev-container bijgewerkt naar
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, met behoud van de
  Python 3.12-runtime van de cursus en de expliciete vastlegging van de hoofdversie van de image.
- CI-dekking toegevoegd waarmee de volledige dev-container wordt gebouwd, de setupopdracht wordt uitgevoerd,
  afhankelijkheden worden gecontroleerd en de root-testsuite wordt uitgevoerd als de niet-root `vscode` gebruiker.
  Een offline contracttest voorkomt dat image-updates ongemerkt de Python-versie wijzigen
  zonder de CI-matrix van de cursus bij te werken.

## 10 december 2026

- Toegevoegd: [Les 8: gehoste agents in uw eigen AKS-cluster](./lesson-8-hosted-agents-on-aks/README.md)
  voor de **preview-** optie waarbij u uw eigen AKS-cluster gebruikt. De les behandelt wanneer u deze optie kiest, het gedeelde operationele
  model en de identiteiten, de beperkingen van de preview (waaronder het ontbreken van implementatie van broncode, waardoor een
  containerimage vereist is), netwerken en machtigingen, en een walkthrough voor implementatie, aanroepen en bewaking
  . De les bevat een voorbeeldagent in een container met een `azure.yaml` die gebruikmaakt van
  `agentHosting`, en een offline `aks_preflight.py` hulpmiddel dat een AKS-cluster controleert aan de hand van de
  gedocumenteerde vereisten. Er zijn een nieuwe `aks-hosted-agents` vaardigheid en offline tests toegevoegd. De
  voorbeeldagent en de containerimage zijn getest met een live `gpt-5.1` implementatie buiten AKS.
  Clusterinrichting, implementatie op AKS en bewaking volgen Microsoft Learn en het officiële
  voorbeeld en zijn niet van begin tot eind uitgevoerd, omdat hiervoor een abonnement met previewtoegang en
  betaalde Kata-nodes nodig zijn.
- Toegevoegd: een [lab met een opgeslagen promptagent en een Microsoft Copilot-harnas](./lesson-2-agent-development/saved-agents/README.md).
  Cursisten kunnen een versiebeheerdefinitie van een prompt vergelijken met een preview-harnas met een werkruimte per gesprek
  en de bestaande gehoste Python-runtime. In het voorbeeld van het harnas is lezen van bestanden ingeschakeld/en schrijven
  zonder shellopdrachten, ophalen van webinhoud of subagents in te schakelen.
- De uitvoerbare voorbeelden bijgewerkt met compatibele SDK-componenten met vastgelegde versies. DevUI-registratie,
  indexering van vectorstores, evaluatie-invoer, gehoste implementatie, het opnieuw afspelen van ChatKit-gesprekken,
  ontdekking van geauthenticeerde Toolbox-services en afhandeling van A2A-aanvraag-/en -antwoordgegevens gecorrigeerd.
- Uitgebreid: [de CI van de cursus](./README.md#validate-the-samples) van bytecompilatie en links naar gewijzigde documenten
  naar runtime-contracttests, frontendcontroles, containerbuilds die de gehoste agents van les 4 en les 8 voor AKS starten,
  controles van azd-definities en alle onderhouden Markdown-bestanden.
  Voor pull-aanvragen en wekelijkse runs zijn geen Azure-referenties nodig. Een aparte handmatige rooktest kan
  worden gericht op een bestaande gehoste implementatie, een standaardprompt of een beheerd harnas. GitHub Actions-
  workflows worden met actionlint gecontroleerd, waaronder de implementatie- en evaluatiesjablonen van les 13.
  De eerste run op GitHub-hosted runners bracht twee defecten aan het licht die lokale runs niet vonden: lychee 0.24 verpakte
  het archief opnieuw, dus de linkchecker is overgezet naar `lychee-action` 2.9.0, en de containerprobes
  proberen nu opnieuw bij elke verbindingsfout, omdat Docker op Linux een verbinding met een gepubliceerde poort reset
  totdat de server in de container luistert.
- Dependabot uitgebreid van GitHub Actions naar de zeven Python-requirementsets met vastgelegde versies, de ChatKit-
  frontend en de basisimages van de containers. Updates worden gebundeld in wekelijkse pull-aanvragen, na een
  wachttijd van zeven dagen, zodat de validatieworkflow van de cursus ze test voordat ze worden samengevoegd.
- De gevalideerde toolchain bijgewerkt naar **azd 1.40.2** en de **Foundry agents-extensie 1.3.1**
  (voorheen `1.0.0-beta.22`). Pull-aanvragen testen die vastgelegde versies. De wekelijkse run test ook
  de nieuwste azd en `azd ext install microsoft.foundry`, het installatiepad dat de lessen
  aanleren. Zo wordt een nieuwe upstreamrelease daar zichtbaar voordat cursisten ermee aan de slag gaan. De
  `microsoft.foundry` bundel bevat niet de Beta evaluations-extensie
  (`azure.ai.evaluations`, gebruikt door `azd ai eval`) of de Beta dataset-extensie
  (`azure.ai.dataset`, gebruikt door `azd ai dataset`); lessen die deze nodig hebben, installeren ze expliciet.
  Een schone installatie liet zien dat de datasetopdrachten bij het opruimen in les 9 de
  documentatiecontrole niet doorstonden totdat die extensie was vastgelegd.
- Offline contracttests voor de repository toegevoegd (`tests/test_repository_contracts.py`). Een controle van de CI
  met een opzettelijk defect manifest liet zien dat `azd ai agent doctor --local-only` niet
  controleert of er een ingangspunt voor code-implementatie bestaat. Daarom controleren de tests de projectmap, het ingangspunt,
  Dockerfile en de gedocumenteerde variabelen van elke azd-definitie. Ze mislukken ook als een testsuite niet
  aan CI is gekoppeld en doorzoeken bronbestanden op verouderde modellen, oude clients en live-id's of geheimen.
  Elke regel is gecontroleerd door een overtreding in te voegen; de controle mislukte zonder de gevonden waarde af te drukken.
- Een documentatiecontrole toegevoegd, `.github/scripts/check_azd_docs.py`, die `azd` opdrachten in
  Markdown-voorbeelden en GitHub Actions- `run:` blokken vergelijkt met de `--help`van de geïnstalleerde CLI en faalt
  bij een onbekende subopdracht of vlag. De controle draait in CI met de extensieversies die zijn vastgelegd in
  `.github/azd-extensions.txt`, en wekelijks met de nieuwste release, zodat een hernoemde vlag wordt ontdekt
  voordat een cursist ermee te maken krijgt. De laatste lokale run controleerde in een schone azd-configuratie met alleen de
  vastgelegde extensies 337 opdrachten (met 64 verschillende) en zonder verouderde opdrachten. Een eerdere test van een
  document met zes ingevoegde fouten meldde ze alle zes.
- De levenscyclus van modellen gedocumenteerd en een wekelijkse controle toegevoegd. Microsoft Learn vermeldt dat `gpt-5-codex` wordt uitgefaseerd
  op 17 maart 2027 en dat `gpt-5.1` op 13 juli 2027 wordt uitgefaseerd. Daarom vermelden de root-README en `AGENTS.md` dit nu en
  leggen ze uit hoe u overstapt op een nieuwer model. `.github/scripts/check_model_lifecycle.py` leest het
  uitfaseringsschema van Learn, zoekt elk model op dat in de bronbestanden wordt genoemd, waarschuwt 180 dagen voor uitfasering en
  faalt 60 dagen ervoor. De controle draait volgens het wekelijkse schema en niet bij pull-aanvragen. De cursusmodellen
  zelf zijn niet gewijzigd en vereisen nog steeds een beslissing vóór die datums.
- Lessen 1–7 uitgevoerd met een live Microsoft Foundry-project (`gpt-5.1`) en de gevonden problemen verholpen.
  De client van les 7 leest nu de A2A Agent Card voordat deze de server aanroept, en de server
  herhaalt het uiteindelijke antwoord niet langer. De eerste live rooktest van de gehoste agent uit les 4 beantwoordde een
  vraag buiten het onderwerp. Daarom zijn de scope-instructies aangescherpt en slaagt de volledige rooktestset nu. Eén
  voorbeeld uit les 2 waarvoor een persoonlijk GitHub-token nodig is, is niet uitgevoerd. Ook zijn de stappen voor eigen
  opslag en de capability-host in les 5 niet live uitgevoerd.
- Toegevoegd: [Les 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (in preview), met een
  evaluatiegestuurde optimalisatie- en kandidaatbeoordelingscyclus. De live winnaar verbeterde de gemeten
  score, maar was te veel afgestemd op de kleine dataset. Daarom vereist de les een evaluatie met achtergehouden gegevens voordat u de oplossing gebruikt.
- Toegevoegd: [Les 10: Routines](./lesson-10-routines/README.md) (in preview), met geplande en
  door gebeurtenissen geactiveerde agentuitvoeringen, uitvoeringsgeschiedenis, levenscyclusbeheer en opruiming. Eenmalige en vijf minuten durende
  cron-routines zijn live getest; paden die door gebeurtenissen worden geactiveerd, zijn gedocumenteerd maar niet geverifieerd.
- Toegevoegd: [Les 11: Voice Agents](./lesson-11-voice-agents/README.md), over het algemeen beschikbare beheerde voice-
  pad en de previewbeperkingen rond realtime, telefonie en verwante functies. Clients met getypte tekst en WAV
  zijn live getest; een schone `azd deploy` en microfooningang zijn niet geverifieerd.
- Toegevoegd: [Les 12: Productiebewaking](./lesson-12-production-monitoring/README.md), over
  Application Insights-traces, KQL en doorlopende evaluatie. De laatste gefilterde query's voor uitvoeringen, volume en
  fouten zijn opnieuw live uitgevoerd; ze tellen serverzijdige agentspans elk één keer.
- Toegevoegd: [Les 13: CI/CD voor agents](./lesson-13-agent-cicd/README.md), met GitHub Actions-sjablonen
  voor offline controles bij pull-aanvragen, rooktests in staging, evaluatiepoorten, promotie en terugdraaien.
  De opdrachten zijn opnieuw uitgevoerd met een wegwerpproject; noch een door GitHub gehoste run, noch
  `azd pipeline config` is uitgevoerd.
- Toegevoegd: [Les 14: Geheugen en vaardigheden](./lesson-14-memory-and-skills/README.md) (in preview), over
  geheugen tussen gesprekken, gebruikersisolatie, het verwijderen van geheugen en herbruikbare vaardigheden met versiebeheer. De
  SDK-workflows zijn live getest; `azd ai skill` CLI-bewerkingen zijn niet geverifieerd.

## 2 december 2026

### Toegevoegd
- **Een agenttype kiezen** in les 1: Foundry-promptagents, promptagents op basis van spraak en gehoste agents;
  rechtstreekse aanroepen van de Responses API; declaratieve en aangepaste engine-agents van Microsoft 365 Copilot; en
  het Microsoft Copilot-harnas als runtimekeuze, niet als een ander agenttype.
- Korte toelichtingen in lessen 4–7 over waarom de Developer Onboarding Agent een gehoste
  agent gebruikt, hoe toolboxes verschillende agenttypen omvatten en hoe ingebouwde subagents verschillen van A2A-peers via het netwerk.
- Een productievergelijking, een checklistitem voor runtimebeheer en een oefening om scenario's te classificeren
  in les 5, plus actuele bronlinks in elke les.

### Gewijzigd
- De actualisering gevalideerd aan de hand van Microsoft-documentatie van **2 december 2026**. De Microsoft
  Copilot-harnas in Foundry blijft in **(preview)**, met alleen selectie bij het aanmaken, zonder ondersteuning voor
  eigen modellen en zonder aanbeveling voor productiegebruik.
- Het upgradepad van Copilot Studio onderscheiden **(in preview)**, waarbij een nieuwe harnasagent wordt gemaakt op basis van een
  standaardagent, van de runtimekeuze van Foundry die alleen bij het aanmaken beschikbaar is.
- Verouderde richtlijnen gecorrigeerd: **Azure AI User → Foundry User**, gratis/altijd actieve tracering →
  expliciet geconfigureerde telemetrie die mogelijk kosten met zich meebrengt; migratie bezig → het reeds
  gemigreerde voorbeeld; en claims over Code Interpreter → het meegeleverde codeervoorbeeld dat alleen het model gebruikt.
- Privénetwerken gescheiden van de basiskeuze voor/standaardopslag: BYO-virtuele netwerken
  ondersteunen beide. Het onderscheid tussen Hosted Agent en Capability Host behouden.
- Oudere Toolbox SDK-fragmenten aangemerkt als historisch of illustratief en gekoppeld aan actuele beheer-
  richtlijnen, zonder codevoorbeelden of vastgelegde afhankelijkheden te wijzigen. Verduidelijkt dat de migratiehandleiding
  de SDK-signaturen van juli vastlegt en niet de huidige afhankelijkheidsversies.
- De tijdelijke aanduiding voor toekomstige hostingopties in de root-README vervangen door het overzicht van agenttypen en
  de richtlijnen voor het uitfaseren van GitHub Models in de verleden tijd gezet.
- Verplaatste ChatKit- en A2A-bronlinks hersteld, gekoppeld aan de Learn MCP-documentatie in plaats van het
  programmatische eindpunt, en een niet-bestaande vermelding van een implementatieplan uit les 4 verwijderd.

### Afgeschaft / Verwijderd
- **Foundry-declaratieve workflows (in preview) uitgefaseerd op 1 december 2026.** Gebruik codegebaseerde
  orkestratie met Microsoft Agent Framework in een gehoste agent. Dit betekent niet dat Agent
  Framework-workflows worden uitgefaseerd. Zie de [migratierichtlijnen voor de service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` blijft een SDK-referentie uit juli 2026 en is geen handleiding voor servicewijzigingen.

## 13 juli 2026

### Toegevoegd
- **Hygiëne van de repository voor openbaar delen** — beveiligd `.gitignore` met een speciale sectie voor
  Python / notebooks / geheimen / en besturingssystemen (varianten van omgevingsbestanden, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), terwijl alle `*.env.example`
  bestanden onder versiebeheer blijven. Dit `CHANGELOG.md`wijzigingslogboek toegevoegd, een `AGENTS.md` handleiding voor bijdragers en/een agenthandleiding en cursusvaardigheid
  bestanden.

### Gewijzigd
- De repository voorbereid op openbaar delen: persoonlijke gegevens en id's van live-omgevingen verwijderd
  (zoals account-, project-, resourcegroep- en identiteitsnamen) uit gepubliceerde documentatie, en het interne
  moderniserings-/rapport met de gapanalyse uit de repository verplaatst (; de samenvatting voor cursisten staat in dit
  wijzigingslogboek).

## [2026 Foundry modernisation]

Een volledige technische, terminologische en curriculumupdate die de cursus afstemt op het
**Microsoft Foundry-platform van 2026** . Zie `MIGRATION-GUIDE.md` voor de migratiedetails op codeniveau.

### Toegevoegd
- **Les 5 – Gehoste agents voor productie** (`lesson-5-hosted-agents-production/`): Hosted Agents versus
  Capability Hosts, eigen Cosmos DB- / opslag / AI Search, geheugen en threadpersistentie,
  goedkeuringsworkflows voor gehoste MCP en een checklist voor governance.
- **Les 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definieer tools één keer en beheer ze
  centraal, plus een uitvoerbaar voorbeeld van een client (`toolbox_agent.py`) die via een
  enkel MCP-eindpunt verbinding maakt met een toolbox.
- **Les 7 – Multi-agent en A2A** (`lesson-7-multi-agent-a2a/`): stel een agent beschikbaar via het open
  Agent-to-Agent- (A2A-) protocol (`a2a_server.py`) en gebruik een externe agent als peer
  (`a2a_client.py`). Van begin tot eind live gevalideerd.
- **Taakaanbevelingsagent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementeert Les 1 Scenario 2 met de GitHub remote MCP-server als tool.
- **Vector-store-installatiescript** (`setup_vector_store.py`): maakt de vector store aan en vult deze
  waarvan de agent voor het zoeken naar werknemers afhankelijk is (eerder vermeld maar ontbrekend).
- **CI-smoketest + statische controle** (`.github/workflows/smoke-test-hosted-agent.yml`): een `static` taak wordt uitgevoerd
  `py_compile` en markdown-link-check bij elke PR/push; een `smoke` taak voert de AI Smoke Test
  actie uit tegen een geïmplementeerde gehoste agent (OIDC, `workflow_dispatch`).
- **Vereisten en installatie-instructies** toegevoegd aan elke les en aan de README in de hoofdmap
  (Python 3.12+, `az login`, modeladvies, kosten en opschoning).
- **Nieuw toonaangevend document**: `MIGRATION-GUIDE.md`.

### Gewijzigd
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** overal in de cursus.
- **SDK-migratie** naar de huidige Microsoft Agent Framework-interface — voorbeelden gebruiken nu
  `agent-framework` `1.2.0` met `FoundryChatClient` en de **Responses API**, ter vervanging van de
  eerdere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patronen.
- **Vastgezette afhankelijkheden**: `requirements.txt` legt nu vast `agent-framework`, `agent-framework-foundry`
  en gerelateerde pakketten in plaats van niet-vastgezette pre-releases te installeren, waardoor voorbeelden reproduceerbaar zijn.
- **Omgevingsvariabelen** afgestemd op `deploy.py`, `agent.yaml`, `main.py` en de
  `.env.example` bestanden.
- README-architectuurdiagrammen en de agent/scenariocatalogus herschreven zodat deze overeenkomt met de geleverde code.

### Opgelost
- De defecte link in de README in de hoofdmap naar Les 4 gecorrigeerd (`lesson-4-agentdeployment`).
- De eerder lege README van Les 3 geschreven (evaluaties + observeerbaarheid).
- Vervangen door het verouderde `asyncio.get_event_loop().run_until_complete` patroon in de
  agent voor leeraanbevelingen.

### Verouderd / Verwijderd
- Alle toepassingen van de uitgefaseerde **GPT-4o / GPT-4.1** modellen. Chat- en evaluatievoorbeelden gebruiken nu
  **gpt-5.1**; codeervoorbeelden gebruiken **gpt-5-codex**.
- Gedocumenteerd dat **GitHub Models** wordt uitgefaseerd (30 juli 2026); de cursus biedt alle modellen aan
  via Microsoft Foundry en is niet afhankelijk van GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->