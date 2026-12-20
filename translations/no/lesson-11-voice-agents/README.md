# Leksjon 11: Gi agenten din en stemme med Foundry-stemmeagenter

> **Status (kontrollert mot Microsoft Learn 10. desember 2026).** Microsoft Foundry **stemmeagenter er
> generelt tilgjengelige (GA)**. Noen deler rundt dem er fortsatt i **forhåndsvisning**: GPT-Live-stemmeagenter
> (`sub_protocol: live`), modellen `microsoft-realtime-flash-1` , SIP-bindinger, telefonikampanjer,
> levering etter samtalen, innebygde underagenter og WebRTC. Denne leksjonen bruker bare GA-løpet og merker alle deler i
> forhåndsvisning. *Forhåndsvisning* betyr at det ikke finnes noen tjenestenivåavtale, funksjoner kan endres, og Microsoft
> anbefaler ikke at det brukes i produksjon.

> **Hva som er validert.** Kjørt live 10. desember 2026 mot et midlertidig Foundry-prosjekt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), oppretting av den administrerte
> stemmeagenten og `voice_client.py` med `--text` og `--wav` (hilsen, verktøykall, transkripsjon og lyd
> tilbake). **Ikke kjørt:** `azd deploy` helt til slutt (se siste del), mikrofonklienten,
> banen med vertsinnpakning og testområdet. Frakoblede tester kjøres i CI uten en Azure-konto.

I [Leksjon 2](../lesson-2-agent-development/README.md) bygde du tekstagenter. Mange virkelige brukere vil ikke
skrive: De vil snakke håndfritt og høre et svar på under ett sekund. En **stemmeagent**
gjør nettopp det. I denne leksjonen oppretter du en med én `azd` kommando, distribuerer den og har en
samtale med den fra Python **uten mikrofon**.

## Dette lærer du

- Hvordan en stemmeagent skiller seg fra tekstagentene du bygde tidligere.
- De to måtene å kjøre en på: **administrert** (Foundry er vert for alt) eller en **vertsinnpakning** (koden din
  genererer svarene).
- Hva innstillingene for sanntidsmodellen, stemmen, turtaking og transkripsjon gjør.
- Hvordan en klient kobler til via en WebSocket, og rekkefølgen på hendelsene du ser i en samtale.
- Hvordan du tester med skrevet tekst eller en innspilt lydfil, og (eventuelt) med en mikrofon.
- Grunnleggende om ventetid, kostnader, region og sikkerhet.

## Forutsetninger

1. [Leksjon 2](../lesson-2-agent-development/README.md) (du vet hva en agent, instruksjoner og et verktøy er).
2. Et Microsoft Foundry-prosjekt i en region der stemmeagenter er tilgjengelige (se
   [støttede regioner](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   og **Modeller** siden for prosjektet ditt).
3. Rollen **Foundry-bruker** på prosjektet (den lar deg opprette og kalle agenter).
4. Du er logget på Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 eller nyere** med
   `azure.ai.agents` utvidelsen **1.0.0 eller nyere** (leksjonen ble kjørt med azd 1.40.2 og utvidelse 1.3.1), og
   **Python 3.12 eller nyere**.
5. **Kostnadsmerknad.** Stemmeagenter faktureres for inndata og utdata fra sanntidsmodellen (lydtoken), talegjenkjenning
   for transkripsjonen og eventuelle telefon- eller avatarfunksjoner du legger til. En kort testsamtale
   koster noen øre; det gjør ikke det å la en økt stå åpen. Se
   [Priser for stemmebaserte agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Sett opp Python fra leksjonsmappen:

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

En **stemmeagent** er en Foundry-agent der kjøretiden er en aktiv **tale-til-tale** økt i stedet for en
forespørsel og et svar. Lyd flyter i begge retninger over én åpen tilkobling. Foundry kjører
økten gjennom **Voice Live**, tjenesten som håndterer talegjenkjenning, **turtaking** (og vet
når du sluttet å snakke), modellen og talesyntese.

| | Tekstagent (Leksjon 2) | Stemmeagent |
|---|---|---|
| Inndata og utdata | Tekst, én forespørsel og ett svar | Strømming av lyd begge veier (tekst fungerer også) |
| Tilkobling | HTTPS (Responses API) | Én WebSocket per samtale |
| Hvem avgjør når en tur er over | Du (du sender en melding) | Tjenesten (turtakingsdeteksjon) |
| Kan brukeren avbryte? | Nei | Ja (avbrytelse mens agenten snakker) |
| Test med `azd ai agent invoke` | Ja | **Nei.** Dette er ikke en stemmeklient. Bruk testområdet eller en Voice Live-klient, for eksempel den i denne leksjonen |
| Samhandlingsmodus | Kan endres | **Fast ved oppretting.** Opprett en annen agent for å bytte |

To **arkitekturer** finnes. Tjenesten velger én basert på modellen du velger:

| Arkitektur | Flyt | Velg når |
|---|---|---|
| **Opprinnelig tale-til-tale** (sanntidsmodell) | lyd inn, modell, lyd ut | Du vil ha en mest mulig naturlig samtale med lavest mulig ventetid. Denne leksjonen bruker den |
| **Kaskadert** | talegjenkjenning, tekstmodell, talesyntese | Du trenger en tekstmodell og full kontroll over transkripsjonen eller Azure-stemmer, og godtar høyere ventetid |

## 2. Administrert eller vertsinnpakning?

| Alternativ | Hva kjører logikken din | Status | Brukes når |
|---|---|---|---|
| **Administrert stemmeagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Ingen kode, ingen container, **ingen egen modelldistribusjon** | GA | Instruksjoner og verktøy er nok. **Denne leksjonen** |
| Administrert stemmeagent med din egen modell (`modelType: self_deployed`) | Foundry, på en distribusjon du opprettet | GA | Du må bruke din egen distribusjon (kvote, samsvarskrav, en kaskadert tekstmodell) |
| **Stemmeinnpakning med vert** (`conversationEngine: { type: hosted_agent }`) | Agenten du har som vert ([Leksjon 4](../lesson-4-agentdeployment/README.md)) genererer svarteksten; en stemmeinnpakning legger til tale | Se gjennom Learn-artikkelen: deler av den er merket som forhåndsvisning | Logikken din trenger tilpasset kode, for eksempel et rammeverk eller tilgang til private data |

Begge de administrerte alternativene gir samme klientopplevelse. Vertsinnpakningen legger til to tjenester i én
`azure.yaml` (målet med vert og en stemmeinnpakning som peker på det med `conversationEngine`). Denne leksjonen
distribuerer den ikke; start med
[Learn-veiledningen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Innstillingene som former en samtale

| Innstilling | Hva den gjør | I denne leksjonen |
|---|---|---|
| **Modell** (`model.id`) | Sanntids talemodell. Med `modelType: managed`, **tjenesten** er den vert for modellen | `gpt-realtime-2.1` |
| **Stemme** (`voice`, eller `audio.output.voice`) | Slik høres agenten ut. Azure-standardstemmer som `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turtakingsdeteksjon** (`audio.input.turnDetection`) | Når den som ringer er ferdig med å snakke. På som standard. Typene omfatter `server_vad` (stillhetsbasert), `semantic_vad` og de semantiske Azure-typene | Standard |
| **Transkripsjon** (`audio.input.transcription`) | Teksten av det den som ringer sa, for logger og visning. Et modell *navn* som `azure-speech`, ikke en distribusjon | Standard |
| **Hilsen** (`greeting`) | Det agenten sier når en økt starter | En mal |
| **Instruksjoner** | Talepromptene er korte: personlighet, miljø («i en samtale»), tone, mål og begrensninger | Se `azure.yaml` |
| **Verktøy** (`tools`) | Funksjoner agenten kan kalle. Klienten din kjører et `function` verktøy og returnerer resultatet | `get_onboarding_checklist` |
| **Lydformat** | 24 kHz, 16-biters mono-PCM som standard | Samme |

Åpne `azure.yaml` i denne mappen. Alt ovenfor som du angir, inngår i én tjenesteblokk uten kode.
Learn viser hele listen over avanserte felt
[Konfigurer en stemmeagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Velg modellen mens du har tidsplanen for avvikling åpen.** Sanntidsmodeller avvikles i henhold til en offentliggjort
> tidsplan. 10. desember 2026 oppga Learn at `gpt-realtime` (2025-08-28) avvikles 2. mars 2027 (erstatning
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. juni 2027 (erstatning `gpt-realtime-2.1-mini`) og
> `gpt-live-1` 10. september 2027 (erstatning `gpt-live-1.1`). `azd` hjelpeteksten viser fortsatt
> `gpt-realtime` som standard, så denne leksjonen angir `gpt-realtime-2.1` uttrykkelig. Sjekk
> [tidsplanen for modellavvikling](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> før du bygger. Kurspolicyen om `gpt-5.1` for tekstagenter gjelder ikke for sanntidsmodeller. De
> er egne modelfamilier med egne datoer.

## 4. Opprett og distribuer stemmeagenten

`azd ai agent init --kind prompt-voice` oppretter manifestet for deg. Dette repositoriet inneholder allerede
resultatet med Dev Buddys instruksjoner, hilsen og verktøy, så du kan hoppe over `init` og bruke `azure.yaml` det som det er.
For å se hva `init` genererer, kjør den i en tom midlertidig mappe:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Kommandoen skriver `kind: prompt-voice`, `modelType: managed`, `model.id` og `voice`. `--voice`
Flagget **ny** gjelder bare `azure.yaml`. Merk at `init` mot et
eksisterende prosjekt også skriver prosjektendepunktet til `azure.yaml`. Ikke sjekk inn den filen med ditt virkelige
endepunkt i den.

For å distribuere agenten fra denne leksjonen kopierer du `azure.yaml` til en tom mappe, kjører deretter `azd ai agent init`
og velger prosjektet ditt, eller peker på et prosjekt du allerede har. Trinnene nedenfor forutsetter at du er i en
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

`azd provision` trengs bare når prosjektet ikke finnes ennå; hvis du bruker et eksisterende prosjekt på nytt,
hopper du over det. Se etter `endpoints.voice` som slutter på `/endpoint/protocols/voice?api-version=v1`.
Dette er WebSocket-adressen til stemmeprotokollen.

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
hvor mye lyd som kom tilbake, tiden til første lyd og hendelsestypene den mottok. Hvis du vil at den skal høre et innspilt
spørsmål som om det kom fra en mikrofon, sender du en 24 kHz, 16-biters mono-WAV-fil med `--wav question.wav`; klienten
strømmer den i sanntidshastighet, etterfulgt av ett sekunds stillhet slik at turtakingsdeteksjonen registrerer at du har sluttet.

### Hendelsesflyten

Du trenger ikke å pugge protokollen, men det hjelper med feilsøking å kjenne rekkefølgen:

| Trinn | Hendelse (fra server til klient, med mindre annet er angitt) | Betydning |
|---|---|---|
| 1 | `session.created`, `session.updated` | Økten åpnes med innstillingene til agenten din |
| 2 | `response.created`, deretter `response.output_audio.delta` og `response.output_audio_transcript.*` | Hilsenen spilles av |
| 3 | `conversation.item.create` og `response.create` (fra klient til server) | Du sender en tekstbasert tur. Med lyd sender du `input_audio_buffer.append` i stedet |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turtakingsdeteksjonen registrerte at du begynte og sluttet å snakke (bare lyd) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teksten av det du sa |
| 6 | `response.function_call_arguments.done` | Agenten vil bruke verktøyet ditt. Du svarer med et `function_call_output` element og `response.create` |
| 7 | `response.output_audio.delta` (mange), `response.output_audio_transcript.done` | Det talte svaret, i små biter som du spiller av etter hvert som de kommer |
| 8 | `response.done` | Turen er avsluttet. `status` er `completed`, eller angir hvorfor ikke |

Alt er JSON-tekst på én WebSocket; lyd er base64 inne i `delta`. I en nettleser ville du brukt
de samme hendelsene, og derfor eksponerer SDK-et dem som typede objekter.

## 6. Valgfritt: bruk en mikrofon

`voice_mic.py` strømmer mikrofonen din til agenten og spiller av svaret, med avbrytelse når du snakker, (når du snakker,
droppes lyd som ligger i kø). Bruk et hodesett slik at agenten ikke hører seg selv.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dette trinnet er **valgfritt og ikke validert** i dette kurset: testmaskinen hadde ingen lydmaskinvare. Hvis
> det ikke fungerer som det skal, kan du teste den samme agenten i lekeplassen i Foundry-portalen (**Bygg > Agenter >** agenten din **> Åpne
> i lekeplassen**) for å skille et klientproblem fra et agentproblem.

## 7. Ventetid, kostnader, regioner og sikkerhet

- **Ventetid.** Naturlige samtaler krever at den første lyden kommer godt under ett sekund. Klienten skriver ut
  *tid til første lyd*. Verktøykall øker denne tiden, så sørg for at verktøyene er raske, og bruk et foreløpig svar (et kort
  «bare et øyeblikk») for trege verktøy. En kaskadearkitektur legger til et hopp for hvert trinn.
- **Kostnader.** Kostnadene følger lydtokenene og taletjenestene, så en lang økt med stillhet
  koster fortsatt penger. Avslutt økter du ikke lenger trenger. Hendelsen `response.done` kan inneholde en anslått kostnad som
  klienten skriver ut. Se på den som et anslag, ikke en faktura.
- **Regioner og modeller.** Tilgjengeligheten avhenger av prosjektregionen, modellen, stemmen og abonnementet.
  Sjekk portalens side for **Modeller** , ikke bare denne leksjonen.
- **Sikkerhet.** Legg aldri nøkler eller token i en nettside eller mobilapp. Python-klienten logger på med
  Microsoft Entra ID-identiteten din. En nettleserapp bør hente en kortvarig legitimasjon fra **din egen
  backend**, , som har identiteten og rollen Foundry User. Ikke loggfør fullstendige lydopptak eller transkripsjoner: en
  stemme kan identifisere en person, og derfor `.gitignore` utelater `*.wav`.
- **Sikkerhetstiltak.** Skriv i instruksjonene dine at agenten ikke må be om passord eller token, slik
  instruksjonene i denne leksjonen gjør, og legg til en innholdssikkerhetspolicy som i [leksjon 5](../lesson-5-hosted-agents-production/README.md).

## 8. Rydd opp

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Legg til `--force` fordi en agent med aktive eller nylige økter ellers ikke blir slettet. Slett de lokale
`reply.wav` filene. Hvis `azd` opprettet et eget prosjekt for deg, `azd down` fjerner **hele ressurs
gruppen**: aldri kjøre dette mot et prosjekt du deler med andre.

## Feilsøking

| Symptom | Årsak | Løsning |
|---|---|---|
| `azd ai agent invoke` sier at den ikke kan starte en talesamtale | Taleagenter er ikke tekstagenter | Bruk `voice_client.py` eller lekeplassen |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabelen mangler | Angi prosjektendepunktet som verdi (med `/api/projects/<project>`) |
| `Could not get an access token` | Ikke logget på | Kjør `az login` |
| `403` eller en tillatelsesfeil ved tilkobling | Manglende rolle | Be om **Foundry User** for prosjektet |
| Modellen eller stemmen avvises ved distribusjon | Ikke tilgjengelig i regionen din | Velg en annen modell eller stemme på portalens side for **Modeller** , eller velg en annen region |
| `needs 24 kHz, 16-bit, mono PCM` | Feil WAV-format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agenten avslutter uten lyd | Lydutdatamodaliteten er fjernet | Behold `outputModalities` som standard, eller inkluder `audio` |
| Ingen transkripsjon av det du sa | Transkripsjon er deaktivert | Sett `audio.input.transcription.model` til `azure-speech` |
| Agenten fortsetter å svare seg selv | Høyttalerne sender lyd til mikrofonen | Bruk et hodesett |
| `Timed out waiting for the agent` | Tregt verktøy eller kapasitetsproblem | Øk `--timeout`, sjekk verktøyet |

## Hva som er validert

Testet direkte med `azure-ai-projects` 2.11.0 og den administrerte modellen `gpt-realtime-2.1` (ingen modell
det var ikke nødvendig å distribuere din egen):

- **`azd ai agent init`** med `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  genererte manifestformatet som brukes her (`modelType: managed`, `model.id`, på toppnivå `voice`). Den skriver
  det faktiske prosjektendepunktet ditt inn i den genererte `azure.yaml`, så ikke sjekk inn den filen.
- **`azd deploy`** godtok manifestet og nådde «Distribuerer taleagent», men på testmaskinen
  mislyktes det tre ganger med `AzureDeveloperCLICredential: exit status 1`: en treg `az` tokenforespørsel overskred
  den korte tidsgrensen for pålogging i azd. Vi opprettet i stedet den samme agentversjonen med Python SDK
  (`agents.create_version` med samme modell, instruksjoner, hilsen og verktøy). Hvis du ser denne feilen,
  varm opp med `az account get-access-token`, og prøv på nytt. Dette kurset bekreftet ikke en vellykket azd-distribusjon.
- **`--text "What should I do on day two?"`**: hilsenen kom som lyd (etter omtrent 9 s), agenten kalte
  `get_onboarding_checklist` med `{"day": 2}`, leste opp de tre elementene og strømmet omtrent 14 s med lyd
  med en transkripsjon. Tiden til første lyd var 0,78 s, inkludert verktøykallet. Omtrent 120 hendelser, hovedsakelig
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` og `response.output_item.added`. Tjenesten rapporterte omtrent
  0,013 USD for turen (et anslag).
- **`--wav`** med en 24 kHz monofil strømmet i sanntid: agenten svarte og kalte verktøyet
  (første lyd etter 1,5 s), men klienten skrev ut `Heard: (nothing)`, så ingen transkripsjon av inndata kom tilbake i
  den kjøringen. Ikke regn transkripsjonen av din egen tale som bekreftet.
- Opprydding: agenten ble slettet med force, og en oppføring etterpå viste at ingen var igjen.

## Kilder

- [Hurtigstart: Opprett en taleinstruksjonsagent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurer en taleagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenter i Microsoft Foundry (taleagenter, GA- og forhåndsvisningsfunksjoner)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Distribuer en driftet taleagent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Priser for taleinstruksjonsagenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Støttede regioner og begrensninger](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Tidsplan for avvikling av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Neste trinn

- Tilbake til [Leksjon 2: bygg agenter](../lesson-2-agent-development/README.md).
- Neste, [Leksjon 12: overvåk agenter i produksjon](../lesson-12-production-monitoring/README.md). Tale
  diagrammer som tilkoblingsventetid krever Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->