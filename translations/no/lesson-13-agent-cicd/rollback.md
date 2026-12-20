# Rull tilbake en vertsbasert agent

En versjon av en vertsbasert agent er uforanderlig, og versjonsnumre brukes aldri på nytt. En tilbakerulling er derfor en **rutingsendring**: som peker agentens endepunkt til den sist fungerende versjonen. Ingenting bygges eller distribueres på nytt, og den dårlige versjonen forblir tilgjengelig for feilsøking.

> **Status:** kontrollert 10. desember 2026 med azd 1.40.2 og `azure.ai.agents` utvidelse 1.3.1. Deler av veiledningen for vertsbasert agent-CI/CD er merket som **(forhåndsversjon)**, så kommandoer og utdata kan endres. Denne kjøreveiledningen er en del av [Leksjon 13](README.md).

## Før du begynner

Du trenger tre ting:

- Agentens **navn** (det `name` for tjenesten i `azure.yaml`) og **tjenestenavnet** (nøkkelen under `services:`). I leksjonen er de `dev-onboarding` for begge. Kommandoene `azd ai agent` tar tjenestenavnet. azd stopper med `no azure.ai.agent service named '<agent-name>' found in azure.yaml` når du oppgir et agentnavn som er forskjellig fra tjenestenavnet. URL-ene for forespørslene nedenfor bruker agentnavnet.
- Det **sist fungerende versjonsnummeret**. står oppført i jobbsammendraget for den mislykkede kjøringen som `Previous version`. Du kan også finne det i Foundry-portalen.
- azd-miljøet for stadiet du retter, opprettet med `azd env new` eller valgt med `azd env select <environment>`, og påloggingsinformasjonen for prosjektet.

## 1. Lås endepunktet til den fungerende versjonen

Endepunktet betjener den nyeste versjonen med mindre en versjonsvelger angir noe annet. Legg til en velger for tjenesten i `azure.yaml`. Bruk et bokstavelig versjonsnummer, én enkelt regel og 100 prosent av trafikken. azd utvider ikke `${VAR}` referanser i denne blokken.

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

Bruk den. Dette oppretter ikke en ny versjon:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Pipelinerens **Gjenopprett forrige versjon** trinn gjør det samme automatisk når et trinn etter promoteringen mislykkes, og det rapporterer en advarsel. Dette trinnet gjenoppretter bare den forrige versjonen. Det sletter aldri kandidaten.

## 2. Kontroller hva endepunktet betjener

Les velgeren tilbake. Utdataene må vise én regel for den fungerende versjonen, med 100 prosent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bekreft deretter med en faktisk forespørsel. Send én **uten** en økt, fordi en økt som er låst til en versjon, fortsetter å bruke den versjonen mens databehandlingen kjører. Svaret angir versjonen som svarte i `agent_reference.version`:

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

Til slutt kjører du røykprøvene på nytt på samme måte som pipelinen gjør i ([trinn 2 i leksjonen](README.md#step-2-replay-the-smoke-cases)). De sender ingen versjon, så de tester ruten klientene dine bruker.

## 3. Finn ut hvem som fortsatt bruker den dårlige versjonen

- **Nye forespørsler** følger endepunktet, så de når den fungerende versjonen så snart oppdateringen er fullført.
- **Økter som er låst til en versjon** fortsetter å kjøre på den. Etter tidsavbruddet for inaktivitet (15 minutter som standard) fortsetter en slik økt på versjonen som endepunktet peker til.

## 4. Rett problemet permanent

Å låse på nytt er en midlertidig løsning. Når du kjenner årsaken, sender du rettelsen gjennom pipelinen:

1. Tilbakestill eller rett endringen på `main`. Pipelinen distribuerer deretter en **ny** versjon, låser produksjon til den versjonen som er aktiv nå, kjører røykprøver på kandidaten og promoterer den etter godkjenning.
2. Ikke kjør arbeidsflytkjøringen for en eldre commit på nytt. Det første trinnet stopper med vilje når `main` har en nyere commit, slik at en foreldet kjøring aldri kan overskrive en nyere utgivelse.
3. Skriv versjonsnummeret og årsaken i utgivelsesposten (pull-forespørselen eller et problem). En manuell ny låsing lagres ikke i git, fordi pipelinen redigerer `azure.yaml` bare i runnerens kopi.

## Slett en dårlig versjon bare som opprydding

Å slette en versjon er ikke en tilbakerulling, fordi det ikke endrer hva endepunktet betjener. Når endepunktet er trygt låst til en versjon, og versjonen ikke lenger trengs, sletter du bare den versjonen:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Uten `--version`sletter kommandoen hele agenten og alle versjonene dens. `--force` avslutter aktive økter og er nødvendig som samtykke når du kjører med `--no-prompt`.

## Når ruten ikke endres

| Symptom | Sannsynlig årsak | Hva du skal gjøre |
| --- | --- | --- |
| `endpoint update` ber deg bekrefte en endring | azd ber om samtykke til en brytende endring. `--force` hopper over bekreftelsen. | Les meldingen, og oppgi deretter `--force` hvis dette er endringen du ønsker. |
| `endpoint show` viser fortsatt den dårlige versjonen | Regelen ble ikke lagret i `azure.yaml` som azd leste. | Kontroller at du er i agentmappen og at tjenestenavnet stemmer, og oppdater deretter på nytt. |
| Forespørsler kommer fortsatt fra den dårlige versjonen | Klienten bruker en økt som er låst til denne versjonen. | Start en ny økt, eller vent til tidsavbruddet for inaktivitet. |
| `azd ai agent show` mislykkes | Den leser verdier som `azd deploy` skriver til azd-miljøet, og dette miljøet har ingen ennå. | Bruk `azd ai agent endpoint show`. Det fungerer i et nytt miljø. |
| Pipelinen gjenopprettet ikke versjonen | Feilen oppsto før promoteringen, så produksjonen ble aldri flyttet. | Ingenting å gjøre. Kontroller endepunktet for å være sikker. |

## Se også

- [Leksjon 13: Lever agenter med CI/CD](README.md)
- [Administrer vertsbaserte agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promoter vertsbaserte agenter til produksjon med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->