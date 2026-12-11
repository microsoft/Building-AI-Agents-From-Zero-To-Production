# Lektion 11: Gib deinem Agenten mit Foundry-Sprachagenten eine Stimme

> **Status (am 10. Dezember 2026 mit Microsoft Learn abgeglichen).** Microsoft Foundry **Sprachagenten sind
> allgemein verfügbar (GA)**. Einige Komponenten sind noch in der **Vorschau**: GPT-Live-Sprachagenten
> (`sub_protocol: live`), das `microsoft-realtime-flash-1` Modell, SIP-Bindungen, Telefoniekampagnen,
> Nachbereitungszustellung, Inline-Subagenten und WebRTC. Diese Lektion verwendet ausschließlich den GA-Pfad und kennzeichnet alle
> Vorschaukomponenten. *Vorschau* bedeutet, dass keine Service-Level-Vereinbarung gilt, sich Funktionen ändern können und Microsoft
> den Einsatz in der Produktion nicht empfiehlt.

> **Was überprüft wurde.** Am 10. Dezember 2026 mit einem eigens dafür erstellten Foundry-Projekt ausgeführt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), wodurch der verwaltete
> Sprachagent erstellt wird, und `voice_client.py` mit `--text` und `--wav` (Begrüßung, Tool-Aufruf, Transkript und Audio
> zurück). **Nicht bis zum Abschluss ausgeführt:** `azd deploy` siehe (letzter Abschnitt), der Mikrofonclient, der
> gehostete Wrapper-Pfad und der Playground. Die Offline-Tests laufen in CI ohne Azure-Konto.

In [Lektion 2](../lesson-2-agent-development/README.md) hast du Textagenten erstellt. Viele echte Benutzer möchten nicht
tippen: Sie möchten freihändig sprechen und innerhalb einer Sekunde eine Antwort hören. Ein **Sprachagent**
macht genau das. In dieser Lektion erstellst du einen mit einem einzigen `azd` Befehl, stellst ihn bereit und führst eine
Konversation mit ihm über Python **ohne Mikrofon**.

## Das lernst du

- Wie sich ein Sprachagent von den zuvor erstellten Textagenten unterscheidet.
- Die zwei Möglichkeiten, einen Sprachagenten auszuführen: **verwaltet** (Foundry hostet alles) oder ein **gehosteter Wrapper** (dein Code
  generiert die Antworten).
- Was die Einstellungen für das Echtzeitmodell, die Stimme, die Sprecherwechselerkennung und die Transkription bewirken.
- Wie sich ein Client über einen WebSocket verbindet und in welcher Reihenfolge die Ereignisse in einer Unterhaltung auftreten.
- Wie du mit eingegebenem Text oder einer aufgezeichneten Audiodatei testest und (optional) mit einem Mikrofon.
- Grundlagen zu Latenz, Kosten, Region und Sicherheit.

## Voraussetzungen

1. [Lektion 2](../lesson-2-agent-development/README.md) (du weißt, was ein Agent, Anweisungen und ein Tool sind).
2. Ein Microsoft-Foundry-Projekt in einer Region, in der Sprachagenten verfügbar sind (siehe
   [unterstützte Regionen](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   und die Seite **Modelle** deines Projekts).
3. Die Rolle **Foundry-Benutzer** für das Projekt (damit kannst du Agenten erstellen und aufrufen).
4. Bei der Azure CLI angemeldet (`az login`), **Azure Developer CLI (`azd`) 1.37.0 oder höher** mit der Erweiterung
   `azure.ai.agents` extension **1.0.0 oder höher** (die Lektion wurde mit azd 1.40.2 und extension 1.3.1 ausgeführt)und
   **Python 3.12 oder höher**.
5. **Kostenhinweis.** Sprachagenten werden nach der Ein- und Ausgabe des Echtzeitmodells abgerechnet (Audiotokens), der Spracherkennung für das Transkript sowie allen hinzugefügten Telefon- oder Avatarfunktionen.
   Eine kurze Testunterhaltung
   kostet Centbeträge; eine offene Sitzung dagegen nicht. Siehe
   [Preise für sprachbasierte Agenten](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Richte Python im Ordner der Lektion ein:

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
Anfrage und Antwort ist. Audio fließt über eine offene Verbindung in beide Richtungen. Foundry führt die
Sitzung über **Voice Live**, aus, den Dienst für Spracherkennung, **Sprecherwechselerkennung** (also die Erkennung,
wann du aufgehört hast zu sprechen), das Modell und die Sprachsynthese.

| | Textagent (Lektion 2) | Sprachagent |
|---|---|---|
| Eingabe und Ausgabe | Text, eine Anfrage und eine Antwort | Audio-Streaming in beide Richtungen (Text funktioniert ebenfalls) |
| Verbindung | HTTPS (Responses API) | Ein WebSocket pro Unterhaltung |
| Wer entscheidet, wann ein Sprecherwechsel endet? | Du (du sendest eine Nachricht) | Der Dienst (Sprecherwechselerkennung) |
| Kann der Benutzer unterbrechen? | Nein | Ja (Barge-in) |
| Testen mit `azd ai agent invoke` | Ja | **Nein.** Es ist kein Sprachclient. Verwende den Playground oder einen Voice-Live-Client wie den in dieser Lektion |
| Interaktionsmodus | Änderbar | **Bei der Erstellung festgelegt.** Zum Wechseln einen weiteren Agenten erstellen |

Zwei **Architekturen** sind verfügbar. Der Dienst wählt anhand des ausgewählten Modells eine davon aus:

| Architektur | Ablauf | Wähle diese Option, wenn |
|---|---|---|
| **Native Sprache-zu-Sprache** (Echtzeitmodell) | Audioeingabe, Modell, Audioausgabe | du eine möglichst natürliche Unterhaltung mit der geringsten Latenz möchtest. Diese Lektion verwendet sie |
| **Kaskadiert** | Spracherkennung, Textmodell, Sprachsynthese | du ein Textmodell und die volle Kontrolle über Transkription oder Azure-Stimmen benötigst und höhere Latenz in Kauf nimmst |

## 2. Verwaltet oder gehosteter Wrapper?

| Option | Wer führt deine Logik aus? | Status | Verwenden, wenn |
|---|---|---|---|
| **Verwalteter Sprachagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Kein Code, kein Container, **keine eigene Modellbereitstellung** | GA | Anweisungen und Tools reichen aus. **Diese Lektion** |
| Verwalteter Sprachagent mit eigenem Modell (`modelType: self_deployed`) | Foundry mit einer von dir erstellten Bereitstellung | GA | Du musst deine eigene Bereitstellung verwenden (Kontingent, Compliance, kaskadiertes Textmodell) |
| **Gehosteter Sprach-Wrapper** (`conversationEngine: { type: hosted_agent }`) | Dein gehosteter Agent ([Lektion 4](../lesson-4-agentdeployment/README.md)) generiert den Antworttext; ein Sprach-Wrapper ergänzt die Sprachausgabe | Sieh dir den Learn-Artikel an: Teile davon sind als Vorschau gekennzeichnet | Deine Logik benötigt benutzerdefinierten Code, etwa ein Framework oder Zugriff auf private Daten |

Beide verwalteten Optionen bieten dieselbe Client-Erfahrung. Der gehostete Wrapper fügt zwei Dienste in einem hinzu:
`azure.yaml` (das gehostete Ziel und einen Sprach-Wrapper, der mit `conversationEngine`)darauf verweist. Diese Lektion
stellt ihn nicht bereit; beginne mit der
[Learn-Anleitung](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Einstellungen, die eine Unterhaltung prägen

| Einstellung | Funktion | In dieser Lektion |
|---|---|---|
| **Modell** (`model.id`) | Das Echtzeit-Sprachmodell. Mit `modelType: managed`, **hostet der Dienst** es | `gpt-realtime-2.1` |
| **Stimme** (`voice`, oder `audio.output.voice`) | So klingt der Agent. Azure-Standardstimmen wie `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Sprecherwechselerkennung** (`audio.input.turnDetection`) | Wann der Anrufer zu Ende gesprochen hat. Standardmäßig aktiviert. Zu den Typen gehören `server_vad` (stillebasierte Erkennung), `semantic_vad` und die semantischen Azure-Typen | Standard |
| **Transkription** (`audio.input.transcription`) | Text dessen, was der Anrufer gesagt hat, für Protokolle und Anzeige. Ein Modell- *name* wie `azure-speech`, keine Bereitstellung | Standard |
| **Begrüßung** (`greeting`) | Was der Agent beim Start einer Sitzung sagt | Eine Vorlage |
| **Anweisungen** | Sprachaufforderungen sind kurz: Persönlichkeit, Umgebung („in einem Anruf“), Ton, Ziel, Leitplanken | Siehe `azure.yaml` |
| **Tools** (`tools`) | Funktionen, die der Agent aufrufen kann. Dein Client führt ein `function` Tool aus und gibt das Ergebnis zurück | `get_onboarding_checklist` |
| **Audioformat** | Standardmäßig 24 kHz, 16-Bit-Mono-PCM | Gleich |

Öffne `azure.yaml` diesen Ordner. Alles, was du oben festlegst, ist ein einzelner Dienstblock ohne Code.
Learn dokumentiert die vollständige Liste der erweiterten Felder
[Sprachagent konfigurieren](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Wähle das Modell aus, während du den Ausmusterungszeitplan geöffnet hast.** Für Echtzeitmodelle gilt ein veröffentlichter
> Zeitplan. Am 10. Dezember 2026 führte Learn `gpt-realtime` (2025-08-28) mit Ausmusterung am 2. März 2027 auf (Ersatz
> `gpt-realtime-2.1`), `gpt-realtime-mini` am 15. Juni 2027 (Ersatz `gpt-realtime-2.1-mini`) und
> `gpt-live-1` am 10. September 2027 (Ersatz `gpt-live-1.1`)auf. Die `azd` Hilfe zeigt weiterhin
> `gpt-realtime` als Standard an, deshalb legt diese Lektion `gpt-realtime-2.1` explizit fest. Prüfe den
> [Ausmusterungszeitplan für Modelle](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> vor dem Erstellen. Die Kursrichtlinie für `gpt-5.1` Textagenten gilt nicht für Echtzeitmodelle. Es handelt sich um
> separate Modellfamilien mit eigenen Terminen.

## 4. Sprachagent erstellen und bereitstellen

`azd ai agent init --kind prompt-voice` erstellt das Manifest für dich. Dieses Repository enthält bereits das
Ergebnis mit Dev Buddys Anweisungen, Begrüßung und Tool, sodass du `init` überspringen und `azure.yaml` unverändert verwenden kannst.
Um zu sehen, was `init` generiert, führe den Vorgang in einem leeren temporären Ordner aus:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Der Befehl schreibt `kind: prompt-voice`, `modelType: managed`, `model.id` und `voice`. Das `--voice`
Flag ist nur für **neue** Sprachagenten vorgesehen: Um die Stimme später zu ändern, bearbeite `azure.yaml`. Beachte, dass `init` bei einem
vorhandenen Projekt auch den Projektendpunkt in `azure.yaml`schreibt. Übermittle diese Datei nicht mit deinem echten
Endpunkt.

Um den Agenten aus dieser Lektion bereitzustellen, kopiere `azure.yaml` in einen leeren Ordner und führe dann `azd ai agent init`
aus. Wähle dein Projekt aus oder verweise auf ein bereits vorhandenes. Die folgenden Schritte setzen voraus, dass du dich in einem
Ordner befindest, dessen `azure.yaml` den `dev-onboarding-voice` Dienst und eine azd-Umgebung definiert:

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

`azd provision` wird nur benötigt, wenn das Projekt noch nicht existiert; verwendest du ein vorhandenes Projekt,
überspringe diesen Schritt. Suche in der Endpunktausgabe nach `endpoints.voice` das auf `/endpoint/protocols/voice?api-version=v1`.
endet. Das ist die WebSocket-Adresse des Sprachprotokolls.

## 5. Ohne Mikrofon über Python verbinden

`voice_client.py` öffnet mithilfe des Foundry SDK einen Voice-Live-WebSocket zu deinem Agenten
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) und deiner eigenen Anmeldung
(`DefaultAzureCredential`). Benötigt werden lediglich der Projektendpunkt und der Agentenname:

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

Der Client gibt die Begrüßung aus, stellt deine Frage, beantwortet Tool-Aufrufe lokal und gibt das Transkript aus,
die Menge des zurückgegebenen Audios, die Zeit bis zum ersten Audio und die empfangenen Ereignistypen. Damit der Client eine aufgezeichnete
Frage so hört, als käme sie von einem Mikrofon, übergib eine 24-kHz-, 16-Bit-Mono-WAV-Datei mit `--wav question.wav`; der Client
streamt sie in Echtzeit und fügt anschließend eine Sekunde Stille ein, damit die Sprecherwechselerkennung bemerkt, dass du aufgehört hast.

### Ereignisablauf

Du musst dir das Protokoll nicht einprägen, aber die Reihenfolge zu kennen, hilft bei der Fehlersuche:

| Schritt | Ereignis (vom Server zum Client, sofern nicht anders angegeben) | Bedeutung |
|---|---|---|
| 1 | `session.created`, `session.updated` | Die Sitzung wurde mit den Einstellungen deines Agenten geöffnet |
| 2 | `response.created`, dann `response.output_audio.delta` und `response.output_audio_transcript.*` | Die Begrüßung wird abgespielt |
| 3 | `conversation.item.create` und `response.create` (vom Client zum Server) | Du sendest einen Textturn. Bei Audio sendest du stattdessen `input_audio_buffer.append` stattdessen |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Die Sprecherwechselerkennung hat erkannt, dass du zu sprechen begonnen und aufgehört hast (nur bei Audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Der Text dessen, was du gesagt hast |
| 6 | `response.function_call_arguments.done` | Der Agent benötigt dein Tool. Du antwortest mit einem `function_call_output` Element und `response.create` |
| 7 | `response.output_audio.delta` (viele), `response.output_audio_transcript.done` | Die gesprochene Antwort, in kleinen Teilen, die du beim Eintreffen abspielst |
| 8 | `response.done` | Der Turn ist beendet. `status` ist `completed`, oder gibt den Grund an, warum nicht |

Alles ist JSON-Text über einen einzigen WebSocket; Audio ist Base64 innerhalb von `delta`. Im Browser würden Sie
dieselben Ereignisse verwenden. Deshalb stellt das SDK sie als typisierte Objekte bereit.

## 6. Optional: Mikrofon verwenden

`voice_mic.py` überträgt Ihr Mikrofon an den Agenten und spielt die Antwort ab; bei Unterbrechungen (wenn Sie sprechen,
werden gepufferte Audiodaten verworfen). Verwenden Sie ein Headset, damit der Agent sich nicht selbst hört.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dieser Schritt ist **optional und wird** in diesem Kurs nicht überprüft: Der Testcomputer hatte keine Audiohardware. Wenn
> es nicht richtig funktioniert, testen Sie denselben Agenten im Playground des Foundry-Portals (**Agents > erstellen >** Ihren Agenten **> Im Playground
> öffnen**) , um ein Clientproblem von einem Agentenproblem zu unterscheiden.

## 7. Latenz, Kosten, Regionen und Sicherheit

- **Latenz.** Für natürliche Gespräche muss die erste Audioausgabe deutlich unter einer Sekunde beginnen. Der Client gibt
  *die Zeit bis zur ersten Audioausgabe*. aus. Tool-Aufrufe verlängern diese Zeit. Halten Sie Tools daher schnell und verwenden Sie bei langsamen Tools eine Zwischenantwort, etwa (ein kurzes
  „Einen Moment“) . Bei einer kaskadierten Architektur kommt für jede Stufe ein zusätzlicher Verarbeitungsschritt hinzu.
- **Kosten.** Die Kosten richten sich nach Audiotokens und den Sprachdiensten. Auch eine lange Sitzung ohne Sprache verursacht weiterhin
  Kosten. Beenden Sie Sitzungen, die Sie nicht mehr benötigen. Das `response.done` Ereignis kann geschätzte Kosten enthalten, die
  der Client ausgibt. Betrachten Sie diese als Schätzung, nicht als Rechnung.
- **Regionen und Modelle.** Die Verfügbarkeit hängt von der Projektregion, dem Modell, der Stimme und dem Abonnement ab.
  Prüfen Sie im Portal die Seite **Modelle** , nicht nur diese Lektion.
- **Sicherheit.** Hinterlegen Sie niemals Schlüssel oder Token in einer Webseite oder einer mobilen App. Der Python-Client meldet sich mit
  Ihrer Microsoft Entra ID-Identität an. Eine Browser-App sollte kurzlebige Anmeldedaten von **Ihrem eigenen
  Back-End**, beziehen, das die Identität und die Rolle „Foundry User“ verwaltet. Protokollieren Sie keine vollständigen Audiodaten oder Transkripte: Eine
  Stimme kann eine Person identifizieren. Deshalb schließt `.gitignore` die Lektion `*.wav`.
- **Leitplanken.** Weisen Sie in Ihren Anweisungen darauf hin, dass der Agent nicht nach Passwörtern oder Token fragen darf, wie es auch die Anweisungen in
  dieser Lektion tun, und fügen Sie eine Richtlinie zur Inhaltssicherheit hinzu, wie in [Lektion 5](../lesson-5-hosted-agents-production/README.md).

## 8. Bereinigen

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Fügen Sie `--force` hinzu, da ein Agent mit aktiven oder kürzlich beendeten Sitzungen sonst nicht gelöscht wird. Löschen Sie die lokalen
`reply.wav` Dateien. Wenn `azd` für Sie ein eigenes Projekt erstellt hat, entfernt `azd down` den **gesamten
Ressourcengruppen**: Führen Sie den Befehl niemals für ein Projekt aus, das Sie gemeinsam nutzen.

## Problembehandlung

| Symptom | Ursache | Lösung |
|---|---|---|
| `azd ai agent invoke` kann keine Sprachkonversation starten | Sprachagenten sind keine Textagenten | Verwenden Sie `voice_client.py` oder den Playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Die Variable fehlt | Legen Sie als Wert den Projektendpunkt fest (mit `/api/projects/<project>`) |
| `Could not get an access token` | Nicht angemeldet | Führen Sie `az login` |
| `403` aus oder es tritt beim Verbinden ein Berechtigungsfehler auf | Rolle fehlt | Fordern Sie die Rolle **Foundry User** für das Projekt an |
| Modell oder Stimme wird bei der Bereitstellung abgelehnt | In Ihrer Region nicht verfügbar | Wählen Sie im Portal auf der Seite **Modelle** ein anderes Modell oder eine andere Stimme oder eine andere Region aus |
| `needs 24 kHz, 16-bit, mono PCM` | Falsches WAV-Format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Der Agent beendet den Vorgang ohne Audioausgabe | Audiomodality für die Ausgabe entfernt | Behalten Sie `outputModalities` als Standard bei oder fügen Sie `audio` |
| Kein Transkript Ihrer Äußerung | Transkription deaktiviert | Legen Sie `audio.input.transcription.model` fest auf `azure-speech` |
| Der Agent antwortet immer wieder sich selbst | Die Lautsprecher geben den Ton an das Mikrofon weiter | Verwenden Sie ein Headset |
| `Timed out waiting for the agent` | Langsames Tool oder geringe Kapazität | Erhöhen Sie `--timeout`, überprüfen Sie das Tool |

## Was überprüft wurde

Live überprüft mit `azure-ai-projects` 2.11.0 und dem verwalteten Modell `gpt-realtime-2.1` (ohne Modell
Eine eigene Bereitstellung war nicht erforderlich):

- **`azd ai agent init`** mit `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  wurde das hier verwendete Manifestformat erstellt (`modelType: managed`, `model.id`, auf oberster Ebene `voice`). Es schreibt
  den tatsächlichen Projektendpunkt in die generierte `azure.yaml`, also übertragen Sie diese Datei nicht in die Versionsverwaltung.
- **`azd deploy`** akzeptierte das Manifest und erreichte den Status „Sprachagent wird bereitgestellt“, scheiterte auf dem Testcomputer jedoch
  dreimal mit `AzureDeveloperCLICredential: exit status 1`: Eine langsame `az` Tokenanforderung überschritt
  das kurze Anmeldezeitlimit von azd. Stattdessen erstellten wir mit dem Python-SDK dieselbe Agentenversion
  (`agents.create_version` mit demselben Modell, denselben Anweisungen, derselben Begrüßung und demselben Tool). Wenn dieser Fehler auftritt,
  wärmen Sie zunächst mit `az account get-access-token`auf und versuchen Sie es dann erneut. In diesem Kurs wurde eine erfolgreiche azd-Bereitstellung nicht bestätigt.
- **`--text "What should I do on day two?"`**: Die Begrüßung kam als Audio an (nach etwa 9 s), der Agent rief
  `get_onboarding_checklist` mit `{"day": 2}`auf, las die drei Einträge vor und streamte etwa 14 s Audio
  mit einem Transkript. Die Zeit bis zur ersten Audioausgabe betrug einschließlich des Tool-Aufrufs 0,78 s. Etwa 120 Ereignisse, hauptsächlich
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` und `response.output_item.added`. Der Dienst meldete etwa
  0,013 USD für den Durchgang (als Schätzwert).
- **`--wav`** Mit einer in Echtzeit gestreamten 24-kHz-Monodatei antwortete der Agent und rief das Tool auf
  (Die erste Audioausgabe erfolgte nach 1,5 s), der Client gab jedoch `Heard: (nothing)`aus, sodass kein Transkript der Eingabe zurückkam
  bei diesem Durchlauf. Betrachten Sie das Transkript Ihrer eigenen Spracheingabe als nicht bestätigt.
- Bereinigung: Der Agent wurde mit force gelöscht. Eine anschließende Auflistung zeigte, dass keine Agenten übrig waren.

## Quellen

- [Schnellstart: Sprachbasierten Prompt-Agenten erstellen](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Sprachagent konfigurieren](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents in Microsoft Foundry (Sprachagenten, allgemein verfügbare und Vorschaufunktionen)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Gehosteten Sprachagenten bereitstellen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Preise für sprachbasierte Agenten](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Unterstützte Regionen und Einschränkungen](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Zeitplan für die Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Nächste Schritte

- Zurück zu [Lektion 2: Agenten erstellen](../lesson-2-agent-development/README.md).
- Als Nächstes: [Lektion 12: Agenten in der Produktion überwachen](../lesson-12-production-monitoring/README.md). Für Sprach-
  Diagramme wie die Verbindungslatenz ist Application Insights erforderlich.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->