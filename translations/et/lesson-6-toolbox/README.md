# Õppetund 6: Microsoft Toolbox — hallatud tööriistad agentidele

Õppetunni [5](../lesson-5-hosted-agents-production/README.md) lõpuks töötab teie hostitud agent
tootmiskeskkonnas teie organisatsiooni vajadustele vastava salvestus- ja halduskorraldusega. Ent vaadake tagasi
4. õppetunni agendile: iga tööriist oli **jäigalt kodeeritud** faili `main.py` — Microsoft Learni MCP URL,
failiotsingu vektorihoidla ja nii edasi. See toimib ühe agendi puhul, kuid **ei** skaleeru
organisatsioonile, kus on kümneid agente ja meeskondi.

See õppetund tutvustab **Microsoft Toolboxi**: Foundry võimalust määratleda hoolikalt valitud
tööriistade kogum **üks kord**, hallata neid **keskselt**, ja teha need mis tahes agendile kättesaadavaks **ühe
hallatud lõpp-punkti kaudu**.

## Õpieesmärgid

Selle õppetunni lõpuks oskate:

- Selgitada tööriistade vohamise probleemi, mida Toolbox lahendab.
- Kirjeldada **Buildi** ja **Consume'i** põhisambaid ning tööriistatüüpe, mida toolbox võib sisaldada.
- **Luua** Foundry SDK abil toolboxi versiooni.
- **Kasutada** toolboxi Microsoft Agent Frameworki hostitud agendist ühe MCP lõpp-punkti kaudu.
- Kasutada **versioonihaldust** tööriistamuudatuste väljalaskmiseks ilma agendi koodi muutmata või agenti uuesti juurutamata.
- Rakendada **haldust**: RBAC-i, identimisteabe sisestamist ja kaitsepiire ehk (RAI) poliitikaid.

---

## Eeldused

1. Läbitud on [4. õppetund](../lesson-4-agentdeployment/README.md) ja võimaluse korral ka
   [5. õppetund](../lesson-5-hosted-agents-production/README.md).
2. Teil on **Microsoft Foundry** projekt, milles on õigus toolboxi ressursse luua ja hallata.
3. **Azure CLI** on autenditud: `az login`. Foundry toolboxi API-d nõuavad
   `https://ai.azure.com/.default` turbeloa ulatust (näidatud allolevas koodis).
4. **Python 3.12+** või uuem koos installitud kursuse sõltuvustega (`pip install -r ../requirements.txt`).
5. Kehtiv, kasutuselt kõrvaldamata mudeli juurutus (näiteks `gpt-5.1`). Vältige kasutuselt kõrvaldatud GPT-4o / GPT-4.1 mudeleid.

---

## 1. Probleem: tööriistade vohamine

Üks agent võib sõltuda paljudest tööriistadest — REST API-dest, MCP-serveritest, konnektoritest ja voogudest —, millest igaühel
on oma autentimismudel ja vastutav meeskond. Kasutuse laiendamisel üle organisatsiooni:

- Meeskonnad **rakendavad samu tööriistu uuesti** üksteisest sõltumatult.
- **Identimisteavet dubleeritakse** agentide ja repositooriumide vahel.
- **Haldus muutub ebaühtlaseks** — iga agent rakendab (või unustab) poliitikaid omal käel.
- Puudub **piisav ülevaade** olemasolevatest tööriistadest ja nende kasutajatest.

Arendajate töö takerdub — mitte mudelite võimekuse puudumise tõttu, vaid seetõttu, et **tööriistade lõimimine muutub
pudelikaelaks**.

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

Ettevõtetel on taristu juba olemas — lüüsid, identimisteabe hoidlad, poliitikad ja jälgitavus.
Puudu oli arenduskogemusest, mis koondaks selle kõigile **korduskasutatavaks,
leitavaks ja vaikimisi hallatavaks lahenduseks**. See ongi Toolbox.

---

## 2. Mis on Toolbox

Üks **toolbox** on **hallatud Foundry ressurss**. Määratlete hoolikalt valitud tööriistade kogumi üks kord, haldate
seda keskselt Foundrys ja teete selle kättesaadavaks **ühe MCP-ga ühilduva lõpp-punkti kaudu** , mida saab kasutada
iga agent. Käitusajal hoolitseb platvorm **identimisteabe sisestamise, turbeloa värskendamise ja
ettevõtte poliitikate jõustamise eest**.

Kuna toolbox on hallatud ressurss, saate tööriistu lisada, eemaldada või ümber seadistada **ilma
agendi koodi muutmata** — agent ühendub alati sama lõpp-punktiga.

Toolbox katab tööriistade elutsükli nelja põhisamba abil; **Build** ja **Consume** on saadaval
juba praegu:

| Põhisammas | Olek | Mida see võimaldab |
|--------|--------|-----------------|
| **Build** | Saadaval praegu | Valida tööriistu, seadistada autentimist keskselt ja avaldada korduskasutatav toolbox, mida iga meeskond saab kasutada. |
| **Consume** | Saadaval praegu | Ühendada mis tahes agent ühe MCP-ga ühilduva lõpp-punktiga, et dünaamiliselt avastada ja käivitada kõik toolboxi tööriistad. |

Kasutusliides on **avatud**: toolboxi saab kasutada iga MCP-ga ühilduv käituskeskkond või klient —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio või
kohandatud kood.

### Tööriistatüübid, mida toolbox võib sisaldada

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · oskuste viited ning
**kaitsepiirde (RAI) poliitika** mida rakendatakse toolboxi kihis.

> **Nõuanne:** Lisage `description` igale **tööriistale** et mudel saaks õige valida. Toolbox
> lubab kõige rohkem **ühe nimetu tööriista iga tüübi kohta** — andke sama tüüpi igale täiendavale eksemplarile
> unikaalne `name`, vastasel juhul saate `invalid_payload` veateate.

---

## 3. Toolboxi loomine

Toolboxe hallatakse Foundry SDK-de (Python/.NET/JavaScript), REST API, `azd`ja
**Microsoft Foundry Toolkit for VS Code'i abil**. Siin on Pythoni (`azure-ai-projects`) kasutusmuster:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Pange tähele, mida te **ei** tee: agendis pole saladusi. Identimisteavet hoitakse Foundry
**ühenduses** (`project_connection_id`) ja platvorm sisestab selle väljakutse ajal.

> **Eelversiooni märkus.** Toolboxi **haldamine** (loomine/versioonide värskendamine) on eelversiooni funktsioon.
> Eespool näidatud `project.toolboxes.*` toimingud on saadaval SDK eelversiooni järkudes, REST API-s `azd`,
> ja tööriistas **Foundry Toolkit for VS Code** — need **ei** sisaldu mujal selles kursuses kasutatavas fikseeritud versiooniga `azure-ai-projects` paketis
> . Käsitlege ülaltoodud koodilõiku Buildi etapi näidisena;
> graafilise liidese kaudu loomiseks kasutage **Foundry portaali** või **Foundry Toolkiti**. Allolev
> **Consume'i** etapp töötab juba praegu kursuse fikseeritud versiooniga SDK-ga.

---

## 4. Toolboxi kasutamine agendist

Toolbox teeb kättesaadavaks **MCP lõpp-punkti**. Selleks on kaks kasutusmustrit:

| Roll | Lõpp-punkt | Millal kasutada |
|------|----------|-------------|
| **Toolboxi kasutaja** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agentide ühendamiseks. Pakub alati **vaikeversiooni**. |
| **Toolboxi arendaja** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Konkreetse versiooni testimiseks enne selle vaikimisi versiooniks määramist. |

> **Ühendage agendid *kasutaja* lõpp-punktiga.** Kuna see pakub alati vaikeversiooni, saate
> määrata uusi vaikeversioone **agendi koodi muutmata või seda uuesti juurutamata**.

### Lõimimine Microsoft Agent Frameworki hostitud agendiga

Tuletage meelde, et 4. õppetunni agent lisas ühe jäigalt kodeeritud MCP-tööriista abil `client.get_mcp_tool(...)`.
Toolboxi puhul suunate selle asemel **ühe** `MCPStreamableHTTPTool` toolboxi lõpp-punkti poole — ja agent
saab **kõik** toolboxi tööriistad, mida hallatakse keskselt:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

Vastav `.env` (märkus: kasutage **kehtivat** mudelit, näiteks `gpt-5.1`, **mitte** kasutuselt kõrvaldatud mudelit
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Kontrollige esmalt.** Enne täieliku agendi ühendamist ühendage MCP-kliendi SDK (`pip install mcp`) järgmisega:
> toolboxi **versioonipõhine** lõpp-punkt ning loetlege tööriistad, et kontrollida nende ootuspärast laadimist.

### Kasutusnäite käivitamine

Selle õppetunniga on kaasas käivitatav kasutusnäide [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). See kasutab
sama `FoundryChatClient.get_mcp_tool(...)` mustrit, mida õppisite 2. õppetunnis, kuid suunab ühe
MCP-tööriista teie **toolboxi** lõpp-punkti poole — nii saab agent kõik toolboxi hallatud tööriistad:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Avage kuvatud `http://localhost:8096` URL ja esitage küsimus, mis kasutab üht teie
toolboxi tööriista. Lisage või uuendage toolboxis tööriista ja küsige uuesti — **seda koodi
muutmata** —, et näha keskset haldust ja versioonihaldust töös.

---

## 5. Versioonihaldus: tööriistamuudatuste turvaline väljalaskmine

Toolboxi versioonihaldus annab teile selge kontrolli selle üle, millal muudatused jõustuvad:

1. **Looge** uuendatud tööriistakomplektiga uus toolboxi versioon.
2. **Testige** seda versioonipõhise (arendaja) lõpp-punkti kaudu.
3. **Määrake** see väärtuseks `default_version` , kui olete valmis.

Iga **kasutaja** lõpp-punktile suunatud agent võtab uue vaikeversiooni automaatselt kasutusele — **koodi
ei muudeta ega juurutata uuesti**. (Esimene loodud versioon määratakse automaatselt vaikeversiooniks.)

See on tööriistahalduse vaste blue/green-juurutusele: valideerite muudatuse eraldi
ja seejärel vahetate vaikeversiooni kõigi kasutajate jaoks korraga.

---

## 6. Haldus: kuidas Toolbox parandab kontrolli

Toolbox on **vaikimisi hallatud**. Olulised haldusvõimalused:

- **RBAC.** Andke projektis roll **Foundry User** igale identiteedile: **arendajale** kes
  haldab toolboxi versioone, **agendi hallatud identiteedile** (hostitud agentide puhul, mis kutsuvad tööriistu välja
  käitusajal), ning OAuthi voogude puhul **lõppkasutajale** kelle identiteeti vahendatakse.
- **Tsentraliseeritud identimisteave.** Tööriistade identimisteavet hoitakse Foundry **ühendustes**, mitte agendi koodis
  ega `.env` failides. Platvorm sisestab selle ja värskendab käitusajal turbelubasid.
- **Kaitsepiirded (RAI poliitika).** Lisage nimega vastutustundliku tehisintellekti poliitika toolboxi versioonile järgmise kaudu:
  `policies.rai_config.rai_policy_name`. See töötab **toolboxi kihis**, sõltumata mis tahes
  mudelitaseme sisufiltrist ning kontrollib tööriistade sisendeid ja väljundeid.
- **MCP kinnitamine.** Iga tööriista `require_approval` määrab, kas MCP-tööriista väljakutse vajab kinnitust —
  sama kinnitusvoo põhimõte, mida nägite [5. õppetunni jaotises 7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Privaatvõrk.** Toolbox toetab virtuaalvõrgu konfiguratsioone ettevõtetele, mis
  hoiavad võrguliikluse oma võrgu sees.
- **Nähtavus.** Kuna tööriistad on keskselt kataloogitud, saate lõpuks ülevaate sellest, mis
  on olemas ja kes seda kasutab.

---

## Praktilised harjutused

1. **Refaktoreerige 4. õppetunni lahendus.** 4. õppetunni agent sisaldab jäigalt kodeeritud Microsoft Learni MCP-tööriista. Visandage, kuidas
   viiksite selle tööriista `agent-tools` toolboxi ja suunaksite `main.py` toolboxi kasutaja
   lõpp-punktile. Mis muutub failis `main.py`? Mida seal enam ei ole?
2. **Kavandage versiooniuuendus.** Peate lisama Web Searchi tööriista töötavasse toolboxi, mida kasutab viis
   agenti. Kirjeldage loomise → testimise → vaikeversiooniks määramise jada ja selgitage, miks ühtegi viiest agendist
   ei ole vaja uuesti juurutada.
3. **Valige autentimisidentiteedid.** Loetlege toolboxi kaudu OAuthil põhinevat MCP-tööriista välja kutsuva
   hostitud agendi puhul identiteedid, mis vajavad rolli **Foundry User** ja selgitage, miks.
4. **Kaitsepiirde paigutus.** Selgitage mudelitaseme sisufiltri ja
   toolboxi kaitsepiirde erinevust ning tooge üks olukord, kus on vaja just toolboxi kaitsepiiret.

---

## Ressursid

- [Toolboxi loomine, testimine ja juurutamine Foundrys](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Tööriistakataloog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry pakkuja (tööriistad)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Kaitsepiirete ülevaade](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Foundry kasutamise alustamine VS Code'is (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Eelmine:** [Õppetund 5 — tootmiskeskkonna hostitud agendid](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Järgmine:** [Õppetund 7 — mitme agendi süsteemid ja A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->