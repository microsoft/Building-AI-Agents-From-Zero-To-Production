# Lezione 11: dai una voce al tuo agente con gli agenti vocali Foundry

> **Stato (verificato rispetto a Microsoft Learn il 10 dicembre 2026).** Gli agenti vocali di **Microsoft Foundry sono
> disponibili a livello generale (GA)**. Alcuni elementi correlati sono ancora in **anteprima**: agenti vocali GPT-Live
> (`sub_protocol: live`), il `microsoft-realtime-flash-1` modello, le associazioni SIP, le campagne telefoniche,
> la consegna post-chiamata, i subagenti in linea e WebRTC. Questa lezione usa solo il percorso GA e contrassegna ogni elemento
> in anteprima. *Anteprima* significa che non è previsto alcun contratto di servizio, le funzionalità possono cambiare e Microsoft
> non ne consiglia l'uso in produzione.

> **Cosa è stato convalidato.** Eseguito in diretta il 10 dicembre 2026 con un progetto Foundry temporaneo:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), creazione dell'agente vocale gestito
> e `voice_client.py` con `--text` e `--wav` (saluto, chiamata dello strumento, trascrizione e audio
> indietro). **Non eseguiti:** `azd deploy` fino al completamento (vedi l'ultima sezione), il client con microfono, il
> percorso del wrapper ospitato e il playground. I test offline vengono eseguiti in CI senza un account Azure.

Nella [Lezione 2](../lesson-2-agent-development/README.md) hai creato agenti testuali. Molti utenti reali non
vogliono digitare: preferiscono parlare a mani libere e sentire una risposta in meno di un secondo. Un **agente vocale**
fa proprio questo. In questa lezione ne crei uno con un solo `azd` comando, lo distribuisci e intrattieni una
conversazione con lui da Python **senza microfono**.

## Cosa imparerai

- In cosa un agente vocale differisce dagli agenti testuali creati in precedenza.
- I due modi per eseguirne uno: **gestito** (Foundry ospita tutto) oppure un **wrapper ospitato** (il tuo codice
  genera le risposte).
- A cosa servono le impostazioni del modello in tempo reale, della voce, del rilevamento dei turni e della trascrizione.
- Come si connette un client tramite WebSocket e in quale ordine vengono visualizzati gli eventi durante una conversazione.
- Come eseguire test con testo digitato o un file audio registrato e (facoltativamente) con un microfono.
- Nozioni di base su latenza, costi, area geografica e sicurezza.

## Prerequisiti

1. [Lezione 2](../lesson-2-agent-development/README.md) (conosci il significato di agente, istruzioni e strumento).
2. Un progetto Microsoft Foundry in un'area geografica in cui sono disponibili gli agenti vocali (vedi
   [le aree geografiche supportate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   e la pagina **Modelli** del tuo progetto).
3. Il ruolo **Utente Foundry** nel progetto (ti consente di creare e chiamare agenti).
4. Accesso effettuato all'interfaccia della riga di comando di Azure (`az login`), **Azure Developer CLI (`azd`) versione 1.37.0 o successiva** con l'estensione
   `azure.ai.agents` versione **1.0.0 o successiva** (la lezione è stata eseguita con azd 1.40.2 ed estensione 1.3.1), e
   **Python 3.12 o successivo**.
5. **Nota sui costi.** Gli agenti vocali addebitano i token di input e output del modello in tempo reale (audio), il riconoscimento vocale
   per la trascrizione e le eventuali funzionalità telefoniche o avatar aggiunte. Una breve conversazione di test
   costa pochi centesimi; lasciare aperta una sessione no. Vedi
   [Prezzi degli agenti basati sulla voce](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configura Python dalla cartella della lezione:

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

## 1. Agente vocale o agente testuale?

Un **agente vocale** è un agente Foundry il cui runtime è una sessione **voce-a-voce** in diretta, anziché una
richiesta e risposta. L'audio scorre in entrambe le direzioni attraverso un'unica connessione aperta. Foundry gestisce la
sessione tramite **Voice Live**, il servizio che gestisce il riconoscimento vocale, **la gestione dei turni** (ovvero capire
quando hai smesso di parlare), il modello e la sintesi vocale.

| | Agente testuale (Lezione 2) | Agente vocale |
|---|---|---|
| Input e output | Testo, una richiesta e una risposta | Audio in streaming in entrambe le direzioni (funziona anche il testo) |
| Connessione | HTTPS (API Responses) | Un WebSocket per conversazione |
| Chi decide quando termina un turno | Tu (invii un messaggio) | Il servizio (rilevamento dei turni) |
| L'utente può interrompere? | No | Sì (interruzione) |
| Test con `azd ai agent invoke` | Sì | **No.** Non è un client vocale. Usa il playground o un client Voice Live, come quello di questa lezione |
| Modalità di interazione | Modificabile | **Fissata al momento della creazione.** Per cambiarla, crea un altro agente |

Esistono **due** architetture. Il servizio ne sceglie una in base al modello selezionato:

| Architettura | Flusso | Sceglila quando |
|---|---|---|
| **Voce-a-voce nativa** (modello in tempo reale) | audio in ingresso, modello, audio in uscita | Vuoi la conversazione più naturale e con la latenza più bassa. Questa lezione la usa |
| **A cascata** | riconoscimento vocale, modello testuale, sintesi vocale | Hai bisogno di un modello testuale, del pieno controllo della trascrizione o delle voci Azure e accetti una latenza maggiore |

## 2. Gestito o wrapper ospitato?

| Opzione | Dove viene eseguita la logica | Stato | Quando usarla |
|---|---|---|---|
| **Agente vocale gestito** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Nessun codice, nessun contenitore, **nessuna distribuzione del modello da parte tua** | GA | Sono sufficienti istruzioni e strumenti. **Questa lezione** |
| Agente vocale gestito con modello personalizzato (`modelType: self_deployed`) | Foundry, su una distribuzione che hai creato | GA | Devi usare la tua distribuzione (quota, conformità, un modello testuale a cascata) |
| **Wrapper vocale ospitato** (`conversationEngine: { type: hosted_agent }`) | Il tuo agente ospitato ([Lezione 4](../lesson-4-agentdeployment/README.md)) genera il testo della risposta; un wrapper vocale aggiunge la voce | Consulta l'articolo di Learn: alcune parti sono contrassegnate come anteprima | La tua logica richiede codice personalizzato, ad esempio un framework o l'accesso a dati privati |

Entrambe le opzioni gestite offrono la stessa esperienza client. Il wrapper ospitato aggiunge due servizi in un unico
`azure.yaml` (la destinazione ospitata e un wrapper vocale che vi punta con `conversationEngine`). Questa lezione
non lo distribuisce; parti dalla
[guida dettagliata di Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Impostazioni che definiscono una conversazione

| Impostazione | Funzione | In questa lezione |
|---|---|---|
| **Modello** (`model.id`) | Il modello vocale in tempo reale. Con `modelType: managed`, il **servizio** lo ospita | `gpt-realtime-2.1` |
| **Voce** (`voice`oppure `audio.output.voice`) | Come suona l'agente. Voci standard di Azure, ad esempio `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Rilevamento dei turni** (`audio.input.turnDetection`) | Quando chi chiama ha finito di parlare. Attivo per impostazione predefinita. I tipi includono `server_vad` (basato sul silenzio), `semantic_vad` e i tipi semantici di Azure | Predefinito |
| **Trascrizione** (`audio.input.transcription`) | Testo di ciò che ha detto chi chiama, per i log e la visualizzazione. Un *nome* di modello, come `azure-speech`, non una distribuzione | Predefinito |
| **Saluto** (`greeting`) | Ciò che dice l'agente all'avvio di una sessione | Un modello |
| **Istruzioni** | Le indicazioni vocali sono brevi: personalità, contesto ("durante una chiamata"), tono, obiettivo, vincoli | Vedi `azure.yaml` |
| **Strumenti** (`tools`) | Funzioni che l'agente può chiamare. Il client esegue uno `function` strumento e restituisce il risultato | `get_onboarding_checklist` |
| **Formato audio** | PCM mono a 24 kHz e 16 bit per impostazione predefinita | Uguale |

Apri `azure.yaml` in questa cartella. Tutto ciò che hai configurato sopra è un unico blocco di servizio, senza codice.
Learn indica l'elenco completo dei campi avanzati
[Configurare un agente vocale](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Scegli il modello tenendo aperto il calendario di ritiro.** I modelli in tempo reale vengono ritirati secondo un
> calendario pubblicato. Il 10 dicembre 2026, Learn indicava `gpt-realtime` (2025-08-28) in fase di ritiro il 2 marzo 2027 (sostituzione
> `gpt-realtime-2.1`), `gpt-realtime-mini` il 15 giugno 2027 (sostituzione `gpt-realtime-2.1-mini`) e
> `gpt-live-1` il 10 settembre 2027 (sostituzione `gpt-live-1.1`). La `azd` documentazione mostra ancora
> `gpt-realtime` come predefinito, quindi questa lezione lo imposta `gpt-realtime-2.1` esplicitamente. Consulta il
> [calendario di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> prima di creare. La politica del corso relativa `gpt-5.1` agli agenti testuali non si applica ai modelli in tempo reale. Si tratta di
> famiglie di modelli separate, con date proprie.

## 4. Creare e distribuire l'agente vocale

`azd ai agent init --kind prompt-voice` crea il manifesto per te. Questo repository include già il
risultato con le istruzioni, il saluto e lo strumento di Dev Buddy, quindi puoi saltare `init` e usare `azure.yaml` così com'è.
Per vedere cosa `init` genera, eseguilo in una cartella temporanea vuota:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Il comando scrive `kind: prompt-voice`, `modelType: managed`, `model.id` e `voice`. Il `--voice`
flag è previsto solo per gli agenti vocali **nuovi** : per cambiare voce in seguito, modifica `azure.yaml`. Nota che `init` su un
progetto esistente scrive anche l'endpoint del progetto in `azure.yaml`. Non eseguire il commit di quel file se contiene il tuo endpoint
reale.

Per distribuire l'agente di questa lezione, copia `azure.yaml` in una cartella vuota, poi esegui `azd ai agent init`
e scegli il tuo progetto, oppure indica un progetto già esistente. I passaggi seguenti presuppongono che tu sia in una
cartella in cui il file `azure.yaml` definisce il servizio e un ambiente azd: `dev-onboarding-voice` in cui il file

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

`azd provision` serve solo se il progetto non esiste ancora; se riutilizzi un progetto esistente,
saltalo. Nell'output dell'endpoint cerca `endpoints.voice` che termina con `/endpoint/protocols/voice?api-version=v1`.
È l'indirizzo WebSocket del protocollo vocale.

## 5. Connettersi da Python senza un microfono

`voice_client.py` apre un WebSocket Voice Live verso il tuo agente usando l'SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) e le tue credenziali
(`DefaultAzureCredential`). Sono sufficienti l'endpoint del progetto e il nome dell'agente:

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

Il client stampa il saluto, invia la tua domanda, gestisce localmente ogni chiamata dello strumento e stampa la trascrizione,
la quantità di audio ricevuta, il tempo necessario per il primo audio e i tipi di evento ricevuti. Per fargli ascoltare una
domanda registrata come se provenisse da un microfono, passa un file WAV mono a 24 kHz e 16 bit con `--wav question.wav`; il client
lo trasmette in streaming alla velocità reale, seguito da un secondo di silenzio, così il rilevamento dei turni riconosce che hai smesso di parlare.

### Il flusso degli eventi

Non è necessario memorizzare il protocollo, ma conoscerne l'ordine aiuta nel debug:

| Passaggio | Evento (dal server al client, salvo diversa indicazione) | Significato |
|---|---|---|
| 1 | `session.created`, `session.updated` | La sessione si è aperta con le impostazioni del tuo agente |
| 2 | `response.created`, poi `response.output_audio.delta` e `response.output_audio_transcript.*` | Viene riprodotto il saluto |
| 3 | `conversation.item.create` e `response.create` (dal client al server) | Invii un turno digitato. Con l'audio invii invece `input_audio_buffer.append` al posto |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Il rilevamento dei turni ha rilevato l'inizio e la fine della conversazione (solo audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Il testo di ciò che hai detto |
| 6 | `response.function_call_arguments.done` | L'agente richiede il tuo strumento. Tu rispondi con un elemento `function_call_output` e un `response.create` |
| 7 | `response.output_audio.delta` (molti), `response.output_audio_transcript.done` | La risposta pronunciata, in piccoli segmenti riprodotti man mano che arrivano |
| 8 | `response.done` | Il turno è terminato. `status` è `completed`, oppure indica il motivo |

Tutto è testo JSON su un unico WebSocket; l'audio è codificato in base64 all'interno di `delta`. In un browser useresti
gli stessi eventi, ed è per questo che l'SDK li espone come oggetti tipizzati.

## 6. Facoltativo: usa un microfono

`voice_mic.py` trasmette l'audio del microfono all'agente e riproduce la risposta, consentendo di interromperla (quando parli,
l'audio in coda viene scartato). Usa una cuffia con microfono per evitare che l'agente senta se stesso.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Questo passaggio è **facoltativo e non è stato convalidato** in questo corso: la macchina di test non aveva hardware audio. Se
> non funziona correttamente, prova lo stesso agente nel playground del portale Foundry (**Build > Agents >** il tuo agente **> Open
> nel playground**) per distinguere un problema del client da un problema dell'agente.

## 7. Latenza, costi, aree geografiche e sicurezza

- **Latenza.** Una conversazione naturale richiede che il primo audio arrivi ben prima di un secondo. Il client stampa
  *il tempo al primo audio*. Le chiamate agli strumenti lo aumentano, quindi mantieni gli strumenti veloci e usa una risposta provvisoria (breve, come
  «un momento») per quelle lente. Un'architettura a cascata aggiunge un passaggio per ogni fase.
- **Costi.** I costi dipendono dai token audio e dai servizi vocali, quindi anche una sessione lunga e silenziosa
  ha un costo. Chiudi le sessioni che non ti servono più. L'evento `response.done` può includere una stima dei costi che
  il client stampa. Considerala una stima, non una fattura.
- **Aree geografiche e modelli.** La disponibilità dipende dall'area geografica del progetto, dal modello, dalla voce e dalla sottoscrizione.
  Controlla la pagina **Models** del portale, non solo questa lezione.
- **Sicurezza.** Non inserire mai chiavi o token in una pagina web o in un'app per dispositivi mobili. Il client Python esegue l'accesso con
  la tua identità Microsoft Entra ID. Un'app browser dovrebbe ottenere una credenziale di breve durata da **un tuo
  back-end**, che detiene l'identità e il ruolo Foundry User. Non registrare audio o trascrizioni complete: una
  voce può identificare una persona, ed è per questo che `.gitignore` esclude `*.wav`.
- **Misure di sicurezza.** Indica nelle istruzioni che l'agente non deve chiedere password o token, come fanno le istruzioni di
  questa lezione, e aggiungi una politica di sicurezza dei contenuti come nella [Lezione 5](../lesson-5-hosted-agents-production/README.md).

## 8. Pulizia

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Aggiungi `--force` perché altrimenti un agente con sessioni attive o recenti non verrà eliminato. Elimina i
`reply.wav` file. Se `azd` hai creato un progetto dedicato per te, `azd down` rimuove l'intero **gruppo di
risorse**: non eseguirlo mai su un progetto condiviso.

## Risoluzione dei problemi

| Sintomo | Causa | Soluzione |
|---|---|---|
| `azd ai agent invoke` segnala che non è possibile avviare una conversazione vocale | Gli agenti vocali non sono agenti di testo | Usa `voice_client.py` o il playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | La variabile non è impostata | Impostala sull'endpoint del progetto (con `/api/projects/<project>`) |
| `Could not get an access token` | Accesso non effettuato | Esegui `az login` |
| `403` oppure errore di autorizzazione durante la connessione | Ruolo mancante | Richiedi il ruolo **Foundry User** nel progetto |
| Il modello o la voce vengono rifiutati durante la distribuzione | Non disponibile nella tua area geografica | Scegli un altro modello o un'altra voce nella pagina **Models** del portale, oppure un'altra area geografica |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV errato | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| L'agente termina senza audio | Modalità di output audio rimossa | Mantieni `outputModalities` come predefinita o includi `audio` |
| Nessuna trascrizione di ciò che hai detto | Trascrizione disabilitata | Imposta `audio.input.transcription.model` su `azure-speech` |
| L'agente continua a rispondere a se stesso | Gli altoparlanti trasmettono l'audio al microfono | Indossa una cuffia con microfono |
| `Timed out waiting for the agent` | Strumento lento o capacità insufficiente | Aumenta `--timeout`, controlla lo strumento |

## Cosa è stato convalidato

Verificato dal vivo, con `azure-ai-projects` 2.11.0 e il modello gestito `gpt-realtime-2.1` (non era necessario alcun modello
né una distribuzione personalizzata):

- **`azd ai agent init`** con `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  ha prodotto la struttura del manifest usata qui (`modelType: managed`, `model.id`, di primo livello `voice`). Scrive
  l'endpoint effettivo del tuo progetto nel file generato `azure.yaml`, quindi non inviare quel file al repository.
- **`azd deploy`** ha accettato il manifest ed è arrivato a «Deploying voice agent», ma sulla macchina di test
  ha avuto tre errori `AzureDeveloperCLICredential: exit status 1`: una richiesta di `az` token lenta ha superato
  il breve timeout di accesso di azd. Abbiamo invece creato la stessa versione dell'agente con l'SDK Python
  (`agents.create_version` con lo stesso modello, le stesse istruzioni, lo stesso saluto e lo stesso strumento). Se visualizzi questo errore,
  prepara l'ambiente con `az account get-access-token`, quindi riprova. Questo corso non ha verificato una distribuzione azd completata correttamente.
- **`--text "What should I do on day two?"`**: il saluto è arrivato in formato audio (dopo circa 9 s), l'agente ha chiamato
  `get_onboarding_checklist` con `{"day": 2}`, ha riletto i tre elementi e ha trasmesso circa 14 s di audio
  con una trascrizione. Il tempo al primo audio è stato di 0,78 s, inclusa la chiamata allo strumento. Circa 120 eventi, principalmente
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` e `response.output_item.added`. Il servizio ha segnalato circa
  0,013 USD per il turno (una stima).
- **`--wav`** con un file mono a 24 kHz trasmesso in tempo reale: l'agente ha risposto e ha chiamato lo strumento
  (il primo audio è arrivato dopo 1,5 s), ma il client ha stampato `Heard: (nothing)`, quindi non è stata restituita alcuna trascrizione dell'input
  in quell'esecuzione. Considera non confermata la trascrizione del tuo parlato.
- Pulizia: l'agente è stato eliminato con force e un successivo elenco ha confermato che non ne era rimasto nessuno.

## Fonti

- [Guida introduttiva: creare un agente prompt basato sulla voce](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurare un agente vocale](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti in Microsoft Foundry (agenti vocali, funzionalità GA e in anteprima)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Distribuire un agente vocale ospitato](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Prezzi degli agenti basati sulla voce](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Aree geografiche supportate e limiti](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Programma di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Passaggi successivi

- Torna a [Lezione 2: creare agenti](../lesson-2-agent-development/README.md).
- Poi, [Lezione 12: monitorare gli agenti in produzione](../lesson-12-production-monitoring/README.md). I
  grafici vocali, ad esempio quelli sulla latenza di connessione, richiedono Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->