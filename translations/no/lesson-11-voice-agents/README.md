# Leksjon 11: Gi agenten din en stemme med Foundry-stemmeagenter

> **Status (kontrollert mot Microsoft Learn 10. desember 2026).** Microsoft Foundry **stemmeagenter er
> generelt tilgjengelige (GA)**. Noen deler rundt dem er fortsatt i **forhåndsversjon**: GPT-Live-stemmeagenter
> (`sub_protocol: live`), modellen `microsoft-realtime-flash-1` , SIP-bindinger, telefonikampanjer,
> levering etter samtalen, innebygde underagenter og WebRTC. Denne leksjonen bruker bare GA-varianten og markerer alle deler i
> forhåndsversjon. *Forhåndsversjon* betyr at det ikke finnes noen tjenestenivåavtale, funksjoner kan endres, og Microsoft
> anbefaler ikke bruk i produksjon.

> **Hva som er validert.** Kjørt direkte 10. desember 2026 mot et midlertidig Foundry-prosjekt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), oppretting av den administrerte
> stemmeagenten og `voice_client.py` med `--text` og `--wav` (hilsen, verktøykall, transkripsjon og lyd
> tilbake). **Ikke kjørt:** `azd deploy` til fullføring (se siste del), mikrofonklienten,
> banen med vertet wrapper og lekeplassen. Frakoblede tester kjøres i CI uten Azure-konto.

I [Leksjon 2](../lesson-2-agent-development/README.md) bygde du tekstagenter. Mange virkelige brukere vil ikke
skrive: de vil snakke håndfritt og høre et svar på under ett sekund. En **stemmeagent**
gjør nettopp det. I denne leksjonen oppretter du en med én `azd` kommando, distribuerer den og fører en
samtale med den fra Python **uten mikrofon**.

## Dette lærer du

- Hvordan en stemmeagent skiller seg fra tekstagentene du har laget tidligere.
- De to måtene å kjøre en på: **administrert** (Foundry drifter alt) eller en **vertet wrapper** (koden din
  genererer svarene).
- Hva innstillingene for sanntidsmodell, stemme, turregistrering og transkripsjon gjør.
- Hvordan en klient kobler til via WebSocket, og rekkefølgen på hendelsene du ser i en samtale.
- Hvordan du tester med skrevet tekst eller en innspilt lydfil, og (eventuelt) med mikrofon.
- Grunnleggende om ventetid, kostnad, region og sikkerhet.

## Forutsetninger

1. [Leksjon 2](../lesson-2-agent-development/README.md) (du vet hva en agent, instruksjoner og et verktøy er).
2. Et Microsoft Foundry-prosjekt i en region der stemmeagenter er tilgjengelige (se
   [støttede regioner](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   og **Modeller-siden** for prosjektet ditt).
3. Rollen **Foundry-bruker** på prosjektet (den lar deg opprette og kalle agenter).
4. Azure CLI innlogget (`az login`), **Azure Developer CLI (`azd`) 1.37.0 eller nyere** med
   `azure.ai.agents` utvidelsen **1.0.0 eller nyere** (leksjonen ble kjørt med azd 1.40.2 og utvidelse 1.3.1), og
   **Python 3.12 eller nyere**.
5. **Kostnadsmerknad.** Stemmeagenter faktureres for inndata og utdata fra sanntidsmodellen (lydtokener), talegjenkjenning
   for transkripsjonen, og eventuelle telefon- eller avatarfunksjoner du legger til. En kort testsamtale
   koster noen cent; det gjør ikke en åpen økt. Se
   [Priser for stemmebaserte agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Konfigurer Python fra leksjonsmappen:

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

En **stemmeagent** er en Foundry-agent der kjøretiden er en aktiv **tale-til-tale-** økt i stedet for en
forespørsel og svar. Lyd flyter begge veier over én åpen tilkobling. Foundry kjører
økten gjennom **Voice Live**, , tjenesten som håndterer talegjenkjenning, **turstyring** (– det å vite
når du har sluttet å snakke), modellen og talesyntese.

| | Tekstagent (Leksjon 2) | Stemmeagent |
|---|---|---|
| Inndata og utdata | Tekst, én forespørsel og ett svar | Strømming av lyd begge veier (tekst fungerer også) |
| Tilkobling | HTTPS (Responses API) | Én WebSocket per samtale |
| Hvem avgjør når en tur avsluttes | Du (du sender en melding) | Tjenesten (turregistrering) |
| Kan brukeren avbryte? | Nei | Ja (avbryting under tale) |
| Test med `azd ai agent invoke` | Ja | **Nei.** Det er ikke en stemmeklient. Bruk lekeplassen eller en Voice Live-klient, for eksempel den i denne leksjonen |
| Samhandlingsmodus | Kan endres | **Fast ved oppretting.** Opprett en ny agent for å bytte |

To **arkitekturer** finnes. Tjenesten velger én ut fra modellen du velger:

| Arkitektur | Flyt | Velg den når |
|---|---|---|
| **Opprinnelig tale-til-tale** (sanntidsmodell) | lyd inn, modell, lyd ut | Du vil ha den mest naturlige samtalen med lavest ventetid. Denne leksjonen bruker den |
| **Kaskadert** | talegjenkjenning, tekstmodell, talesyntese | Du trenger en tekstmodell, full kontroll over transkripsjon eller Azure-stemmer, og godtar høyere ventetid |

## 2. Administrert eller vertet wrapper?

| Alternativ | Hva som kjører logikken din | Status | Bruk den når |
|---|---|---|---|
| **Administrert stemmeagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Ingen kode, ingen container, **ingen egen modelldistribusjon** | GA | Instruksjoner pluss verktøy er nok. **Denne leksjonen** |
| Administrert stemmeagent med egen modell (`modelType: self_deployed`) | Foundry, på en distribusjon du har opprettet | GA | Du må bruke din egen distribusjon (kvote, samsvarskrav, en kaskadert tekstmodell) |
| **Vertet stemmewrapper** (`conversationEngine: { type: hosted_agent }`) | Den vertede agenten din ([Leksjon 4](../lesson-4-agentdeployment/README.md)) genererer svarteksten; en stemmewrapper legger til tale | Sjekk Learn-artikkelen: deler av den er merket som forhåndsversjon | Logikken din trenger egendefinert kode, for eksempel et rammeverk eller tilgang til private data |

Begge administrerte alternativene gir samme klientopplevelse. Den vertede wrapperen legger til to tjenester i én
`azure.yaml` (det vertede målet og en stemmewrapper som peker på det med `conversationEngine`). Denne leksjonen
distribuerer den ikke; start med
[Learn-veiledningen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Innstillingene som former en samtale

| Innstilling | Hva den gjør | I denne leksjonen |
|---|---|---|
| **Modell** (`model.id`) | Sanntids talemodell. Med `modelType: managed`, den **tjenesten** drifter den | `gpt-realtime-2.1` |
| **Stemme** (`voice`, eller `audio.output.voice`) | Slik agenten høres ut. Azure-standardstemmer som `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turregistrering** (`audio.input.turnDetection`) | Når innringeren er ferdig med å snakke. Aktivert som standard. Typene inkluderer `server_vad` (stillhetsbasert), `semantic_vad` og de semantiske Azure-typene | Standard |
| **Transkripsjon** (`audio.input.transcription`) | Teksten av det innringeren sa, for logger og visning. Et modell- *navn* som `azure-speech`, ikke en distribusjon | Standard |
| **Hilsen** (`greeting`) | Det agenten sier når en økt starter | En mal |
| **Instruksjoner** | Talepromptene er korte: personlighet, miljø («i en samtale»), tone, mål, sikkerhetsregler | Se `azure.yaml` |
| **Verktøy** (`tools`) | Funksjoner agenten kan kalle. Klienten din kjører et `function` verktøy og returnerer resultatet | `get_onboarding_checklist` |
| **Lydformat** | 24 kHz, 16-biters mono-PCM som standard | Samme |

Åpne `azure.yaml` i denne mappen. Alt ovenfor som du konfigurerer, ligger i én tjenesteblokk, uten kode.
Learn omtaler hele listen over avanserte felt
[Konfigurer en stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Velg modellen mens du har utfasingstidsplanen åpen.** Sanntidsmodeller fases ut etter en publisert
> tidsplan. 10. desember 2026 oppga Learn at `gpt-realtime` (2025-08-28) fases ut 2. mars 2027 (erstattes
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. juni 2027 (erstattes `gpt-realtime-2.1-mini`) og
> `gpt-live-1` 10. september 2027 (erstattes `gpt-live-1.1`). Hjelpen `azd` viser fortsatt
> `gpt-realtime` som standardmodell, så denne leksjonen angir `gpt-realtime-2.1` eksplisitt. Sjekk
> [tidsplanen for utfasing av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> før du bygger. Kursretningslinjen om `gpt-5.1` for tekstagenter gjelder ikke sanntidsmodeller. De
> er separate modelfamilier med egne datoer.

## 4. Opprett og distribuer stemmeagenten

`azd ai agent init --kind prompt-voice` oppretter manifestet for deg. Dette repositoriet inneholder allerede
resultatet med Dev Buddys instruksjoner, hilsen og verktøy, så du kan hoppe over `init` og bruke `azure.yaml` det som det er.
For å se hva `init` genererer, kjør den i en tom skrapemappe:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Kommandoen skriver `kind: prompt-voice`, `modelType: managed`, `model.id` og `voice`. Flagget `--voice`
brukes bare for **nye** stemmeagenter: hvis du vil endre stemme senere, rediger `azure.yaml`. Merk at `init` mot et
eksisterende prosjekt også skriver prosjektendepunktet til `azure.yaml`. Ikke send inn den filen med ditt virkelige
endepunkt i den.

For å distribuere denne leksjonens agent, kopier `azure.yaml` til en tom mappe, og kjør deretter `azd ai agent init`
og velg prosjektet ditt, eller angi et prosjekt du allerede har. Trinnene nedenfor forutsetter at du er i en
mappe der `azure.yaml` definerer `dev-onboarding-voice` tjenesten og et azd-miljø:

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

`azd provision` trengs bare når prosjektet ennå ikke finnes; hvis du bruker et eksisterende prosjekt på nytt,
hopper du over det. Se etter `endpoints.voice` som slutter på `/endpoint/protocols/voice?api-version=v1`.
Det er WebSocket-adressen til taleprotokollen.

## 5. Koble til fra Python uten mikrofon

`voice_client.py` åpner en Voice Live-WebSocket til agenten din ved hjelp av Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) og din egen pålogging
(`DefaultAzureCredential`). Den trenger bare prosjektendepunktet og agentnavnet:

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

Klienten skriver ut hilsenen, kjører spørsmålet ditt, svarer lokalt på eventuelle verktøykall og skriver ut transkripsjonen,
hvor mye lyd som kom tilbake, tiden til første lyd og hendelsestypene den mottok. For å få den til å høre en innspilt
forespørsel som om den kom fra en mikrofon, sender du en 24 kHz, 16-biters mono-WAV-fil med `--wav question.wav`; klienten
strømmer den i sanntidshastighet, etterfulgt av ett sekunds stillhet, slik at turregistreringen oppfatter at du har sluttet å snakke.

### Hendelsesflyten

Du trenger ikke å memorere protokollen, men hvis du kjenner rekkefølgen, blir feilsøking enklere:

| Trinn | Hendelse (server til klient med mindre annet er angitt) | Betydning |
|---|---|---|
| 1 | `session.created`, `session.updated` | Økten åpnet med agentinnstillingene dine |
| 2 | `response.created`, deretter `response.output_audio.delta` og `response.output_audio_transcript.*` | Hilsenen spilles av |
| 3 | `conversation.item.create` og `response.create` (klient til server) | Du sender en skrevet tur. Med lyd sender du i stedet `input_audio_buffer.append` i stedet |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turregistreringen oppdaget at du begynte og sluttet å snakke (bare lyd) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teksten av det du sa |
| 6 | `response.function_call_arguments.done` | Agenten vil bruke verktøyet ditt. Du svarer med et `function_call_output` element og `response.create` |
| 7 | `response.output_audio.delta` (mange), `response.output_audio_transcript.done` | Det talte svaret, i små biter som spilles av etter hvert som de kommer |
| 8 | `response.done` | Turen ble avsluttet. `status` er `completed`, eller oppgir hvorfor ikke |

Alt er JSON-tekst over én WebSocket; lyd er base64 inni `delta`.
de samme hendelsene, og derfor viser SDK-et dem som typede objekter.

## 6. Valgfritt: bruk en mikrofon

`voice_mic.py` strømmer mikrofonen din til agenten og spiller av svaret, med avbrytelse (når du snakker,
settes lyd som står i kø, til side). Bruk et headset slik at agenten ikke hører seg selv.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dette trinnet er **valgfritt og ikke validert** i dette kurset: testmaskinen hadde ingen lydmaskinvare. Hvis
> det ikke fungerer som det skal, kan du teste den samme agenten i lekeplassen i Foundry-portalen (**Bygg > agenter >** agenten din **> Åpne
> i lekeplassen**) for å skille et klientproblem fra et agentproblem.

## 7. Ventetid, kostnader, regioner og sikkerhet

- **Ventetid.** Naturlig samtale krever at den første lyden kommer på godt under ett sekund. Klienten skriver ut
  *tid til første lyd*. Verktøykall øker ventetiden, så hold verktøyene raske, og bruk et foreløpig svar (et kort
  «et øyeblikk») for langsomme kall. En kaskadearkitektur legger til ett ekstra hopp for hvert trinn.
- **Kostnader.** Kostnadene følger lydtokenene og taletjenestene, så en lang økt med stillhet koster fortsatt
  penger. Avslutt økter du ikke lenger trenger. Hendelsen `response.done` kan inneholde en anslått kostnad som
  klienten skriver ut. Betrakt den som et anslag, ikke en regning.
- **Regioner og modeller.** Tilgjengeligheten avhenger av prosjektregionen, modellen, stemmen og abonnementet.
  Se på portalens side for **modeller** , ikke bare denne leksjonen.
- **Sikkerhet.** Legg aldri nøkler eller token i en nettside eller mobilapp. Python-klienten logger på med
  Microsoft Entra ID-identiteten din. En nettleserapp bør hente en kortvarig legitimasjon fra **din egen
  backend**, , som har identiteten og Foundry User-rollen. Ikke logg fullstendig lyd eller transkripsjoner: en
  stemme kan identifisere en person, og derfor `.gitignore` utelater `*.wav`.
- **Sikkerhetsregler.** Skriv i instruksjonene dine at agenten ikke må be om passord eller token, slik instruksjonene i
  denne leksjonen gjør, og legg til en innholdssikkerhetspolicy som i [leksjon 5](../lesson-5-hosted-agents-production/README.md).

## 8. Rydd opp

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Legg til `--force` fordi en agent med aktive eller nylige økter ellers ikke blir slettet. Slett de lokale
`reply.wav` filene. Hvis `azd` du opprettet et eget prosjekt for deg selv, `azd down` sletter **hele ressurs
gruppen**: ikke kjør den mot et prosjekt du deler med andre.

## Feilsøking

| Symptom | Årsak | Løsning |
|---|---|---|
| `azd ai agent invoke` sier at den ikke kan starte en talesamtale | Taleagenter er ikke tekstagenter | Bruk `voice_client.py` eller lekeplassen |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabelen mangler | Angi prosjektendepunktet som verdien (med `/api/projects/<project>`) |
| `Could not get an access token` | Ikke pålogget | Kjør `az login` |
| `403` eller en tillatelsesfeil ved tilkobling | Manglende rolle | Be om **Foundry User** for prosjektet |
| Modellen eller stemmen avvises ved distribusjon | Ikke tilgjengelig i regionen din | Velg en annen modell eller stemme på portalens side for **modeller** , eller velg en annen region |
| `needs 24 kHz, 16-bit, mono PCM` | Feil WAV-format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agenten fullfører uten lyd | Lydutdatamodaliteten er fjernet | Behold `outputModalities` som standard, eller inkluder `audio` |
| Ingen transkripsjon av det du sa | Transkripsjon er deaktivert | Sett `audio.input.transcription.model` til `azure-speech` |
| Agenten fortsetter å svare seg selv | Høyttalerne sender lyden inn i mikrofonen | Bruk et headset |
| `Timed out waiting for the agent` | Langsomt verktøy eller kapasitetsproblem | Øk `--timeout`, sjekk verktøyet |

## Hva som er validert

Testet live med `azure-ai-projects` 2.11.0 og den administrerte modellen `gpt-realtime-2.1` (ingen modell
egen distribusjon var nødvendig):

- **`azd ai agent init`** med `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  genererte manifestformatet som brukes her (`modelType: managed`, `model.id`, på toppnivå `voice`). Den skriver
  det faktiske prosjektendepunktet ditt inn i den genererte `azure.yaml`, så ikke sjekk inn denne filen.
- **`azd deploy`** godtok manifestet og kom til «Deploying voice agent», men på testmaskinen
  feilet den tre ganger med `AzureDeveloperCLICredential: exit status 1`: en langsom `az` tokenforespørsel overskred
  den korte påloggingstidsavbruddet i azd. Vi opprettet i stedet samme versjon av agenten med Python SDK
  (`agents.create_version` med samme modell, instruksjoner, hilsen og verktøy). Hvis du ser denne feilen,
  varm opp med `az account get-access-token`, og prøv deretter på nytt. Dette kurset bekreftet ikke en vellykket azd-distribusjon.
- **`--text "What should I do on day two?"`**: hilsenen kom som lyd (etter omtrent 9 s)agenten kalte
  `get_onboarding_checklist` med `{"day": 2}`, leste opp de tre elementene og strømmet omtrent 14 s med lyd
  med en transkripsjon. Tiden til første lyd var 0,78 s, inkludert verktøykallet. Omtrent 120 hendelser, hovedsakelig
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` og `response.output_item.added`. Tjenesten rapporterte omtrent
  0,013 USD for turen (et anslag).
- **`--wav`** med en 24 kHz mono-fil strømmet i sanntid: agenten svarte og kalte verktøyet
  (første lyd etter 1,5 s), men klienten skrev ut `Heard: (nothing)`, så ingen transkripsjon av inndata kom tilbake i
  den kjøringen. Betrakt transkripsjonen av din egen tale som ubekreftet.
- Opprydding: agenten ble slettet med force, og en etterfølgende oppføring viste at ingen var igjen.

## Kilder

- [Hurtigstart: Opprett en talebasert prompt-agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurer en taleagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenter i Microsoft Foundry (taleagenter, GA- og forhåndsvisningsfunksjoner)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Distribuer en driftet taleagent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Priser for talebaserte agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Støttede regioner og grenser](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Plan for avvikling av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Neste trinn

- Tilbake til [Leksjon 2: bygg agenter](../lesson-2-agent-development/README.md).
- Neste, [Leksjon 12: overvåk agenter i produksjon](../lesson-12-production-monitoring/README.md). Tale
  diagrammer, som tilkoblingsventetid, krever Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->