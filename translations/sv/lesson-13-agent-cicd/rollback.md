# Återställa en hostad agent

En version av en hostad agent är oföränderlig, och versionsnummer återanvänds aldrig. En återställning är därför en **routningsändring**: som pekar agentens endpoint på den senast fungerande versionen. Ingenting byggs om eller distribueras på nytt, och den felaktiga versionen finns kvar för felsökning.

> **Status:** kontrollerad den 10 december 2026 med azd 1.40.2 och `azure.ai.agents` tillägget 1.3.1. Delar av Learn-vägledningen för CI/CD är märkta som **(förhandsversion)**, så kommandon och utdata kan ändras. Den här körhandboken ingår i [Lektion 13](README.md).

## Innan du börjar

Du behöver tre saker:

- Agentens **agentnamn** (det `name` för tjänsten i `azure.yaml`) och **tjänstnamnet** (nyckeln under `services:`). I lektionen är de `dev-onboarding` för båda. Kommandona använder tjänstnamnet. The `azd ai agent` kommandon stoppar med `no azure.ai.agent service named '<agent-name>' found in azure.yaml` när du anger ett agentnamn som skiljer sig från tjänstnamnet. Begärande-URL:erna nedan använder agentnamnet.
- Det **senast fungerande versionsnumret**. Körningssammanfattningen för den misslyckade körningen anger det som `Previous version`. Du kan också läsa det i Foundry-portalen.
- azd-miljön för det steg du åtgärdar, skapad med `azd env new` eller vald med `azd env select <environment>`, och inloggningsuppgifter för projektet.

## 1. Peka endpointen på den fungerande versionen

Endpointen visar den senaste versionen om inte en versionsväljare anger något annat. Lägg till en väljare för tjänsten i `azure.yaml`. Använd ett bokstavligt versionsnummer, en enda regel och 100 procent av trafiken. azd expanderar inte `${VAR}` referenser i det här blocket.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Tillämpa ändringen. Det skapar ingen ny version:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Pipelinen har steget **Återställ den föregående versionen** som gör samma sak automatiskt om ett steg efter befordran misslyckas och rapporterar en varning. Steget återställer bara den föregående versionen. Det tar aldrig bort kandidaten.

## 2. Kontrollera vad endpointen visar

Läs tillbaka väljaren. Utdata ska visa en regel för den fungerande versionen med 100 procent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bekräfta sedan med en riktig begäran. Skicka en **utan** en session, eftersom en session som är låst till en version fortsätter att använda den versionen medan dess beräkning körs. Svaret anger versionen som svarade i `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Slutligen kör du om röktesterna på samma sätt som pipelinen gör i ([steg 2 i lektionen](README.md#step-2-replay-the-smoke-cases)). De skickar ingen version, så de testar routen som dina klienter använder.

## 3. Ta reda på vem som fortfarande använder den felaktiga versionen

- **Nya begäranden** följer endpointen, så de når den fungerande versionen så snart uppdateringen har slutförts.
- **Sessioner som är låsta till en version** fortsätter att köra på den. Efter inaktivitetstimeouten (15 minuter som standard) återupptas en sådan session på endpointens version.

## 4. Åtgärda problemet permanent

Att låsa om till en annan version är en tillfällig lösning. När du känner till orsaken skickar du ut åtgärden via pipelinen:

1. Återställ eller rätta ändringen på `main`. Pipelinen distribuerar då en **ny** version, låser produktion till den version som är aktiv för tillfället, röktestar kandidaten och befordrar den efter godkännande.
2. Kör inte om en arbetsflödeskörning från en äldre incheckning. Det första steget avbryts avsiktligt när `main` har en nyare incheckning, så en inaktuell körning kan aldrig skriva över en nyare version.
3. Skriv versionsnumret och orsaken i versionsposten (pull-begäran eller ett ärende). En manuell omlåsning sparas inte i git, eftersom pipelinen bara redigerar `azure.yaml` i körarens kopia.

## Ta bara bort en felaktig version som en städåtgärd

Att ta bort en version är inte en återställning, eftersom det inte ändrar vilken version endpointen visar. När endpointen är säkert låst till en version och versionen inte längre behövs tar du bara bort den versionen:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Utan `--version`tar kommandot bort hela agenten och alla dess versioner. `--force` avslutar aktiva sessioner och krävs som godkännande när du kör med `--no-prompt`.

## När routen inte ändras

| Symptom | Trolig orsak | Åtgärd |
| --- | --- | --- |
| `endpoint update` ber dig bekräfta en ändring | azd ber dig godkänna en inkompatibel ändring. `--force` hoppar över bekräftelsen. | Läs meddelandet och skicka sedan `--force` om det är den ändring du avser att göra. |
| `endpoint show` visar fortfarande den felaktiga versionen | Regeln sparades inte i den `azure.yaml` som azd läste. | Kontrollera att du befinner dig i agentmappen och att tjänstnamnet stämmer, och uppdatera sedan igen. |
| Begäranden kommer fortfarande från den felaktiga versionen | Anroparen använder en session som är låst till den versionen. | Starta en ny session eller vänta tills inaktivitetstimeouten löper ut. |
| `azd ai agent show` misslyckas | Den läser värden som `azd deploy` skriver till azd-miljön, och den här miljön har inga värden ännu. | Använd `azd ai agent endpoint show`. Det fungerar i en ny miljö. |
| Pipelinen återställde inte versionen | Felet inträffade före befordran, så produktionen flyttades aldrig. | Du behöver inte göra något. Kontrollera endpointen för säkerhets skull. |

## Se även

- [Lektion 13: Skicka ut agenter med CI/CD](README.md)
- [Hantera hostade agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Befordra hostade agenter till produktion med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->