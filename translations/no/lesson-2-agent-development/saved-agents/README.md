# Kjør den samme introduksjonsoppgaven med to Foundry-promptkjøremiljøer

En [lagret promptagent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) har et navn og en versjon i Foundry-prosjektet ditt. Foundry kjører instruksjonene. Dette er forskjellig fra et Lesson 2 DevUI-eksempel, der Python styrer modellkallene, og fra [den vertsbaserte agenten i Lesson 4](../../lesson-4-agentdeployment/README.md), der Foundry kjører **koden din**.

| Prøv dette | Hva du skal se etter |
| --- | --- |
| [Standard promptkjøremiljø](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | En versjonert agent svarer på et sjekklistespørsmål. Ingen container, egendefinert orkestrering eller verktøy fra et testmiljø. |
| [Microsoft Copilot-testmiljø (forhåndsversjon)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Fortsatt en promptagent. Den kan skrive sjekklisten til det administrerte arbeidsområdet sitt og lese den ved neste tur. Ingen Docker-avbildning eller lokalt testmiljø å kjøre. |

## 1. Opprett en standard promptagent

Installer [rotavhengighetene](../../../../requirements.txt), logg på med `az login`, og kopier [`.env.example`](../../../../.env.example) til `.env` i rotmappen til repositoriet. Angi `FOUNDRY_PROJECT_ENDPOINT` og `FOUNDRY_MODEL` til din **prosjekt** endepunkt og **distribusjonsnavn**. Identiteten din trenger **Foundry User** tilgang til dette prosjektet.

Fra rotmappen til repositoriet:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Se etter `Created onboarding-…, version …` etterfulgt av en sjekkliste som ikke er tom. Skriptet oppretter en agent med et unikt navn, starter en samtale, kaller agentens Responses-endepunkt og sletter samtalen og eksempelagenten ved avslutning. SDK-ens `allow_preview=True` aktiverer **klient avgrenset til agenten**; det aktiverer ikke Copilot-testmiljøet. Dette kallet medfører modellbruk. Hvis du avbryter prosessen før oppryddingen, må du bare slette eksempelagenten som skrives ut i Foundry.

## 2. Prøv det administrerte Copilot-testmiljøet (offentlig forhåndsversjon)

Bruk et **nytt agentnavn**: du kan ikke legge til eller fjerne testmiljøet ved å endre en eksisterende agentversjon i denne forhåndsversjonen. Sjekk [støttede regioner og modeller](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) først. Distribusjonen må støtte resonnering og verktøykall; distribusjoner med egen modell støttes ikke. Denne forhåndsversjonen har ingen produksjons-SLA.

Bruk et **eksisterende læringsprosjekt** og en modelldistribusjon. Installer [azd og Foundry-utvidelsene](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), logg på med `azd auth login`, og åpne `managed-harness` i en terminal. Aktiver forhåndsversjonen for dette skallet:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bruk `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`i Bash. Angi azd-miljøet eksplisitt: det er separat fra repositoriets Python `.env`. Erstatt plassholderne nedenfor med de eksisterende verdiene dine. Hvis `onboarding-checklist` allerede er i bruk, endrer du tjenestens `name` i `azure.yaml` til et nytt navn før distribusjon.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kontroller den publiserte versjonen: definisjonen skal ha `kind: prompt`, `harness.type: microsoft_copilot_preview`, og bare lesing av filer/skriving aktivert i verktøysettet for testmiljøet. Eksemplet trenger ikke skall, nettilgang, underagenter eller en verktøytilkobling.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Se etter filoperasjonene i svarsporet, ikke bare en påstand om at en fil ble skrevet. I SDK-utdata er de `function_call` elementer som `create` og `view`, hver etterfulgt av en `function_call_output`. Den andre turen må bruke **den samme samtalen**. En ny samtale får et separat arbeidsområde og kan ikke se filen; dette er ikke varig dokumentlagring. I SDK-kode bruker du **agentens** Responses-endepunkt og en eksplisitt samtale i hver forespørsel. Responses-endepunktet på prosjektnivå kan ikke brukes om hverandre her.

Å lese sjekklisten tilbake som tekst er noe annet enn å returnere en fil som kan lastes ned. For å returnere genererte filer eller bruke en Toolbox trenger **agentidentiteten** også Foundry User på prosjektet; det er ikke nok å gi den bare til utvikleren. Dette laboratoriet trenger ingen av disse funksjonene.

Når du er ferdig, kjører du `azd ai agent delete` i mappen til dette eksemplet. Kontroller målnavnet ved bekreftelsesforespørselen; ikke **slett** det delte prosjektet eller ressursgruppen. I et skript `--no-prompt` trenger også `--force` som eksplisitt samtykke. Se [Bruk Copilot-testmiljøet](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) for gjeldende begrensninger for verktøy, filer, identitet og forhåndsversjonen.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->