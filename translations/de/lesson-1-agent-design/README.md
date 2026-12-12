# Lektion 1: KI-Agenten entwerfen

In dieser Lektion entwirfst du einen Assistenten für die erste Arbeitswoche eines Entwicklers. Du wählst den Agententyp, entscheidest, wer das Routing zwischen Spezialisten verwaltet, und ordnest jeder Onboarding-Aufgabe die benötigten Tools und Daten zu.

> **Bevor du mit dem Kurs beginnst.** Diese erste Lektion ist konzeptionell – es gibt keinen Code auszuführen.
> Ab [Lektion 2](../lesson-2-agent-development/README.md) benötigst du: ein **Azure
> Abonnement** mit Zugriff auf **Microsoft Foundry**, ein bereitgestelltes **`gpt-5.1` Modell**
> (`gpt-5-codex` für Programmieraufgaben), **Python 3.12+**, und die **Azure CLI**
> (`az login`). Eine vollständige [Liste der Voraussetzungen](../README.md#what-you-need) und Links findest du in der Kurs-README.
> und Links.

## Was sind KI-Agenten?

![Was sind KI-Agenten?](../../../translated_images/de/what-are-ai-agents.47a544a1d03481ab.webp)

Ein Agent verwendet ein Modell und Anweisungen, um zu entscheiden, wie eine Aufgabe ausgeführt werden soll. Fragt beispielsweise ein neuer Mitarbeiter: „Wer ist für mein Team zuständig?“, sollte der Mitarbeiter-Agent die Antwort nachschlagen und nicht raten.

- **Modell und Anweisungen:** Das Modell interpretiert die Anfrage; seine Anweisungen erklären, welche Aufgabe es hat und wann es das Verzeichnis konsultieren soll.
- **Tools:** Ein Tool ermöglicht es dem Agenten, etwas außerhalb des Modells zu tun, beispielsweise eine Datei zu durchsuchen oder eine API nach offenen Issues abzufragen.
- **Gesprächszustand:** Der Zustand bewahrt den Kontext zwischen Gesprächsrunden. Informationen über mehrere getrennte Gespräche hinweg zu speichern, erfordert ein explizites Konzept für Speicherung und Abruf; dies geschieht nicht automatisch.

## Einen Agententyp auswählen

Bevor du Tools auswählst, solltest du entscheiden, wie viel vom Agenten du selbst verwalten musst. Microsoft beschreibt Agenten
typen innerhalb der jeweiligen Plattform. Ein Foundry-Prompt-Agent und ein deklarativer Microsoft 365-Agent
sind also keine austauschbaren Bezeichnungen. Beginne mit dieser Frage zur Produktion: **Wer verwaltet die Orchestrierung
und die Laufzeit – Microsoft oder du?** Die Orchestrierung ist die Logik, die den nächsten Modellaufruf, das nächste
Tool, den nächsten Spezialisten oder Genehmigungsschritt auswählt. Verwaltetes Hosting bedeutet nicht unbedingt, dass Microsoft diese
Logik verwaltet: Ein gehosteter Agent führt deinen Code auf einer von Foundry verwalteten Infrastruktur aus.

### Beginne mit der Plattform und der Zuständigkeitsgrenze

Nutze diese Übersicht, um den erforderlichen Grad an Kontrolle auf dein Onboarding-Szenario abzustimmen, anstatt
standardmäßig die flexibelste Option auszuwählen.

| Plattform und Option | Was du bereitstellst | Wer verwaltet Orchestrierung und Ausführung? | Wähle diese Option, wenn |
|---|---|---|---|
| **Foundry Agent Service: Prompt-Agent** | Ein Modell, Anweisungen und unterstützte Tools, als versionierte Konfiguration gespeichert | Foundry führt den Agenten aus und koordiniert Modell und Tools; du rufst ihn über die Responses API auf | Anweisungen und unterstützte Tools reichen für die Aufgabe aus; es ist kein benutzerdefinierter Laufzeitcode erforderlich |
| **Foundry Agent Service: sprachbasierter Prompt-Agent** | Die Konfiguration des Sprachagenten | Foundry verwaltet die Orchestrierung; Clients stellen über Voice Live eine Verbindung her | Du benötigst eine gesprochene Interaktion in Echtzeit, ohne die Sprach-Orchestrierung selbst zu hosten |
| **Foundry Agent Service: gehosteter Agent** | Dein Code und Framework, als Container paketiert | Du verwaltest die Anwendungslogik; Foundry stellt Endpunkt, Identität, Skalierung, Sitzungen und Beobachtbarkeit bereit | Du benötigst benutzerdefinierte Orchestrierung, Middleware, Zustand, Verzweigungen, menschliche Genehmigungen oder Multi-Agent-Abläufe |
| **Microsoft 365 Copilot: deklarativer Agent** | Anweisungen, Wissen und Aktionen | Copilot stellt Orchestrator und Modelle bereit, ohne dass eine zusätzliche Engine gehostet werden muss | Du möchtest Copilot innerhalb seiner vorhandenen Orchestrierung und Microsoft 365-Kontrollen erweitern |
| **Microsoft 365 Copilot: Agent mit benutzerdefinierter Engine** | Deine Modelle und Orchestrierung | Du verwaltest die Engine und organisierst das Hosting außerhalb von Microsoft 365 | Du benötigst komplexe oder autonome Workflows oder die Zusammenarbeit zwischen Agenten |

In diesem Kurs verwenden wir **Microsoft Foundry**. Ein gehosteter Agent kann Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK oder ein anderes Framework verwenden; der Container bildet die Bereitstellungsgrenze,
es ist nicht erforderlich, eine bestimmte Orchestrierungsbibliothek zu verwenden. Die Ausfallsicherheit für lang laufende gehostete
Agenten ist seit dem **28. Oktober 2026**. allgemein verfügbar. Diese Verfügbarkeit macht nicht automatisch jede
Anwendung ausfallsicher: Berücksichtige Wiederherstellung und den Umgang mit doppelten Aktionen in deinem Entwurf.

Ein direkter Aufruf der **Responses API** ist eine weitere Option, wenn deine Anwendung die
Definition selbst verwaltet und keine gespeicherte Agentenressource benötigt. Verwechsle dieses Muster nicht mit der Bereitstellung eines
versionierten Prompt-Agenten oder einer gehosteten Anwendung. Deklarative Foundry-Workflows (in der Vorschau) wurden eingestellt
Am **1. Dezember 2026**; solltest du für neue benutzerdefinierte Workflows eine codebasierte Orchestrierung mit Microsoft
Agent Framework in einem gehosteten Agenten verwenden.

### Betrachte den Microsoft Copilot-Harness als Laufzeitoption

Der **Microsoft Copilot-Harness** stellt eine von Microsoft verwaltete Agentenschleife bereit. Er wählt während des
Arbeitsablaufs die nächsten Schritte aus, ruft Tools auf, wendet wiederverwendbare Skills an, arbeitet mit Dateien in einer Sandbox und
delegiert begrenzte Aufgaben an integrierte Subagenten. Er ist kein vierter Foundry-Agententyp.

In Foundry wurde der Harness am **28. Oktober 2026 als öffentliche Vorschau veröffentlicht**. Wähle ihn für einen
**Prompt-Agenten** aus, der mehrstufige Arbeit mit Tools, Skills, Dateien oder Befehlen benötigt, ohne dass dein
Team die Agentenschleife betreiben muss. Die Ressource bleibt ein Prompt-Agent, der über seinen agentenspezifischen
Responses API-Endpunkt aufgerufen wird. Zu seinen Funktionen gehören Datei-, Shell-, Web-Fetch- und Subagenten-
Tools, als `SKILL.md` Ordner paketierte Skills und kompatible MCP-Tools. Jede Unterhaltung verfügt über einen
separaten, isolierten Arbeitsbereich.

> **Wichtiger Hinweis:** Wähle in Foundry den Microsoft Copilot-Harness **(in der Vorschau)** nur beim
> Erstellen des Agenten aus; ein vorhandener Agent lässt sich nicht umstellen. Bring-your-own-model wird
> von dieser Laufzeit nicht unterstützt. Microsoft empfiehlt die Vorschau nicht für Produktionsworkloads.

Vergleiche die beiden Laufzeitumgebungen im [Lab für gespeicherte Agenten](../lesson-2-agent-development/saved-agents/README.md):
Bitte zuerst einen standardmäßigen Prompt-Agenten um eine Checkliste und anschließend den Harness, sie zu speichern und in der nächsten Runde wieder auszulesen.

Copilot Studio bietet den Microsoft Copilot-Harness ebenfalls neben seinem Standard-Harness an.
Das Erstellen in natürlicher Sprache **(in der Vorschau)** ersetzt das explizite Erstellen von Themen; Skills ersetzen
Prompt-Tools, und Hooks ersetzen Themen für das Verhalten während des Lebenszyklus. Die Lösung umfasst den nativen Code-
Interpreter und eine Speichervorschau **(in der Vorschau)**, mit nutzungsbasierter Abrechnung in **Copilot Credits**.
Die Upgrade-Vorschau von Studio **(in der Vorschau)** kann aus einem Standard-Agenten einen neuen Harness-Agenten erstellen; gehe nicht
davon aus, dass die Auswahlbeschränkungen von Foundry plattformübergreifend identisch gelten.

### Produktionsentscheidungen getrennt betrachten

Wähle eine von Microsoft verwaltete Schleife, wenn die unterstützten Funktionen ausreichen. Wähle einen gehosteten Agenten,
wenn du Framework, Orchestrierung, Middleware, Abhängigkeiten oder Prozessmodell selbst verwalten musst.
Prüfe in beiden Fällen vor der Bereitstellung Identitäten, Toolberechtigungen, Genehmigungsgrenzen, Tracing und Kosten.
Eine verwaltete Laufzeit hebt die Verantwortung für das Verhalten deiner Tools nicht auf.

Für Microsoft 365-Benutzer übernehmen deklarative Agenten die Sicherheits-, Compliance- und
Responsible-AI-Kontrollen von Microsoft 365. Bei Agenten mit benutzerdefinierter Engine hast du die Kontrolle, aber die Verantwortung für Sicherheit
und Compliance deiner Engine liegt bei dir. Foundry-Agenten lassen sich auch in Microsoft
Teams und Microsoft 365 Copilot veröffentlichen: Wo Benutzer einem Agenten begegnen, entscheidet nicht darüber, wer seine Engine verwaltet.

> **Wichtiger Hinweis:** Soll Microsoft die Entscheidungsschleife ausführen? Wähle einen deklarativen Agenten oder einen Foundry-
> Prompt-Agenten; ziehe den Copilot-Harness in Betracht **(in der Vorschau)** in Foundry erst, nachdem du dessen
> Vorschau-Bedingungen akzeptiert hast. Musst du die Schleife selbst verwalten? Wähle einen Agenten mit benutzerdefinierter Engine oder einen gehosteten Foundry-Agenten.

### Warum dieser Kurs einen gehosteten Agenten verwendet

Dein Entwickler-Onboarding-Agent umfasst die Aufgabenbereiche **Mitarbeitersuche**, **Aufgabenempfehlung** und
**Programmierassistent** . Mit Microsoft Agent Framework kannst du ihr Routing,
ihre Übergaben und die Multi-Agent-Orchestrierung selbst verwalten, statt von einer fest vorgegebenen verwalteten Schleife abhängig zu sein. **Deshalb
wird in Lektion 4 ein gehosteter Agent bereitgestellt.** . Diese Bereitstellung beginnt bewusst mit einem einzelnen Agenten, der Tools verwendet und Mitarbeitersuche, Lernen und Programmieren abdeckt, nicht mit dem vollständigen Spezialisten-Workflow; in den Lektionen 2–3
lernst du Übergaben kennen, und in Lektion 7 kommen vernetzte Agenten hinzu. Ein gehosteter Agent ermöglicht weiterhin benutzerdefinierte
Orchestrierung, ohne dass du die Hosting-Infrastruktur selbst verwalten musst.
So bleibt der Weg zu einer benutzerdefinierten Orchestrierung offen, ohne dass du die Hosting-Infrastruktur selbst verwalten musst.

## Unser Anwendungsfall für KI-Agenten

![Was entwickeln wir?](../../../translated_images/de/what-are-we-building.1ff3b9a752eb8570.webp)

In diesem Kurs entwickeln wir eine KI-Agentenanwendung, die neuen Entwicklern den Einstieg in unser KI-Agenten-Entwicklungsteam erleichtert.!

Bevor wir mit der Entwicklung beginnen, müssen wir für eine erfolgreiche KI-Agentenanwendung zunächst klare Szenarien festlegen, die beschreiben, wie unsere Benutzer mit unseren KI-Agenten arbeiten sollen.

Für diese Anwendung arbeiten wir mit folgenden Szenarien:

**Szenario 1**:  Ein neuer Mitarbeiter tritt unserem Unternehmen bei und möchte mehr über das Team erfahren, dem er beigetreten ist, und wissen, wie er mit ihm Kontakt aufnehmen kann.

**Szenario 2:** Ein neuer Mitarbeiter möchte wissen, welche erste Aufgabe für ihn am besten geeignet wäre.

**Szenario 3:** Ein neuer Mitarbeiter möchte Lernressourcen und Codebeispiele sammeln, die ihm den Einstieg in die Bearbeitung dieser Aufgabe erleichtern.

## Tools und Dienste ermitteln

Nachdem wir diese Szenarien erstellt haben, ordnen wir ihnen als Nächstes die Tools und Dienste zu, die unsere KI-Agenten zur Erledigung dieser Aufgaben benötigen.

Dieser Prozess gehört zum Context Engineering, denn wir konzentrieren uns darauf, sicherzustellen, dass unsere KI-Agenten zur richtigen Zeit über den richtigen Kontext verfügen, um die Aufgaben zu erledigen.

Gehen wir Szenario für Szenario vor und entwerfen wir gute Agenten, indem wir die Aufgabe, die Tools und die gewünschten Ergebnisse jedes Agenten auflisten.

![Agentenentwurf](../../../translated_images/de/agent-design.07edb7ae37f47803.webp)

### Szenario 1 – Agent für die Mitarbeitersuche

**Aufgabe** -   Fragen zu Mitarbeitern im Unternehmen beantworten, etwa zu Eintrittsdatum, aktuellem Team, Standort und letzter Position.

**Tools** - Datenspeicher mit aktueller Mitarbeiterliste und Organigramm

**Ergebnisse** - Informationen aus dem Datenspeicher abrufen können, um allgemeine Fragen zum Unternehmen und konkrete Fragen zu Mitarbeitern zu beantworten.

### Szenario 2 – Agent für Aufgabenempfehlungen

**Aufgabe** - Ausgehend von der Entwicklererfahrung des neuen Mitarbeiters 1–3 Issues finden, an denen er arbeiten kann.

**Tools** - GitHub-MCP-Server, um offene Issues abzurufen und ein Entwicklerprofil zu erstellen

**Ergebnisse** - Die zuletzt sichtbaren Commits eines Entwicklers mit offenen Issues in einem von ihm angegebenen Repository abgleichen. Reicht der verfügbare Verlauf für eine Empfehlung nicht aus, erklären, welche Informationen fehlen.

### Szenario 3 – Programmierassistent-Agent

**Aufgabe** - Ausgehend von den vom Agenten „Aufgabenempfehlung“ vorgeschlagenen offenen Issues recherchieren, Ressourcen bereitstellen und Code-Snippets erstellen, um den Mitarbeiter zu unterstützen.

**Tools** - Microsoft Learn MCP zum Auffinden von Ressourcen; ein Programmiermodell zum Erstellen benutzerdefinierter Code-Snippets.

**Ergebnisse** - Wenn du um zusätzliche Programmierhilfe bittest, verwendet der Workflow Microsoft Learn MCP, um
Ressourcen zu finden, und übergibt die Aufgabe anschließend an den Coding-Agenten, der Snippets mit Erläuterungen erstellt.
Das bereitgestellte Programmierbeispiel generiert Code mit dem Modell; es führt diesen Code nicht im Code
Interpreter aus.

## Unsere Agentenanwendung entwerfen

Nachdem wir unsere Agenten definiert haben, erstellen wir ein Architekt diagramm, das uns zeigt, wie die einzelnen Agenten je nach Aufgabe zusammenarbeiten oder unabhängig voneinander arbeiten:

![Agentenarchitektur](../../../translated_images/de/agent-architecture.4fd5efa371e77a3c.webp)

In Lektion 2 läuft der GitHub-Aufgabenempfehler separat. Kopiere ein empfohlenes Issue in den Onboarding-Workflow, wenn du Hilfe bei der Recherche oder beim Programmieren benötigst. Der Workflow selbst leitet Aufgaben zwischen den Spezialisten für Mitarbeiter, Lernen und Programmieren weiter.

## Nächste Schritte

Nachdem wir jeden Agenten und unser agentisches System entworfen haben, fahren wir mit der nächsten Lektion fort und entwickeln diese Agenten.!

## Ressourcen

- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Den Microsoft Copilot-Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung zum Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenten mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agenten und Agenten mit benutzerdefinierter Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration von Microsoft Agent Framework in Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Einstellung deklarativer Foundry-Workflows und Migration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ausfallsicherheit für lang laufende gehostete Agenten](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Weiter:** [Lektion 2 – Agentenentwicklung](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->