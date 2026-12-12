# Kjør den samme introduksjonsoppgaven med to Foundry-kjøremiljøer for prompt

En [lagret prompt-agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) har et navn og en versjon i Foundry-prosjektet ditt. Foundry kjører instruksjonene. Dette skiller seg fra et DevUI-eksempel i Lesson 2, der Python orkestrerer modellkall, og fra [den vertsbaserte agenten i Lesson 4](../../lesson-4-agentdeployment/README.md), der Foundry kjører **koden din**.

| Prøv dette | Dette bør du se etter |
| --- | --- |
| [Standard kjøremiljø for prompt](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | En versjonert agent svarer på et sjekkliste-spørsmål. Ingen container, egendefinert orkestrering eller harness-verktøy. |
| [Microsoft Copilot-harness (forhåndsversjon)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Fortsatt en prompt-agent. Den kan skrive sjekklisten til det administrerte arbeidsområdet sitt og lese den i neste tur. Ingen Docker-avbildning eller lokal harness å kjøre. |

## 1. Opprett en standard prompt-agent

Installer [avhengighetene i rotkatalogen](../../../../requirements.txt), logg på med `az login`og kopier [`.env.example`](../../../../.env.example) til `.env` i rotkatalogen til repositoriet. Angi `FOUNDRY_PROJECT_ENDPOINT` og `FOUNDRY_MODEL` til din **prosjekt-** endepunkt og **distribusjonsnavn**. Identiteten din trenger **Foundry User** tilgang til dette prosjektet.

Fra rotkatalogen til repositoriet:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Se etter `Created onboarding-…, version …` etterfulgt av en sjekkliste som ikke er tom. Skriptet oppretter en agent med et unikt navn, starter en samtale, kaller agentens Responses-endepunkt og sletter samtalen og eksempelagenten når det avsluttes. SDK-ens `allow_preview=True` aktiverer **klient som er avgrenset til agenten**; men den aktiverer ikke Copilot-harness. Dette kallet medfører modellbruk. Hvis du avbryter prosessen før oppryddingen, må du bare slette eksempelagenten som ble skrevet ut i Foundry.

## 2. Prøv den administrerte Copilot-harnessen (offentlig forhåndsversjon)

Bruk et **nytt agentnavn**: du kan ikke legge til eller fjerne harnessen ved å endre en eksisterende agentversjon i denne forhåndsversjonen. Sjekk [støttede regioner og modeller](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) først. Distribusjonen må støtte resonnering og verktøykall; distribusjoner med egne modeller støttes ikke. Denne forhåndsversjonen har ingen produksjons-SLA.

Bruk et **eksisterende læringsprosjekt** og en modelldistribusjon. Installer [azd og Foundry-utvidelsene](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), logg på med `azd auth login`og åpne `managed-harness` i en terminal. Aktiver forhåndsversjonen for dette skallet:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

I Bash bruker du `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Angi azd-miljøet eksplisitt: det er separat fra Python `.env`. Erstatt plassholderne nedenfor med dine eksisterende verdier. Hvis `onboarding-checklist` allerede er i bruk, endrer du tjenestens `name` i `azure.yaml` til et nytt navn før distribusjonen.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kontroller den publiserte versjonen: definisjonen skal ha `kind: prompt`, `harness.type: microsoft_copilot_preview`, og bare fil lesing/og skriving aktivert i verktøysettet til harnessen. Eksemplet trenger ikke skall, nettilgang, underagenter eller en verktøytilkobling.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Se etter filoperasjonene i svarsporet, ikke bare en påstand om at en fil ble skrevet. I SDK-utdata er de `function_call` elementer som `create` og `view`, som hver etterfølges av en `function_call_output`. Den andre turen må bruke den **samme samtalen**. En ny samtale får et eget arbeidsområde og kan ikke se filen; dette er ikke varig dokumentlagring. I SDK-kode bruker du agentens **eget** Responses-endepunkt og en eksplisitt samtale i hver forespørsel. Responses-endepunktet på prosjektnivå kan ikke brukes i stedet her.

Å lese sjekklisten tilbake som tekst er noe annet enn å returnere en fil som kan lastes ned. For å returnere genererte filer eller bruke en Toolbox må **agentidentiteten** også ha Foundry User-tilgang til prosjektet; det er ikke nok å gi denne tilgangen bare til utvikleren. Dette laboratoriet trenger ingen av disse funksjonene.

Når du er ferdig, kjører du `azd ai agent delete` i katalogen til dette eksemplet. Kontroller målnavnet ved bekreftelsesmeldingen; **ikke** slett det delte prosjektet eller ressursgruppen. I et skript `--no-prompt` trenger du også `--force` som uttrykkelig samtykke. Se [Bruk Copilot-harnessen](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) for gjeldende begrensninger for verktøy, filer, identitet og forhåndsversjonen.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->