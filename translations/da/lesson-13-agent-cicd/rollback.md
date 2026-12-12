# Rul en hostet agent tilbage

En hostet agentversion er uforanderlig, og versionsnumre genbruges aldrig. En tilbagerulning er derfor en **routingændring**: peg agentens endpoint på den seneste velfungerende version. Intet genopbygges eller genudrulles, og den fejlbehæftede version forbliver tilgængelig til diagnosticering.

> **Status:** kontrolleret 10. december 2026 med azd 1.40.2 og `azure.ai.agents` udvidelsen 1.3.1. Dele af Learn-vejledningen om CI/CD for hostede agenter er markeret som **(forhåndsvisning)**, så kommandoer og output kan ændre sig. Denne vejledning er en del af [Lektion 13](README.md).

## Før du går i gang

Du skal bruge tre ting:

- Agentens **agentnavn** (navnet på `name` tjenesten i `azure.yaml`) og **tjenestenavnet** (nøglen under `services:`). I lektionen er de `dev-onboarding` for begge. Kommandoerne `azd ai agent` bruger tjenestenavnet. azd stopper med `no azure.ai.agent service named '<agent-name>' found in azure.yaml` hvis du angiver et agentnavn, der er forskelligt fra tjenestenavnet. Anmodnings-URL'erne nedenfor bruger agentnavnet.
- Det **seneste velfungerende versionsnummer**. er angivet i joboversigten for den fejlbehæftede kørsel som `Previous version`. Du kan også finde det i Foundry-portalen.
- azd-miljøet for det trin, du retter, oprettet med `azd env new` eller valgt med `azd env select <environment>`, samt indloggede legitimationsoplysninger til projektet.

## 1. Fastgør endpointet til den velfungerende version

Endpointet betjener den nyeste version, medmindre en versionsvælger angiver andet. Føj en vælger til tjenesten i `azure.yaml`. Brug et bogstaveligt versionsnummer, en enkelt regel og 100 procent af trafikken. azd udvider ikke `${VAR}` referencer i denne blok.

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

Anvend ændringen. Dette opretter ikke en ny version:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Pipelinens **Gendan den forrige version** trin gør automatisk det samme, hvis et trin efter promoveringen mislykkes, og viser en advarsel. Dette trin gendanner kun den forrige version. Det sletter aldrig kandidaten.

## 2. Kontrollér, hvilken version endpointet betjener

Læs vælgeren tilbage. Outputtet skal vise én regel for den velfungerende version med 100 procent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bekræft det derefter med en faktisk anmodning. Send én **uden** en session, fordi en session, der er fastgjort til en version, forbliver på den version, mens dens beregningsressourcer kører. Svaret angiver den version, der besvarede anmodningen, i `agent_reference.version`:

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

Afspil til sidst smoke-testene på samme måde, som pipelinen gør ([Lektionens trin 2](README.md#step-2-replay-the-smoke-cases)). De angiver ingen version, så de tester den rute, dine klienter bruger.

## 3. Forstå, hvem der stadig bruger den fejlbehæftede version

- **Nye anmodninger** følger endpointet, så de når frem til den velfungerende version, så snart opdateringen lykkes.
- **Sessioner, der er fastgjort til en version** fortsætter med at køre på den. Når timeouten for inaktivitet (15 minutter som standard) er gået, genoptages sessionen med den version, endpointet peger på.

## 4. Ret det permanent

En ny fastgørelse er en midlertidig løsning. Når du kender årsagen, skal du levere rettelsen gennem pipelinen:

1. Rul ændringen tilbage, eller ret den på `main`. Pipelinen udruller derefter en **ny** version, fastgør produktionen til den version, der aktuelt er live, udfører smoke-tests af kandidaten og promoverer den efter godkendelse.
2. Kør ikke workflowkørslen for en ældre commit igen. Dens første trin stopper med vilje, når `main` der findes en nyere commit, så en forældet kørsel aldrig kan overskrive en nyere udgivelse.
3. Skriv versionsnummeret og årsagen i udgivelsesregistreringen (pull requesten eller et issue). En manuel fastgørelse gemmes ikke i git, fordi pipelinen kun redigerer `azure.yaml` i runnerens kopi.

## Slet kun en fejlbehæftet version som oprydning

Sletning af en version er ikke en tilbagerulning, fordi det ikke ændrer, hvilken version endpointet betjener. Når endpointet er fastgjort sikkert, og versionen ikke længere er nødvendig, skal du kun slette den pågældende version:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Uden `--version`sletter kommandoen hele agenten og alle dens versioner. `--force` afslutter aktive sessioner og er påkrævet som samtykke, når du kører med `--no-prompt`.

## Når ruten ikke ændres

| Symptom | Sandsynlig årsag | Hvad du skal gøre |
| --- | --- | --- |
| `endpoint update` beder dig om at bekræfte en ændring | azd beder om samtykke til en ikke-bagudkompatibel ændring. `--force` springer bekræftelsen over. | Læs meddelelsen, og angiv derefter `--force` hvis ændringen er den, du ønsker. |
| `endpoint show` viser stadig den fejlbehæftede version | Reglen blev ikke gemt i den `azure.yaml` som azd læste. | Kontrollér, at du er i agentmappen, og at tjenestenavnet stemmer. Opdatér derefter igen. |
| Anmodninger kommer stadig fra den fejlbehæftede version | Kaldet bruger en session, der er fastgjort til den version. | Start en ny session, eller vent, til timeouten for inaktivitet udløber. |
| `azd ai agent show` mislykkes | Den læser værdier, som `azd deploy` skriver til azd-miljøet, og dette miljø indeholder endnu ingen værdier. | Brug `azd ai agent endpoint show`. Det fungerer i et nyt miljø. |
| Pipelinen gendannede ikke versionen | Fejlen opstod før promoveringen, så produktionen blev aldrig flyttet. | Du behøver ikke gøre noget. Kontrollér endpointet for en sikkerheds skyld. |

## Se også

- [Lektion 13: Udrul agenter med CI/CD](README.md)
- [Administrer hostede agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promovér hostede agenter til produktion med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->