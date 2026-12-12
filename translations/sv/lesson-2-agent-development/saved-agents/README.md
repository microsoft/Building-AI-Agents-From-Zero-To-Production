# Kör samma introduktionsuppgift med två Foundry-promptkörmiljöer

En [sparad promptagent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) har ett namn och en version i ditt Foundry-projekt. Foundry kör dess instruktioner. Detta skiljer sig från ett DevUI-exempel i lektion 2, där Python orkestrerar modell-anrop, och från [en hostad agent i lektion 4](../../lesson-4-agentdeployment/README.md), där Foundry kör **din kod**.

| Testa detta | Vad du ska hålla utkik efter |
| --- | --- |
| [Standardkörmiljö för promptar](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | En versionshanterad agent besvarar en checklistefråga. Ingen container, anpassad orkestrering eller harness-verktyg. |
| [Microsoft Copilot-harness (förhandsversion)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Fortfarande en promptagent. Den kan skriva checklistan till sin hanterade arbetsyta och läsa den vid nästa tur. Ingen Docker-avbildning eller lokal harness att köra. |

## 1. Skapa en standardagent för promptar

Installera [kraven i rotkatalogen](../../../../requirements.txt), logga in med `az login`, och kopiera [`.env.example`](../../../../.env.example) till `.env` i projektets rotkatalog. Ange `FOUNDRY_PROJECT_ENDPOINT` och `FOUNDRY_MODEL` till ditt **projekts** slutpunkt och **distributionsnamn**. Din identitet behöver **Foundry User** åtkomst till projektet.

Från projektets rotkatalog:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Håll utkik efter `Created onboarding-…, version …` följt av en checklista som inte är tom. Skriptet skapar en agent med ett unikt namn, startar en konversation, anropar agentens Responses-slutpunkt och tar bort konversationen och exempelagenten när det avslutas. SDK:ns `allow_preview=True` aktiverar **den agentbundna klienten**; det aktiverar inte Copilot-harnessen. Det här anropet medför modellförbrukning. Om du avbryter processen innan rensningen är klar ska du endast ta bort den utskrivna exempelagenten i Foundry.

## 2. Testa den hanterade Copilot-harnessen (offentlig förhandsversion)

Använd **ett nytt agentnamn**: du kan inte lägga till eller ta bort harnessen genom att ändra en befintlig agentversion under den här förhandsversionen. Kontrollera [regioner och modeller som stöds](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) först. Distributionen måste ha stöd för resonemang och verktygsanrop; distributioner med egna modeller stöds inte. Den här förhandsversionen har inget produktions-SLA.

Använd ett **befintligt inlärningsprojekt** och en modelldistribution. Installera [azd och Foundry-tilläggen](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), logga in med `azd auth login`, och öppna `managed-harness` i en terminal. Aktivera förhandsversionen för det skalet:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

I Bash använder du `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Ange azd-miljön uttryckligen: den är separat från projektets Python `.env`. Ersätt platshållarna nedan med dina befintliga värden. Om `onboarding-checklist` redan används ändrar du tjänstens `name` i `azure.yaml` till ett nytt namn före distributionen.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kontrollera den publicerade versionen: dess definition bör ha `kind: prompt`, `harness.type: microsoft_copilot_preview`, och endast filläsning/skrivning aktiverad i harness-verktygsuppsättningen. Exemplet behöver inte skal, webbtillgång, underagenter eller en verktygsanslutning.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Håll utkik efter filåtgärder i svarsspåret, inte bara ett påstående om att en fil har skrivits. I SDK-utdata är de `function_call` objekt som `create` och `view`, som var och en följs av en `function_call_output`. Den andra turen måste använda **samma konversation**. En ny konversation får en separat arbetsyta och kan inte se filen; det här är inte beständig dokumentlagring. I SDK-kod använder du **agentens** Responses-slutpunkt och en uttrycklig konversation vid varje begäran. Projektets Responses-slutpunkt kan inte användas i stället här.

Att läsa tillbaka checklistan som text är inte samma sak som att returnera en nedladdningsbar fil. För att returnera genererade filer eller använda en Toolbox behöver **agentidentiteten** också Foundry User för projektet; det räcker inte att bara ge utvecklaren den behörigheten. Den här laborationen behöver ingetdera.

När du är klar kör du `azd ai agent delete` i den här exempel katalogen. Granska målnamnet vid bekräftelsefrågan; **inte** ta bort det delade projektet eller resursgruppen. I ett skript `--no-prompt` behöver också `--force` som uttryckligt samtycke. Se [Använd Copilot-harnessen](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) för aktuella begränsningar för verktyg, filer, identitet och förhandsversioner.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->