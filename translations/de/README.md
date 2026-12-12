# KI-Agenten von Grund auf bis zur Produktionsreife entwickeln

![KI-Agenten von Grund auf bis zur Produktionsreife entwickeln](../../translated_images/de/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Mehrsprachige Unterstützung

#### Übersetzungen gepflegt mit [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisch](../ar/README.md) | [Bengalisch](../bn/README.md) | [Bulgarisch](../bg/README.md) | [Birmanisch (Myanmar)](../my/README.md) | [Chinesisch (Vereinfacht)](../zh-CN/README.md) | [Chinesisch (Traditionell, Hongkong)](../zh-HK/README.md) | [Chinesisch (Traditionell, Macau)](../zh-MO/README.md) | [Chinesisch (Traditionell, Taiwan)](../zh-TW/README.md) | [Kroatisch](../hr/README.md) | [Tschechisch](../cs/README.md) | [Dänisch](../da/README.md) | [Niederländisch](../nl/README.md) | [Estnisch](../et/README.md) | [Finnisch](../fi/README.md) | [Französisch](../fr/README.md) | [Deutsch](./README.md) | [Griechisch](../el/README.md) | [Hebräisch](../he/README.md) | [Hindi](../hi/README.md) | [Ungarisch](../hu/README.md) | [Indonesisch](../id/README.md) | [Italienisch](../it/README.md) | [Japanisch](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreanisch](../ko/README.md) | [Litauisch](../lt/README.md) | [Malaiisch](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalesisch](../ne/README.md) | [Nigerianisches Pidgin](../pcm/README.md) | [Norwegisch](../no/README.md) | [Persisch (Farsi)](../fa/README.md) | [Polnisch](../pl/README.md) | [Portugiesisch (Brasilien)](../pt-BR/README.md) | [Portugiesisch (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumänisch](../ro/README.md) | [Russisch](../ru/README.md) | [Serbisch (Kyrillisch)](../sr/README.md) | [Slowakisch](../sk/README.md) | [Slowenisch](../sl/README.md) | [Spanisch](../es/README.md) | [Suaheli](../sw/README.md) | [Schwedisch](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Türkisch](../tr/README.md) | [Ukrainisch](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesisch](../vi/README.md)

> **Lokal klonen?**
>
> Dieses Repository enthält Übersetzungen in mehr als 50 Sprachen, wodurch die Downloadgröße erheblich zunimmt. Um das Repository ohne Übersetzungen zu klonen, verwende einen Sparse-Checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Damit erhältst du alles, was du zum Abschließen des Kurses benötigst – und der Download ist deutlich schneller.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Ein Kurs zu den Grundlagen des Entwicklungslebenszyklus von KI-Agenten

[![GitHub-Lizenz](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-Mitwirkende](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-Issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-Pull-Requests](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Beiträge willkommen](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Erste Schritte

Dieser Kurs umfasst Lektionen zu den Grundlagen der Entwicklung und Bereitstellung von KI-Agenten.

Jede Lektion baut auf der vorherigen auf. Deshalb empfehlen wir, am Anfang zu beginnen und den Kurs bis zum Ende durchzuarbeiten.

Wenn du mehr über Themen rund um KI-Agenten erfahren möchtest, kannst du dir den [Kurs „KI-Agenten für Einsteiger“](https://aka.ms/ai-agents-beginners).

### Lerne andere Kursteilnehmende kennen und erhalte Antworten auf deine Fragen

Wenn du nicht weiterkommst oder Fragen zur Entwicklung von KI-Agenten hast, tritt unserem speziellen Discord-Kanal im [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Voraussetzungen

Lektion 1 und 5 befassen sich mit Entscheidungen zu Design und Produktion. Die übrigen Lektionen enthalten ausführbare Beispiele. Du kannst dieses Repository [abspalten](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) , um eine eigene Kopie zu erstellen.

In diesem Kurs werden derzeit folgende Komponenten verwendet:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) – ein Projekt mit einem bereitgestellten **Modell der GPT-5-Reihe** Modell (zum Beispiel `gpt-5.1`). Verwende **nicht** die eingestellten GPT-4o- / oder GPT-4.1-Modelle.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) – melde dich mit `az login` an, bevor du ein Beispiel ausführst
- **Python 3.12 oder höher**

Stelle sicher, dass du Zugriff auf diese Dienste hast, bevor du beginnst.

**Modelllebenszyklus:** Die Modelle in Foundry werden nach einem veröffentlichten Zeitplan eingestellt. Am 10. Dezember 2026 führt Microsoft Learn das Modell des `gpt-5-codex` (Coding-Agenten) mit dem Einstellungsdatum **17. März 2027** und `gpt-5.1` dem Einstellungsdatum **13. Juli 2027**; auf. Neuere GPT-5- und GPT-6-Modelle sind allgemein verfügbar. Die meisten Beispiele für textbasierte Agenten lesen den Bereitstellungsnamen aus einer Umgebungsvariablen wie `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` oder `MODEL_DEPLOYMENT`; einige benötigen diese Variable, während andere einen Standardwert verwenden. Um zu einem neueren Modell zu wechseln, stelle es bereit und ändere die Variable des Beispiels oder die gespeicherte Agentenkonfiguration. Einige Manifeste legen ein Modell direkt fest, darunter das Manifest in Lektion 8: `azure.yaml`. Prüfe den [Zeitplan für die Modelleinstellungen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) , bevor du beginnst. Eine wöchentliche CI-Prüfung warnt, wenn ein in diesem Kurs genanntes Modell bald eingestellt wird.

### Entwicklung in einem Container

Die [devcontainer-Konfiguration](../../.devcontainer/devcontainer.json) stellt Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI sowie Python- und Bicep-
Erweiterungen für VS Code bereit. Sie funktioniert auch in GitHub Codespaces.

1. Installiere für die lokale Entwicklung Docker Desktop (oder eine andere Docker-kompatible Laufzeitumgebung) und die VS Code-Erweiterung **Dev Containers** , und starte anschließend Docker.
2. Öffne dieses Repository in VS Code und führe **Dev Containers: Reopen in Container** über die Befehlspalette aus, oder erstelle einen Codespace für das Repository.
3. Warte, bis die Einrichtung die Python-Abhängigkeiten im Stammverzeichnis installiert hat. Sie werden `/home/vscode/.venvs/course`automatisch für Python und neue Terminals ausgewählt. Aktiviere keine virtuelle Umgebung, die auf deinem Hostbetriebssystem erstellt wurde.
4. Erstelle im Stammverzeichnis eine `.env` ausgehend von [`.env.example`](../../.env.example), behalte vorhandene Werte bei und trage die Einstellungen für dein Microsoft Foundry-Projekt und -Modell ein.
5. Melde dich im Containerterminal mit `az login --use-device-code`an. Führe für Lektionen zur Bereitstellung zusätzlich `azd auth login --use-device-code`.

aus. Die Ports der Beispiele werden weitergeleitet: DevUI verwendet **8090-8096**, den A2A-
Serverport **9000**, und ChatKit die Ports **3000** und **8001** .
Während der Containereinrichtung werden keine Agenten gestartet und keine Azure-Ressourcen bereitgestellt.

Für Lektion 4 sind zusätzliche Abhängigkeiten für Backend, gehostete Agenten und Frontend erforderlich. Folge den
[Einrichtungsanweisungen](./lesson-4-agentdeployment/README.md)und verwende separate
virtuelle Umgebungen für die Python-Komponenten, damit jede ihre eigenen Abhängigkeiten verwendet.
Installiere Frontend-Pakete mit `npm ci`
aus dem Frontend-Verzeichnis.

Python 3.12 im Dev-Container kann die Kursbeispiele und ChatKit ausführen. Für die
gehostete Laufzeitumgebung selbst verwendest du deren Python-3.13-Dockerfile oder den `azd` Quellcode
der Lektion; beide wählen die Laufzeit unabhängig vom Dev-Container aus.

Wenn du GitHub Codespaces im Browser verwendest, starte das Frontend aus diesem Verzeichnis
und erlaube den weitergeleiteten Hostnamen ausdrücklich, indem du Folgendes ausführst:
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Der Container kann auf den Docker-Daemon des Hosts zugreifen, um Images für Lektion 4 zu erstellen. Öffne darin nur
vertrauenswürdige Repositorys, da der Docker-Zugriff die Kontrolle über den Host-Daemon ermöglicht.
Azure-Anmeldedaten werden nicht von deinem Host eingebunden. Melde dich nach dem Neuerstellen des Containers erneut
darin an. Vorhandene `.env` Dateien werden bei der Containereinrichtung niemals überschrieben.

> **💰 Kosten und Bereinigung.** In den praktischen Lektionen werden echte Azure-Ressourcen erstellt – ein Microsoft-Foundry-
> Projekt, eine Modellbereitstellung, ein Vektorspeicher sowie (in den Lektionen 4–6) gehostete Agenten und Toolboxes.
> Solange diese Ressourcen vorhanden sind, können Kosten entstehen. Lösche nach Abschluss einer Lektion – oder des gesamten Kurses – alle
> Ressourcen, die du nicht mehr benötigst. Am einfachsten ist es, alles in eine eigene Ressourcengruppe zu legen
> und nach Abschluss die ganze Gruppe zu löschen:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kannst einzelne Agenten, Vektorspeicher und Toolboxes auch im Foundry-Portal löschen.

> **Hinweis zu Modellen.** Dieser Kurs stellt alle Modelle über **Microsoft Foundry**. bereit. Er **verwendet**
> nicht *GitHub Models,*, das am **30. Juli 2026** eingestellt wurde – Microsoft Foundry ist der
> offizielle Migrationspfad. Wenn du älteren Code hast, der GitHub Models aufruft, verweise ihn stattdessen auf eine Foundry-
> Modellbereitstellung.

Beginne mit [Auswahl eines Agententyps](./lesson-1-agent-design/README.md#choosing-an-agent-type)
und vergleiche Foundry-Prompt-Agenten und gehostete Agenten, das Microsoft-Copilot-Harness **((Vorschau))** in
Foundry sowie Microsoft-365-Copilot-Agenten. Der Kurs belässt die
Logik des Developer Onboarding Agent in deinem Code, während Foundry dessen Hosting in der Produktionsumgebung verwaltet.

Um den Unterschied im Code zu sehen, führe das Beispiel für den [gespeicherten Prompt-Agenten und das verwaltete Harness](./lesson-2-agent-development/saved-agents/README.md)aus. Der standardmäßige Prompt-Agent gibt eine Onboarding-Checkliste zurück. Das Harness-Beispiel speichert sie in einem Konversationsarbeitsbereich und liest sie beim nächsten Durchlauf wieder aus. Verwende stattdessen [Lektion 4,](./lesson-4-agentdeployment/README.md) wenn Foundry deinen eigenen Python-Prozess ausführen soll. Prüfe die [Verfügbarkeitstabelle von Foundry,](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) bevor du ein Modell, Tool oder eine Laufzeitumgebung in der Vorschau auswählst.

## 🗃️ Lektionen

| **Lektion**         | **Beschreibung**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentendesign](./lesson-1-agent-design/README.md)       | Einführung in unseren Anwendungsfall „Developer Onboarding Agent“ und die Gestaltung effektiver Agenten  |
| [Agentenentwicklung](./lesson-2-agent-development/README.md)  | Mit dem Microsoft Agent Framework (MAF)eine Reihe spezialisierter Agenten erstellen, die neue Entwickler beim Onboarding unterstützen.       |
| [Agentenbewertungen](./lesson-3-agent-evals/README.md)  | Mit Microsoft Foundry herausfinden, wie gut unsere KI-Agenten arbeiten und wie sie verbessert werden können. |
| [Agentenbereitstellung](./lesson-4-agentdeployment/README.md)   | Mit gehosteten Agenten von Microsoft Foundry und OpenAI ChatKit erfahren, wie ein KI-Agent in einer Produktionsumgebung bereitgestellt wird.       |
| [Gehostete Agenten in der Produktionsumgebung](./lesson-5-hosted-agents-production/README.md)   | Einen gehosteten Agenten in die Unternehmensproduktion überführen: gehostete Agenten im Vergleich zu Capability Hosts, eigener Speicher, Arbeitsspeicher und Governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Tools einmal definieren und zentral verwalten: eine Toolbox erstellen, sie über einen einzigen MCP-Endpunkt in einem Agenten verwenden und Tools sicher versionieren.       |
| [Multi-Agent und A2A](./lesson-7-multi-agent-a2a/README.md)   | Stelle Agenten als vernetzte Dienste zusammen: Stelle einen Agenten über das offene Agent-to-Agent- (A2A) -Protokoll bereit und nutze einen Remote-Agenten als Peer.       |
| [Gehostete Agenten auf Ihrem eigenen AKS (Vorschau)](./lesson-8-hosted-agents-on-aks/README.md)   | Führe einen gehosteten Agenten auf einem Kubernetes-Cluster aus, den du betreibst: eigenes AKS, gemeinsames Betriebsmodell, Vorabprüfung des Clusters und Bereitstellungsanleitung.       |
| [Agent Optimizer (Vorschau)](./lesson-9-agent-optimizer/README.md)   | Verbessere einen Agenten mit einem evaluierungsbasierten Prozess: Bewerte eine Ausgangsbasis, lasse vom Agent Optimizer Vorschläge erstellen und prüfe und übernimm anschließend den besten.       |
| [Routinen (Vorschau)](./lesson-10-routines/README.md)   | Führe einen Agenten nach Zeitplan oder als Reaktion auf ein Ereignis aus, lies den Ausführungsverlauf und lösche Routinen, damit sie keine Tokens mehr verbrauchen.       |
| [Sprachagenten](./lesson-11-voice-agents/README.md)   | Gib einem Agenten eine Stimme: Erstelle einen verwalteten Sprachagenten, sprich ohne Mikrofon über Python mit ihm und behandle Ereignisablauf, Latenz und Sicherheit.       |
| [Produktionsüberwachung](./lesson-12-production-monitoring/README.md)   | Betreibe einen Agenten nach dem Start: Sende Traces an Application Insights, frage sie mit KQL ab und bewerte Live-Datenverkehr mit kontinuierlicher Evaluierung (Vorschau).       |
| [CI/CD für Agenten](./lesson-13-agent-cicd/README.md)   | Verhindere Regressionen bei Agenten: Führe Evaluierungen und Smoke-Tests in GitHub Actions aus und stelle eine getestete Version in der Produktion bereit.       |
| [Speicher und Skills (Vorschau)](./lesson-14-memory-and-skills/README.md)   | Gib einem Agenten ein Langzeitgedächtnis über mehrere Unterhaltungen hinweg und bündele wiederverwendbare, versionierte Skills, die du Agenten zuweist.       |


## Beispiele validieren

Der [Validierungsworkflow des Kurses](../../.github/workflows/smoke-test-hosted-agent.yml) läuft bei Pull Requests, Pushes auf `main`und wöchentlich. Der wöchentliche Lauf erkennt Änderungen außerhalb dieses Repositorys, darunter Abhängigkeiten, neue Versionen der azd- oder Foundry-Erweiterungen und verschobene Dokumentation. Diese Jobs benötigen Netzwerkzugriff, um Pakete zu installieren, aber **weder Azure-Konto noch Modellbereitstellung, PAT oder echte `.env`**.

| Prüfung | Lokal reproduzieren |
| --- | --- |
| Verhalten der Python-Beispiele und SDK-Kompatibilität | Verwende eine **separate virtuelle Umgebung** im Stammverzeichnis des Repositorys (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, passend zu dessen Laufzeit)und `lesson-4-agentdeployment/chatkit-server` (3.12). Führe in jeder Umgebung `python -m pip install -r requirements.txt`, `python -m pip check`aus und anschließend `python -m unittest discover -v -s tests`. |
| Repository-Verträge | Teil der Testsuite im Stammverzeichnis (`tests/test_repository_contracts.py`). Der Test schlägt fehl, wenn eine azd-Definition auf einen fehlenden Einstiegspunkt, eine fehlende Dockerfile oder einen fehlenden Projektordner verweist, eine nicht dokumentierte Variable ausliest oder eine Testsuite enthält, die CI nicht ausführt. Außerdem werden Quelltexte nach veralteten Modellen, Legacy-Clients sowie Live-Kennungen oder Geheimnissen durchsucht. |
| ChatKit-Frontend | Führe `lesson-4-agentdeployment/chatkit-server/frontend`aus und dann `npm ci` sowie `npm run build` mit Node.js 22. |
| Bereitstellungspaketierung | CI kompiliert die optionale Registry-Bicep-Datei, erstellt die Docker-Images für den gehosteten Agenten in Lektion 4 und den AKS-Agenten in Lektion 8 anhand ihrer festgelegten Anforderungen und überprüft `/readiness` jeweils. Es wird `azd ai agent doctor --local-only` mit einem nicht routbaren Testendpunkt bei jedem `azure.yaml` des Kurses ausgeführt (gehosteter, verwalteter Harness und [auf AKS gehosteter](./lesson-8-hosted-agents-on-aks/README.md) aktuell). Pull Requests verwenden festgelegte azd- und Erweiterungsversionen (`.github/azd-extensions.txt`); beim wöchentlichen Lauf wird außerdem die neueste Version mit `azd ext install microsoft.foundry`installiert. Dabei wird kein Agent bereitgestellt. |
| Workflow-Syntax | CI führt actionlint für den Kursworkflow sowie die Bereitstellungs- und Evaluierungsvorlagen aus Lektion 13 aus. Führe lokal `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentierte azd-Befehle | `python .github/scripts/check_azd_docs.py` prüft Markdown-Beispiele und GitHub-Actions- `run:` Blöcke und schlägt fehl, wenn ein `azd` Befehl, Unterbefehl oder Flag in der installierten CLI nicht vorhanden ist. Führe es nach der Installation der unter `.github/azd-extensions.txt`aufgeführten Erweiterungen aus; eine Anmeldung ist nicht erforderlich. |
| Modelllebenszyklus | Beim wöchentlichen Lauf `python .github/scripts/check_model_lifecycle.py` werden alle in den Quellen genannten Modelle mit [dem Zeitplan für die Ausmusterung in Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)verglichen. 180 Tage vor der Ausmusterung wird eine Warnung ausgegeben und 60 Tage davor schlägt der Test fehl. |
| Dokumentation und Syntax | CI kompiliert nachverfolgte Python-Dateien und prüft lokale Pfade, Anker und öffentliche Links im Markdown-Quelltext. Generierte Übersetzungen werden nicht bearbeitet. |

**Was Azure erfordert:** Lokale Prüfungen können nicht feststellen, ob ein Modell in deiner Region verfügbar ist, eine Identität deine Daten lesen kann oder ein Agent eine nützliche Antwort gibt. Um eine **bestehende** Bereitstellung einem Smoke-Test zu unterziehen, führe **Foundry-Kursvalidierung → Workflow ausführen** unter `main`aus. Wähle `hosted`, `prompt`oder `harness` und gib den entsprechenden Agentennamen an. Die/Harness-Prüfung überprüft die gespeicherte Laufzeit, sendet eine Eingabeaufforderung über den agentenbezogenen Responses-Endpunkt, verlangt einen abgeschlossenen, nicht leeren Text und bereinigt anschließend die Unterhaltung. Bei der gehosteten Prüfung werden die [Smoke-Testfälle aus Lektion 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)verwendet. Keiner der beiden Jobs stellt einen Agenten bereit.

Konfiguriere die Repository-Variable `FOUNDRY_PROJECT_ENDPOINT`sowie die Geheimnisse `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` und `AZURE_SUBSCRIPTION_ID` für eine [mit OIDC föderierte GitHub-Identität](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) mit **Foundry-Benutzer-** Zugriff auf das Testprojekt. Modell- und Toolaufrufe können Kosten verursachen. Verwende [Lektion 3](./lesson-3-agent-evals/README.md) zur Qualitätsbewertung; ein erfolgreicher Smoke-Test ist keine Qualitätsbewertung.

## 🎒 Weitere Kurse

Unser Team erstellt weitere Kurse! Sieh dir Folgendes an:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j für Einsteiger](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js für Einsteiger](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain für Einsteiger](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenten
[![AZD für Einsteiger](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI für Einsteiger](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP für Einsteiger](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![KI-Agenten für Einsteiger](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generative-KI-Reihe
[![Generative KI für Einsteiger](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative KI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative KI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative KI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Grundlagen
[![Maschinelles Lernen für Einsteiger](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Data Science für Einsteiger](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![KI für Einsteiger](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersicherheit für Einsteiger](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webentwicklung für Einsteiger](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT für Einsteiger](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-Entwicklung für Einsteiger](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-Reihe
[![Copilot für KI-gestützte Paarprogrammierung](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot für C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-Abenteuer](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Mitwirken

Dieses Projekt begrüßt Beiträge und Vorschläge. Für die meisten Beiträge musst du einer
Contributor License Agreement (CLA) zustimmen, in der du erklärst, dass du berechtigt bist und uns tatsächlich
die Rechte zur Nutzung deines Beitrags einräumst. Weitere Informationen findest du unter <https://cla.opensource.microsoft.com>.

Wenn du einen Pull Request einreichst, stellt ein CLA-Bot automatisch fest, ob du
ein CLA einreichen musst, und kennzeichnet den PR entsprechend ((z. B. mit einer Statusprüfung oder einem Kommentar)). Folge einfach den Anweisungen
des Bots. Dies musst du in allen Repositories, die unser CLA verwenden, nur einmal tun.

Dieses Projekt hat den [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
übernommen. Weitere Informationen findest du in den [häufig gestellten Fragen zum Code of Conduct](https://opensource.microsoft.com/codeofconduct/faq/) oder
wende dich an [opencode@microsoft.com](mailto:opencode@microsoft.com) wenn du weitere Fragen oder Anmerkungen hast.

## Marken

Dieses Projekt kann Marken oder Logos für Projekte, Produkte oder Dienste enthalten. Die autorisierte Verwendung von Microsoft-
Marken oder -Logos unterliegt den
[Microsoft-Richtlinien zu Marken und Markenauftritt](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Die Verwendung von Microsoft-Marken oder -Logos in geänderten Versionen dieses Projekts darf keine Verwirrung stiften und keine Unterstützung durch Microsoft suggerieren.
Die Verwendung von Marken oder Logos Dritter unterliegt den Richtlinien der jeweiligen Dritten.

## Hilfe erhalten

Wenn du nicht weiterkommst oder Fragen zur Entwicklung von KI-Apps hast, tritt bei:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Wenn du Feedback zu Produkten hast oder bei der Entwicklung auf Fehler stößt, besuche:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->