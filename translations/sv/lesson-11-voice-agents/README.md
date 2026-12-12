# Lektion 11: Ge din agent en röst med Foundry-röstagenter

> **Status (kontrollerat mot Microsoft Learn den 10 december 2026).** Microsoft Foundry- **röstagenter är
> allmänt tillgängliga (GA)**. Några delar kring dem är fortfarande **förhandsversion**: GPT-Live-röstagenter
> (`sub_protocol: live`), modellen `microsoft-realtime-flash-1` , SIP-bindningar, telefonikampanjer,
> leverans efter samtal, infogade underagenter och WebRTC. Den här lektionen använder endast GA-vägen och markerar varje
> del i förhandsversion. *Förhandsversion* innebär att inget serviceavtal gäller, funktioner kan ändras och Microsoft
> rekommenderar inte användning i produktion.

> **Vad som har validerats.** Kördes live den 10 december 2026 mot ett tillfälligt Foundry-projekt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), skapande av den hanterade
> röstagenten och `voice_client.py` med `--text` samt `--wav` (hälsning, verktygsanrop, transkription och ljud
> tillbaka). **Inte körd:** `azd deploy` till slut (se sista avsnittet), mikrofonklienten,
> den värdbaserade omslagslösningen och lekplatsen. Offline-testerna körs i CI utan Azure-konto.

I [Lektion 2](../lesson-2-agent-development/README.md) byggde du textagenter. Många verkliga användare vill inte
skriva: de vill prata handsfree och höra ett svar på mindre än en sekund. En **röstagent**
gör precis det. I den här lektionen skapar du en med ett enda `azd` kommando, distribuerar den och för en
konversation med den från Python **utan mikrofon**.

## Vad du får lära dig

- Hur en röstagent skiljer sig från de textagenter du byggt tidigare.
- De två sätten att köra en: **hanterad** (Foundry hanterar allt) eller en **värdbaserad omslagslösning** (din kod
  genererar svaren).
- Vad inställningarna för realtidsmodellen, rösten, tursdetekteringen och transkriptionen gör.
- Hur en klient ansluter via WebSocket och i vilken ordning händelserna visas i en konversation.
- Hur du testar med inskriven text eller en inspelad ljudfil, och (valfritt) med en mikrofon.
- Grunderna i latens, kostnad, region och säkerhet.

## Förkunskaper

1. [Lektion 2](../lesson-2-agent-development/README.md) (du vet vad en agent, instruktioner och ett verktyg är).
2. Ett Microsoft Foundry-projekt i en region där röstagenter är tillgängliga (se
   [regioner som stöds](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   och sidan **Modeller** i projektet).
3. Rollen **Foundry-användare** för projektet (den låter dig skapa och anropa agenter).
4. Inloggad i Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 eller senare** med tillägget
   `azure.ai.agents` extension **1.0.0 eller senare** (lektionen kördes med azd 1.40.2 och extension 1.3.1), samt
   **Python 3.12 eller senare**.
5. **Kostnadsinformation.** Röstagenter faktureras för indata och utdata från realtidsmodellen (ljudtoken), taligenkänning
   för transkriptionen och eventuella telefon- eller avatarfunktioner som du lägger till. Ett kort testsamtal
   kostar några cent; det gör inte en öppen session. Se
   [Priser för röstbaserade agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Konfigurera Python från lektionsmappen:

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

## 1. Röstagent eller textagent?

En **röstagent** är en Foundry-agent vars körning är en live **tal-till-tal-** session i stället för en
begäran och ett svar. Ljud flödar åt båda hållen via en enda öppen anslutning. Foundry kör
sessionen via **Voice Live**, , tjänsten som hanterar taligenkänning, **turtagning** (– att veta
när du har slutat prata), modellen och talsyntes.

| | Textagent (Lektion 2) | Röstagent |
|---|---|---|
| Indata och utdata | Text, en begäran och ett svar | Strömmande ljud åt båda hållen (text fungerar också) |
| Anslutning | HTTPS (Responses API) | En WebSocket per konversation |
| Vem avgör när en tur avslutas | Du (du skickar ett meddelande) | Tjänsten (tursdetektering) |
| Kan användaren avbryta? | Nej | Ja (avbrytning mitt i talet) |
| Testa med `azd ai agent invoke` | Ja | **Nej.** Det är inte en röstklient. Använd lekplatsen eller en Voice Live-klient, till exempel den här lektionens |
| Interaktionsläge | Ändringsbart | **Fast vid skapandet.** Skapa en annan agent om du vill byta |

Två **arkitekturer** finns. Tjänsten väljer en utifrån den modell du väljer:

| Arkitektur | Flöde | Välj den när |
|---|---|---|
| **Inbyggd tal-till-tal** (realtidsmodell) | ljud in, modell, ljud ut | Du vill ha den mest naturliga konversationen med lägst latens. Den här lektionen använder den |
| **Kaskad** | taligenkänning, textmodell, talsyntes | Du behöver en textmodell, full kontroll över transkriptionen eller Azure-röster och accepterar högre latens |

## 2. Hanterad eller värdbaserad omslagslösning?

| Alternativ | Var körs logiken | Status | Använd den när |
|---|---|---|---|
| **Hanterad röstagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Ingen kod, ingen container, **ingen egen modelldistribution** | GA | Det räcker med instruktioner och verktyg. **Den här lektionen** |
| Hanterad röstagent med egen modell (`modelType: self_deployed`) | Foundry, på en distribution som du har skapat | GA | Du måste använda din egen distribution (kvot, efterlevnad, en kaskadbaserad textmodell) |
| **Värdbaserad röstomslagslösning** (`conversationEngine: { type: hosted_agent }`) | Din värdbaserade agent ([Lektion 4](../lesson-4-agentdeployment/README.md)) genererar svarstexten; en röstomslagslösning lägger till tal | Läs Learn-artikeln: delar av den är markerade som förhandsversion | Din logik behöver anpassad kod, till exempel ett ramverk eller åtkomst till privata data |

Båda de hanterade alternativen ger samma klientupplevelse. Den värdbaserade omslagslösningen lägger till två tjänster i en
`azure.yaml` (det värdbaserade målet och en röstomslagslösning som pekar på det med `conversationEngine`). Den här lektionen
distribuerar den inte; utgå från
[Learn-genomgången](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Inställningarna som formar en konversation

| Inställning | Vad den gör | I den här lektionen |
|---|---|---|
| **Modell** (`model.id`) | Realtidstalmodellen. Med `modelType: managed`, är **tjänsten** värd för den | `gpt-realtime-2.1` |
| **Röst** (`voice`, eller `audio.output.voice`) | Hur agenten låter. Azure-standardröster som `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Tursdetektering** (`audio.input.turnDetection`) | När den som ringer har slutat prata. Aktiverad som standard. Typerna omfattar `server_vad` (tystnadsbaserad), `semantic_vad` och Azure-semantiktyperna | Standard |
| **Transkription** (`audio.input.transcription`) | Texten av det den som ringer sa, för loggar och visning. Ett modell- *namn* som `azure-speech`, inte en distribution | Standard |
| **Hälsning** (`greeting`) | Vad agenten säger när en session startar | En mall |
| **Instruktioner** | Röstprompter är korta: personlighet, miljö (”i ett samtal”), ton, mål och skyddsräcken | Se `azure.yaml` |
| **Verktyg** (`tools`) | Funktioner som agenten kan anropa. Din klient kör ett `function` verktyg och returnerar resultatet | `get_onboarding_checklist` |
| **Ljudformat** | 24 kHz, 16-bitars mono-PCM som standard | Samma |

Öppna `azure.yaml` i den här mappen. Allt ovan som du anger är ett tjänsteblock, utan kod.
Learn anropar hela listan med avancerade fält
[Konfigurera en röstagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Välj modell med avvecklingsschemat öppet.** Realtidsmodeller avvecklas enligt ett publicerat
> schema. Den 10 december 2026 angav Learn att `gpt-realtime` (2025-08-28) avvecklas den 2 mars 2027 (ersättning
> `gpt-realtime-2.1`), `gpt-realtime-mini` den 15 juni 2027 (ersättning `gpt-realtime-2.1-mini`) och
> `gpt-live-1` den 10 september 2027 (ersättning `gpt-live-1.1`). Hjälpen `azd` visar fortfarande
> `gpt-realtime` som standard, så den här lektionen anger `gpt-realtime-2.1` uttryckligen. Kontrollera
> [modellernas avvecklingsschema](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> innan du bygger. Kursens policy om `gpt-5.1` för textagenter gäller inte realtidsmodeller. De
> är separata modelfamiljer med egna datum.

## 4. Skapa och distribuera röstagenten

`azd ai agent init --kind prompt-voice` skapar manifestet åt dig. Den här lagringsplatsen innehåller redan
resultatet med Dev Buddys instruktioner, hälsning och verktyg, så du kan hoppa över `init` och använda `azure.yaml` som den är.
Om du vill se vad `init` genererar kör du det i en tom tillfällig mapp:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Kommandot skriver `kind: prompt-voice`, `modelType: managed`, `model.id` och `voice`. Flaggan `--voice`
används bara för **nya** röstagenter: om du vill ändra en röst senare redigerar du `azure.yaml`. Observera att `init` mot ett
befintligt projekt även skriver projektets slutpunkt till `azure.yaml`. Checka inte in den filen med din verkliga
slutpunkt i den.

Om du vill distribuera agenten i den här lektionen kopierar du `azure.yaml` till en tom mapp och kör sedan `azd ai agent init`
och väljer projektet eller anger ett projekt som du redan har. Stegen nedan förutsätter att du befinner dig i en
mapp vars `azure.yaml` definierar `dev-onboarding-voice` tjänsten och en azd-miljö:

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

`azd provision` behövs bara om projektet ännu inte finns; om du återanvänder ett befintligt projekt,
hoppar du över det. Leta i utdata för slutpunkten efter `endpoints.voice` som slutar på `/endpoint/protocols/voice?api-version=v1`.
Det är WebSocket-adressen för röstprotokollet.

## 5. Anslut från Python utan mikrofon

`voice_client.py` öppnar en Voice Live-WebSocket till din agent med Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) och din egen inloggning
(`DefaultAzureCredential`). Den behöver bara projektets slutpunkt och agentnamnet:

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

Klienten skriver ut hälsningen, kör frågan, besvarar alla verktygsanrop lokalt och skriver ut transkriptionen,
hur mycket ljud som kom tillbaka, tiden till första ljudet och vilka händelsetyper den tog emot. Om du vill att den ska höra en inspelad
fråga som om den kom från en mikrofon skickar du en 24 kHz, 16-bitars mono-WAV-fil med `--wav question.wav`; klienten
strömmar den i realtidshastighet, följt av en sekunds tystnad så att tursdetekteringen märker att du har slutat.

### Händelseförloppet

Du behöver inte memorera protokollet, men det hjälper vid felsökning att känna till ordningen:

| Steg | Händelse (server till klient om inget annat anges) | Betydelse |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sessionen öppnades med agentens inställningar |
| 2 | `response.created`, sedan `response.output_audio.delta` och `response.output_audio_transcript.*` | Hälsningen spelas upp |
| 3 | `conversation.item.create` och `response.create` (klient till server) | Du skickar en textbaserad tur. Med ljud skickar du `input_audio_buffer.append` i stället |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Tursdetekteringen såg att du började och slutade prata (endast ljud) |
| 5 | `conversation.item.input_audio_transcription.completed` | Texten av det du sa |
| 6 | `response.function_call_arguments.done` | Agenten vill använda verktyget. Du svarar med ett `function_call_output` objekt och `response.create` |
| 7 | `response.output_audio.delta` (flera), `response.output_audio_transcript.done` | Det talade svaret i små delar som du spelar upp när de kommer |
| 8 | `response.done` | Turen avslutades. `status` är `completed`, eller anger varför inte |

Allt är JSON-text över en enda WebSocket; ljudet är base64 inuti `delta`. I en webbläsare skulle du använda
samma händelser, och därför exponerar SDK:t dem som typade objekt.

## 6. Valfritt: använd en mikrofon

`voice_mic.py` strömmar ljudet från mikrofonen till agenten och spelar upp svaret, med avbrott (när du talar,
kastas köat ljud bort). Använd ett headset så att agenten inte hör sig själv.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Det här steget är **valfritt och valideras inte** i den här kursen: testdatorn hade ingen ljudhårdvara. Om
> det inte fungerar som det ska kan du testa samma agent i Foundry-portalens lekplats (**Skapa > Agenter >** din agent **> Öppna
> i lekplatsen**) för att skilja ett klientproblem från ett agentproblem.

## 7. Svarstid, kostnad, regioner och säkerhet

- **Svarstid.** Ett naturligt samtal kräver att det första ljudet kommer på klart under en sekund. Klienten skriver ut
  *tiden till första ljudet*. Verktygsanrop förlänger svarstiden, så håll verktygen snabba och använd ett tillfälligt svar (ett kort
  ”ett ögonblick”) för långsamma anrop. En kaskadarkitektur lägger till ett hopp per steg.
- **Kostnad.** Avgifterna baseras på ljudtoken och taltjänsterna, så även en lång session med tystnad
  kostar. Stäng sessioner du inte längre behöver. Händelsen `response.done` kan innehålla en uppskattad kostnad som
  klienten skriver ut. Se den som en uppskattning, inte en faktura.
- **Regioner och modeller.** Tillgängligheten beror på projektets region, modell, röst och prenumeration.
  Kontrollera portalens sida **Modeller** , inte bara den här lektionen.
- **Säkerhet.** Lägg aldrig in nycklar eller token på en webbsida eller i en mobilapp. Python-klienten loggar in med
  din Microsoft Entra ID-identitet. En webbläsarapp bör hämta en kortlivad autentiseringsuppgift från **din egen
  serverdel**, som har identiteten och rollen Foundry User. Logga inte fullständigt ljud eller fullständiga transkriptioner: en
  röst kan identifiera en person, och därför `.gitignore` utelämnar `*.wav`.
- **Skyddsräcken.** Skriv i instruktionerna att agenten inte får be om lösenord eller token, precis som
  instruktionerna i den här lektionen gör, och lägg till en innehållssäkerhetspolicy som i [Lektion 5](../lesson-5-hosted-agents-production/README.md).

## 8. Rensa upp

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Lägg till `--force` eftersom en agent med aktiva eller nyligen använda sessioner annars inte tas bort. Ta bort de lokala
`reply.wav` filerna. Om `azd` skapade ett särskilt projekt åt dig `azd down` tar bort hela **resursgruppen
kör det aldrig mot ett projekt som du delar med andra.**: kör det aldrig mot ett projekt som du delar med andra.

## Felsökning

| Symptom | Orsak | Åtgärd |
|---|---|---|
| `azd ai agent invoke` anger att en röstsamtalskonversation inte kan startas | Röstagenter är inte textagenter | Använd `voice_client.py` eller lekplatsen |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabeln saknas | Ange projektets slutpunkt som värde (med `/api/projects/<project>`) |
| `Could not get an access token` | Inte inloggad | Kör `az login` |
| `403` eller ett behörighetsfel vid anslutning | Roll saknas | Be om rollen **Foundry User** för projektet |
| Modellen eller rösten avvisas vid distributionen | Inte tillgänglig i din region | Välj en annan modell eller röst på portalens sida **Modeller** eller en annan region |
| `needs 24 kHz, 16-bit, mono PCM` | Fel WAV-format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agenten avslutar utan ljud | Ljudutdatamodaliteten har tagits bort | Behåll `outputModalities` som standard eller inkludera `audio` |
| Ingen transkription av det du sa | Transkribering inaktiverad | Ange `audio.input.transcription.model` till `azure-speech` |
| Agenten fortsätter att svara sig själv | Högtalarna matar in ljud i mikrofonen | Använd ett headset |
| `Timed out waiting for the agent` | Långsamt verktyg eller kapacitetsproblem | Öka `--timeout`, kontrollera verktyget |

## Vad som har validerats

Kontrollerades live med `azure-ai-projects` 2.11.0 och den hanterade modellen `gpt-realtime-2.1` (ingen modelldistribution
av en egen modell behövdes):

- **`azd ai agent init`** med `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  skapade manifestformatet som används här (`modelType: managed`, `model.id`, på översta nivån `voice`). Den skriver
  den verkliga slutpunkten för ditt projekt till den genererade `azure.yaml`, så checka inte in den filen.
- **`azd deploy`** accepterade manifestet och nådde ”Distribuerar röstagent”, men på testdatorn
  misslyckades det tre gånger med `AzureDeveloperCLICredential: exit status 1`: en långsam `az` tokenbegäran överskred
  azd:s korta inloggningstidsgräns. Vi skapade i stället samma agentversion med Python SDK
  (`agents.create_version` med samma modell, instruktioner, hälsningsfras och verktyg). Om du ser det här felet
  värm upp med `az account get-access-token`, och försök sedan igen. Kursen bekräftade inte att en ren azd-distribution fungerar.
- **`--text "What should I do on day two?"`**: hälsningsfrasen kom som ljud (efter cirka 9 s), agenten anropade
  `get_onboarding_checklist` med `{"day": 2}`, läste upp de tre punkterna och strömmade cirka 14 s ljud
  med en transkription. Tiden till första ljudet var 0,78 s inklusive verktygsanropet. Cirka 120 händelser, främst
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` och `response.output_item.added`. Tjänsten rapporterade cirka
  0,013 USD för turen (en uppskattning).
- **`--wav`** med en 24 kHz-mono-fil som strömmades i realtid: agenten svarade och anropade verktyget
  (första ljudet efter 1,5 s), men klienten skrev ut `Heard: (nothing)`, så ingen transkription av indata kom tillbaka
  i den körningen. Se transkriptionen av ditt eget tal som obekräftad.
- Rensning: agenten togs bort med force, och en efterföljande listning visade att ingen fanns kvar.

## Källor

- [Snabbstart: Skapa en promptagent baserad på röst](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurera en röstagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenter i Microsoft Foundry (röstagenter, allmänt tillgängliga funktioner och förhandsversionsfunktioner)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Distribuera en värdbaserad röstagent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Priser för röstbaserade agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regioner och begränsningar som stöds](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Schema för modellernas utfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Nästa steg

- Tillbaka till [Lektion 2: skapa agenter](../lesson-2-agent-development/README.md).
- Nästa, [Lektion 12: övervaka agenter i produktion](../lesson-12-production-monitoring/README.md). Röst
  diagram som anslutningsfördröjning kräver Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->