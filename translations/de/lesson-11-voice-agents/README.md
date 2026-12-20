# Lektion 11: Verleihen Sie Ihrem Agenten mit Foundry-Sprachagenten eine Stimme

> **Status (am 10. Dezember 2026 mit Microsoft Learn abgeglichen).** Microsoft Foundry **Sprachagenten sind
> allgemein verfügbar (GA)**. Einige Bestandteile sind weiterhin **Vorschau**: GPT-Live-Sprachagenten
> (`sub_protocol: live`), das `microsoft-realtime-flash-1` Modell, SIP-Bindungen, Telefoniekampagnen,
> Nachbearbeitung nach Anrufen, Inline-Unteragenten und WebRTC. Diese Lektion verwendet nur den GA-Pfad und kennzeichnet alle
> Vorschaukomponenten. *Vorschau* bedeutet, dass keine Dienst-Level-Vereinbarung gilt, sich Funktionen ändern können und Microsoft sie
> nicht für den Produktionseinsatz empfiehlt.

> **Was überprüft wurde.** Am 10. Dezember 2026 mit einem temporären Foundry-Projekt ausgeführt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), das den verwalteten
> Sprachagenten erstellt, und `voice_client.py` mit `--text` sowie `--wav` (Begrüßung, Toolaufruf, Transkript und Audio
> zurück). **Nicht vollständig:** `azd deploy` ausgeführt (siehe den letzten Abschnitt), den Mikrofonclient, den
> Pfad mit gehostetem Wrapper und die Testumgebung. Die Offlinetests laufen in CI ohne Azure-Konto.

In [Lektion 2](../lesson-2-agent-development/README.md) haben Sie Textagenten erstellt. Viele echte Benutzer möchten nicht
tippen: Sie möchten freihändig sprechen und innerhalb einer Sekunde eine Antwort hören. Ein **Sprachagent**
tut genau das. In dieser Lektion erstellen Sie einen mit einem einzigen `azd` Befehl, stellen ihn bereit und führen eine
Unterhaltung mit ihm über Python **ohne Mikrofon**.

## Das lernen Sie

- Wie sich ein Sprachagent von den zuvor erstellten Textagenten unterscheidet.
- Die zwei Möglichkeiten, einen auszuführen: **verwaltet** (Foundry hostet alles) oder ein **gehosteter Wrapper** (Ihr Code
  generiert die Antworten).
- Welche Funktion die Einstellungen für Echtzeitmodell, Stimme, Sprecherwechselerkennung und Transkription haben.
- Wie ein Client eine Verbindung über einen WebSocket herstellt und in welcher Reihenfolge Ereignisse während einer Unterhaltung auftreten.
- Wie Sie mit eingegebenem Text oder einer aufgezeichneten Audiodatei testen und (optional) mit einem Mikrofon.
- Grundlagen zu Latenz, Kosten, Region und Sicherheit.

## Voraussetzungen

1. [Lektion 2](../lesson-2-agent-development/README.md) (Sie wissen, was ein Agent, Anweisungen und ein Tool sind).
2. Ein Microsoft Foundry-Projekt in einer Region, in der Sprachagenten verfügbar sind (siehe
   [unterstützte Regionen](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   und die Seite **Modelle** Ihres Projekts).
3. Die Rolle **Foundry-Benutzer** für das Projekt (Sie ermöglicht das Erstellen und Aufrufen von Agenten).
4. Bei der Azure CLI angemeldet (`az login`), **Azure Developer CLI (`azd`) 1.37.0 oder höher** mit der Erweiterung
   `azure.ai.agents` Erweiterung **1.0.0 oder höher** (Die Lektion wurde mit azd 1.40.2 und Erweiterung 1.3.1 ausgeführt), und
   **Python 3.12 oder höher**.
5. **Hinweis zu den Kosten.** Sprachagenten berechnen die Ein- und Ausgabe des Echtzeitmodells (Audiotokens), Spracherkennung
   für das Transkript sowie alle Telefon- oder Avatarfunktionen, die Sie hinzufügen. Ein kurzes Testgespräch
   kostet Centbeträge; eine offene Sitzung verursacht keine Kosten. Siehe
   [Preise für sprachbasierte Agenten](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Richten Sie Python im Lektionsordner ein:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Sprachagent oder Textagent?

Ein **Sprachagent** ist ein Foundry-Agent, dessen Laufzeit eine Live- **Sprache-zu-Sprache-** Sitzung statt einer
Anfrage und Antwort ist. Audio fließt in beide Richtungen über eine einzige offene Verbindung. Foundry führt die
Sitzung über **Voice Live**, den Dienst, der Spracherkennung, **Sprecherwechsel** (also zu erkennen,
wann Sie aufgehört haben zu sprechen), das Modell und die Sprachsynthese verarbeitet.

| | Textagent (Lektion 2) | Sprachagent |
|---|---|---|
| Ein- und Ausgabe | Text, eine Anfrage und eine Antwort | Audio wird in beide Richtungen gestreamt (Text funktioniert auch) |
| Verbindung | HTTPS (Responses API) | Ein WebSocket pro Unterhaltung |
| Wer entscheidet, wann ein Sprecherwechsel endet? | Sie (Sie senden eine Nachricht) | Der Dienst (Sprecherwechselerkennung) |
| Kann der Benutzer unterbrechen? | Nein | Ja (Zwischenruf) |
| Test mit `azd ai agent invoke` | Ja | **Nein.** Es ist kein Sprachclient. Verwenden Sie die Testumgebung oder einen Voice-Live-Client wie den in dieser Lektion |
| Interaktionsmodus | Änderbar | **Bei der Erstellung festgelegt.** Zum Wechseln einen weiteren Agenten erstellen |

Zwei **Architekturen** sind verfügbar. Der Dienst wählt anhand des von Ihnen ausgewählten Modells eine davon aus:

| Architektur | Ablauf | Verwenden, wenn |
|---|---|---|
| **Nativer Sprache-zu-Sprache-Modus** (Echtzeitmodell) | Audioeingabe, Modell, Audioausgabe | Sie die natürlichste Unterhaltung mit der geringsten Latenz wünschen. Diese Lektion verwendet ihn |
| **Kaskadiert** | Spracherkennung, Textmodell, Sprachsynthese | Sie ein Textmodell und vollständige Kontrolle über Transkription oder Azure-Stimmen benötigen und mehr Latenz in Kauf nehmen |

## 2. Verwaltet oder gehosteter Wrapper?

| Option | Wo Ihre Logik ausgeführt wird | Status | Verwenden, wenn |
|---|---|---|---|
| **Verwalteter Sprachagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Kein Code, kein Container, **keine eigene Modellbereitstellung** | GA | Anweisungen und Tools reichen aus. **Diese Lektion** |
| Verwalteter Sprachagent mit eigenem Modell (`modelType: self_deployed`) | Foundry mit einer von Ihnen erstellten Bereitstellung | GA | Sie müssen Ihre eigene Bereitstellung verwenden (Kontingent, Compliance, ein kaskadiertes Textmodell) |
| **Gehosteter Sprach-Wrapper** (`conversationEngine: { type: hosted_agent }`) | Ihr gehosteter Agent ([Lektion 4](../lesson-4-agentdeployment/README.md)) generiert den Antworttext; ein Sprach-Wrapper fügt Sprache hinzu | Lesen Sie den Learn-Artikel: Teile davon sind als Vorschau gekennzeichnet | Ihre Logik benötigt benutzerdefinierten Code, etwa ein Framework oder Zugriff auf private Daten |

Bei beiden verwalteten Optionen ist die Clienterfahrung identisch. Der gehostete Wrapper fügt zwei Dienste in einem
`azure.yaml` (dem gehosteten Ziel und einem Sprach-Wrapper, der mit `conversationEngine`)darauf verweist. Diese Lektion
stellt ihn nicht bereit; beginnen Sie mit der
[Learn-Anleitung](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Einstellungen, die eine Unterhaltung prägen

| Einstellung | Funktion | In dieser Lektion |
|---|---|---|
| **Modell** (`model.id`) | Das Echtzeit-Sprachmodell. Mit `modelType: managed`, wird es vom **Dienst** gehostet | `gpt-realtime-2.1` |
| **Stimme** (`voice`, oder `audio.output.voice`) | Wie der Agent klingt. Azure-Standardstimmen wie `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Sprecherwechselerkennung** (`audio.input.turnDetection`) | Wann der Anrufer zu Ende gesprochen hat. Standardmäßig aktiviert. Zu den Typen zählen `server_vad` (stillebasierte Erkennung), `semantic_vad` und die semantischen Azure-Typen | Standard |
| **Transkription** (`audio.input.transcription`) | Text dessen, was der Anrufer gesagt hat, für Protokolle und Anzeige. Ein Modell- *name* wie `azure-speech`, keine Bereitstellung | Standard |
| **Begrüßung** (`greeting`) | Was der Agent beim Start einer Sitzung sagt | Eine Vorlage |
| **Anweisungen** | Sprachaufforderungen sind kurz: Persönlichkeit, Umgebung („bei einem Anruf“), Tonfall, Ziel, Leitplanken | Siehe `azure.yaml` |
| **Tools** (`tools`) | Funktionen, die der Agent aufrufen kann. Ihr Client führt ein `function` Tool aus und gibt das Ergebnis zurück | `get_onboarding_checklist` |
| **Audioformat** | Standardmäßig 24 kHz, 16-Bit-Mono-PCM | Gleich |

Öffnen Sie `azure.yaml` diesen Ordner. Alle oben festgelegten Einstellungen befinden sich in einem Dienstblock, ganz ohne Code.
Learn führt die vollständige Liste der erweiterten Felder auf
[Sprachagent konfigurieren](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Wählen Sie das Modell bei geöffneter Ablaufterminübersicht aus.** Für Echtzeitmodelle wird ein veröffentlichter
> Zeitplan für die Einstellung geführt. Am 10. Dezember 2026 führte Learn `gpt-realtime` (2025-08-28) mit Einstellung am 2. März 2027 (als Ersatz
> `gpt-realtime-2.1`), `gpt-realtime-mini` am 15. Juni 2027 (als Ersatz `gpt-realtime-2.1-mini`) sowie
> `gpt-live-1` am 10. September 2027 (als Ersatz `gpt-live-1.1`). Die `azd` Hilfe zeigt weiterhin
> `gpt-realtime` als Standard an, daher legt diese Lektion `gpt-realtime-2.1` explizit fest. Prüfen Sie den
> [Zeitplan für die Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> bevor Sie beginnen. Die Kursrichtlinie für `gpt-5.1` Textagenten gilt nicht für Echtzeitmodelle. Es handelt sich
> um separate Modellfamilien mit eigenen Terminen.

## 4. Sprachagent erstellen und bereitstellen

`azd ai agent init --kind prompt-voice` erstellt das Manifest für Sie. Dieses Repository enthält bereits das
Ergebnis mit Dev Buddys Anweisungen, Begrüßung und Tool, sodass Sie `init` überspringen und `azure.yaml` unverändert verwenden können.
Um zu sehen, was `init` generiert, führen Sie den Befehl in einem leeren Testordner aus:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Der Befehl schreibt `kind: prompt-voice`, `modelType: managed`, `model.id` und `voice`. Das `--voice`
Flag ist nur für **neue** Sprachagenten vorgesehen: Um die Stimme später zu ändern, bearbeiten Sie `azure.yaml`. Beachten Sie, dass `init` bei einem
vorhandenen Projekt auch den Projektendpunkt in `azure.yaml`schreibt. Übernehmen Sie diese Datei nicht mit Ihrem echten
Endpunkt in das Repository.

Um den Agenten aus dieser Lektion bereitzustellen, kopieren Sie `azure.yaml` in einen leeren Ordner und führen Sie dann `azd ai agent init`
aus und wählen Ihr Projekt aus oder geben ein bereits vorhandenes Projekt an. Für die folgenden Schritte wird angenommen, dass Sie sich in einem
Ordner befinden, dessen `azure.yaml` den `dev-onboarding-voice` Dienst und eine azd-Umgebung definiert:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` wird nur benötigt, wenn das Projekt noch nicht vorhanden ist. Wenn Sie ein vorhandenes Projekt wiederverwenden,
überspringen Sie diesen Schritt. Suchen Sie in der Endpunktausgabe nach `endpoints.voice` mit der Endung `/endpoint/protocols/voice?api-version=v1`.
Das ist die WebSocket-Adresse des Sprachprotokolls.

## 5. Ohne Mikrofon eine Verbindung von Python aus herstellen

`voice_client.py` öffnet mithilfe des Foundry-SDK einen Voice-Live-WebSocket zu Ihrem Agenten
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) und Ihrer eigenen Anmeldung
(`DefaultAzureCredential`). Benötigt werden nur der Projektendpunkt und der Agentenname:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

Der Client gibt die Begrüßung aus, verarbeitet Ihre Frage, beantwortet lokal alle Toolaufrufe und gibt das Transkript aus,
wie viel Audio zurückkam, die Zeit bis zum ersten Audio und die empfangenen Ereignistypen. Damit der Client eine aufgezeichnete
Frage so hört, als käme sie von einem Mikrofon, übergeben Sie eine Mono-WAV-Datei mit 24 kHz und 16 Bit mit `--wav question.wav`; der Client
streamt sie in Echtzeit und fügt anschließend eine Sekunde Stille ein, damit die Sprecherwechselerkennung merkt, dass Sie aufgehört haben.

### Der Ereignisablauf

Sie müssen sich das Protokoll nicht einprägen, aber wenn Sie die Reihenfolge kennen, können Sie Fehler besser beheben:

| Schritt | Ereignis (vom Server zum Client, sofern nicht anders angegeben) | Bedeutung |
|---|---|---|
| 1 | `session.created`, `session.updated` | Die Sitzung wurde mit den Einstellungen Ihres Agenten geöffnet |
| 2 | `response.created`, dann `response.output_audio.delta` und `response.output_audio_transcript.*` | Die Begrüßung wird abgespielt |
| 3 | `conversation.item.create` und `response.create` (vom Client zum Server) | Sie senden einen Textbeitrag. Mit Audio senden Sie stattdessen `input_audio_buffer.append` anstelle davon |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Die Sprecherwechselerkennung hat erkannt, wann Sie angefangen und aufgehört haben zu sprechen (nur bei Audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Der Text Ihrer Äußerung |
| 6 | `response.function_call_arguments.done` | Der Agent möchte Ihr Tool verwenden. Sie antworten mit einem `function_call_output` Element und `response.create` |
| 7 | `response.output_audio.delta` (mehreren), `response.output_audio_transcript.done` | Die gesprochene Antwort, in kleinen Abschnitten, die Sie bei ihrem Eintreffen abspielen |
| 8 | `response.done` | Der Sprecherwechsel ist beendet. `status` ist `completed`, oder gibt den Grund an |

Alles ist JSON-Text über einen einzelnen WebSocket; Audio liegt als Base64 innerhalb von `delta`. In einem Browser würden Sie
dieselben Ereignisse verwenden; deshalb stellt das SDK sie als typisierte Objekte bereit.

## 6. Optional: Mikrofon verwenden

`voice_mic.py` überträgt Ihr Mikrofon an den Agenten und gibt die Antwort wieder, mit Unterbrechungsfunktion (wenn Sie sprechen,
wird die Audiowarteschlange verworfen). Verwenden Sie ein Headset, damit der Agent sich nicht selbst hört.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dieser Schritt ist **optional und wird nicht validiert** in diesem Kurs: Der Testcomputer hatte keine Audiohardware. Wenn
> es Probleme macht, testen Sie denselben Agenten im Playground des Foundry-Portals (**Erstellen > Agents >** Ihren Agenten **> Im
> Playground öffnen**) um ein Clientproblem von einem Agentenproblem zu unterscheiden.

## 7. Latenz, Kosten, Regionen und Sicherheit

- **Latenz.** Ein natürliches Gespräch braucht die erste Audioausgabe deutlich unter einer Sekunde. Der Client gibt
  *die Zeit bis zur ersten Audioausgabe*. aus. Toolaufrufe verlängern sie, halten Sie Tools also schnell und verwenden Sie eine Zwischenmeldung (ein kurzes
  „einen Moment“) bei langsamen Vorgängen. Eine kaskadierte Architektur fügt pro Stufe einen zusätzlichen Schritt hinzu.
- **Kosten.** Die Gebühren richten sich nach Audiotokens und den Sprachdiensten, daher kostet selbst eine lange Sitzung ohne Sprache weiterhin
  etwas. Schließen Sie Sitzungen, die Sie nicht mehr benötigen. Das `response.done` Ereignis kann geschätzte Kosten enthalten, die
  der Client ausgibt. Betrachten Sie sie als Schätzung, nicht als Rechnung.
- **Regionen und Modelle.** Die Verfügbarkeit hängt von der Projektregion, dem Modell, der Stimme und dem Abonnement ab.
  Prüfen Sie im Portal die Seite **Modelle** und nicht nur diese Lektion.
- **Sicherheit.** Stellen Sie niemals Schlüssel oder Token auf eine Webseite oder in eine mobile App. Der Python-Client meldet sich mit
  Ihrer Microsoft Entra ID-Identität an. Eine Browser-App sollte ein kurzlebiges Anmeldemittel von **Ihrem eigenen
  Back-End**, erhalten, das die Identität und die Rolle Foundry User besitzt. Protokollieren Sie keine vollständigen Audiodaten oder Transkripte: Eine
  Stimme kann eine Person identifizieren, weshalb `.gitignore` ausschließt `*.wav`.
- **Leitplanken.** Geben Sie in Ihren Anweisungen an, dass der Agent nicht nach Passwörtern oder Token fragen darf, wie es
  die Anweisungen dieser Lektion tun, und fügen Sie eine Inhaltssicherheitsrichtlinie hinzu, wie in [Lektion 5](../lesson-5-hosted-agents-production/README.md).

## 8. Bereinigen

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Fügen Sie `--force` hinzu, da ein Agent mit aktiven oder kürzlich abgeschlossenen Sitzungen andernfalls nicht gelöscht wird. Löschen Sie die lokalen
`reply.wav` Dateien. Wenn `azd` Sie ein dediziertes Projekt für sich erstellt haben, `azd down` entfernt die **gesamte Ressourcengruppe
. Führen Sie dies niemals für ein gemeinsam genutztes Projekt aus.**: Löschen Sie dies niemals für ein gemeinsam genutztes Projekt.

## Fehlerbehebung

| Symptom | Ursache | Lösung |
|---|---|---|
| `azd ai agent invoke` meldet, dass keine Sprachunterhaltung gestartet werden kann | Sprachagenten sind keine Textagenten | Verwenden Sie `voice_client.py` oder den Playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Die Variable fehlt | Legen Sie als Wert den Projektendpunkt fest (mit `/api/projects/<project>`) |
| `Could not get an access token` | Nicht angemeldet | Führen Sie `az login` |
| `403` oder ein Berechtigungsfehler beim Verbinden | Fehlende Rolle | Bitten Sie um **Foundry User** für das Projekt |
| Modell oder Stimme wird bei der Bereitstellung abgelehnt | In Ihrer Region nicht verfügbar | Wählen Sie im Portal auf der Seite **Modelle** ein anderes Modell oder eine andere Stimme oder eine andere Region |
| `needs 24 kHz, 16-bit, mono PCM` | Falsches WAV-Format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Der Agent beendet den Vorgang ohne Audio | Audi-Ausgabemodalität entfernt | Behalten Sie `outputModalities` als Standard bei oder schließen Sie ein `audio` |
| Kein Transkript dessen, was Sie gesagt haben | Transkription deaktiviert | Setzen Sie `audio.input.transcription.model` auf `azure-speech` |
| Der Agent antwortet sich ständig selbst | Lautsprecher speisen das Mikrofon | Tragen Sie ein Headset |
| `Timed out waiting for the agent` | Langsames Tool oder fehlende Kapazität | Erhöhen Sie `--timeout`, prüfen Sie das Tool |

## Was validiert wurde

Live geprüft, mit `azure-ai-projects` 2.11.0 und dem verwalteten Modell `gpt-realtime-2.1` (keine Bereitstellung eines eigenen Modells
erforderlich war):

- **`azd ai agent init`** mit `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  erzeugte die hier verwendete Manifeststruktur (`modelType: managed`, `model.id`, auf oberster Ebene `voice`). Es schreibt
  Ihren tatsächlichen Projektendpunkt in die generierte `azure.yaml`, committen Sie diese Datei also nicht.
- **`azd deploy`** akzeptierte das Manifest und erreichte „Deploying voice agent“, aber auf dem Testcomputer
  schlug es dreimal mit `AzureDeveloperCLICredential: exit status 1`fehl: eine langsame `az` Tokenanforderung überschritt
  das kurze Anmeldezeitlimit von azd. Stattdessen erstellten wir dieselbe Agentenversion mit dem Python-SDK
  (`agents.create_version` mit demselben Modell, denselben Anweisungen, derselben Begrüßung und demselben Tool). Wenn dieser Fehler auftritt,
  wärmen Sie mit `az account get-access-token`auf und versuchen Sie es dann erneut. In diesem Kurs wurde keine erfolgreiche azd-Bereitstellung bestätigt.
- **`--text "What should I do on day two?"`**: die Begrüßung wurde als Audio ausgegeben (nach etwa 9 s), der Agent rief
  `get_onboarding_checklist` mit `{"day": 2}`auf, las die drei Elemente vor und streamte etwa 14 s Audio
  mit einem Transkript. Die Zeit bis zur ersten Audioausgabe betrug einschließlich des Toolaufrufs 0,78 s. Etwa 120 Ereignisse, hauptsächlich
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` und `response.output_item.added`. Der Dienst meldete etwa
  0,013 USD für den Durchlauf (eine Schätzung).
- **`--wav`** mit einer mit 24 kHz mono in Echtzeit gestreamten Datei: Der Agent antwortete und rief das Tool auf
  (erste Audioausgabe nach 1,5 s), aber der Client gab `Heard: (nothing)`aus, daher kam in
  diesem Durchlauf kein Eingabetranskript zurück. Betrachten Sie das Transkript Ihrer eigenen Spracheingabe als unbestätigt.
- Bereinigung: Der Agent wurde mit force gelöscht, und eine anschließende Auflistung zeigte, dass keiner mehr vorhanden war.

## Quellen

- [Schnellstart: Einen sprachbasierten Prompt-Agenten erstellen](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Einen Sprachagenten konfigurieren](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents in Microsoft Foundry (Sprachagenten, GA- und Preview-Funktionen)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Einen gehosteten Sprachagenten bereitstellen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Preise für sprachbasierte Agenten](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Unterstützte Regionen und Grenzwerte](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Zeitplan für die Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Nächste Schritte

- Zurück zu [Lektion 2: Agenten erstellen](../lesson-2-agent-development/README.md).
- Als Nächstes, [Lektion 12: Agenten in der Produktion überwachen](../lesson-12-production-monitoring/README.md). Sprach
  Diagramme wie die Verbindungslatenz benötigen Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->