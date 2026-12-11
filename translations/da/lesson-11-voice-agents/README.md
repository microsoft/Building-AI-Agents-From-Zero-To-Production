# Lektion 11: Giv din agent en stemme med Foundry-stemmeagenter

> **Status (kontrolleret mod Microsoft Learn den 10. december 2026).** Microsoft Foundry **stemmeagenter er
> generelt tilgængelige (GA)**. Nogle få dele omkring dem er stadig **preview**: GPT-Live-stemmeagenter
> (`sub_protocol: live`), modellen `microsoft-realtime-flash-1` SIP-bindinger, telefonikampagner,
> levering efter opkald, indlejrede underagenter og WebRTC. Denne lektion bruger kun GA-forløbet og markerer alle
> preview-elementer. *Preview* betyder ingen serviceaftale, funktioner kan ændre sig, og Microsoft
> anbefaler det ikke til produktion.

> **Hvad der er valideret.** Kørt live den 10. december 2026 mod et midlertidigt Foundry-projekt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), der opretter den administrerede
> stemmeagenten, og `voice_client.py` med `--text` og `--wav` (hilsen, værktøjskald, transskription og lyd
> tilbage). **Ikke kørt:** `azd deploy` til afslutning (se sidste afsnit), mikrofonklienten, stien med
> hostet wrapper og legepladsen. Offline-testene køres i CI uden Azure-konto.

I [Lektion 2](../lesson-2-agent-development/README.md) vil skrive: de vil ikke
skrive: de vil tale håndfrit og høre et svar på under et sekund. En **stemmeagent**
gør præcis det. I denne lektion opretter du en med én `azd` kommando, implementerer den og fører en
samtale med den fra Python **uden mikrofon**.

## Det lærer du

- Hvordan en stemmeagent adskiller sig fra de tekstagenter, du byggede før.
- De to måder at køre en på: **administreret** (Foundry hoster alt) eller en **hostet wrapper** (din kode
  genererer svarene).
- Hvad indstillingerne for realtidsmodellen, stemmen, turskiftsregistreringen og transskriptionen gør.
- Hvordan en klient opretter forbindelse via WebSocket, og rækkefølgen af hændelser, du ser i en samtale.
- Sådan tester du med indtastet tekst eller en optaget lydfil, og (eventuelt) med en mikrofon.
- Grundlæggende om ventetid, omkostninger, region og sikkerhed.

## Forudsætninger

1. [Lektion 2](../lesson-2-agent-development/README.md) (du ved, hvad en agent, instruktioner og et værktøj er).
2. Et Microsoft Foundry-projekt i en region, hvor stemmeagenter er tilgængelige (se
   [understøttede regioner](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   og projektets **Modeller** side).
3. rollen **Foundry User** for projektet (den giver dig mulighed for at oprette og kalde agenter).
4. Azure CLI er logget ind (`az login`), **Azure Developer CLI (`azd`) 1.37.0 eller nyere** med
   `azure.ai.agents` udvidelsen **1.0.0 eller nyere** (lektionen blev kørt med azd 1.40.2 og udvidelse 1.3.1), og
   **Python 3.12 eller nyere**.
5. **Omkostningsbemærkning.** Stemmeagenter faktureres for input- og outputtokens for realtidsmodellen (lydtokens), talegenkendelse
   til transskriptionen samt eventuelle telefon- eller avatarfunktioner, du tilføjer. En kort testsamtale
   koster få cent; en åben session gør ikke. Se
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

En **stemmeagent** er en Foundry-agent, hvis runtime er en live **tale-til-tale** session i stedet for en
anmodning og et svar. Lyd flyder i begge retninger over én åben forbindelse. Foundry kører sessionen via
sessionen via **Voice Live**, tjenesten, der håndterer talegenkendelse, **turtagning** (ved at vide
hvornår du er holdt op med at tale), modellen og talesyntese.

| | Tekstagent (Lektion 2) | Stemmeagent |
|---|---|---|
| Input og output | Tekst, én anmodning og ét svar | Streaming af lyd i begge retninger (tekst fungerer også) |
| Forbindelse | HTTPS (Responses API) | Én WebSocket pr. samtale |
| Hvem afgør, hvornår en tur slutter | Dig (du sender en besked) | Tjenesten (turskiftsregistrering) |
| Kan brugeren afbryde? | Nej | Ja (barge-in) |
| Test med `azd ai agent invoke` | Ja | **Nej.** Det er ikke en stemmeklient. Brug legepladsen eller en Voice Live-klient som denne lektions |
| interaktionstilstand | Kan ændres | **Fast ved oprettelse.** Skift ved at oprette en anden agent |

To **arkitekturer** findes. Tjenesten vælger én ud fra den model, du vælger:

| Arkitektur | Flow | Vælg den, når |
|---|---|---|
| **Indbygget tale-til-tale** (realtidsmodel) | lyd ind, model, lyd ud | Du vil have den mest naturlige samtale med lavest ventetid. Denne lektion bruger den |
| **Kaskaderet** | talegenkendelse, tekstmodel, talesyntese | Du har brug for en tekstmodel, fuld kontrol over transskription eller Azure-stemmer og accepterer højere ventetid |

## 2. Administreret eller hostet wrapper?

| Mulighed | Hvad der kører din logik | Status | Brug den, når |
|---|---|---|---|
| **Administreret stemmeagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Ingen kode, ingen container, **ingen modelimplementering af din egen** | GA | Instruktioner plus værktøjer er nok. **Denne lektion** |
| Administreret stemmeagent med din egen model (`modelType: self_deployed`) | Foundry på en implementering, du har oprettet | GA | Du skal bruge din egen implementering (kvote, overholdelse, en kaskaderet tekstmodel) |
| **Hostet stemmewrapper** (`conversationEngine: { type: hosted_agent }`) | Din hostede agent ([Lektion 4](../lesson-4-agentdeployment/README.md)) genererer svarteksten; en stemmewrapper tilføjer tale | Tjek Learn-artiklen: dele af den er markeret som preview | Din logik kræver brugerdefineret kode, f.eks. et framework eller adgang til private data |

Begge administrerede muligheder giver samme klientoplevelse. Den hostede wrapper tilføjer to tjenester i én
`azure.yaml` (det hostede mål og en stemmewrapper, der peger på det med `conversationEngine`). Denne lektion
implementerer det ikke; start med
[Learn-gennemgangen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Indstillingerne, der former en samtale

| Indstilling | Hvad den gør | I denne lektion |
|---|---|---|
| **Model** (`model.id`) | Realtidsstemmemodellen. Med `modelType: managed`, **tjenesten** hoster den | `gpt-realtime-2.1` |
| **Stemme** (`voice`eller `audio.output.voice`) | Sådan lyder agenten. Azure-standardstemmer såsom `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turskiftsregistrering** (`audio.input.turnDetection`) | Hvornår den, der ringer op, er færdig med at tale. Aktiveret som standard. Typer omfatter `server_vad` (stilhedsbaseret), `semantic_vad` og Azure-semantiktyperne | Standard |
| **Transskription** (`audio.input.transcription`) | Teksten af det, den, der ringer op, sagde, til logfiler og visning. Et model *navn* såsom `azure-speech`, ikke en implementering | Standard |
| **Hilsen** (`greeting`) | Hvad agenten siger, når en session starter | En skabelon |
| **Instruktioner** | Stemmeprompter er korte: personlighed, miljø ("i et opkald"), tone, mål, sikkerhedsregler | Se `azure.yaml` |
| **Værktøjer** (`tools`) | Funktioner, agenten kan kalde. Din klient kører et `function` værktøj og returnerer resultatet | `get_onboarding_checklist` |
| **Lydformat** | 24 kHz, 16-bit mono PCM som standard | Samme |

Åbn `azure.yaml` i denne mappe. Alt det ovenstående, du angiver, er én serviceblok uden kode.
Learn angiver den fulde liste over avancerede felter
[Konfigurer en stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Vælg modellen med udfasningsplanen åben.** Realtidsmodeller udfases efter en offentliggjort
> plan. Den 10. december 2026 angav Learn, at `gpt-realtime` (2025-08-28) udfases den 2. marts 2027 (erstatning
> `gpt-realtime-2.1`), `gpt-realtime-mini` den 15. juni 2027 (erstatning `gpt-realtime-2.1-mini`) og
> `gpt-live-1` den 10. september 2027 (erstatning `gpt-live-1.1`). `azd` hjælpen viser stadig
> `gpt-realtime` som standard, så denne lektion angiver `gpt-realtime-2.1` eksplicit. Tjek
> [modeludfasningsplanen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> før du bygger. Kursets politik om `gpt-5.1` for tekstagenter gælder ikke for realtidsmodeller. De
> er separate modelfamilier med deres egne datoer.

## 4. Opret og implementer stemmeagenten

`azd ai agent init --kind prompt-voice` opretter manifestet for dig. Dette repository indeholder allerede
resultatet med Dev Buddys instruktioner, hilsen og værktøj, så du kan springe `init` over og bruge `azure.yaml` som det er.
For at se, hvad `init` genererer, skal du køre den i en tom midlertidig mappe:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Kommandoen skriver `kind: prompt-voice`, `modelType: managed`, `model.id` og `voice`. `--voice`
flaget bruges kun til **nye** stemmeagenter: Hvis du vil ændre en stemme senere, skal du redigere `azure.yaml`. Bemærk, at `init` mod et
eksisterende projekt også skriver projektets endpoint til `azure.yaml`. Indsend ikke den fil med dit rigtige
endpoint i.

For at implementere denne lektions agent skal du kopiere `azure.yaml` til en tom mappe og derefter køre `azd ai agent init`
og vælge dit projekt eller pege på et projekt, du allerede har. Trinene nedenfor forudsætter, at du er i en
mappe, hvis `azure.yaml` definerer `dev-onboarding-voice` tjenesten og et azd-miljø:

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

`azd provision` er kun nødvendig, når projektet endnu ikke findes; hvis du genbruger et eksisterende projekt,
skal du springe det over. I endpoint-outputtet skal du se efter `endpoints.voice` der ender på `/endpoint/protocols/voice?api-version=v1`.
Det er WebSocket-adressen for stemmeprotokollen.

## 5. Opret forbindelse fra Python uden mikrofon

`voice_client.py` åbner en Voice Live-WebSocket til din agent ved hjælp af Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) og dit eget login
(`DefaultAzureCredential`). Den kræver kun projektets endpoint og agentens navn:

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

Klienten udskriver hilsenen, kører dit spørgsmål, besvarer eventuelle værktøjskald lokalt og udskriver transskriptionen,
hvor meget lyd der kom tilbage, tiden til den første lyd og hændelsestyperne, den modtog. For at få den til at høre et optaget
spørgsmål, som om det kom fra en mikrofon, skal du angive en 24 kHz, 16-bit mono WAV-fil med `--wav question.wav`; klienten
streamer den i realtidshastighed efterfulgt af et sekunds stilhed, så turskiftsregistreringen opdager, at du er holdt op.

### Hændelsesforløbet

Du behøver ikke at lære protokollen udenad, men det hjælper med fejlfinding at kende rækkefølgen:

| Trin | Hændelse (server til klient, medmindre andet er angivet) | Betydning |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sessionen blev åbnet med agentens indstillinger |
| 2 | `response.created`, derefter `response.output_audio.delta` og `response.output_audio_transcript.*` | Hilsenen afspilles |
| 3 | `conversation.item.create` og `response.create` (klient til server) | Du sender en tur med tekst. Med lyd sender du `input_audio_buffer.append` i stedet |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turskiftsregistreringen registrerede, at du begyndte og holdt op med at tale (kun lyd) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teksten af det, du sagde |
| 6 | `response.function_call_arguments.done` | Agenten vil bruge dit værktøj. Du svarer med et `function_call_output` element og `response.create` |
| 7 | `response.output_audio.delta` (mange), `response.output_audio_transcript.done` | Det talte svar i små bidder, efterhånden som de ankommer |
| 8 | `response.done` | Turen sluttede. `status` er `completed`, eller angiver hvorfor ikke |

Alt er JSON-tekst på én WebSocket; lyd er base64 inde i `delta`. I en browser ville du bruge
de samme hændelser, og derfor viser SDK'et dem som typede objekter.

## 6. Valgfrit: brug en mikrofon

`voice_mic.py` streamer din mikrofon til agenten og afspiller svaret med mulighed for afbrydelse (når du taler,
droppes lyd, der ligger i kø). Brug et headset, så agenten ikke kan høre sig selv.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dette trin er **valgfrit og ikke valideret** i dette kursus: testmaskinen havde ingen lydhardware. Hvis
> den opfører sig forkert, kan du teste den samme agent i Foundry-portalens legeplads (**Byg > Agenter >** din agent **> Åbn
> i legepladsen**) for at skelne mellem et klientproblem og et agentproblem.

## 7. Forsinkelse, omkostninger, regioner og sikkerhed

- **Forsinkelse.** En naturlig samtale kræver, at den første lyd kommer på godt under et sekund. Klienten udskriver
  *tid til første lyd*. Værktøjskald lægger tid til, så hold værktøjerne hurtige, og brug et mellemliggende svar (et kort
  "et øjeblik") til langsomme kald. En kaskadearkitektur tilføjer et hop pr. trin.
- **Omkostninger.** Gebyrerne afhænger af lydtokens og taletjenesterne, så selv en lang session uden lyd stadig
  koster. Luk sessioner, du ikke længere har brug for. Hændelsen `response.done` kan indeholde en anslået omkostning, som
  klienten udskriver. Betragt den som et estimat, ikke en regning.
- **Regioner og modeller.** Tilgængeligheden afhænger af projektregionen, modellen, stemmen og abonnementet.
  Se portalens **Modeller** side, ikke kun denne lektion.
- **Sikkerhed.** Læg aldrig nøgler eller tokens på en webside eller i en mobilapp. Python-klienten logger på med
  din Microsoft Entra ID-identitet. En browserapp bør hente en kortlivet legitimationsoplysning fra **din egen
  backend**, med identiteten og rollen Foundry User. Log ikke fuld lyd eller transskriptioner: en
  stemme kan identificere en person, og derfor `.gitignore` udelader `*.wav`.
- **Sikkerhedsforanstaltninger.** Angiv i dine instruktioner, at agenten ikke må bede om adgangskoder eller tokens, sådan som
  instruktionerne i denne lektion gør, og tilføj en indholdssikkerhedspolitik som i [Lektion 5](../lesson-5-hosted-agents-production/README.md).

## 8. Ryd op

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Tilføj `--force` fordi en agent med aktive eller nylige sessioner ellers ikke slettes. Slet de lokale
`reply.wav` filer. Hvis `azd` du oprettede et dedikeret projekt, `azd down` fjerner **hele ressource
gruppen**: skal du aldrig køre den mod et projekt, du deler.

## Fejlfinding

| Symptom | Årsag | Løsning |
|---|---|---|
| `azd ai agent invoke` siger, at den ikke kan starte en stemmesamtale | Stemmeagenter er ikke tekstagenter | Brug `voice_client.py` eller legepladsen |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variablen mangler | Angiv projektets endpoint (med `/api/projects/<project>`) |
| `Could not get an access token` | Ikke logget ind | Kør `az login` |
| `403` eller en tilladelsesfejl ved forbindelse | Manglende rolle | Bed om **Foundry User** på projektet |
| Model eller stemme afvises under implementeringen | Ikke tilgængelig i din region | Vælg en anden model eller stemme på portalens **Modeller** side eller vælg en anden region |
| `needs 24 kHz, 16-bit, mono PCM` | Forkert WAV-format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agenten afslutter uden lyd | Lydoutputmodaliteten er fjernet | Behold `outputModalities` som standard, eller medtag `audio` |
| Ingen transskription af det, du sagde | Transskription er deaktiveret | Indstil `audio.input.transcription.model` til `azure-speech` |
| Agenten bliver ved med at svare sig selv | Højttalerne sender lyd til mikrofonen | Brug et headset |
| `Timed out waiting for the agent` | Langsomt værktøj eller kapacitet | Forøg `--timeout`, kontrollér værktøjet |

## Hvad der er valideret

Kontrolleret live med `azure-ai-projects` 2.11.0 og den administrerede model `gpt-realtime-2.1` (ingen model
egen implementering var nødvendig):

- **`azd ai agent init`** med `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  producerede den manifestform, der bruges her (`modelType: managed`, `model.id`, øverste niveau `voice`). Den skriver
  dit rigtige projekts endpoint i den genererede `azure.yaml`, så du skal ikke indchecke den fil.
- **`azd deploy`** accepterede manifestet og nåede frem til "Deploying voice agent", men på testmaskinen
  fejlede tre gange med `AzureDeveloperCLICredential: exit status 1`: en langsom `az` tokenanmodning overskred
  azd's korte login-timeout. Vi oprettede i stedet den samme agentversion med Python SDK'et
  (`agents.create_version` med samme model, instruktioner, hilsen og værktøj). Hvis du ser denne fejl,
  varm op med `az account get-access-token`, og prøv derefter igen. Dette kursus bekræftede ikke en vellykket azd-implementering.
- **`--text "What should I do on day two?"`**: hilsenen kom som lyd (efter ca. 9 s), agenten kaldte
  `get_onboarding_checklist` med `{"day": 2}`, læste de tre punkter tilbage og streamede ca. 14 s lyd
  med en transskription. Tid til første lyd var 0,78 s inklusive værktøjskaldet. Ca. 120 hændelser, primært
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` og `response.output_item.added`. Tjenesten rapporterede ca.
  0,013 USD for turen (et estimat).
- **`--wav`** med en 24 kHz-mono-fil, der blev streamet i realtid: agenten svarede og kaldte værktøjet
  (første lyd efter 1,5 s), men klienten udskrev `Heard: (nothing)`, så der kom ingen inputtransskription tilbage i
  den kørsel. Betragt transskriptionen af din egen tale som ubekræftet.
- Oprydning: agenten blev slettet med force, og en efterfølgende liste viste, at der ikke var nogen tilbage.

## Kilder

- [Hurtigstart: Opret en promptagent baseret på stemme](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurer en stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenter i Microsoft Foundry (stemmeagenter, GA- og preview-funktioner)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementer en hostet stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Priser for stemmebaserede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Understøttede regioner og begrænsninger](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Tidsplan for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Næste trin

- Tilbage til [Lektion 2: byg agenter](../lesson-2-agent-development/README.md).
- Næste, [Lektion 12: overvåg agenter i produktion](../lesson-12-production-monitoring/README.md). Stemme
  diagrammer som forbindelsesforsinkelse kræver Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->