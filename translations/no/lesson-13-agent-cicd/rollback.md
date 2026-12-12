# Rull tilbake en vertsbasert agent

En vertsbasert agentversjon er uforanderlig, og versjonsnumre brukes aldri på nytt. En tilbakerulling er derfor en **endring av rutingen**: peke agentens endepunkt mot den sist fungerende versjonen. Ingenting bygges eller distribueres på nytt, og den dårlige versjonen forblir tilgjengelig for feilsøking.

> **Status:** kontrollert 10. desember 2026 med azd 1.40.2 og `azure.ai.agents` utvidelse 1.3.1. Deler av Learn-veiledningen for CI/CD for vertsbaserte agenter/er merket **(forhåndsversjon)**, så kommandoer og utdata kan endres. Denne fremgangsmåten er en del av [leksjon 13](README.md).

## Før du begynner

Du trenger tre ting:

- Agentens **navn** (den `name` for tjenesten i `azure.yaml`) og **tjenestenavn** (nøkkelen under `services:`). I leksjonen er de `dev-onboarding` for begge. Kommandoene `azd ai agent` bruker tjenestenavnet. azd stopper med `no azure.ai.agent service named '<agent-name>' found in azure.yaml` når du oppgir et agentnavn som er forskjellig fra tjenestenavnet. URL-ene til forespørslene nedenfor bruker agentnavnet.
- Det **sist fungerende versjonsnummeret**. Sammendraget for jobben i den mislykkede kjøringen viser det som `Previous version`. Du kan også lese det i Foundry-portalen.
- azd-miljøet for fasen du retter, opprettet med `azd env new` eller valgt med `azd env select <environment>`, samt påloggingsinformasjon for prosjektet.

## 1. Fest endepunktet til den fungerende versjonen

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

Bruk endringen. Dette oppretter ikke en ny versjon:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Pipeline-trinnet **Sett tilbake forrige versjon** gjør det samme automatisk hvis et trinn etter promoteringen mislykkes, og viser en advarsel. Dette trinnet gjenoppretter bare den forrige versjonen. Det sletter aldri kandidatversjonen.

## 2. Kontroller hva endepunktet betjener

Les velgeren tilbake. Utdataene må vise én regel for den fungerende versjonen, med 100 prosent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bekreft deretter med en faktisk forespørsel. Send én **uten** en økt, fordi en økt som er festet til en versjon, fortsetter å bruke den versjonen så lenge beregningsressursene kjører. Svaret angir versjonen som svarte, i `agent_reference.version`:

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

Til slutt kjører du røyketestene på nytt på samme måte som pipelinen ([trinn 2 i leksjonen](README.md#step-2-replay-the-smoke-cases)). De sender ikke med noen versjon, så de tester ruten klientene dine bruker.

## 3. Forstå hvem som fortsatt bruker den dårlige versjonen

- **Nye forespørsler** følger endepunktet, så de når den fungerende versjonen så snart oppdateringen er fullført.
- **Økter som er festet til en versjon** fortsetter å kjøre på den. Etter tidsavbruddet for inaktivitet (15 minutter som standard) fortsetter en slik økt på versjonen som endepunktet peker på.

## 4. Rett problemet permanent

Å feste på nytt er en midlertidig løsning. Når du vet årsaken, leverer du rettelsen gjennom pipelinen:

1. Tilbakestill eller rett opp endringen på `main`. Pipelinen distribuerer deretter en **ny** versjon, fester produksjon til den versjonen som er aktiv nå, kjører røyketester av kandidaten og promoterer den etter godkjenning.
2. Ikke kjør arbeidsflytkjøringen for en eldre commit på nytt. Det første trinnet stopper med hensikt når `main` har en nyere commit, slik at en utdatert kjøring aldri kan overskrive en nyere utgivelse.
3. Skriv versjonsnummeret og årsaken i utgivelsesloggen (pull-forespørselen eller en sak). En manuell ny festing lagres ikke i git, fordi pipelinen redigerer `azure.yaml` bare i runnerens kopi.

## Slett en dårlig versjon bare som opprydding

Å slette en versjon er ikke en tilbakerulling, fordi det ikke endrer hva endepunktet betjener. Når endepunktet er trygt festet til riktig versjon og versjonen ikke lenger trengs, sletter du bare den versjonen:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Uten `--version`sletter kommandoen hele agenten og alle versjonene dens. `--force` avslutter aktive økter og kreves som samtykke når du kjører med `--no-prompt`.

## Når rutingen ikke endres

| Symptom | Sannsynlig årsak | Hva du skal gjøre |
| --- | --- | --- |
| `endpoint update` ber deg bekrefte en endring | azd ber om samtykke til en inkompatibel endring. `--force` hopper over bekreftelsen. | Les meldingen, og angi deretter `--force` hvis endringen er den du har tenkt å gjøre. |
| `endpoint show` viser fortsatt den dårlige versjonen | Regelen ble ikke lagret i `azure.yaml` som azd leste. | Kontroller at du er i agentmappen og at tjenestenavnet stemmer, og oppdater deretter på nytt. |
| Forespørsler kommer fortsatt fra den dårlige versjonen | Kalleren bruker en økt som er festet til den versjonen. | Start en ny økt, eller vent til tidsavbruddet for inaktivitet. |
| `azd ai agent show` mislykkes | Den leser verdier som `azd deploy` skriver til azd-miljøet, og dette miljøet har ingen ennå. | Bruk `azd ai agent endpoint show`. Det fungerer i et nytt miljø. |
| Pipelinen gjenopprettet ikke versjonen | Feilen oppsto før promoteringen, så produksjonen ble aldri flyttet. | Du trenger ikke å gjøre noe. Kontroller endepunktet for å være sikker. |

## Se også

- [Leksjon 13: Lever agenter med CI/CD](README.md)
- [Administrer vertsbaserte agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promoter vertsbaserte agenter til produksjon med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->