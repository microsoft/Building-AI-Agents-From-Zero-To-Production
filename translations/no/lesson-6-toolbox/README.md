# Leksjon 6: Microsoft Toolbox — styrte verktøy for agenter

Av [Leksjon 5](../lesson-5-hosted-agents-production/README.md) kjører den vertsbaserte agenten din i
produksjon med lagrings- og styringsnivået organisasjonen din trenger. Men se tilbake på
agenten fra leksjon 4: hvert verktøy var **hardkodet** i `main.py` — Microsoft Learn MCP-URL-en, vektorlageret for filsøk og så videre. Det fungerer for én agent. Det
skalerer **ikke** til en
organisasjon med dusinvis av agenter og team.

Denne leksjonen introduserer **Microsoft Toolbox**: måten Foundry lar deg definere et kuratert sett med
verktøy **én gang**, administrere dem **sentralt**, og gjøre dem tilgjengelige for enhver agent via ett **felles,
styrt endepunkt**. Den [Toolbox-tjenesten er generelt tilgjengelig](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
enkeltverktøy og klientintegrasjoner kan ha en annen utgivelsesstatus.

## Læringsmål

Når du er ferdig med denne leksjonen, skal du kunne:

- Forklare problemet med verktøyspredning som Toolbox løser.
- Beskrive hvordan du bygger, finner, bruker og styrer Toolbox-verktøy.
- **Bygge** en Toolbox-versjon med Foundry SDK.
- **Bruke** en Toolbox fra en lokal Microsoft Agent Framework-agent via ett MCP-endepunkt.
- Bruke **versjonering** til å levere verktøyendringer uten kodeendringer eller ny utrulling av agenten.
- Ta i bruk **styring**: RBAC, innsetting av legitimasjon og retningslinjer for (ansvarlig kunstig intelligens) .

---

## Forutsetninger

1. Fullført [leksjon 4](../lesson-4-agentdeployment/README.md) og helst
   [leksjon 5](../lesson-5-hosted-agents-production/README.md).
2. Et **Microsoft Foundry** -prosjekt med tillatelse til å opprette og administrere Toolbox-ressurser.
3. **Azure CLI** autentisert: `az login`. Eksemplet ber om token for
   `https://ai.azure.com/.default` med utvikleridentiteten din.
4. **Python 3.12+** med kursavhengighetene installert (`python -m pip install -r requirements.txt`
   fra rotmappen til repositoriet).
5. En modelldistribusjon (for eksempel `gpt-5.1`). I rotmappen `.env`, angi `FOUNDRY_PROJECT_ENDPOINT`
   til prosjektendepunktet ditt og `FOUNDRY_MODEL` til **distribusjonsnavnet**.

---

## 1. Problemet: verktøyspredning

Én agent kan være avhengig av mange verktøy – REST-API-er, MCP-servere, koblinger og flyter – som alle
har sin egen autentiseringsmodell og sitt eget ansvarlige team. Når organisasjonen skalerer:

- Team **implementerer de samme verktøyene på nytt** uavhengig av hverandre.
- **Legitimasjon blir duplisert** på tvers av agenter og repositorier.
- **Styringen blir inkonsekvent** – hver agent håndhever (eller glemmer) retningslinjene på egen hånd.
- Det er **lite innsyn** i hvilke verktøy som finnes, eller hvem som bruker dem.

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

Store virksomheter har allerede infrastrukturen – gatewayer, legitimasjonslagre, retningslinjer og observerbarhet.
Det som manglet, var en utvikleropplevelse som pakker dette inn i noe **gjenbrukbart,
lett å finne og styrt som standard**. Det er Toolbox.

---

## 2. Hva er en Toolbox?

En **Toolbox** er en **administrert Foundry-ressurs**. Du definerer et kuratert verktøysett én gang, administrerer
det sentralt i Foundry og gjør det tilgjengelig via **ett MCP-kompatibelt endepunkt** som enhver
agent kan bruke. Ved kjøring håndterer plattformen **innsetting av legitimasjon, fornyelse av token og
håndheving av virksomhetens retningslinjer**.

Siden en Toolbox er en administrert ressurs, kan du legge til, fjerne eller konfigurere verktøy på nytt **uten å
endre kode i agenten** – agenten kobler seg alltid til det samme endepunktet.

Oversikten over [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beskriver fire måter å arbeide med verktøy på:

| Hovedområde | Hva det muliggjør |
|--------|-----------------|
| **Bygg** | Velg verktøy, konfigurer tilkoblingene deres og publiser en versjon. |
| **Finn** | Bruk verktøysøk for å finne relevante verktøy uten å oppgi alle definisjonene i hver modellforespørsel. |
| **Bruk** | Koble en agent til ett MCP-kompatibelt endepunkt for å finne og kalle verktøy. |
| **Styr** | Administrer tilgang, retningslinjer og versjonsopprykk sentralt. |

Bruksgrensesnittet er **åpent**: alle MCP-kompatible kjøremiljøer eller klienter kan bruke en Toolbox –
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio eller
egendefinert kode.

Toolbox-er deles mellom agenttyper og er ikke forbeholdt vertsbaserte agenter.
En prompteagent som bruker Microsoft Copilot-harnessen **(forhåndsversjon)** kan kalle en Toolbox, men dens egen
instansidentitet trenger rollen **Foundry User** i prosjektet, uavhengig av brukerrollen din.
Tildel denne rollen først etter at agenten finnes; se
[forutsetningene for harnessens identitet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Verktøytyper en Toolbox kan inneholde

Nettsøk · MCP · Azure AI Search · Code Interpreter · Filsøk · OpenAPI · **agent-til-agent
(A2A)** · Fabric IQ · Verktøysøk · Work IQ · Nettleserautomatisering · Ferdighetsreferanser (forhåndsversjon), samt en
**guardrail (RAI) -retningslinje** som brukes på Toolbox-nivå.

> **Tips:** Bruk tydelige, ulike navn og beskrivelser, slik at modellen kan skille mellom lignende verktøy.
> Se [veiledningen for Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> for informasjon om støtte for verktøy, regioner, modeller og klienter.

---

## 3. Bygg en Toolbox

Bruk kursets `azure-ai-projects` pakke, `project.toolboxes.create_version` og en
verktøyklasse som er spesifikk for Toolbox. Følgende eksempel publiserer en versjon som inneholder det skrivebeskyttede
Microsoft Learn-dokumentasjonssøket. **Når du kjører det, skrives det til Foundry-prosjektet ditt**. Hvis du allerede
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

Den offentlige Learn MCP-serveren trenger ingen nedstrømslegitimasjon. For en beskyttet server
konfigurerer du en Foundry- **tilkobling** og viser til dens `project_connection_id`; ikke legg en API-
nøkkel i agenten din. Du kan også administrere Toolbox-er med REST API-et, `azd`, eller Foundry Toolkit.

---

## 4. Bruk en Toolbox fra agenten din

En Toolbox eksponerer et **MCP-endepunkt**. Det finnes to mønstre:

| Rolle | Endepunkt | Når det brukes |
|------|----------|-------------|
| **Toolbox-forbruker** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Koble til agenter. Leverer alltid **standardversjonen**. |
| **Toolbox-utvikler** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test en bestemt versjon før du promoterer den. |

> **Koble agenter til *forbruker-* endepunktet.** Siden det alltid leverer standardversjonen, kan du
> promotere nye versjoner **uten å endre agentkode eller distribuere på nytt**.

### Koble til den lokale agenten

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) bruker `FoundryToolbox`, som leveres av den
forhåndsutgitte `agent-framework-foundry-hosting` pakken. I motsetning til et vertsbasert MCP-verktøy som kalles av modelltjenesten,
kjører denne adapteren i agentprosessen din. Den autentiserer **både** verktøyoppdagelse og verktøykall
og tilordner godkjenningsinnstillingene for hvert Toolbox-verktøy til godkjenningsforespørsler i Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Angi disse variablene i rotmappen din `.env`. Bruk det pålitelige HTTPS-endepunktet til din egen Toolbox:
adapteren sender et Foundry-bærertoken til den URL-en.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Bekreft først.** Bruk en autentisert MCP-klient med det **versjonsspesifikke** endepunktet og
> `tools/list` for å undersøke verktøynavnene. Oppføringen bekrefter oppdagelse, ikke tilgang nedstrøms: test et
> skrivebeskyttet verktøykall før du promoterer versjonen.

### Kjør eksemplet for bruk

Fra rotmappen til repositoriet:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Åpne den lokale DevUI-URL-en som vises for port **8096**. Hvis du blir bedt om det, bruker du DevUI-tokenet som vises i
terminalen; det gjelder bare for denne lokale økten. For eksemplet ovenfor kan du be om «Søk i Microsoft
Learn etter forutsetningene for en Foundry Toolbox.» Gå gjennom verktøynavnet og argumentene før
du godkjenner søket. Hvis oppdagelsen eller kallet gir `401` eller `403`, må du kontrollere hvilken identitet som
får tilgang til Toolbox-en, og separat hvilken tilkobling som får tilgang til den nedstrøms tjenesten.

Slik kontrollerer du eksempelkoblingen **uten Azure**, kjører du `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Det bruker en MCP-server på loopback-adressen og et syntetisk token, ikke et Foundry-prosjekt.

---

## 5. Versjonering: lever verktøyendringer trygt

Versjonering av Toolbox gir deg eksplisitt kontroll over når endringer trer i kraft:

1. **Opprett** en ny Toolbox-versjon med det oppdaterte verktøysettet.
2. **Test** den mot det versjonsspesifikke (utvikler-) endepunktet.
3. **Promoter** den til `default_version` når du er klar.

Alle agenter som er koblet til **forbruker-** endepunktet, tar automatisk i bruk den promoterte versjonen – **uten
kodeendringer eller ny utrulling**. (Den første versjonen du oppretter, promoteres automatisk til standardversjonen.)

Dette er verktøystyringens motstykke til en blå/grønn utrulling: Du validerer en endring isolert,
og bytter deretter standardversjon for alle forbrukere på én gang.

---

## 6. Styring: hvordan Toolbox forbedrer kontrollen

Toolbox er **styrt som standard**. Styringsmekanismene du bør kjenne til:

- **RBAC.** Tildel rollen **Foundry User** på Toolbox-prosjektet til **utvikleren** som
  administrerer versjoner, og, for OAuth-flyter, til hver **sluttbruker** hvis identitet brukes som mellomledd.
  Prompteagenter trenger også rolletildelingen på sin egen instansidentitet. For vertsbaserte agenter
  må du kontrollere autentiseringskravene for kallende identitet og tilkobling, i stedet for å anta
  at utviklertillatelsene dine gjelder under kjøring.
- **Sentraliserte legitimasjonsopplysninger.** Verktøyopplysninger lagres i Foundry- **tilkoblinger**, ikke i agentkoden
  eller `.env` filer. Plattformen setter dem inn og fornyer token under kjøring.
- **Guardrails (RAI-retningslinje).** Knytt en navngitt retningslinje for ansvarlig KI til en Toolbox-versjon via
  `policies.rai_config.rai_policy_name`. Den kjøres på **Toolbox-nivå**, uavhengig av eventuelle
  innholdsfiltre på modellnivå, og kontrollerer inndata og utdata fra verktøy.
- **MCP-godkjenning.** `tools/list` rapporterer retningslinjene for hvert verktøy. Toolbox-endepunktet **blokkerer**
  ikke `tools/call` kall `require_approval="always"`: **agentens kjøremiljø** må sette på pause og vente
  på brukerens avgjørelse før hvert kall. Ikke overstyr adapterens metadatapolicy med en
  generell «aldri krev». Se [Håndhev verktøygodkjenning](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privat nettverk.** Toolbox støtter konfigurasjoner for virtuelle nettverk for virksomheter som
  holder trafikken innenfor nettverket sitt.
- **Innsyn.** Siden verktøyene katalogiseres sentralt, får du endelig en oversikt over hva som
  finnes, og hvem som bruker det.

---

## Praktiske øvelser

1. **Refaktorer leksjon 4.** Agenten i leksjon 4 hardkoder Microsoft Learn MCP-verktøyet. Skisser hvordan du
   ville flyttet verktøyet til en `agent-tools` Toolbox og pekt `main.py` mot Toolbox-forbruker-
   endepunktet. Hva endres i `main.py`? Hva hører ikke lenger hjemme der?
2. **Planlegg en versjonsøkning.** Du må legge til et nettsøksverktøy i en aktiv Toolbox som brukes av fem
   agenter. Beskriv sekvensen opprett → test → promoter, og forklar hvorfor ingen av de fem agentene
   må distribueres på nytt.
3. **Velg autentiseringsidentitetene.** For en vertsbasert agent som kaller et OAuth-basert MCP-verktøy via en
   Toolbox, oppgi hvilke identiteter som trenger rollen **Foundry User** og hvorfor.
4. **Plassering av guardrail.** Forklar forskjellen mellom et innholdsfilter på modellnivå og en
   Toolbox-guardrail, og gi et eksempel på en situasjon der du trenger Toolbox-guardrailen spesielt.

---

## Relatert: ferdigheter

En Toolbox deler **verktøy** (ting en agent kan kalle). En **ferdighet** deler **instruksjoner** (en versjonert kunnskapspakke som agenten følger). [leksjon 14](../lesson-14-memory-and-skills/README.md) (forhåndsversjon) sammenligner de to og viser hvordan du oppretter og versjonerer en ferdighet.

---

## Ressurser

- [Opprett, test og distribuer en Toolbox i Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Verktøykatalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-leverandør (verktøy)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Oversikt over guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Kom i gang med Foundry i VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompteagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompteagenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for vertsbaserte agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasjon av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Forrige:** [Leksjon 5 — hostede agenter i produksjon](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Neste:** [Leksjon 7 — multiagent og A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->