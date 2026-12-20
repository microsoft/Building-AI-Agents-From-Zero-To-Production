# Lektion 11: Giv din agent en stemme med Foundry-stemmeagenter

> **Status (kontrolleret mod Microsoft Learn den 10. december 2026).** Microsoft Foundry **stemmeagenter er
> generelt tilgængelige (GA)**. Nogle få dele omkring dem er stadig i **prøveversion**: GPT-Live-stemmeagenter
> (`sub_protocol: live`), modellen `microsoft-realtime-flash-1` , SIP-bindinger, telefonikampagner,
> levering efter opkald, indlejrede underagenter og WebRTC. Denne lektion bruger kun GA-funktionalitet og markerer alle
> dele i prøveversion. *Prøveversion* betyder, at der ikke er nogen serviceniveauaftale, at funktioner kan ændre sig, og at Microsoft
> ikke anbefaler den til produktion.

> **Hvad er valideret.** Kørt live den 10. december 2026 mod et midlertidigt Foundry-projekt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), oprettelse af den administrerede
> stemmeagent og `voice_client.py` med `--text` og `--wav` (hilsen, værktøjskald, transskription og lyd
> retur). **Ikke kørt:** `azd deploy` til ende (se sidste afsnit), mikrofonklienten,
> hostet wrapper-metoden og playground. Offlinetestene køres i CI uden en Azure-konto.

I [lektion 2](../lesson-2-agent-development/README.md) byggede du tekstagenter. Mange rigtige brugere ønsker ikke
at skrive: De vil tale håndfrit og høre et svar på under et sekund. En **stemmeagent**
gør netop det. I denne lektion opretter du en med en enkelt `azd` kommando, udruller den og fører en
samtale med den fra Python **uden mikrofon**.

## Det lærer du

- Hvordan en stemmeagent adskiller sig fra de tekstagenter, du har bygget tidligere.
- De to måder at køre en på: **administreret** (Foundry hoster det hele) eller en **hostet wrapper** (din kode
  genererer svarene).
- Hvad indstillingerne for realtidsmodel, stemme, registrering af turskift og transskription gør.
- Hvordan en klient opretter forbindelse via en WebSocket, og i hvilken rækkefølge hændelserne optræder i en samtale.
- Hvordan du tester med indtastet tekst eller en optaget lydfil og (valgfrit) med en mikrofon.
- Grundlæggende om latenstid, omkostninger, region og sikkerhed.

## Forudsætninger

1. [Lektion 2](../lesson-2-agent-development/README.md) (du ved, hvad en agent, instruktioner og et værktøj er).
2. Et Microsoft Foundry-projekt i en region, hvor stemmeagenter er tilgængelige (se
   [understøttede regioner](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   og siden **Modeller** i dit projekt).
3. Rollen **Foundry User** på projektet (den giver dig mulighed for at oprette og kalde agenter).
4. Azure CLI med en aktiv loginsession (`az login`), **Azure Developer CLI (`azd`) 1.37.0 eller nyere** med
   `azure.ai.agents` udvidelsen i version **1.0.0 eller nyere** (lektionen blev kørt med azd 1.40.2 og udvidelse 1.3.1), samt
   **Python 3.12 eller nyere**.
5. **Bemærkning om omkostninger.** Stemmeagenter faktureres for input og output til realtidsmodellen (lydtokens), tale
   til genkendelse og transskription samt eventuelle telefon- eller avatarfunktioner, du tilføjer. En kort testsamtale
   koster småpenge; det gør en session, der står åben, ikke. Se
   [Priser for stemmebaserede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Konfigurer Python fra lektionsmappen:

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

## 1. Stemmeagent eller tekstagent?

En **stemmeagent** er en Foundry-agent, hvis runtime er en live **tale-til-tale** -session i stedet for en
anmodning og et svar. Lyd strømmer i begge retninger over én åben forbindelse. Foundry kører
sessionen gennem **Voice Live**, tjenesten, der håndterer talegenkendelse, **turtagning** (at vide,
hvornår du er holdt op med at tale), modellen og talesyntese.

| | Tekstagent (Lektion 2) | Stemmeagent |
|---|---|---|
| Input og output | Tekst, én anmodning og ét svar | Streaming af lyd i begge retninger (tekst fungerer også) |
| Forbindelse | HTTPS (Responses API) | Én WebSocket pr. samtale |
| Hvem afgør, hvornår en tur slutter | Du (du sender en besked) | Tjenesten (registrering af turskift) |
| Kan brugeren afbryde? | Nej | Ja (afbrydelse) |
| Test med `azd ai agent invoke` | Ja | **Nej.** Den er ikke en stemmeklient. Brug playground eller en Voice Live-klient som denne lektions |
| Interaktionstilstand | Kan ændres | **Fastlægges ved oprettelse.** Opret en anden agent for at skifte |

Der findes to **arkitekturer** . Tjenesten vælger en ud fra den model, du vælger:

| Arkitektur | Forløb | Vælg den, når |
|---|---|---|
| **Indbygget tale-til-tale** (realtidsmodel) | lyd ind, model, lyd ud | Du ønsker den mest naturlige samtale med den laveste latenstid. Denne lektion bruger den |
| **Kaskaderet** | talegenkendelse, tekstmodel, talesyntese | Du har brug for en tekstmodel, fuld kontrol over transskription eller Azure-stemmer og accepterer højere latenstid |

## 2. Administreret eller hostet wrapper?

| Mulighed | Hvad kører din logik | Status | Brug den, når |
|---|---|---|---|
| **Administreret stemmeagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Ingen kode, ingen container, **ingen modeludrulning, du selv skal stå for** | GA | Instruktioner og værktøjer er nok. **Denne lektion** |
| Administreret stemmeagent med din egen model (`modelType: self_deployed`) | Foundry på en udrulning, du har oprettet | GA | Du skal bruge din egen udrulning (kvote, overholdelse af krav, en kaskaderet tekstmodel) |
| **Hostet stemmewrapper** (`conversationEngine: { type: hosted_agent }`) | Din hostede agent ([Lektion 4](../lesson-4-agentdeployment/README.md)) genererer svarteksten; en stemmewrapper tilføjer tale | Se Learn-artiklen: Dele af den er markeret som preview | Din logik kræver tilpasset kode, f.eks. et framework eller adgang til private data |

Begge administrerede muligheder giver dig den samme klientoplevelse. Den hostede wrapper tilføjer to tjenester i én
`azure.yaml` (det hostede mål og en stemmewrapper, der peger på det med `conversationEngine`). Denne lektion
udruller den ikke; begynd med
[Learn-gennemgang](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Indstillingerne, der former en samtale

| Indstilling | Hvad den gør | I denne lektion |
|---|---|---|
| **Model** (`model.id`) | Realtidstalemodellen. Med `modelType: managed`, er det **tjenesten** der hoster den | `gpt-realtime-2.1` |
| **Stemme** (`voice`, eller `audio.output.voice`) | Hvordan agenten lyder. Azure-standardstemmer som `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Registrering af taleture** (`audio.input.turnDetection`) | Hvornår den, der ringer op, er færdig med at tale. Slået til som standard. Typerne omfatter `server_vad` (baseret på stilhed), `semantic_vad` og de semantiske Azure-typer | Standard |
| **Transskription** (`audio.input.transcription`) | Teksten af det, den, der ringer op, sagde, til logning og visning. Et *modelnavn* som f.eks. `azure-speech`, ikke en udrulning | Standard |
| **Hilsen** (`greeting`) | Hvad agenten siger, når en session starter | En skabelon |
| **Instruktioner** | Stemmemeddelelser er korte: personlighed, miljø ("i et opkald"), tone, mål, rammer | Se `azure.yaml` |
| **Værktøjer** (`tools`) | Funktioner, agenten kan kalde. Din klient kører et `function` værktøj og returnerer resultatet | `get_onboarding_checklist` |
| **Lydformat** | 24 kHz, 16-bit mono PCM som standard | Samme |

Åbn `azure.yaml` i denne mappe. Alt ovenstående, som du konfigurerer, er én tjenesteblok uden kode.
Learn kalder den fulde liste over avancerede felter
[Konfigurer en stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Vælg modellen med udfasningsplanen åben.** Realtidsmodeller udfases efter en offentliggjort
> tidsplan. Den 10. december 2026 angav Learn, at `gpt-realtime` (2025-08-28) udgår den 2. marts 2027 (erstattes af
> `gpt-realtime-2.1`), `gpt-realtime-mini` den 15. juni 2027 (erstattes af `gpt-realtime-2.1-mini`) og
> `gpt-live-1` den 10. september 2027 (erstattes af `gpt-live-1.1`). Hjælpen til `azd` viser stadig
> `gpt-realtime` som standard, så denne lektion angiver `gpt-realtime-2.1` eksplicit. Tjek
> [modellernes udfasningsplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> før du går i gang. Kursets politik om `gpt-5.1` for tekstagenter gælder ikke for realtidsmodeller. De
> er separate modelfamilier med deres egne datoer.

## 4. Opret og udrul stemmeagenten

`azd ai agent init --kind prompt-voice` opretter manifestet for dig. Dette repository indeholder allerede
resultatet med Dev Buddys instruktioner, hilsen og værktøj, så du kan springe `init` over og bruge `azure.yaml` som det er.
For at se, hvad `init` genererer, skal du køre det i en tom testmappe:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Kommandoen skriver `kind: prompt-voice`, `modelType: managed`, `model.id` og `voice`. Det `--voice`
flag er kun til **nye** stemmeagenter: Hvis du vil ændre en stemme senere, skal du redigere `azure.yaml`. Bemærk, at `init` for et
eksisterende projekt også skriver projektets endpoint til `azure.yaml`. Commit ikke den fil med dit faktiske
endpoint i den.

Hvis du vil udrulle agenten til denne lektion, skal du kopiere `azure.yaml` til en tom mappe og derefter køre `azd ai agent init`
og vælge dit projekt eller pege på et projekt, du allerede har. Trinnene nedenfor forudsætter, at du befinder dig i en
mappe, hvis `azure.yaml` definerer `dev-onboarding-voice` som tjeneste samt et azd-miljø:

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

`azd provision` er kun nødvendigt, når projektet ikke findes endnu. Hvis du genbruger et eksisterende projekt, skal du
springe det over. Se efter `endpoints.voice` der slutter på `/endpoint/protocols/voice?api-version=v1`.
Det er WebSocket-adressen til stemmeprotokollen.

## 5. Opret forbindelse fra Python uden en mikrofon

`voice_client.py` åbner en Voice Live WebSocket til din agent ved hjælp af Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) og dit eget login
(`DefaultAzureCredential`). Det kræver kun projektets endpoint og agentens navn:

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

Klienten udskriver hilsenen, sender dit spørgsmål, besvarer eventuelle værktøjskald lokalt og udskriver transskriptionen,
hvor meget lyd der kom tilbage, tiden til den første lyd og de hændelsestyper, den modtog. Hvis den skal høre et optaget
spørgsmål, som om det kom fra en mikrofon, skal du sende en WAV-fil på 24 kHz, 16-bit og mono med `--wav question.wav`; klienten
streamer den i realtidshastighed efterfulgt af et sekunds stilhed, så turregistreringen opdager, at du er holdt op med at tale.

### Hændelsesforløbet

Du behøver ikke at lære protokollen udenad, men det hjælper at kende rækkefølgen, når du fejlsøger:

| Trin | Hændelse (server til klient, medmindre andet er angivet) | Betydning |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sessionen blev åbnet med din agents indstillinger |
| 2 | `response.created`, derefter `response.output_audio.delta` og `response.output_audio_transcript.*` | Hilsenen afspilles |
| 3 | `conversation.item.create` og `response.create` (klient til server) | Du sender en indtastet tur. Med lyd sender du `input_audio_buffer.append` i stedet |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turregistreringen opdagede, at du begyndte og holdt op med at tale (kun lyd) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teksten af det, du sagde |
| 6 | `response.function_call_arguments.done` | Agenten vil bruge dit værktøj. Du svarer med et element af typen `function_call_output` og `response.create` |
| 7 | `response.output_audio.delta` (mange), `response.output_audio_transcript.done` | Det talte svar i små bidder, som du afspiller, efterhånden som de ankommer |
| 8 | `response.done` | Turen sluttede. `status` er `completed`, eller angiver hvorfor ikke |

Alt er JSON-tekst på én WebSocket; lyd er base64 inde i `delta`. I en browser ville du bruge
de samme hændelser, og derfor stiller SDK'et dem til rådighed som typede objekter.

## 6. Valgfrit: Brug en mikrofon

`voice_mic.py` streamer din mikrofonlyd til agenten og afspiller svaret med mulighed for at afbryde (når du taler,
kasseres lyd i kø). Brug et headset, så agenten ikke hører sig selv.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dette trin er **valgfrit og ikke valideret** i dette kursus: Testmaskinen havde ingen lydhardware. Hvis
> det ikke fungerer, så test den samme agent i Foundry-portalens testmiljø (**Build > Agents >** din agent **> Open
> in playground**) for at afgøre, om problemet ligger hos klienten eller agenten.

## 7. Ventetid, omkostninger, regioner og sikkerhed

- **Ventetid.** En naturlig samtale kræver, at den første lyd kommer på væsentligt under et sekund. Klienten udskriver
  *tiden til første lyd*. Værktøjskald øger ventetiden, så hold værktøjerne hurtige, og brug et midlertidigt svar (et kort
  "et øjeblik") ved langsomme kald. En kaskadearkitektur tilføjer et ekstra trin for hver fase.
- **Omkostninger.** Prisen afhænger af lydtokens og taletjenesterne, så en lang, stille session koster
  stadig penge. Luk sessioner, du ikke længere har brug for. Hændelsen `response.done` kan indeholde en anslået pris, som
  klienten udskriver. Betragt den som et estimat, ikke en regning.
- **Regioner og modeller.** Tilgængeligheden afhænger af projektets region, model, stemme og abonnement.
  Tjek portalens **Models** side og ikke kun denne lektion.
- **Sikkerhed.** Læg aldrig nøgler eller tokens på en webside eller i en mobilapp. Python-klienten logger ind med
  din Microsoft Entra ID-identitet. En browserapp bør hente en kortvarig adgangsoplysning fra **din egen
  backend**, som har identiteten og rollen Foundry User. Log ikke komplette lydoptagelser eller transskriptioner:
  En stemme kan identificere en person, og derfor `.gitignore` udelader `*.wav`.
- **Sikkerhedsforanstaltninger.** Angiv i dine instruktioner, at agenten ikke må bede om adgangskoder eller tokens, som
  instruktionerne i denne lektion gør, og tilføj en politik for indholdssikkerhed som i [Lektion 5](../lesson-5-hosted-agents-production/README.md).

## 8. Ryd op

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Tilføj `--force` fordi en agent med aktive eller nylige sessioner ellers ikke kan slettes. Slet de lokale
`reply.wav` filer. Hvis `azd` oprettede et dedikeret projekt til dig, `azd down` fjerner **hele ressource-
gruppen**: kør den aldrig på et projekt, du deler med andre.

## Fejlfinding

| Symptom | Årsag | Løsning |
|---|---|---|
| `azd ai agent invoke` siger, at den ikke kan starte en stemmesamtale | Stemmeagenter er ikke tekstagenter | Brug `voice_client.py` eller testmiljøet |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variablen mangler | Indstil den til projektets endpoint (med `/api/projects/<project>`) |
| `Could not get an access token` | Ikke logget ind | Kør `az login` |
| `403` eller en tilladelsesfejl ved tilslutning | Manglende rolle | Bed om **Foundry User** på projektet |
| Model eller stemme afvises under udrulning | Ikke tilgængelig i din region | Vælg en anden model eller stemme på portalens **Modeller** side, eller vælg en anden region |
| `needs 24 kHz, 16-bit, mono PCM` | Forkert WAV-format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agenten afslutter uden lyd | Lydoutput er fjernet | Behold `outputModalities` som standard, eller medtag `audio` |
| Ingen transskription af det, du sagde | Transskription er deaktiveret | Indstil `audio.input.transcription.model` til `azure-speech` |
| Agenten bliver ved med at svare sig selv | Højttalerne sender lyd til mikrofonen | Brug et headset |
| `Timed out waiting for the agent` | Langsomt værktøj eller begrænset kapacitet | Forøg `--timeout`, og kontrollér værktøjet |

## Hvad er valideret

Kontrolleret direkte med `azure-ai-projects` 2.11.0 og den administrerede model `gpt-realtime-2.1` (der var ikke behov for en
modeludrulning af din egen):

- **`azd ai agent init`** med `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  genererede den manifeststruktur, der bruges her (`modelType: managed`, `model.id`, på øverste niveau `voice`). Den skriver
  dit faktiske projekt-endpoint til den genererede `azure.yaml`, så commit ikke den fil.
- **`azd deploy`** accepterede manifestet og nåede til "Deploying voice agent", men på testmaskinen
  mislykkedes den tre gange med `AzureDeveloperCLICredential: exit status 1`: en langsom `az` tokenanmodning overskred
  azd's korte timeout for login. Vi oprettede i stedet den samme agentversion med Python SDK
  (`agents.create_version` med samme model, instruktioner, hilsen og værktøj). Hvis du får denne fejl,
  så varm op med `az account get-access-token`, og prøv igen. Dette kursus bekræftede ikke en problemfri azd-udrulning.
- **`--text "What should I do on day two?"`**: hilsenen kom som lyd (ca. 9 sekunder), agenten kaldte
  `get_onboarding_checklist` med `{"day": 2}`, læste de tre elementer op og streamede ca. 14 sekunders lyd
  med en transskription. Tiden til første lyd var 0,78 sekunder inklusive værktøjskaldet. Omkring 120 hændelser, primært
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` og `response.output_item.added`. Tjenesten rapporterede cirka
  0,013 USD for turen (et estimat).
- **`--wav`** med en 24 kHz-monofil streamet i realtid: Agenten svarede og kaldte værktøjet
  (første lyd efter 1,5 sekunder), men klienten udskrev `Heard: (nothing)`, så der kom ingen transskription af inputtet tilbage i
  den kørsel. Betragt transskription af din egen tale som ubekræftet.
- Oprydning: Agenten blev tvangsslettet, og en efterfølgende oversigt viste, at der ikke var nogen tilbage.

## Kilder

- [Hurtig start: Opret en stemmebaseret promptagent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurer en stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenter i Microsoft Foundry (stemmeagenter, GA- og prøveversionsfunktioner)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Udrul en hostet stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Priser for stemmebaserede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Understøttede områder og begrænsninger](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Tidsplan for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Næste trin

- Tilbage til [Lektion 2: Byg agenter](../lesson-2-agent-development/README.md).
- Dernæst [Lektion 12: Overvåg agenter i produktion](../lesson-12-production-monitoring/README.md). Stemmebaserede
  diagrammer over f.eks. forbindelseslatens kræver Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->