# Leksjon 6: Microsoft Toolbox – styrte verktøy for agenter

Av [Leksjon 5](../lesson-5-hosted-agents-production/README.md) kjører den vertsbaserte agenten din
i produksjon med lagrings- og styringsoppsettet organisasjonen din trenger. Men se tilbake på
Leksjon 4-agenten: hvert verktøy var **hardkodet** i `main.py` – Microsoft Learn MCP-URL-en,
vektorlageret for filsøk og så videre. Det fungerer for én agent. Det **skalerer ikke** til en
organisasjon med dusinvis av agenter og team.

Denne leksjonen introduserer **Microsoft Toolbox**: måten Foundry lar deg definere et kuratert sett med
verktøy **én gang**, administrere dem **sentralt**, og gjøre dem tilgjengelige for enhver agent via ett **felles,
styrt endepunkt**. Tjenesten [Toolbox er generelt tilgjengelig](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
enkeltverktøy og klientintegrasjoner kan ha en annen utgivelsesstatus.

## Læringsmål

Når du er ferdig med denne leksjonen, skal du kunne:

- Forklare problemet med verktøyspredning som Toolbox løser.
- Beskrive hvordan du bygger, finner, bruker og styrer Toolbox-verktøy.
- **Bygge** en Toolbox-versjon med Foundry SDK.
- **Bruke** en Toolbox fra en lokal Microsoft Agent Framework-agent via ett MCP-endepunkt.
- Bruke **versjonering** til å ta i bruk verktøyendringer uten kodeendringer eller ny distribusjon av agenten.
- Ta i bruk **styring**: RBAC, innsetting av legitimasjon og retningslinjer for guardrails (RAI) policyer.

---

## Forutsetninger

1. Gjennomført [Leksjon 4](../lesson-4-agentdeployment/README.md) og helst
   [Leksjon 5](../lesson-5-hosted-agents-production/README.md).
2. Et **Microsoft Foundry** prosjekt der du har tillatelse til å opprette og administrere Toolbox-ressurser.
3. **Azure CLI** autentisert: `az login`. Eksemplet ber om token for
   `https://ai.azure.com/.default` med utvikleridentiteten din.
4. **Python 3.12+** med kursavhengighetene installert (`python -m pip install -r requirements.txt`
   fra rotmappen til repositoriet).
5. En modelldistribusjon (for eksempel `gpt-5.1`). I roten `.env`, angi `FOUNDRY_PROJECT_ENDPOINT`
   til prosjektets endepunkt og `FOUNDRY_MODEL` til **distribusjonsnavnet**.

---

## 1. Problemet: verktøyspredning

En enkelt agent kan være avhengig av mange verktøy – REST API-er, MCP-servere, koblinger og flyter – som alle
har sin egen autentiseringsmodell og sitt eget ansvarlige team. Når du skalerer på tvers av en organisasjon:

- Team **implementerer de samme verktøyene på nytt** uavhengig av hverandre.
- **Legitimasjon blir duplisert** på tvers av agenter og repositorier.
- **Styringen blir inkonsekvent** – hver agent håndhever (eller glemmer) retningslinjer på egen hånd.
- Det er **lite oversikt** over hvilke verktøy som finnes, eller hvem som bruker dem.

Utviklere blir stående fast – ikke fordi modellene mangler kapasitet, men fordi **verktøyintegrasjon blir
flaskehalsen**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Virksomheter har allerede infrastrukturen – gatewayer, legitimasjonsarkiver, retningslinjer og observerbarhet.
Det som manglet, var en utvikleropplevelse som pakker dette inn i noe **gjenbrukbart,
som er lett å finne, og som er styrt som standard**. Det er Toolbox.

---

## 2. Hva er en Toolbox?

En **Toolbox** er en **administrert Foundry-ressurs**. Du definerer et kuratert sett med verktøy én gang, administrerer
dem sentralt i Foundry og gjør dem tilgjengelige via **ett MCP-kompatibelt endepunkt** som enhver
agent kan bruke. Under kjøring håndterer plattformen **innsetting av legitimasjon, tokenoppdatering og
håndheving av virksomhetspolicyer**.

Fordi en Toolbox er en administrert ressurs, kan du legge til, fjerne eller konfigurere verktøy på nytt **uten å
endre kode i agenten** – agenten kobler seg alltid til det samme endepunktet.

Oversikten over [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beskriver fire måter å arbeide med verktøy på:

| Søyle | Hva den muliggjør |
|--------|-----------------|
| **Bygg** | Velg verktøy, konfigurer tilkoblingene deres og publiser en versjon. |
| **Finn** | Bruk verktøysøk til å finne relevante verktøy uten å liste opp hver definisjon i hver modellforespørsel. |
| **Bruk** | Koble en agent til ett MCP-kompatibelt endepunkt for å finne og kalle verktøy. |
| **Styr** | Administrer tilgang, policyer og versjonsopprykk sentralt. |

Bruksgrensesnittet er **åpent**: alle MCP-kompatible kjøremiljøer eller klienter kan bruke en Toolbox –
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio eller
egendefinert kode.

Toolbox-er deles på tvers av agenttyper og er ikke forbeholdt vertsbaserte agenter.
En prompt-agent som bruker Microsoft Copilot-harnessen **(forhåndsversjon)** kan kalle en Toolbox, men dens egen
instansidentitet må ha rollen **Foundry User** i prosjektet, separat fra brukerrollen din.
Tildel rollen først etter at agenten finnes; se
[forutsetningene for harness-identitet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Verktøytyper en Toolbox kan inneholde

Nettsøk · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-til-agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill-referanser (forhåndsversjon), samt en
**Guardrail (RAI) policy** som brukes på Toolbox-laget.

> **Tips:** Bruk tydelige navn og beskrivelser, slik at modellen kan skille mellom lignende verktøy.
> Se [Toolbox-veiledningen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> for informasjon om støtte per verktøy, region, modell og klient.

---

## 3. Bygg en Toolbox

Bruk kursets `azure-ai-projects` pakke, `project.toolboxes.create_version` og en
verktøyklasse som er spesifikk for Toolbox. Eksemplet nedenfor publiserer en versjon som inneholder det skrivebeskyttede
søket i Microsoft Learn-dokumentasjonen. **Når du kjører dette, skrives det til Foundry-prosjektet ditt**. Hvis du allerede
har en Toolbox, kan du hoppe over dette trinnet og bruke forbrukerendepunktet dens.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Den offentlige Learn MCP-serveren trenger ikke legitimasjon for videre tilkobling. For en beskyttet server må du
konfigurere en Foundry **tilkobling** og referere til dens `project_connection_id`; ikke legg en API
nøkkel i agenten. Du kan også administrere Toolbox-er med REST API-et, `azd`, eller Foundry Toolkit.

---

## 4. Bruk en Toolbox fra agenten din

En Toolbox eksponerer et **MCP-endepunkt**. Det finnes to mønstre:

| Rolle | Endepunkt | Når det brukes |
|------|----------|-------------|
| **Toolbox-forbruker** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Koble til agenter. Betjener alltid **standardversjonen**. |
| **Toolbox-utvikler** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test en bestemt versjon før du setter den i drift. |

> **Koble agenter til *forbruker-* endepunktet.** Siden det alltid betjener standardversjonen, kan du
> sette nye versjoner i drift **uten å endre agentkoden eller distribuere på nytt**.

### Koble til den lokale agenten

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) bruker `FoundryToolbox`, som leveres av
forhåndsutgivelses- `agent-framework-foundry-hosting` pakken. I motsetning til et vertsbasert MCP-verktøy som kalles av modellens tjeneste,
kjører denne adapteren i agentprosessen din. Den autentiserer **både** verktøyoppdagelse og verktøykall
og oversetter godkjenningsinnstillingene for hvert enkelt verktøy i Toolbox til godkjenningsforespørsler i Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Angi disse variablene i roten `.env`. Bruk det pålitelige HTTPS-endepunktet til din egen Toolbox:
adapteren sender et Foundry-bærertoken til denne URL-en.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Bekreft først.** Bruk en autentisert MCP-klient med det **versjonsspesifikke** endepunktet og
> `tools/list` for å undersøke verktøynavnene. At verktøyene listes opp, bekrefter at de kan oppdages, ikke at de er tilgjengelige videre: test et
> skrivebeskyttet verktøykall før du setter versjonen i drift.

### Kjør eksemplet for bruk

Fra rotmappen til repositoriet:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Åpne den lokale DevUI-URL-en som vises for port **8096**. Hvis du blir bedt om det, bruker du DevUI-tokenet som vises i
terminalen; det gjelder bare for denne lokale økten. For eksemplet ovenfor kan du spørre «Søk i Microsoft
Learn etter forutsetningene for en Foundry Toolbox.» Kontroller verktøynavnet og argumentene før
du godkjenner søket. Hvis oppdagelsen eller kallet returnerer `401` eller `403`, må du undersøke hvilken identitet som
har tilgang til Toolbox, og separat hvilken tilkobling som har tilgang til tjenesten den kobler videre til.

For å kontrollere hvordan eksemplet er satt opp **uten Azure**, kjører du `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Det bruker en MCP-server på loopback-adressen og et syntetisk token, ikke et Foundry-prosjekt.

---

## 5. Versjonering: ta i bruk verktøyendringer på en trygg måte

Versjonering av Toolbox gir deg eksplisitt kontroll over når endringer trer i kraft:

1. **Opprett** en ny Toolbox-versjon med det oppdaterte verktøysettet.
2. **Test** den mot det versjonsspesifikke (utvikler-) endepunktet.
3. **Sett** den i `default_version` produksjon når du er klar.

Hver agent som peker på **forbruker-** endepunktet, tar automatisk i bruk den versjonen som er satt i drift – **uten
kodeendringer eller ny distribusjon**. (Den første versjonen du oppretter, blir automatisk satt som standard.)

Dette tilsvarer en blå/grønn utrulling for verktøystyring: Du validerer en endring isolert,
og bytter deretter standardversjonen for alle forbrukere samtidig.

---

## 6. Styring: hvordan Toolbox forbedrer kontrollen

Toolbox er **styrt som standard**. Styringsmekanismene du bør kjenne til:

- **RBAC.** Tildel rollen **Foundry User** på Toolbox-prosjektet til **utvikleren** som
  administrerer versjoner, og ved OAuth-flyter til hver **sluttbruker** hvis identitet videresendes.
  Prompt-agenter trenger også denne rolletildelingen på sin egen instansidentitet. For vertsbaserte agenter
  må du kontrollere autentiseringskravene for den kallende identiteten og tilkoblingen, i stedet for å anta at
  utviklertillatelsene dine gjelder under kjøring.
- **Sentraliserte legitimasjonsopplysninger.** Legitimasjon for verktøy lagres i Foundry- **tilkoblinger**, ikke i agentkoden
  eller `.env` filer. Plattformen setter dem inn og oppdaterer tokenene under kjøring.
- **Guardrails (RAI-policy).** Knytt en navngitt policy for ansvarlig KI til en Toolbox-versjon via
  `policies.rai_config.rai_policy_name`. Den kjøres på **Toolbox-laget**, uavhengig av ethvert
  innholdsfilter på modellnivå, og kontrollerer inndata og utdata fra verktøyene.
- **MCP-godkjenning.** `tools/list` rapporterer policyen for hvert enkelt verktøy. Toolbox-endepunktet **gjør ikke**
  blokkering `tools/call` for `require_approval="always"`: agentens **kjøremiljø** må sette på pause og vente
  på brukerens avgjørelse før hvert kall. Ikke overstyr adapterens metadatapolicy med en
  generell innstilling om «aldri krev godkjenning». Se [Håndhev godkjenning av verktøy](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privat nettverk.** Toolbox støtter konfigurasjoner for virtuelle nettverk for virksomheter som
  holder trafikken innenfor sitt eget nettverk.
- **Synlighet.** Fordi verktøy katalogiseres sentralt, får du endelig en oversikt over hva som
  finnes, og hvem som bruker det.

---

## Praktiske øvelser

1. **Refaktorer leksjon 4.** Agenten i leksjon 4 hardkoder Microsoft Learn MCP-verktøyet. Skisser hvordan du
   ville flyttet verktøyet inn i en `agent-tools` Toolbox og latt `main.py` peke på Toolbox-forbrukerens
   endepunkt. Hva endres i `main.py`? Hva trenger ikke lenger å være der?
2. **Planlegg en versjonsoppdatering.** Du må legge til et nettsøkeverktøy i en aktiv Toolbox som brukes av fem
   agenter. Beskriv sekvensen opprett → test → sett i drift, og forklar hvorfor ingen av de fem agentene
   trenger å distribueres på nytt.
3. **Velg autentiseringsidentitetene.** For en vertsbasert agent som kaller et OAuth-basert MCP-verktøy via en
   Toolbox, oppgi hvilke identiteter som må ha rollen **Foundry User** og hvorfor.
4. **Plassering av guardrail.** Forklar forskjellen mellom et innholdsfilter på modellnivå og en
   guardrail for Toolbox, og gi ett eksempel på en situasjon der du spesifikt trenger guardrail for Toolbox.

---

## Relatert: ferdigheter

En Toolbox deler **verktøy** (ting en agent kan kalle). En **ferdighet** deler **instruksjoner** (en versjonert pakke med kunnskap agenten følger). [leksjon 14](../lesson-14-memory-and-skills/README.md) (forhåndsversjon) sammenligner de to og viser hvordan du oppretter og versjonerer en ferdighet.

---

## Ressurser

- [Opprett, test og distribuer en Toolbox i Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Verktøykatalog – Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework – Microsoft Foundry-leverandør (verktøy)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Oversikt over guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Kom i gang med Foundry i VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for vertsbaserte agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med egendefinert motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasjon av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Forrige:** [Leksjon 5 — Produksjonsvertsbaserte agenter](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Neste:** [Leksjon 7 — Multiagenter og A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->