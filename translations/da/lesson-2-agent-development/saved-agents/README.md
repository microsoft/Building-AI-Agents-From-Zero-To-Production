# Kør den samme onboardingopgave med to Foundry-promptkørselsmiljøer

En [gemt promptagent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) har et navn og en version i dit Foundry-projekt. Foundry kører dens instruktioner. Dette adskiller sig fra et DevUI-eksempel fra lektion 2, hvor Python orkestrerer modelkald, og fra [den hostede agent i lektion 4](../../lesson-4-agentdeployment/README.md), hvor Foundry kører **din kode**.

| Prøv dette | Hvad du skal holde øje med |
| --- | --- |
| [Standardpromptkørselsmiljø](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | En agent med versionsstyring besvarer et spørgsmål på en tjekliste. Ingen container, brugerdefineret orkestrering eller harness-værktøjer. |
| [Microsoft Copilot-harness (forhåndsvisning)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Det er stadig en promptagent. Den kan skrive tjeklisten til sit administrerede arbejdsområde og læse den ved næste tur. Ingen Docker-afbildning eller lokalt harness, der skal køres. |

## 1. Opret en standardpromptagent

Installer [requirements-filen i roden](../../../../requirements.txt), log ind med `az login`, og kopiér [`.env.example`](../../../../.env.example) til `.env` i roden af lageret. Angiv `FOUNDRY_PROJECT_ENDPOINT` og `FOUNDRY_MODEL` til dit **projekt** slutpunkt og **implementeringsnavn**. Din identitet skal have **Foundry User** adgang til det pågældende projekt.

Fra roden af lageret:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Se efter `Created onboarding-…, version …` efterfulgt af en tjekliste, der ikke er tom. Scriptet opretter en agent med et unikt navn, starter en samtale, kalder agentens Responses-slutpunkt og sletter samtalen og eksempelagenten ved afslutning. SDK'ets `allow_preview=True` aktiverer **den agentafgrænsede klient**; men det aktiverer ikke Copilot-harness. Dette kald medfører modelbrug. Hvis du afbryder processen, før oprydningen er fuldført, skal du kun slette den udskrevne eksempelagent i Foundry.

## 2. Prøv det administrerede Copilot-harness (offentlige forhåndsvisning)

Brug et **nyt agentnavn**: du kan ikke tilføje eller fjerne harness ved at ændre en eksisterende agentversion under denne forhåndsvisning. Tjek [understøttede områder og modeller](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) først. Implementeringen skal understøtte ræsonnering og værktøjskald; implementeringer med din egen model understøttes ikke. Denne forhåndsvisning har ingen produktions-SLA.

Brug et **eksisterende læringsprojekt** og modelimplementering. Installer [azd og Foundry-udvidelserne](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), log ind med `azd auth login`, og åbn `managed-harness` i en terminal. Aktivér forhåndsvisningen for den pågældende shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Brug i Bash `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Angiv azd-miljøet eksplicit: det er adskilt fra lagerets Python `.env`. Erstat pladsholderne nedenfor med dine eksisterende værdier. Hvis `onboarding-checklist` allerede er i brug, skal du ændre tjenestens `name` i `azure.yaml` til et nyt navn før implementeringen.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kontrollér den publicerede version: dens definition skal have `kind: prompt`, `harness.type: microsoft_copilot_preview`, og kun fillæsning/og fils skrivning aktiveret i harness-værktøjssættet. Eksemplet kræver ikke shell, webadgang, underagenter eller en værktøjsforbindelse.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Se efter filhandlingerne i svarsporet, ikke blot en påstand om, at en fil blev skrevet. I SDK-output er de `function_call` elementer som `create` og `view`, hver efterfulgt af en `function_call_output`. Den anden tur skal bruge den **samme samtale**. En ny samtale får et separat arbejdsområde og kan ikke se filen; dette er ikke varig dokumentlagring. I SDK-kode skal du bruge **agentens** Responses-slutpunkt og en eksplicit samtale ved hver anmodning. Projektets Responses-slutpunkt kan ikke bruges i stedet her.

At læse tjeklisten tilbage som tekst er ikke det samme som at returnere en fil, der kan downloades. Hvis du vil returnere genererede filer eller bruge en Toolbox, skal **agentens identitet** også have Foundry User på projektet; det er ikke nok kun at give udvikleren denne adgang. Dette laboratorie kræver ingen af disse funktioner.

Når du er færdig, skal du køre `azd ai agent delete` i mappen til dette eksempel. Gennemgå målnavnet ved bekræftelsesprompten; **ikke** slette det delte projekt eller ressourcegruppen. I et script `--no-prompt` kræver også `--force` som eksplicit samtykke. Se [Brug Copilot-harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) for aktuelle begrænsninger for værktøjer, filer, identitet og forhåndsvisning.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->