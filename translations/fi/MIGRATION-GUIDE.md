# Siirtymisopas — Microsoft Foundry Agent Framework (heinäkuu 2026)

Tässä oppaassa yhdistetään SDK:n rajapinnat, joita kurssin esimerkit alun perin käyttivät
Microsoft Agent Framework -paketteihin, joita käytetään **heinäkuun 2026 siirtymässä**. Jokainen vastaavuus ja
allekirjoitus vahvistettiin tuolloin tarkastelemalla asennettuja paketteja
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-tilannekuva, ei ajantasainen API-viite.** Juurihakemisto `requirements.txt` valitsee nyt uudemmat
> pakettiversiot kuin tässä dokumentoidussa siirtymässä. Käytä sitä kurssiympäristössä ja tutustu
> nykyiseen [Foundry-integraation viiteoppaaseen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ja [mallintarjoajan viiteoppaaseen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> ennen SDK-kutsujen päivittämistä. Alla olevat ennen/ja jälkeen -esimerkit ovat historiallisia siirtymäesimerkkejä.

Asenna nykyistä kurssia varten komponenttipaketit tiedostosta [requirements.txt](../../requirements.txt).
Älä etenkään siirrä vanhaa `client.get_toolbox()` kutsua alla olevasta taulukosta:
käytä [suoritettavaa Toolbox-asiakasesimerkkiä](../../lesson-6-toolbox/toolbox_agent.py).
Jos kyse on versioiduista agenttiresursseista paikallisten framework-agenttien sijaan, vertaa
[tallennettujen promptien ja hallittujen harnessien esimerkkejä](./lesson-2-agent-development/saved-agents/README.md)
ja [isännöityä runtime-ympäristöä](./lesson-4-agentdeployment/README.md).

> **Miksi tällä on merkitystä:** brändiuudistuksen myötä **Microsoft Foundryksi**, asiakasrajapinta siirtyi
> pois `agent_framework.azure` (vanhoista `AzureAI*` luokista) uusiin **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Vanhat ylätason isännöityjen työkalujen luokat
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) poistettiin; isännöidyt
> työkalut luodaan nyt **asiakasoliosta** käyttämällä `get_*_tool(...)` tehdasmetodeja.

---

## 1. Tuontien ja asiakasolion vastaavuudet

| Vanha (kurssiesimerkki) | Uusi (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → palauttaa `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (asiakaspuolen MCP) | ennallaan — edelleen `from agent_framework import MCPStreamableHTTPTool` |

**Tunnisteparametri nimetty uudelleen:** vanhat asiakasoliot käyttivät `async_credential=...`;
`FoundryChatClient` käyttää `credential=...`.

---

## 2. Vahvistetut allekirjoitukset

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. Ennen / jälkeen — yksi agentti ja isännöity MCP-työkalu

**Ennen** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**Jälkeen** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. Ennen / jälkeen — isännöity tiedostohaku (vektoritietovarasto)

**Ennen** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**Jälkeen**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Vanhentunut asynkroninen toimintamalli

**Ennen** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` on vanhentunut. Suosi isännöityä `client.get_mcp_tool(...)`
(ei manuaalista yhteyden muodostamista), tai jos sinun on käytettävä asiakaspuolen `MCPStreamableHTTPTool`, kääri se
sisään `asyncio.run(...)` tai `async with` kontekstiin.

---

## 6. Siirtymän aikaiset edistyneet rajapinnat

| Ominaisuus | Tuonti |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Havainnointi / arviointi** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Isännöityjen agenttien runtime-ympäristö** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Huomautus.** Nämä esimerkit tarkistettiin tuontien ja allekirjoitusten osalta yllä mainittuja heinäkuun 2026 paketteja vasten.
> Päästä päähän -suoritus edellyttää lisäksi Microsoft Foundry -projektia, käyttöönotettua chat-
> mallia sekä (tiedostohakua varten) täytettyä vektoritietovarastoa.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->