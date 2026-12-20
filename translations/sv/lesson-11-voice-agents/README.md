# Lektion 11: Ge din agent en röst med Foundry-röstagenter

> **Status (kontrollerad mot Microsoft Learn den 10 december 2026).** Microsoft Foundry **röstagenter är
> allmänt tillgängliga (GA)**. Några delar kring dem är fortfarande i **förhandsversion**: GPT-Live-röstagenter
> (`sub_protocol: live`), `microsoft-realtime-flash-1` modellen, SIP-bindningar, telefonikampanjer,
> leverans efter samtal, inbäddade underagenter och WebRTC. Den här lektionen använder bara den allmänt tillgängliga lösningen och markerar varje del i
> förhandsversion. *Förhandsversion* innebär att det inte finns något serviceavtal, att funktioner kan ändras och att Microsoft
> inte rekommenderar den för produktion.

> **Vad som har validerats.** Kördes live den 10 december 2026 mot ett tillfälligt Foundry-projekt:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), skapande av den hanterade
> röstagenten och `voice_client.py` med `--text` samt `--wav` (hälsning, verktygsanrop, transkription och ljud
> tillbaka). **Kördes inte:** `azd deploy` till slut (se det sista avsnittet), mikrofonklienten, sökvägen med
> värd-wrappare och lekplatsen. Offline-testerna körs i CI utan Azure-konto.

I [Lektion 2](../lesson-2-agent-development/README.md) byggde du textagenter. Många verkliga användare vill inte
skriva: de vill prata handsfree och höra ett svar på mindre än en sekund. En **röstagent**
gör precis det. I den här lektionen skapar du en med ett enda `azd` kommando, distribuerar den och håller ett
samtal med den från Python **utan mikrofon**.

## Det här får du lära dig

- Hur en röstagent skiljer sig från textagenterna du byggt tidigare.
- De två sätten att köra en: **hanterad** (Foundry står för allt) eller en **värd-wrappare** (din kod
  skapar svaren).
- Vad inställningarna för realtidsmodell, röst, turtagning och transkribering gör.
- Hur en klient ansluter via en WebSocket och i vilken ordning händelserna visas i ett samtal.
- Hur du testar med skriven text eller en inspelad ljudfil, och (valfritt) med en mikrofon.
- Grunderna i svarstid, kostnad, region och säkerhet.

## Förutsättningar

1. [Lektion 2](../lesson-2-agent-development/README.md) (du vet vad en agent, instruktioner och ett verktyg är).
2. Ett Microsoft Foundry-projekt i en region där röstagenter är tillgängliga (se
   [regioner som stöds](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   och **sidan Modeller** i projektet).
3. Rollen **Foundry-användare** för projektet (den ger dig rätt att skapa och anropa agenter).
4. Du är inloggad i Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 eller senare** med
   `azure.ai.agents` tillägget **1.0.0 eller senare** (lektionen kördes med azd 1.40.2 och tillägg 1.3.1), och
   **Python 3.12 eller senare**.
5. **Kostnadsinformation.** Röstagenter debiteras för indata och utdata från realtidsmodellen (ljudtoken), taligenkänning
   för transkriptionen och eventuella telefon- eller avatarfunktioner du lägger till. Ett kort testsamtal
   kostar några cent; det kostar inget att lämna en session öppen. Se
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

En **röstagent** är en Foundry-agent vars körning är en aktiv **tal-till-tal** session i stället för en
begäran och ett svar. Ljud flödar i båda riktningarna via en enda öppen anslutning. Foundry kör
sessionen via **Voice Live**, tjänsten som hanterar taligenkänning, **turtagning** (att avgöra
när du har slutat prata), modellen och talsyntes.

| | Textagent (Lektion 2) | Röstagent |
|---|---|---|
| Indata och utdata | Text, en begäran och ett svar | Ljud strömmas i båda riktningarna (text fungerar också) |
| Anslutning | HTTPS (Responses API) | En WebSocket per samtal |
| Vem avgör när en tur avslutas | Du (du skickar ett meddelande) | Tjänsten (turtagningsdetektering) |
| Kan användaren avbryta? | Nej | Ja (avbrott mitt i talet) |
| Testa med `azd ai agent invoke` | Ja | **Nej.** Det är inte en röstklient. Använd lekplatsen eller en Voice Live-klient, till exempel den här lektionens |
| Interaktionsläge | Ändringsbart | **Fast vid skapandet.** Skapa en annan agent för att byta |

Två **arkitekturer** finns. Tjänsten väljer en utifrån den modell du väljer:

| Arkitektur | Flöde | Välj den när |
|---|---|---|
| **Inbyggt tal-till-tal** (realtidsmodell) | ljud in, modell, ljud ut | Du vill ha ett så naturligt samtal med så låg svarstid som möjligt. Den här lektionen använder den |
| **Kaskadbaserad** | taligenkänning, textmodell, talsyntes | Du behöver en textmodell och full kontroll över transkribering eller Azure-röster, och accepterar högre svarstid |

## 2. Hanterad eller värd-wrappare?

| Alternativ | Var körs logiken | Status | Använd när |
|---|---|---|---|
| **Hanterad röstagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Ingen kod, ingen container, **ingen egen modelldistribution** | GA | Instruktioner och verktyg räcker. **Den här lektionen** |
| Hanterad röstagent med egen modell (`modelType: self_deployed`) | Foundry, på en distribution som du har skapat | GA | Du måste använda en egen distribution (kvot, efterlevnad, en kaskadbaserad textmodell) |
| **Värd röstomslagare** (`conversationEngine: { type: hosted_agent }`) | Din agent som körs på en värd ([Lektion 4](../lesson-4-agentdeployment/README.md)) skapar svarstexten; en röstomslagare lägger till tal | Kontrollera Learn-artikeln: delar av den är markerade som förhandsversion | Logiken behöver anpassad kod, till exempel ett ramverk eller åtkomst till privata data |

Båda hanterade alternativen ger samma klientupplevelse. Den värdbaserade omslagaren lägger till två tjänster i en
`azure.yaml` (det värdbaserade målet och en röstomslagare som pekar på det med `conversationEngine`). Den här lektionen
distribuerar den inte; utgå från
[Learn-genomgången](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Inställningarna som formar ett samtal

| Inställning | Vad den gör | I den här lektionen |
|---|---|---|
| **Modell** (`model.id`) | Realtidstalmodellen. Med `modelType: managed`, **tjänsten** är värd för den | `gpt-realtime-2.1` |
| **Röst** (`voice`, eller `audio.output.voice`) | Så låter agenten. Azure-standardröster som `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turtagningsdetektering** (`audio.input.turnDetection`) | När den som ringer har slutat prata. På som standard. Typerna omfattar `server_vad` (tystnadsbaserad), `semantic_vad` och Azure-semantiska typer | Standard |
| **Transkribering** (`audio.input.transcription`) | Text av det som den som ringer sa, för loggar och visning. Ett modell *namn* som `azure-speech`, inte en distribution | Standard |
| **Hälsning** (`greeting`) | Vad agenten säger när en session startar | En mall |
| **Instruktioner** | Röstuppmaningar är korta: personlighet, miljö (”i ett samtal”), ton, mål och skyddsräcken | Se `azure.yaml` |
| **Verktyg** (`tools`) | Funktioner som agenten kan anropa. Klienten kör ett `function` verktyg och returnerar resultatet | `get_onboarding_checklist` |
| **Ljudformat** | 24 kHz, 16-bitars mono-PCM som standard | Samma |

Öppna `azure.yaml` i den här mappen. Allt ovanför som du ställer in är ett enda tjänstblock, utan kod.
Learn beskriver den fullständiga listan med avancerade fält
[Konfigurera en röstagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Välj modell med avvecklingsschemat öppet.** Realtidsmodeller avvecklas enligt ett publicerat
> schema. Den 10 december 2026 angav Learn att `gpt-realtime` (2025-08-28) avvecklas den 2 mars 2027 (ersättare
> `gpt-realtime-2.1`), `gpt-realtime-mini` den 15 juni 2027 (ersättare `gpt-realtime-2.1-mini`) och
> `gpt-live-1` den 10 september 2027 (ersättare `gpt-live-1.1`). `azd` hjälpen visar fortfarande
> `gpt-realtime` som standard, så i den här lektionen ställs `gpt-realtime-2.1` in uttryckligen. Kontrollera
> [schemat för modellavveckling](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> innan du bygger. Kursens policy om `gpt-5.1` för textagenter gäller inte realtidsmodeller. De
> är separata modellfamiljer med egna datum.

## 4. Skapa och distribuera röstagenten

`azd ai agent init --kind prompt-voice` skapar manifestet åt dig. Den här lagringsplatsen innehåller redan
resultatet med Dev Buddys instruktioner, hälsning och verktyg, så du kan hoppa över `init` och använda `azure.yaml` som den är.
Om du vill se vad `init` genererar kör du den i en tom testmapp:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Kommandot skriver `kind: prompt-voice`, `modelType: managed`, `model.id` och `voice`. `--voice`
Flaggan **ny** röstagent: om du vill ändra en röst senare redigerar du `azure.yaml`. Observera att `init` mot ett
befintligt projekt även skriver projektets slutpunkt till `azure.yaml`. Checka inte in den filen med din riktiga
slutpunkt i den.

Om du vill distribuera agenten i den här lektionen kopierar du `azure.yaml` till en tom mapp och kör sedan `azd ai agent init`
och väljer projektet, eller anger ett projekt som du redan har. Stegen nedan förutsätter att du befinner dig i en
mapp där `azure.yaml` definierar `dev-onboarding-voice` tjänsten och en azd-miljö:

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

`azd provision` behövs bara när projektet ännu inte finns; om du återanvänder ett befintligt projekt
hoppar du över det. Leta i slutpunktsutdata efter `endpoints.voice` som slutar med `/endpoint/protocols/voice?api-version=v1`.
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

Klienten skriver ut hälsningen, ställer din fråga, besvarar eventuella verktygsanrop lokalt och skriver ut transkriptionen,
hur mycket ljud som kom tillbaka, tiden till det första ljudet och typerna av händelser den tog emot. Om du vill att den ska höra en inspelad
fråga som om den kom från en mikrofon skickar du en 24 kHz, 16-bitars mono-WAV-fil med `--wav question.wav`; klienten
strömma den med realtidshastighet, följt av en sekunds tystnad så att turtagningsdetekteringen märker att du har slutat.

### Händelseflödet

Du behöver inte memorera protokollet, men om du känner till ordningen blir det lättare att felsöka:

| Steg | Händelse (server till klient om inget annat anges) | Betydelse |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sessionen öppnades med agentens inställningar |
| 2 | `response.created`, sedan `response.output_audio.delta` och `response.output_audio_transcript.*` | Hälsningen spelas upp |
| 3 | `conversation.item.create` och `response.create` (klient till server) | Du skickar en skriven tur. Med ljud skickar du i stället `input_audio_buffer.append` i stället |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turtagningsdetekteringen märkte att du började och slutade prata (endast ljud) |
| 5 | `conversation.item.input_audio_transcription.completed` | Texten av det du sa |
| 6 | `response.function_call_arguments.done` | Agenten vill använda ditt verktyg. Du svarar med ett `function_call_output` objekt och `response.create` |
| 7 | `response.output_audio.delta` (många), `response.output_audio_transcript.done` | Det talade svaret, i små delar som spelas upp när de kommer |
| 8 | `response.done` | Turen avslutades. `status` är `completed`eller anger varför inte |

Allt är JSON-text på en enda WebSocket; ljudet är base64-kodat inuti `delta`. I en webbläsare skulle du använda
samma händelser, vilket är anledningen till att SDK:t exponerar dem som typade objekt.

## 6. Valfritt: använd en mikrofon

`voice_mic.py` strömmar ljudet från din mikrofon till agenten och spelar upp svaret, med avbrott (när du talar,
kastas ljud som ligger i kö bort). Använd ett headset så att agenten inte hör sig själv.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Det här steget är **valfritt och har inte validerats** i den här kursen: testmaskinen hade ingen ljudmaskinvara. Om
> det inte fungerar som det ska kan du testa samma agent i Foundry-portalens lekplats (**Bygg > agenter >** din agent **> Öppna
> i lekplatsen**) för att skilja ett klientproblem från ett agentproblem.

## 7. Svarstid, kostnad, regioner och säkerhet

- **Svarstid.** Naturliga samtal kräver att det första ljudet kommer på långt under en sekund. Klienten skriver ut
  *tid till första ljudet*. Verktygsanrop ökar svarstiden, så se till att verktygen är snabba och använd ett preliminärt svar (ett kort
  ”ett ögonblick”) för långsamma verktyg. En kaskadarkitektur lägger till ett steg för varje fas.
- **Kostnad.** Kostnaderna baseras på ljudtoken och taltjänsterna, så även en lång session i tystnad
  kostar. Stäng sessioner som du inte längre behöver. Händelsen `response.done` kan innehålla en uppskattad kostnad som
  klienten skriver ut. Se den som en uppskattning, inte en faktura.
- **Regioner och modeller.** Tillgängligheten beror på projektregion, modell, röst och prenumeration.
  Kontrollera portalens sida **Modeller** , inte bara den här lektionen.
- **Säkerhet.** Lägg aldrig nycklar eller token i en webbsida eller mobilapp. Python-klienten loggar in med
  din Microsoft Entra ID-identitet. En webbläsarapp bör hämta en kortlivad autentiseringsuppgift från **din egen
  backend**, , som innehåller identiteten och rollen Foundry User. Logga inte fullständigt ljud eller transkriptioner: en
  röst kan identifiera en person, vilket är anledningen till att `.gitignore` utesluter `*.wav`.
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
`reply.wav` filerna. Om `azd` skapade ett dedikerat projekt åt dig, `azd down` tar bort hela **resursgruppen
helt**: kör det aldrig mot ett projekt som du delar med andra.

## Felsökning

| Symtom | Orsak | Åtgärd |
|---|---|---|
| `azd ai agent invoke` säger att den inte kan starta ett röstsamtal | Röstagenter är inte textagenter | Använd `voice_client.py` eller lekplatsen |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabeln saknas | Ange projektets slutpunkt som värde (med `/api/projects/<project>`) |
| `Could not get an access token` | Inte inloggad | Kör `az login` |
| `403` eller ett behörighetsfel vid anslutning | Rollen saknas | Be om **Foundry User** för projektet |
| Modellen eller rösten avvisas vid distributionen | Inte tillgänglig i din region | Välj en annan modell eller röst på portalens sida **Modeller** , eller välj en annan region |
| `needs 24 kHz, 16-bit, mono PCM` | Fel WAV-format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agenten avslutar utan ljud | Ljudutdatamodaliteten har tagits bort | Behåll `outputModalities` som standard eller inkludera `audio` |
| Ingen transkription av det du sa | Transkribering inaktiverad | Ange `audio.input.transcription.model` till `azure-speech` |
| Agenten fortsätter att svara sig själv | Högtalarna matar in ljud i mikrofonen | Använd ett headset |
| `Timed out waiting for the agent` | Långsamt verktyg eller kapacitetsproblem | Höj `--timeout`, kontrollera verktyget |

## Vad som har validerats

Testat live med `azure-ai-projects` 2.11.0 och den hanterade modellen `gpt-realtime-2.1` (ingen modell
egen distribution behövdes):

- **`azd ai agent init`** med `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  skapade den manifeststruktur som används här (`modelType: managed`, `model.id`, på toppnivå `voice`). Den skriver
  projektets verkliga slutpunkt i den genererade `azure.yaml`, så checka inte in den filen.
- **`azd deploy`** accepterade manifestet och nådde ”Deploying voice agent”, men på testmaskinen
  misslyckades den tre gånger med `AzureDeveloperCLICredential: exit status 1`: en långsam `az` tokenbegäran hann före
  azd:s korta inloggningstidsgräns. I stället skapade vi samma agentversion med Python SDK
  (`agents.create_version` med samma modell, instruktioner, hälsning och verktyg). Om du ser det här felet kan du
  värma upp med `az account get-access-token`och sedan försöka igen. Den här kursen bekräftade inte en lyckad azd-distribution.
- **`--text "What should I do on day two?"`**: hälsningen kom som ljud (efter ungefär 9 s), agenten anropade
  `get_onboarding_checklist` med `{"day": 2}`, läste upp de tre objekten och strömmade ungefär 14 s ljud
  med en transkription. Tiden till första ljudet var 0,78 s inklusive verktygsanropet. Cirka 120 händelser, huvudsakligen
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` och `response.output_item.added`. Tjänsten rapporterade ungefär
  0,013 USD för turen (en uppskattning).
- **`--wav`** med en monofil på 24 kHz som strömmades i realtid: agenten svarade och anropade verktyget
  (första ljudet efter 1,5 s), men klienten skrev ut `Heard: (nothing)`, så ingen indatatranskription kom tillbaka
  i den körningen. Betrakta transkriptionen av ditt eget tal som obekräftad.
- Rensning: agenten togs bort med force, och en efterföljande listning visade att ingen fanns kvar.

## Källor

- [Snabbstart: Skapa en röstbaserad promptagent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurera en röstagent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenter i Microsoft Foundry (röstagenter, allmänt tillgängliga och förhandsgranskningsfunktioner)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Distribuera en driftad röstagent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Prissättning för röstbaserade agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regioner och begränsningar som stöds](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Schema för modellens utfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Nästa steg

- Tillbaka till [Lektion 2: bygg agenter](../lesson-2-agent-development/README.md).
- Nästa, [Lektion 12: övervaka agenter i produktion](../lesson-12-production-monitoring/README.md). Röst
  diagram som anslutningssvarstid kräver Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->