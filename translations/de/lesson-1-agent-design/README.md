# Lektion 1: KI-Agenten entwerfen

In dieser Lektion entwirfst du einen Assistenten für die erste Arbeitswoche eines Entwicklers. Du wählst den Agententyp aus, entscheidest, wer für die Weiterleitung zwischen den Spezialisten zuständig ist, und ordnest jeder Onboarding-Aufgabe die benötigten Tools und Daten zu.

> **Bevor du mit dem Kurs beginnst.** Diese erste Lektion ist konzeptionell – es muss kein Code ausgeführt werden.
> Ab [Lektion 2](../lesson-2-agent-development/README.md) benötigst du Folgendes: ein **Azure-
> Abonnement** mit Zugriff auf **Microsoft Foundry,**, ein bereitgestelltes **`gpt-5.1` Modell**
> (`gpt-5-codex` für Programmieraufgaben), **Python 3.12+**, und die **Azure CLI**
> (`az login`). Die vollständige [Liste der benötigten Ressourcen](../README.md#what-you-need) und die Links dazu findest du in der Kurs-README.
> Sie enthält die vollständige Liste und die Links.

## Was sind KI-Agenten?

![Was sind KI-Agenten?](../../../translated_images/de/what-are-ai-agents.47a544a1d03481ab.webp)

Ein Agent verwendet ein Modell und Anweisungen, um zu entscheiden, wie eine Aufgabe ausgeführt wird. Wenn beispielsweise ein neuer Mitarbeiter fragt: „Wer leitet mein Team?“, sollte der Mitarbeiter-Agent die Antwort nachschlagen, statt zu raten.

- **Modell und Anweisungen:** Das Modell interpretiert die Anfrage; die Anweisungen erklären seine Aufgabe und wann es das Verzeichnis abfragen soll.
- **Tools:** Mit einem Tool kann der Agent etwas außerhalb des Modells tun, etwa eine Datei durchsuchen oder eine API nach offenen Issues fragen.
- **Konversationszustand:** Der Zustand überträgt Kontext zwischen Gesprächsrunden. Um sich etwas über mehrere separate Gespräche hinweg zu merken, ist ein explizites Konzept für Speicherung und Abruf erforderlich; dies geschieht nicht automatisch.

## Einen Agententyp auswählen

Entscheide vor der Auswahl von Tools, wie viel des Agenten du selbst verantworten musst. Microsoft beschreibt Agenten-
typen innerhalb der jeweiligen Plattform. Ein Foundry-Prompt-Agent und ein deklarativer Microsoft 365-Agent
sind also keine austauschbaren Bezeichnungen. Beginne mit dieser Frage zur Produktionsumgebung: **Wer ist für die Orchestrierung
und die Laufzeit verantwortlich – Microsoft oder du?** Die Orchestrierung ist die Logik, die den nächsten Modellaufruf, das nächste
Tool, den nächsten Spezialisten oder den nächsten Genehmigungsschritt auswählt. Verwaltetes Hosting bedeutet nicht zwangsläufig, dass Microsoft diese
Logik verantwortet: Ein gehosteter Agent führt deinen Code auf einer von Foundry verwalteten Infrastruktur aus.

### Beginne mit der Plattform und der Zuständigkeitsgrenze

Nutze diese Übersicht, um den passenden Kontrollumfang für dein Onboarding-Szenario zu finden, statt
standardmäßig die flexibelste Option auszuwählen.

| Plattform und Option | Was du bereitstellst | Wer ist für Orchestrierung und Ausführung zuständig? | Wähle diese Option, wenn |
|---|---|---|---|
| **Foundry Agent Service: Prompt-Agent** | Ein Modell, Anweisungen und unterstützte Tools, gespeichert als versionierte Konfiguration | Foundry führt den Agenten aus und koordiniert dessen Modell und Tools; du rufst ihn über die Responses API auf | Anweisungen und unterstützte Tools reichen für die Aufgabe aus; benutzerdefinierter Laufzeitcode ist nicht erforderlich |
| **Foundry Agent Service: sprachbasierter Prompt-Agent** | Die Konfiguration des Sprachagenten | Foundry verwaltet die Orchestrierung; Clients stellen über Voice Live eine Verbindung her | Du benötigst Sprachinteraktion in Echtzeit, ohne die Sprach-Orchestrierung selbst zu hosten |
| **Foundry Agent Service: gehosteter Agent** | Dein Code und Framework, als Container paketiert | Du verantwortest die Anwendungslogik; Foundry stellt Endpunkt, Identität, Skalierung, Sitzungen und Beobachtbarkeit bereit | Du benötigst eine benutzerdefinierte Orchestrierung, Middleware, Zustandsverwaltung, Verzweigungen, menschliche Genehmigungen oder Multi-Agenten-Abläufe |
| **Microsoft 365 Copilot: deklarativer Agent** | Anweisungen, Wissen und Aktionen | Copilot stellt seinen Orchestrator und seine Modelle bereit, ohne dass eine zusätzliche Engine gehostet werden muss | Du möchtest Copilot innerhalb seiner bestehenden Orchestrierung und Microsoft-365-Steuerungsmöglichkeiten erweitern |
| **Microsoft 365 Copilot: Agent mit benutzerdefinierter Engine** | Deine Modelle und deine Orchestrierung | Du verantwortest die Engine und organisierst das Hosting außerhalb von Microsoft 365 | Du benötigst komplexe oder autonome Workflows oder die Zusammenarbeit zwischen Agenten |

Dieser Kurs verwendet **Microsoft Foundry**. Ein gehosteter Agent kann Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK oder ein anderes Framework verwenden; der Container bildet die Bereitstellungsgrenze,
nicht die Vorgabe, eine bestimmte Orchestrierungsbibliothek zu verwenden. Die allgemeine Verfügbarkeit der Ausfallsicherheit für lang laufende gehostete
Agenten begann am **28. Oktober 2026**. Diese Verfügbarkeit macht nicht automatisch jede
Anwendung ausfallsicher: Berücksichtige Wiederherstellung und den Umgang mit doppelten Aktionen in deinem Design.

Der direkte Aufruf der **Responses API** ist eine weitere Option, wenn deine Anwendung die
Definition selbst verwaltet und keine gespeicherte Agentenressource benötigt. Verwechsle dieses Muster nicht mit der Bereitstellung eines
versionierten Prompt-Agenten oder einer gehosteten Anwendung. Deklarative Foundry-Workflows in der (Vorschau) wurden eingestellt.
Ab dem **1. Dezember 2026**; solltest du für neue benutzerdefinierte Workflows eine codebasierte Orchestrierung mit Microsoft
Agent Framework in einem gehosteten Agenten verwenden.

### Betrachte den Microsoft-Copilot-Harness als Laufzeitoption

Der **Microsoft-Copilot-Harness** stellt eine von Microsoft verwaltete Agentenschleife bereit. Während
die Arbeit voranschreitet, wählt er die nächsten Schritte aus, ruft Tools auf, wendet wiederverwendbare Skills an, arbeitet mit Dateien in einer Sandbox und
delegiert begrenzte Aufgaben an integrierte Subagenten. Er ist kein vierter Foundry-Agententyp.

In Foundry wechselte der Harness am **28. Oktober 2026 in die öffentliche Vorschau**. Wähle ihn für einen
**Prompt-Agenten** aus, der mehrstufige Arbeit mit Tools, Skills, Dateien oder Befehlen erledigen muss, ohne dass dein
Team die Schleife selbst betreiben muss. Die Ressource bleibt ein Prompt-Agent, der über seinen agentenspezifischen
Responses-API-Endpunkt aufgerufen wird. Zu seinen Funktionen gehören Dateisystem-, Shell-, Webabruf- und Subagenten-
Tools, in `SKILL.md` Ordnern paketierte Skills sowie kompatible MCP-Tools. Jede Konversation verfügt über einen
separaten, isolierten Arbeitsbereich.

> **Wichtig:** Wähle in Foundry den Microsoft-Copilot-Harness in der **(Vorschau)** nur beim
> Erstellen des Agenten aus; ein Wechsel bei einem bestehenden Agenten wird nicht unterstützt. Bring Your Own Model wird mit dieser
> Laufzeit nicht unterstützt. Microsoft empfiehlt die Vorschau nicht für Produktionsworkloads.

Vergleiche die beiden Laufzeiten zunächst im [Lab für gespeicherte Agenten](../lesson-2-agent-development/saved-agents/README.md):
Bitte zuerst einen standardmäßigen Prompt-Agenten um eine Checkliste und anschließend den Harness, eine Checkliste zu speichern und sie im nächsten Gesprächsschritt auszulesen.

Copilot Studio bietet den Microsoft-Copilot-Harness ebenfalls neben seinem Standard-Harness an.
Das Erstellen in natürlicher Sprache **(in der Vorschau)** ersetzt das explizite Erstellen von Themen; Skills ersetzen
Prompt-Tools, und Hooks ersetzen Themen für das Laufzeitverhalten. Die Funktion umfasst den nativen Code
Interpreter und die Vorschau der Arbeitsspeicherfunktion **(in der Vorschau)**, mit nutzungsbasierter Abrechnung über **Copilot Credits**.
Das Upgrade in Studio **(in der Vorschau)** kann aus einem Standard-Agenten einen neuen Harness-Agenten erstellen; gehe
nicht davon aus, dass die Auswahlbeschränkungen von Foundry auf anderen Plattformen identisch gelten.

### Produktionsentscheidungen getrennt betrachten

Wähle eine von Microsoft verwaltete Schleife, wenn die unterstützten Funktionen ausreichen. Wähle einen gehosteten Agenten,
wenn du Framework, Orchestrierung, Middleware, Abhängigkeiten oder Prozessmodell selbst verantworten musst.
Prüfe in jedem Fall vor der Bereitstellung Identitäten, Toolberechtigungen, Genehmigungsgrenzen, Tracing und Kosten. Eine verwaltete Laufzeit
entbindet dich nicht von der Verantwortung für das Verhalten deiner Tools.

Deklarative Agenten übernehmen für Microsoft-365-Benutzer die Sicherheits-, Compliance- und
Responsible-AI-Steuerungsmöglichkeiten von Microsoft 365. Bei Agenten mit benutzerdefinierter Engine hast du die Kontrolle, bist aber selbst für die Sicherheit
und Compliance deiner Engine verantwortlich. Foundry-Agenten können auch in Microsoft
Teams und Microsoft 365 Copilot veröffentlicht werden: Wo Benutzer einem Agenten begegnen, entscheidet nicht darüber, wer für seine Engine verantwortlich ist.

> **Wichtig:** Soll Microsoft die Entscheidungsschleife ausführen? Wähle einen deklarativen Agenten oder einen Foundry-
> Prompt-Agenten; ziehe den Copilot-Harness **(in der Vorschau)** in Foundry nur dann in Betracht, wenn du dessen
> Vorschau-Bedingungen akzeptierst. Musst du die Schleife selbst verantworten? Wähle einen Agenten mit benutzerdefinierter Engine oder einen gehosteten Foundry-Agenten.

### Warum dieser Kurs einen gehosteten Agenten verwendet

Dein Entwickler-Onboarding-Agent vereint die Zuständigkeiten für **Mitarbeitersuche**, **Aufgabenempfehlungen** und
**Codeassistenz. Mit Microsoft Agent Framework kannst du deren Weiterleitung,** Übergaben und Multi-Agenten-Orchestrierung selbst verantworten, statt von einer festgelegten verwalteten Schleife abhängig zu sein.
So kannst du **in Lektion 4 einen gehosteten Agenten bereitstellen.
Bei dieser Bereitstellung beginnt der Ablauf bewusst mit einem Agenten, der Tools verwendet und.** Mitarbeitersuche, Lernen und Programmierung abdeckt, nicht mit dem vollständigen Workflow für Spezialisten. In den Lektionen 2–3
lernst du Übergaben kennen, und in Lektion 7 kommen vernetzte Agenten hinzu. Ein gehosteter Agent lässt dir den Weg zu einer benutzerdefinierten
Orchestrierung offen, ohne dass du die Hosting-Infrastruktur selbst verwalten musst.
So bleibt dir dieser Weg offen, ohne dass du die Hosting-Infrastruktur selbst verwalten musst.

## Unser Anwendungsfall für KI-Agenten

![Was bauen wir?](../../../translated_images/de/what-are-we-building.1ff3b9a752eb8570.webp)

In diesem Kurs erstellen wir eine KI-Agentenanwendung, die neue Entwickler beim Onboarding in unserem KI-Agenten-Entwicklungsteam unterstützt.!

Bevor wir mit der Entwicklung beginnen, müssen wir für eine erfolgreiche KI-Agentenanwendung zunächst klare Szenarien dafür festlegen, wie unsere Benutzer mit unseren KI-Agenten arbeiten sollen.

Für diese Anwendung betrachten wir folgende Szenarien:

**Szenario 1**:  Ein neuer Mitarbeiter tritt unserem Unternehmen bei und möchte mehr über sein Team erfahren und wissen, wie er mit den Teammitgliedern in Kontakt treten kann.

**Szenario 2:** Ein neuer Mitarbeiter möchte wissen, mit welcher Aufgabe er am besten beginnen sollte.

**Szenario 3:** Ein neuer Mitarbeiter möchte Lernmaterialien und Codebeispiele sammeln, die ihm den Einstieg in die Bearbeitung dieser Aufgabe erleichtern.

## Tools und Dienste ermitteln

Nachdem wir diese Szenarien erstellt haben, ordnen wir ihnen im nächsten Schritt die Tools und Dienste zu, die unsere KI-Agenten zur Erledigung dieser Aufgaben benötigen.

Dieser Prozess gehört zum Context Engineering. Dabei konzentrieren wir uns darauf, sicherzustellen, dass unsere KI-Agenten zum richtigen Zeitpunkt den passenden Kontext haben, um die Aufgaben zu erledigen.

Gehen wir die Szenarien einzeln durch und wenden wir bewährtes Agentendesign an, indem wir die Aufgabe, die Tools und die gewünschten Ergebnisse jedes Agenten auflisten.

![Agentendesign](../../../translated_images/de/agent-design.07edb7ae37f47803.webp)

### Szenario 1 – Agent für die Mitarbeitersuche

**Aufgabe** -   Fragen zu Mitarbeitern des Unternehmens beantworten, etwa zu Eintrittsdatum, aktuellem Team, Standort und letzter Position.

**Tools** - Datenspeicher mit aktueller Mitarbeiterliste und Organigramm

**Ergebnisse** - Informationen aus dem Datenspeicher abrufen können, um allgemeine Fragen zur Organisation und spezifische Fragen zu Mitarbeitern zu beantworten.

### Szenario 2 – Agent für Aufgabenempfehlungen

**Aufgabe** - Je nach Entwicklererfahrung des neuen Mitarbeiters 1–3 Issues vorschlagen, an denen er arbeiten kann.

**Tools** - GitHub-MCP-Server zum Abrufen offener Issues und Erstellen eines Entwicklerprofils

**Ergebnisse** - Die zuletzt sichtbaren Commits eines Entwicklers mit offenen Issues in einem von ihm angegebenen Repository abgleichen. Ist der verfügbare Verlauf zu kurz für eine Empfehlung, erklären, welche Informationen fehlen.

### Szenario 3 – Codeassistent-Agent

**Aufgabe** - Auf Grundlage der vom Agenten „Aufgabenempfehlung“ vorgeschlagenen offenen Issues recherchieren, Ressourcen bereitstellen und Codeausschnitte generieren, um den Mitarbeiter zu unterstützen.

**Tools** - Microsoft Learn MCP zum Auffinden von Ressourcen; ein Codierungsmodell zum Generieren benutzerdefinierter Codeausschnitte.

**Ergebnisse** - Bei der Bitte um weitere Programmierhilfe verwendet der Workflow Microsoft Learn MCP, um
Ressourcen zu finden, und übergibt die Aufgabe dann an den Coding-Agent, der Codeausschnitte mit Erläuterungen generiert.
Das bereitgestellte Programmierbeispiel generiert Code mit dem Modell; es führt diesen Code nicht im Code
Interpreter aus.

## Die Architektur unserer Agentenanwendung entwerfen

Nachdem wir jeden unserer Agenten definiert haben, erstellen wir ein Architekturschaubild. Es hilft uns zu verstehen, wie die Agenten je nach Aufgabe zusammenarbeiten oder unabhängig voneinander arbeiten:

![Agentenarchitektur](../../../translated_images/de/agent-architecture.4fd5efa371e77a3c.webp)

In Lektion 2 läuft der GitHub-Aufgabenempfehler separat. Kopiere ein empfohlenes Issue in den Onboarding-Workflow, wenn du Hilfe bei der Recherche oder Programmierung benötigst. Der Workflow selbst leitet Aufgaben zwischen den Spezialisten für Mitarbeiter, Lernen und Programmierung weiter.

## Nächste Schritte

Nachdem wir jeden Agenten und unser agentisches System entworfen haben, geht es in der nächsten Lektion mit der Entwicklung dieser Agenten weiter.!

## Ressourcen

- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Den Microsoft-Copilot-Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft-Copilot-Harness und Ausfallsicherheit gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenten mit Microsoft-Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agenten und Agenten mit benutzerdefinierter Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration von Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Einstellung deklarativer Foundry-Workflows und Migration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ausfallsicherheit lang laufender gehosteter Agenten](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Weiter:** [Lektion 2 – Agentenentwicklung](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->