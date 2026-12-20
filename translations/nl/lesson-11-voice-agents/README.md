# Les 11: Geef je agent een stem met Foundry-spraakagents

> **Status (geverifieerd aan de hand van Microsoft Learn op 10 december 2026).** Microsoft Foundry **spraakagents zijn
> algemeen beschikbaar (GA)**. Enkele onderdelen eromheen zijn nog in **preview**: GPT-Live-spraakagents
> (`sub_protocol: live`), het `microsoft-realtime-flash-1` model, SIP-bindingen, telefoniecampagnes,
> bezorging na het gesprek, inline-subagents en WebRTC. In deze les gebruiken we alleen het GA-pad en markeren we elk
> onderdeel in preview. *Preview* betekent dat er geen service level agreement is, functies kunnen veranderen en Microsoft het
> niet aanbeveelt voor productie.

> **Wat is gevalideerd.** Live uitgevoerd op 10 december 2026 tegen een tijdelijke Foundry-projectomgeving:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), waarmee de beheerde
> spraakagent wordt gemaakt, en `voice_client.py` met `--text` en `--wav` (begroeting, toolaanroep, transcriptie en audio
> terug). **Niet uitgevoerd:** `azd deploy` tot voltooiing (zie het laatste gedeelte), de microfoonclient, het
> pad met gehoste wrapper en de playground. De offline tests draaien in CI zonder Azure-account.

In [Les 2](../lesson-2-agent-development/README.md) heb je tekstagents gebouwd. Veel echte gebruikers willen niet
typen: ze willen handsfree praten en binnen een seconde een antwoord horen. Een **spraakagent**
doet precies dat. In deze les maak je er een met één `azd` opdracht, implementeer je die en voer je een
gesprek ermee vanuit Python **zonder microfoon**.

## Wat je leert

- Hoe een spraakagent verschilt van de tekstagents die je eerder hebt gebouwd.
- De twee manieren om er een uit te voeren: **beheerd** (Foundry host alles) of een **gehoste wrapper** (jouw code
  genereert de antwoorden).
- Wat de instellingen voor het realtime model, de stem, beurtendetectie en transcriptie doen.
- Hoe een client verbinding maakt via een WebSocket en in welke volgorde gebeurtenissen in een gesprek plaatsvinden.
- Hoe je test met getypte tekst of een opgenomen audiobestand, en (optioneel) met een microfoon.
- Basisprincipes van latentie, kosten, regio en beveiliging.

## Vereisten

1. [Les 2](../lesson-2-agent-development/README.md) (je weet wat een agent, instructies en een tool zijn).
2. Een Microsoft Foundry-project in een regio waar spraakagents beschikbaar zijn (zie
   [ondersteunde regio's](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   en de pagina **Modellen** van je project).
3. De rol **Foundry-gebruiker** voor het project (hiermee kun je agents maken en aanroepen).
4. Aangemeld zijn bij Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 of hoger** met de extensie
   `azure.ai.agents` extensie **1.0.0 of hoger** (de les is uitgevoerd met azd 1.40.2 en extensie 1.3.1), en
   **Python 3.12 of hoger**.
5. **Kostenopmerking.** Voor invoer- en uitvoeraudio van realtime modellen worden kosten in rekening gebracht voor spraakagents (audio-tokens), spraak
   herkenning voor de transcriptie en eventuele telefoon- of avatarfuncties die je toevoegt. Een kort testgesprek
   kost centen; een sessie open laten staan niet. Zie
   [Prijzen voor agents op basis van spraak](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Stel Python in vanuit de lesmap:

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

## 1. Spraakagent of tekstagent?

Een **spraakagent** is een Foundry-agent waarvan de runtime een live **spraak-naar-spraak** sessie is in plaats van een
aanvraag en antwoord. Audio stroomt in beide richtingen via één open verbinding. Foundry voert de
sessie uit via **Voice Live**, , de service die spraakherkenning, **beurtwisseling** ((bepalen
wanneer je bent gestopt met praten)), het model en spraaksynthese afhandelt.

| | Tekstagent (Les 2) | Spraakagent |
|---|---|---|
| Invoer en uitvoer | Tekst, één aanvraag en één antwoord | Streaming audio in beide richtingen (tekst werkt ook) |
| Verbinding | HTTPS (Responses API) | Eén WebSocket per gesprek |
| Wie bepaalt wanneer een beurt eindigt | Jij (je stuurt een bericht) | De service (beurtendetectie) |
| Kan de gebruiker onderbreken? | Nee | Ja (er tussendoor praten) |
| Testen met `azd ai agent invoke` | Ja | **Nee.** Het is geen spraakclient. Gebruik de playground of een Voice Live-client zoals die van deze les |
| Interactie­modus | Wijzigbaar | **Vast bij het maken.** Maak een andere agent om te wisselen |

Er bestaan **architecturen** . De service kiest er een op basis van het model dat je selecteert:

| Architectuur | Stroom | Kies deze wanneer |
|---|---|---|
| **Native spraak-naar-spraak** (realtime model) | audio in, model, audio uit | Je het meest natuurlijke gesprek met de laagste latentie wilt. In deze les gebruiken we deze optie |
| **Gecascadeerd** | spraakherkenning, tekstmodel, spraaksynthese | Je een tekstmodel en volledige controle over transcriptie of Azure-stemmen nodig hebt, en meer latentie accepteert |

## 2. Beheerde agent of gehoste wrapper?

| Optie | Waar je logica wordt uitgevoerd | Status | Gebruik deze wanneer |
|---|---|---|---|
| **Beheerde spraakagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Geen code, geen container, **geen eigen modelimplementatie** | GA | Instructies plus tools zijn voldoende. **Deze les** |
| Beheerde spraakagent met je eigen model (`modelType: self_deployed`) | Foundry, op een implementatie die je hebt gemaakt | GA | Je moet je eigen implementatie gebruiken (quota, naleving, een gecascadeerd tekstmodel) |
| **Gehoste spraakwrapper** (`conversationEngine: { type: hosted_agent }`) | Je gehoste agent ([Les 4](../lesson-4-agentdeployment/README.md)) genereert de antwoordtekst; een spraakwrapper voegt spraak toe | Controleer het Learn-artikel: sommige onderdelen ervan zijn gemarkeerd als preview | Je logica vereist aangepaste code, zoals een framework of toegang tot privégegevens |

Beide beheerde opties bieden dezelfde clientervaring. De gehoste wrapper voegt twee services samen in één
`azure.yaml` (het gehoste doel en een spraakwrapper die er met `conversationEngine`)naartoe verwijst. In deze les
wordt deze niet geïmplementeerd; begin met de
[Learn-stapsgewijze handleiding](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Instellingen die een gesprek vormgeven

| Instelling | Wat deze doet | In deze les |
|---|---|---|
| **Model** (`model.id`) | Het realtime spraakmodel. Met `modelType: managed`, wordt het **model** gehost door de service | `gpt-realtime-2.1` |
| **Stem** (`voice`, of `audio.output.voice`) | Hoe de agent klinkt. Azure-standaardstemmen zoals `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Beurtendetectie** (`audio.input.turnDetection`) | Wanneer de beller klaar is met spreken. Standaard ingeschakeld. Typen omvatten `server_vad` (stiltegebaseerd), `semantic_vad` en de Azure-semantische typen | Standaard |
| **Transcriptie** (`audio.input.transcription`) | Tekst van wat de beller heeft gezegd, voor logboeken en weergave. Een model *naam* zoals `azure-speech`, geen implementatie | Standaard |
| **Begroeting** (`greeting`) | Wat de agent zegt wanneer een sessie begint | Een sjabloon |
| **Instructies** | Spraakprompts zijn kort: persoonlijkheid, omgeving ("tijdens een gesprek"), toon, doel, richtlijnen | Zie `azure.yaml` |
| **Tools** (`tools`) | Functies die de agent kan aanroepen. Je client voert een `function` tool uit en retourneert het resultaat | `get_onboarding_checklist` |
| **Audio-indeling** | Standaard 24 kHz, 16-bits mono PCM | Hetzelfde |

Open `azure.yaml` in deze map. Alles hierboven wat je instelt, vormt één serviceblok, zonder code.
Learn vermeldt de volledige lijst met geavanceerde velden
[Een spraakagent configureren](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Kies het model terwijl je het uitfaseringsschema bij de hand hebt.** Realtime modellen worden uitgefaseerd volgens een gepubliceerd
> schema. Op 10 december 2026 vermeldde Learn dat `gpt-realtime` (2025-08-28) op 2 maart 2027 wordt uitgefaseerd (vervanging
> `gpt-realtime-2.1`), `gpt-realtime-mini` op 15 juni 2027 (vervanging `gpt-realtime-2.1-mini`) en
> `gpt-live-1` op 10 september 2027 (vervanging `gpt-live-1.1`). De `azd` documentatie geeft nog steeds
> `gpt-realtime` als standaard weer, dus in deze les wordt `gpt-realtime-2.1` expliciet ingesteld. Controleer het
> [uitfaseringsschema voor modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> voordat je aan de slag gaat. Het cursusbeleid voor `gpt-5.1` tekstagents geldt niet voor realtime modellen. Dit zijn
> afzonderlijke modelfamilies met hun eigen datums.

## 4. De spraakagent maken en implementeren

`azd ai agent init --kind prompt-voice` maakt het manifest voor je aan. Deze repository bevat al het
resultaat met de instructies, begroeting en tool van Dev Buddy, dus je kunt `init` overslaan en `azure.yaml` ongewijzigd gebruiken.
Als je wilt zien wat `init` genereert, voer je dit uit in een lege tijdelijke map:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

De opdracht schrijft `kind: prompt-voice`, `modelType: managed`, `model.id` en `voice`weg. De `--voice`
vlag is alleen voor **nieuwe** spraakagents: als je later een stem wilt wijzigen, bewerk je `azure.yaml`. Houd er rekening mee dat `init` tegen een
bestaand project ook het projecteindpunt naar `azure.yaml`schrijft. Leg dat bestand niet vast als het je echte
eindpunt bevat.

Als je de agent uit deze les wilt implementeren, kopieer je `azure.yaml` naar een lege map en voer je vervolgens `azd ai agent init`
uit en kies je je project, of verwijs je naar een project dat je al hebt. Bij de onderstaande stappen wordt ervan uitgegaan dat je in een
map staat waarvan het `azure.yaml` de `dev-onboarding-voice` service en een azd-omgeving definieert:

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

`azd provision` is alleen nodig als het project nog niet bestaat; gebruik je een bestaand project opnieuw,
sla dit dan over. Zoek in de uitvoer met eindpunten naar `endpoints.voice` dat eindigt op `/endpoint/protocols/voice?api-version=v1`.
Dit is het WebSocket-adres van het spraakprotocol.

## 5. Verbinding maken vanuit Python zonder microfoon

`voice_client.py` opent een Voice Live-WebSocket naar je agent met de Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) en je eigen aanmeldgegevens
(`DefaultAzureCredential`). Alleen het projecteindpunt en de agentnaam zijn nodig:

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

De client drukt de begroeting af, voert je vraag uit, handelt toolaanroepen lokaal af en drukt het transcript af,
hoeveel audio er is teruggekomen, de tijd tot de eerste audio en de gebeurtenistypen die zijn ontvangen. Als je een opgenomen
vraag wilt aanbieden alsof die via een microfoon komt, geef je een mono-WAV-bestand van 24 kHz en 16 bits mee met `--wav question.wav`; de client
streamt het in realtime, gevolgd door een seconde stilte zodat de beurtendetectie merkt dat je bent gestopt.

### De gebeurtenisstroom

Je hoeft het protocol niet uit je hoofd te leren, maar als je de volgorde kent, kun je problemen beter oplossen:

| Stap | Gebeurtenis (van server naar client, tenzij anders aangegeven) | Betekenis |
|---|---|---|
| 1 | `session.created`, `session.updated` | De sessie is gestart met de instellingen van je agent |
| 2 | `response.created`, gevolgd door `response.output_audio.delta` en `response.output_audio_transcript.*` | De begroeting wordt afgespeeld |
| 3 | `conversation.item.create` en `response.create` (client naar server) | Je stuurt een getypte beurt. Met audio stuur je in plaats daarvan `input_audio_buffer.append` in plaats daarvan |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | De beurtendetectie zag dat je begon en stopte met spreken (alleen audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | De tekst van wat je hebt gezegd |
| 6 | `response.function_call_arguments.done` | De agent wil je tool gebruiken. Je antwoordt met een `function_call_output` item en `response.create` |
| 7 | `response.output_audio.delta` (meerdere), `response.output_audio_transcript.done` | Het gesproken antwoord, in kleine delen die je afspeelt zodra ze binnenkomen |
| 8 | `response.done` | De beurt is beëindigd. `status` is `completed`, of geeft aan waarom niet |

Alles is JSON-tekst op één WebSocket; audio is base64 in `delta`. In een browser zou je
dezelfde gebeurtenissen gebruiken. Daarom stelt de SDK ze beschikbaar als getypeerde objecten.

## 6. Optioneel: gebruik een microfoon

`voice_mic.py` streamt je microfoon naar de agent en speelt het antwoord af, met de mogelijkheid om te onderbreken (wanneer je spreekt,
wordt audio in de wachtrij verwijderd). Gebruik een headset zodat de agent zichzelf niet hoort.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Deze stap is **optioneel en niet gevalideerd** in deze cursus: de testcomputer had geen audiohardware. Als
> deze niet goed werkt, test dan dezelfde agent in de Foundry-portalspeelomgeving (**Bouwen > Agents >** je agent **> Openen
> in de speelomgeving**) om een probleem met de client te onderscheiden van een probleem met de agent.

## 7. Latentie, kosten, regio's en beveiliging

- **Latentie.** Voor een natuurlijk gesprek moet de eerste audio er ruim binnen een seconde zijn. De client toont
  *tijd tot de eerste audio*. Toolaanroepen verhogen dit, dus houd tools snel en gebruik een tussentijds antwoord (een korte
  "een momentje") voor trage tools. Een cascaderende architectuur voegt per fase een extra stap toe.
- **Kosten.** De kosten zijn gebaseerd op audiotokens en de spraakservices, dus zelfs een lange sessie zonder geluid
  kost geld. Sluit sessies die je niet meer nodig hebt. De `response.done` gebeurtenis kan geschatte kosten bevatten die
  de client toont. Beschouw dit als een schatting, niet als een rekening.
- **Regio's en modellen.** De beschikbaarheid hangt af van de projectregio, het model, de stem en het abonnement.
  Controleer de pagina **Modellen** in de portal, niet alleen deze les.
- **Beveiliging.** Zet nooit sleutels of tokens in een webpagina of mobiele app. De Python-client meldt zich aan met
  je Microsoft Entra ID-identiteit. Een browserapp moet een tijdelijke referentie ophalen bij **je eigen
  back-end**, die de identiteit en de rol Foundry User heeft. Leg geen volledige audio of transcripties vast: een
  stem kan iemand identificeren. Daarom `.gitignore` sluit `*.wav`.
- **Beveiligingsmaatregelen.** Vermeld in je instructies dat de agent niet om wachtwoorden of tokens mag vragen, zoals de instructies in deze
  les doen, en voeg een inhoudsveiligheidsbeleid toe zoals in [Les 5](../lesson-5-hosted-agents-production/README.md).

## 8. Opruimen

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Voeg `--force` toe, omdat een agent met actieve of recente sessies anders niet wordt verwijderd. Verwijder de lokale
`reply.wav` bestanden. Als `azd` een speciaal project voor je heeft aangemaakt, `azd down` wordt de **volledige resource
groep**: verwijderd. Voer dit nooit uit op een project dat je deelt.

## Probleemoplossing

| Symptoom | Oorzaak | Oplossing |
|---|---|---|
| `azd ai agent invoke` geeft aan dat er geen spraakgesprek kan worden gestart | Spraakagents zijn geen tekstagents | Gebruik `voice_client.py` of de speelomgeving |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | De variabele ontbreekt | Stel deze in op het projectendpoint (met `/api/projects/<project>`) |
| `Could not get an access token` | Niet aangemeld | Voer uit `az login` |
| `403` of er treedt een machtigingsfout op bij het verbinden | Ontbrekende rol | Vraag om **Foundry User** voor het project |
| Model of stem wordt afgewezen tijdens de implementatie | Niet beschikbaar in je regio | Kies een ander model of een andere stem op de pagina **Modellen** van de portal, of kies een andere regio |
| `needs 24 kHz, 16-bit, mono PCM` | Onjuiste WAV-indeling | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| De agent is klaar zonder audio | De uitvoermodaliteit voor audio is verwijderd | Behoud `outputModalities` als standaardwaarde of voeg toe `audio` |
| Geen transcriptie van wat je hebt gezegd | Transcriptie uitgeschakeld | Stel `audio.input.transcription.model` in op `azure-speech` |
| De agent blijft zichzelf antwoorden | Luidsprekers voeren geluid naar de microfoon | Gebruik een headset |
| `Timed out waiting for the agent` | Trage tool of beperkte capaciteit | Verhoog `--timeout`, controleer de tool |

## Wat is gevalideerd

Live getest met `azure-ai-projects` 2.11.0 en het beheerde model `gpt-realtime-2.1` (er was geen model
implementatie van jezelf nodig):

- **`azd ai agent init`** met `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  leverde de manifeststructuur op die hier wordt gebruikt (`modelType: managed`, `model.id`, op hoofdniveau `voice`). Hiermee wordt
  het werkelijke projectendpoint in het gegenereerde `azure.yaml`gezet. Commit dat bestand dus niet.
- **`azd deploy`** accepteerde het manifest en bereikte "Deploying voice agent", maar op de testcomputer
  mislukte dit drie keer met `AzureDeveloperCLICredential: exit status 1`een trage `az` tokenaanvraag die langer duurde dan
  de korte aanmeldtime-out van azd. In plaats daarvan hebben we dezelfde versie van de agent gemaakt met de Python-SDK,
  (`agents.create_version` met hetzelfde model, dezelfde instructies, begroeting en tool). Als je deze fout ziet,
  warm dan eerst op met `az account get-access-token`en probeer het opnieuw. Deze cursus heeft geen succesvolle azd-implementatie bevestigd.
- **`--text "What should I do on day two?"`**: de begroeting kwam als audio binnen (na ongeveer 9 s), de agent riep
  `get_onboarding_checklist` aan met `{"day": 2}`, las de drie items voor en streamde ongeveer 14 s audio
  met een transcriptie. De tijd tot de eerste audio was 0,78 s, inclusief de toolaanroep. Ongeveer 120 gebeurtenissen, voornamelijk
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` en `response.output_item.added`. De service meldde ongeveer
  0,013 USD voor de beurt (een schatting).
- **`--wav`** met een mono-bestand van 24 kHz dat in realtime werd gestreamd: de agent antwoordde en riep de tool aan
  (de eerste audio kwam na 1,5 s), maar de client toonde `Heard: (nothing)`, dus er kwam geen transcriptie van de invoer terug in
  die uitvoering. Beschouw de transcriptie van je eigen spraak als niet bevestigd.
- Opruimen: de agent is met force verwijderd en een daaropvolgende lijstweergave liet zien dat er geen meer over waren.

## Bronnen

- [Snelstart: een spraakgestuurde promptagent maken](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Een spraakagent configureren](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents in Microsoft Foundry (spraakagents, algemeen beschikbaar en previewfuncties)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Een gehoste spraakagent implementeren](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Prijzen voor spraakgestuurde agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Ondersteunde regio's en limieten](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Schema voor het uitfaseren van modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Volgende stappen

- Terug naar [Les 2: agents bouwen](../lesson-2-agent-development/README.md).
- Hierna, [Les 12: agents in productie monitoren](../lesson-12-production-monitoring/README.md). Voor spraak
  hebben grafieken, zoals verbindingslatentie, Application Insights nodig.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->