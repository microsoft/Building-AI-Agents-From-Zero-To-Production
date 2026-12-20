# Änderungsprotokoll

Alle bemerkenswerten Änderungen an **Building AI Agents from Zero to Production** werden hier dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dieser Kurs ist ein fortlaufender Lehrplan und kein versioniertes Softwarepaket. Daher werden die Einträge nach dem Datum gruppiert,
an dem eine Reihe von Änderungen eingeführt wurde, und nicht nach einer semantischen Versionsnummer.

## 11. Dezember 2026

- Das öffentliche Basisimage des Dev-Containers wurde aktualisiert auf
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, wobei die
  Python-3.12-Laufzeitumgebung des Kurses und die explizite Bindung an die Hauptversion des Images beibehalten wurden.
- CI-Abdeckung hinzugefügt, die den vollständigen Dev-Container erstellt, seinen Setup-Befehl ausführt,
  Abhängigkeiten überprüft und die Testsuite im Stammverzeichnis als Nicht-Root- `vscode` Benutzer ausführt.
  Ein Offline-Vertragstest verhindert, dass Image-Aktualisierungen unbemerkt die Python-Version ändern,
  ohne zugleich die CI-Matrix des Kurses zu aktualisieren.

## 10. Dezember 2026

- Hinzugefügt: [Lektion 8: Gehostete Agents im eigenen AKS-Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  für die **Vorschau-** Option „Bring your own AKS“. Sie behandelt, wann diese Option sinnvoll ist, das gemeinsame Betriebsmodell
  und die Identitäten, die Einschränkungen der Vorschau (einschließlich der fehlenden Bereitstellung von Quellcode, weshalb ein
  Container-Image erforderlich ist), Netzwerke und Berechtigungen sowie eine Anleitung zum Bereitstellen, Aufrufen und Überwachen.
  Enthalten ist ein beispielhafter containerbasierter Agent mit einem `azure.yaml` , der
  `agentHosting`verwendet, sowie ein Offline- `aks_preflight.py` Tool, das einen AKS-Cluster anhand der
  dokumentierten Anforderungen überprüft. Ein neuer `aks-hosted-agents` Skill und Offline-Tests sind enthalten. Der
  Beispiel-Agent und sein Container-Image wurden anhand einer Live- `gpt-5.1` Bereitstellung außerhalb von AKS ausgeführt.
  Die Clusterbereitstellung, die Bereitstellung auf AKS und die Überwachung orientieren sich an Microsoft Learn und dem offiziellen
  Beispiel. Sie wurden nicht vollständig durchgängig ausgeführt, da dafür ein Abonnement mit aktivierter Vorschau und
  kostenpflichtige Kata-Knoten erforderlich sind.
- Hinzugefügt: ein [Lab zu einem gespeicherten Prompt-Agent und einem Microsoft-Copilot-Harness](./lesson-2-agent-development/saved-agents/README.md).
  Lernende können eine versionierte Promptdefinition, ein Vorschau-Harness mit einem dateibasierten Arbeitsbereich pro Unterhaltung
  und die bestehende gehostete Python-Laufzeitumgebung vergleichen. Das Harness-Beispiel ermöglicht das Lesen und/Schreiben
  von Dateien, ohne Shell-Befehle, Webabrufe oder Subagents zu aktivieren.
- Die ausführbaren Beispiele wurden auf kompatible, festgelegte SDK-Komponenten aktualisiert. Die DevUI-Registrierung,
  die Vektorspeicherindizierung, die Evaluierungseingaben, die gehostete Bereitstellung, die Wiedergabe von ChatKit-Unterhaltungen,
  die authentifizierte Toolbox-Ermittlung und die A2A-Anfrage-/und Antwortverarbeitung wurden korrigiert.
- Erweitert: [die Kurs-CI](./README.md#validate-the-samples) von Bytecode-Kompilierung und Links zu geänderten Dokumenten
  auf Laufzeit-Vertragstests, Frontend-Prüfungen, Container-Builds, die die gehosteten Agents aus Lektion 4 und den AKS-Agent aus Lektion 8 starten,
  azd-Definitionsprüfungen und alle gepflegten Markdown-Dateien.
  Für Pull Requests und wöchentliche Durchläufe sind keine Azure-Anmeldedaten erforderlich. Ein separater manueller Smoke-Test kann
  auf eine bestehende gehostete Bereitstellung, eine Standard-Prompt-Bereitstellung oder eine verwaltete Harness-Bereitstellung abzielen. GitHub-Actions-
  Workflows werden mit actionlint geprüft, einschließlich der Bereitstellungs- und Evaluierungsvorlagen aus Lektion 13.
  Der erste von GitHub gehostete Durchlauf fand zwei Fehler, die bei lokalen Durchläufen nicht auftraten: lychee 0.24 packte
  sein Archiv neu, weshalb die Linkprüfung auf `lychee-action` 2.9.0 umgestellt wurde. Die Containerprüfungen
  wiederholen nun jeden Verbindungsfehler, da Docker unter Linux die Verbindung zu einem veröffentlichten Port zurücksetzt,
  bis der Server im Container auf Anfragen lauscht.
- Dependabot wurde über GitHub Actions hinaus auf die sieben festgelegten Python-Abhängigkeitssätze, das ChatKit-
  Frontend und die Container-Basisimages ausgeweitet. Aktualisierungen werden nach einer
  siebentägigen Wartezeit zu wöchentlichen Pull Requests zusammengefasst, damit der Kursvalidierungs-Workflow sie vor dem Zusammenführen prüft.
- Die validierte Toolchain wurde auf **azd 1.40.2** und die **Foundry-Agents-Erweiterung 1.3.1**
  ((zuvor `1.0.0-beta.22`)) umgestellt. Pull Requests testen diese festgelegten Versionen. Der wöchentliche Durchlauf testet außerdem
  das neueste azd und `azd ext install microsoft.foundry`, also den Installationsweg, den die Lektionen
  vermitteln, damit eine neue Upstream-Version dort erscheint, bevor sie die Lernenden erreicht. Das
  `microsoft.foundry` Bundle enthält nicht die Beta-Erweiterung für Evaluierungen
  (`azure.ai.evaluations`, die von `azd ai eval`) oder die Beta-Dataset-Erweiterung
  (`azure.ai.dataset`, die von `azd ai dataset`)verwendet wird; Lektionen, die diese Erweiterungen benötigen, installieren sie ausdrücklich.
  Ein Durchlauf mit einer sauberen Installation zeigte, dass die Dataset-Befehle in der Bereinigung von Lektion 9 die
  Dokumentationsprüfung nicht bestanden, solange die Erweiterung nicht festgelegt war.
- Offline-Vertragstests für das Repository hinzugefügt (`tests/test_repository_contracts.py`). Beim Ausführen der CI-
  Prüfung mit einem absichtlich fehlerhaften Manifest zeigte sich, dass `azd ai agent doctor --local-only` nicht
  überprüft, ob ein Code-Deployment-Einstiegspunkt vorhanden ist. Daher prüfen die Tests für jede azd-Definition den Projektordner,
  den Einstiegspunkt, die Dockerfile und die dokumentierten Variablen. Sie schlagen außerdem fehl, wenn eine Testsuite nicht
  in die CI eingebunden ist, und durchsuchen Quellen nach veralteten Modellen, älteren Clients sowie Live-Kennungen oder Geheimnissen.
  Jede Regel wurde mit einem gezielt eingebrachten Verstoß auf ihr erwartetes Scheitern geprüft, ohne den gefundenen Wert auszugeben.
- Eine Dokumentationsprüfung hinzugefügt, `.github/scripts/check_azd_docs.py`, die `azd` Befehle in
  Markdown-Beispielen und GitHub-Actions- `run:` Blöcken anhand der installierten CLI `--help`auflöst und
  bei unbekannten Unterbefehlen oder Flags fehlschlägt. Sie läuft in der CI mit den festgelegten Erweiterungsversionen in
  `.github/azd-extensions.txt`und wöchentlich mit der neuesten Version, damit umbenannte Flags erkannt werden,
  bevor Lernende darauf stoßen. Der letzte lokale Durchlauf prüfte in einer sauberen azd-Konfiguration, die nur die
  festgelegten Erweiterungen enthielt, 337 Befehle und (64 verschiedene) ohne veraltete Befehle. Bei einer früheren Prüfung
  wurden alle sechs gezielt eingebauten Fehler im Dokument erkannt.
- Der Modelllebenszyklus wurde dokumentiert und eine wöchentliche Schutzprüfung hinzugefügt. Microsoft Learn führt `gpt-5-codex` als auslaufend
  am 17. März 2027 und `gpt-5.1` am 13. Juli 2027 auf. Daher weisen die README im Stammverzeichnis und `AGENTS.md` nun darauf hin und
  erläutern den Wechsel zu einem neueren Modell. `.github/scripts/check_model_lifecycle.py` liest den
  Auslaufplan von Learn, ermittelt alle in den Quellen genannten Modelle, warnt 180 Tage vor dem Auslaufen und
  schlägt 60 Tage davor fehl. Sie läuft nach Zeitplan wöchentlich statt bei Pull Requests. Die Kursmodelle
  selbst bleiben unverändert; vor diesen Terminen ist weiterhin eine Entscheidung erforderlich.
- Die Lektionen 1–7 wurden anhand eines Live-Microsoft-Foundry-Projekts ausgeführt, (`gpt-5.1`) und dabei gefundene Probleme wurden behoben.
  Der Client in Lektion 7 liest nun die A2A-Agent-Karte, bevor er den Server aufruft, und der Server
  wiederholt die endgültige Antwort nicht mehr. Beim ersten Live-Smoke-Test beantwortete der gehostete Agent aus Lektion 4 eine
  nicht zum Thema gehörende Anfrage. Daher wurden seine Bereichsanweisungen verschärft; nun besteht die gesamte Smoke-Test-Suite. Ein
  Beispiel aus Lektion 2, das ein persönliches GitHub-Token benötigt, wurde nicht ausgeführt. Auch die Bring-your-own-
  Speicher- und Capability-Host-Schritte aus Lektion 5 wurden nicht live ausgeführt.
- Hinzugefügt: [Lektion 9: Agent-Optimierer](./lesson-9-agent-optimizer/README.md) ((Vorschau)), mit einem
  evaluierungsgesteuerten Optimierungs- und Kandidatenprüfungsprozess. Der Live-Gewinner verbesserte den gemessenen
  Wert, passte sich jedoch zu stark an den kleinen Datensatz an. Daher verlangt die Lektion vor der Verwendung eine Evaluierung mit zurückgehaltenen Daten.
- Hinzugefügt: [Lektion 10: Routinen](./lesson-10-routines/README.md) ((Vorschau)), mit zeitgesteuerten und
  ereignisgesteuerten Agent-Ausführungen, Ausführungsverlauf, Lebenszyklusverwaltung und Bereinigung. Einmalige und fünfminütige
  Cron-Routinen wurden live getestet; ereignisgesteuerte Abläufe sind dokumentiert, aber nicht verifiziert.
- Hinzugefügt: [Lektion 11: Sprach-Agents](./lesson-11-voice-agents/README.md), zu verwalteter Sprachverarbeitung mit allgemeiner Verfügbarkeit
  und den Vorschau-Einschränkungen für Echtzeit, Telefonie und verwandte Funktionen. Clients für eingegebenen Text und WAV
  wurden live getestet; ein sauberer `azd deploy` und Mikrofoneingaben sind weiterhin nicht verifiziert.
- Hinzugefügt: [Lektion 12: Produktionsüberwachung](./lesson-12-production-monitoring/README.md), zu
  Application-Insights-Traces, KQL und kontinuierlicher Evaluierung. Die abschließenden gefilterten Abfragen für Durchläufe, Volumen und
  Fehler wurden live erneut ausgeführt und zählen serverseitige Agent-Spans jeweils einmal.
- Hinzugefügt: [Lektion 13: CI/CD für Agents](./lesson-13-agent-cicd/README.md), mit GitHub-Actions-Vorlagen
  für Offline-Prüfungen bei Pull Requests, Smoke-Tests in Staging, Evaluierungsschranken, Beförderung und Rollback.
  Die Befehle wurden anhand eines Wegwerfprojekts erneut ausgeführt; weder ein von GitHub gehosteter Durchlauf noch
  `azd pipeline config` wurde ausgeführt.
- Hinzugefügt: [Lektion 14: Memory und Skills](./lesson-14-memory-and-skills/README.md) ((Vorschau)), zu
  konversationsübergreifendem Memory, Benutzerisolierung, Löschen von Memory und versionierten wiederverwendbaren Skills. Die
  SDK-Abläufe wurden live getestet; `azd ai skill` CLI-Vorgänge sind weiterhin nicht verifiziert.

## 2. Dezember 2026

### Hinzugefügt
- **Auswahl eines Agent-Typs** in Lektion 1: Foundry-Prompt-, sprachbasierte Prompt- und gehostete Agents;
  direkte Aufrufe der Responses API; deklarative und Custom-Engine-Agents für Microsoft 365 Copilot; sowie
  das Microsoft-Copilot-Harness als Laufzeitoption und nicht als weiterer Agent-Typ.
- Kurze Verbindungen in den Lektionen 4–7 erläutern, warum der Developer Onboarding Agent einen gehosteten
  Agent verwendet, wie Toolboxes Agent-Typen übergreifen und wie sich integrierte Subagents von vernetzten A2A-Peers unterscheiden.
- Ein Produktionsvergleich, ein Punkt zur Laufzeit-Governance-Checkliste und eine Übung zur Szenarioklassifizierung
  in Lektion 5 sowie aktuelle Quellenlinks in jeder Lektion.

### Geändert
- Die Aktualisierung wurde anhand der Microsoft-Dokumentation vom **2. Dezember 2026**. validiert. Das Microsoft
  Copilot-Harness in Foundry bleibt **(in der Vorschau,)**, mit Auswahl nur bei der Erstellung, ohne Unterstützung für
  eigene Modelle und ohne Empfehlung für die Produktion.
- Die Upgrade-Vorschau von Copilot Studio wurde unterschieden, **(die)**, aus einem
  Standard-Agent einen neuen Harness-Agent erstellt, von der Laufzeitoption in Foundry, die nur bei der Erstellung gewählt wird.
- Veraltete Anleitungen wurden korrigiert: **Azure AI User → Foundry User;**, kostenlose/permanente Ablaufverfolgung →
  explizit konfigurierte Telemetrie mit möglichen Gebühren; Migration in Bearbeitung → das bereits
  migrierte Beispiel; und Aussagen zum Code Interpreter → das mitgelieferte modellbasierte Programmierbeispiel.
- Private Netzwerke wurden von der grundlegenden/Standard-Speicheroption abgegrenzt: BYO-Virtual-Networking
  unterstützt beides. Die Unterscheidung zwischen Hosted Agent und Capability Host wurde beibehalten.
- Frühere Toolbox-SDK-Auszüge wurden als historisch oder beispielhaft gekennzeichnet und mit aktueller Verwaltungs-
  dokumentation verknüpft, ohne Codebeispiele oder festgelegte Abhängigkeiten zu ändern. Außerdem wurde klargestellt, dass der Migrationsleitfaden
  die SDK-Signaturen vom Juli und nicht die aktuellen Abhängigkeitsversionen dokumentiert.
- Der Platzhalter zu künftigen Hosting-Optionen in der README im Stammverzeichnis wurde durch die Übersicht der Agent-Typen ersetzt; außerdem wurden
  die Hinweise zum Auslaufen von GitHub Models in die Vergangenheitsform gesetzt.
- Verschobene ChatKit- und A2A-Ressourcenlinks wurden repariert, die MCP-Dokumentation von Learn statt des programmgesteuerten
  Endpunkts verlinkt und ein nicht existierender Eintrag zum Implementierungsplan aus Lektion 4 entfernt.

### Veraltet / Entfernt
- **Deklarative Foundry-Workflows ((Vorschau)) wurden am 1. Dezember 2026 eingestellt..** Verwenden Sie codebasierte
  Orchestrierung mit dem Microsoft Agent Framework in einem gehosteten Agent. Dadurch werden Agent-
  Framework-Workflows nicht eingestellt. Siehe die [Migrationsanleitung für den Dienst.](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` bleibt eine SDK-Referenz vom Juli 2026 und ist keine Anleitung zu Dienständerungen.

## 13. Juli 2026

### Hinzugefügt
- **Bereinigung des Repositorys für die öffentliche Freigabe** – gehärtet `.gitignore` mit einem eigenen Abschnitt zu
  Python- / Notebooks, / Geheimnissen und / Betriebssystemen (sowie Varianten von Env-Dateien, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)wobei alle `*.env.example`
  dateien weiterhin versioniert bleiben. Dieses `CHANGELOG.md`Änderungsprotokoll, ein `AGENTS.md` Leitfaden für Mitwirkende und/Kurs-Skill-
  Dateien wurden hinzugefügt.

### Geändert
- Das Repository wurde für die öffentliche Freigabe vorbereitet: persönliche Angaben und Kennungen aus Live-Umgebungen wurden bereinigt
  ((Konto-, Projekt-, Ressourcengruppen- und Identitätsnamen)) aus veröffentlichten Dokumenten entfernt, und der interne Bericht zur
  Modernisierung/und Lückenanalyse wurde aus dem Repository verschoben; (die für Lernende bestimmte Zusammenfassung befindet sich in diesem
  Änderungsprotokoll.).

## [2026 Foundry modernisation]

Eine vollständige technische, terminologische und curriculare Aktualisierung, die den Kurs an die
**Microsoft-Foundry-Plattform 2026** anpasst. Siehe `MIGRATION-GUIDE.md` für Einzelheiten zur Migration auf Codeebene.

### Hinzugefügt
- **Lektion 5 – Gehostete Agents für die Produktion** (`lesson-5-hosted-agents-production/`): Hosted Agents und
  Capability Hosts, eigene Cosmos-DB- / Speicher, / AI Search, Memory und Thread-Persistenz,
  Genehmigungsworkflows für gehostetes MCP und eine Governance-Checkliste.
- **Lektion 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): Tools einmal definieren und zentral verwalten,
  sowie ein ausführbares Beispiel zur Nutzung, (`toolbox_agent.py`) das über einen
  einzigen MCP-Endpunkt auf eine Toolbox zugreift.
- **Lektion 7 – Multi-Agent und A2A** (`lesson-7-multi-agent-a2a/`): Einen Agent über das offene
  Agent-to-Agent- (A2A-) Protokoll bereitstellen (`a2a_server.py`) und einen Remote-Agent als Peer nutzen
  (`a2a_client.py`). Durchgängig live validiert.
- **Aufgabenempfehlungs-Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  setzt Szenario 2 von Lektion 1 mithilfe des GitHub-Remote-MCP-Servers als Tool um.
- **Vektor-Store-Setupskript** (`setup_vector_store.py`): erstellt und befüllt den Vektor-Store
  von dem der Mitarbeitersuch-Agent abhängt (zuvor erwähnt, aber fehlend).
- **CI-Smoke-Test + statisches Gate** (`.github/workflows/smoke-test-hosted-agent.yml`): ein `static` Job führt
  `py_compile` und markdown-link-check bei jedem PR/Push; ein `smoke` Job führt den AI Smoke Test
  Action für einen bereitgestellten gehosteten Agenten (OIDC, `workflow_dispatch`).
- **Voraussetzungen und Einrichtungsanleitungen** wurden jeder Lektion und der README im Stammverzeichnis hinzugefügt
  (Python 3.12+, `az login`, Hinweise zu Modellen, Kosten und Bereinigung).
- **Neues Leitdokument**: `MIGRATION-GUIDE.md`.

### Geändert
- **Umbenennung**: *Azure AI Foundry* → **Microsoft Foundry** im gesamten Kurs.
- **SDK-Migration** auf die aktuelle Oberfläche des Microsoft Agent Framework – die Beispiele verwenden jetzt
  `agent-framework` `1.2.0` mit `FoundryChatClient` sowie die **Responses API**, die die
  früheren `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` Muster ersetzt.
- **Festgelegte Abhängigkeiten**: `requirements.txt` legt jetzt `agent-framework`, `agent-framework-foundry`
  und verwandte Pakete fest, statt nicht festgelegte Vorabversionen zu installieren, wodurch die Beispiele reproduzierbar werden.
- **Umgebungsvariablen** sind über `deploy.py`, `agent.yaml`, `main.py` und die
  `.env.example` Dateien hinweg angeglichen.
- README-Architekturdiagramme und der Agenten-/Szenariokatalog wurden passend zum ausgelieferten Code überarbeitet.

### Behoben
- Den defekten Link im Stammverzeichnis-README zu Lektion 4 korrigiert (`lesson-4-agentdeployment`).
- Das zuvor leere README zu Lektion 3 verfasst (Evaluierungen + Observability).
- Ersetzte das veraltete `asyncio.get_event_loop().run_until_complete` Muster im
  Agenten für Lernempfehlungen.

### Veraltet / Entfernt
- Jegliche Verwendung der eingestellten **GPT-4o / GPT-4.1** Modelle wurde entfernt. Chat- und Evaluierungsbeispiele verwenden jetzt
  **gpt-5.1**; Bei Codebeispielen kommt **gpt-5-codex**.
- Es wurde dokumentiert, dass **GitHub Models** wird zum (30. Juli 2026); der Kurs stellt alle Modelle bereit
  über Microsoft Foundry und ist nicht von GitHub Models abhängig.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->