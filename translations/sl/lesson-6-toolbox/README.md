# Lekcija 6: Microsoftova orodna zbirka — Upravljana orodja za agente

Po [Lekciji 5](../lesson-5-hosted-agents-production/README.md) vaš gostujoči agent teče v
produkciji z načinom shranjevanja in upravljanja, kot ga potrebuje vaša organizacija. Toda poglejmo nazaj na
Lekcija 4 agent: vsak pripomoček je bil **trdo kodiran** v `main.py` — Microsoft Learn MCP URL,
shrambni vektor za iskanje datotek in tako dalje. To deluje za enega agenta. Ne **škaluje** za
organizacijo z ducatom agentov in ekip.

Ta lekcija uvaja **Microsoft Toolbox**: način, kako Foundry omogoča, da določite skrbno izbrano zbirko
pripomočkov **enkrat**, upravljate jih **centralno** in jih izpostavite kateremukoli agentu preko **enotne,
urejene končne točke**.

## Cilji učenja

Do konca te lekcije boste znali:

- Pojasniti problem razpršenosti pripomočkov, ki ga rešuje Toolbox.
- Opisati stebre **Gradnja** in **Poraba** ter vrste pripomočkov, ki jih lahko Toolbox vsebuje.
- **Zgraditi** različico Toolboxa z Foundry SDK.
- **Porabiti** Toolbox iz agenta gostovanega v Microsoft Agent Framework preko enotne MCP končne točke.
- Uporabiti **verzioniranje** za pošiljanje sprememb pripomočkov brez sprememb kode agentov ali ponovnih nameščanj.
- Uvesti **upravljanje**: RBAC, vbrizgavanje poverilnic in varovalne (RAI) politike.

---

## Zahteve

1. Dokončana [Lekcija 4](../lesson-4-agentdeployment/README.md) in po možnosti
   [Lekcija 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** s pravico do ustvarjanja in upravljanja virov Toolboxa.
3. Avtenticirani **Azure CLI**: `az login`. API-ji Foundry Toolboxa zahtevajo
   obseg žetona `https://ai.azure.com/.default` (prikazan v spodnji kodi).
4. **Python 3.12+** s nameščenimi odvisnostmi tečaja (`pip install -r ../requirements.txt`).
5. Trenutno implementirana različica modela, ki ni upokojena (na primer `gpt-5.1`). Izogibajte se upokojenemu GPT-4o / GPT-4.1.

---

## 1. Problem: razrast orodij

En sam agent je lahko odvisen od mnogih orodij — REST API-jev, MCP strežnikov, konektorjev in tokov — vsako
z lastnim modelom avtentikacije in lastniško ekipo. Ko se širite po organizaciji:

- Ekipe **neodvisno ponovno implementirajo ista orodja**.
- **Prijavni podatki se podvajajo** med agenti in repozitoriji.
- **Upravljanje postane nekonsistentno** — vsak agent izvaja (ali pozabi) politiko sam.
- Obstaja **malo preglednosti** o tem, katera orodja obstajajo ali kdo jih uporablja.

Razvijalci zastajajo — ne zaradi nezmožnosti modelov, temveč ker **integracija orodij postane
ozko grlo**.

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

Podjetja že imajo infrastrukturo — prehode, shrambo poverilnic, politike, opazovanje.
Manjkala je izkušnja za razvijalce, ki bi to zapakirala v nekaj **ponovno uporabnega,
odkriteljskega in po privzetku upravljanega**. To je Toolbox.

---

## 2. Kaj je Toolbox

**Toolbox** je **upravljani Foundry vir**. Natančno določite izbor orodij enkrat, jih upravljate
osredinjeno v Foundry in jih izpostavite prek **enotne MCP združljive točke**, ki jo lahko kateri koli
agent uporablja. Med izvajanjem platforma skrbi za **vbrizg poverilnic, osvežitev žetonov in
uveljavljanje podjetniških politik**.

Ker je toolbox upravljalni vir, lahko dodajate, odstranite ali prekonfigurirate orodja **brez
spreminjanja kode v vašem agentu** — agent se vedno povezuje na isto točko.

Toolbox zajema življenjski cikel orodja skozi štiri stebre; **Build** in **Consume** sta na voljo
danes:

| Steber | Status | Kaj omogoča |
|--------|--------|-----------------|
| **Build** | Na voljo danes | Izberite orodja, centralno konfigurirajte overjanje, objavite ponovno uporabno orodjarno, ki jo lahko uporablja katerakoli ekipa. |
| **Consume** | Na voljo danes | Povežite kateregakoli agenta z enim MCP-kompatibilnim končnim točko, da dinamično odkrijete in pokličete vsa orodja v orodjarni. |

Površina uporabe je **odprta**: vsak MCP-kompatibilen runtime ali odjemalec lahko uporablja orodjarno —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ali
lasten kodo.

### Vrste orodij, ki jih orodjarna lahko vsebuje

Iskanje po spletu · MCP · Azure AI Search · Interpreter kode · Iskanje po datotekah · OpenAPI · **Agent-do-agent
(A2A)** · Fabric IQ · Iskanje orodij · Work IQ · Avtomatizacija brskalnika · Sklicevanja na veščine, plus
**politika Guardrail (RAI)**, ki se uporablja na nivoju orodjarne.

> **Namig:** Dodajte `description` k **vsakemu** orodju, da model lahko izbere pravo. Orodjarna
> dovoljuje največ **eno neimenovano orodje na tip** — vsaki dodatni primerku istega tipa dodelite
> edinstven `name`, sicer boste dobili napako `invalid_payload`.

---

## 3. Ustvarite orodjarno

Orodjarne se upravljajo s Foundry SDK-ji (Python/.NET/JavaScript), REST API-jem, `azd` in
**Microsoft Foundry Toolkit za VS Code**. Tukaj je vzorec za Python (`azure-ai-projects`):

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

Opazite, kaj **ne počnete**: v agentu ni skrivnosti. Vdaji so shranjene v Foundry
**povezavi** (`project_connection_id`) in jih platforma vgradi ob klicu.

> **Opomba predogleda.** Upravljanje orodjarne (ustvarjanje/posodabljanje različic) je funkcija v predogledu.
> Prikazane operacije `project.toolboxes.*` so na voljo v predoglednih SDK različicah, REST API-ju, `azd`,
> in **Foundry Toolkit za VS Code** — ti **niso** vključeni v pripete `azure-ai-projects`, ki se uporabljajo
> drugje v tem tečaju. Zgornji odlomek obravnava obliko koraka Build; za
> pot, kjer klikate naprej, ustvarite orodjarno v **Foundry portalu** ali **Foundry Toolkitu**. Korak
> **Consume** spodaj deluje z danes pritrjenim SDK v tečaju.

---

## 4. Poraba orodjarne iz vašega agenta

Orodjarna razkriva **MCP konektor**. Obstajata dva vzorca:

| Vloga | Konektor | Kdaj uporabiti |
|------|----------|-------------|
| **Porabnik orodjarne** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Povežite agente. Vedno streže **privzeto različico**. |
| **Razvijalec orodjarne** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Preizkusite specifično različico pred promoviranjem. |

> **Povežite agente na *porabniški* konektor.** Ker vedno streže privzeto različico, lahko
> nove različice promovirate **brez spreminjanja kode agenta ali ponovnega nameščanja**.

### Integracija z gostovanim agentom Microsoft Agent Framework

Spomnimo se, da je agent iz Lekcije 4 dodal eno trdo kodirano MCP orodje z `client.get_mcp_tool(...)`. Pri
Toolbox pa namesto tega usmerite **eno** `MCPStreamableHTTPTool` na konektor orodjarne — in agent
prejme **vsa** orodja v orodjarni, ki jih upravlja osrednje:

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

Ustrezni `.env` (opomba: uporabite **trenutni** model, npr. `gpt-5.1`, **ne** upokojeni
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Najprej preverite.** Preden povežete celoten agent, povežite MCP odjemalski SDK (`pip install mcp`) na
> **različici specifičen** konektor in izpišite orodja, da potrdite, da se naložijo kot pričakovano.

### Zaženite vzorec za porabo

Ta lekcija vključuje zagonljivi vzorec za porabno stran, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Uporablja
isti vzorec `FoundryChatClient.get_mcp_tool(...)`, ki ste se ga naučili v Lekciji 2, vendar usmeri eno
MCP orodje na konektor vaše **orodjarne** — tako agent prejme vsa upravljana orodja v orodjarni:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Odprite natisnjeni URL `http://localhost:8096` in postavite vprašanje, ki aktivira eno izmed
orodij v vaši orodjarni. Dodajte ali posodobite orodje v orodjarni in vprašajte znova — **brez spreminjanja te
kode** — da vidite, kako centralno upravljanje in različice delujejo v praksi.

---

## 5. Verzije: varno pošiljanje sprememb orodij

Verzije orodjarne vam dajejo izrecno kontrolo nad tem, kdaj spremembe začnejo veljati:

1. **Ustvarite** novo različico orodjarne z posodobljenim kompletom orodij.
2. **Preizkusite** jo na različici specifičnem (razvijalčevem) konektorju.
3. **Promovirajte** jo na `default_version`, ko ste pripravljeni.

Vsak agent, usmerjen na **porabniški** konektor, samodejno prevzame promovirano različico — **brez
sprememb kode, brez ponovnega nameščanja**. (Prva različica, ki jo ustvarite, se samodejno promovira v privzeto.)

To je ekvivalent orodjarne za modro/zeleno nameščanje: validirate spremembo samostojno,
nato naenkrat zamenjate privzeto za vse porabnike.

---

## 6. Upravljanje: kako Toolbox izboljša kontrolo

Toolbox je **privzeto upravljan**. Vodila upravljanja, ki jih morate poznati:

- **RBAC.** Dodelite vlogo **Foundry User** za projekt vsaki identiteti: **razvijalcu**, ki
  upravlja različice orodjarne, **upravljani identiteti agenta** (za gostovane agente, ki kličejo orodja med
  izvajanjem), in za OAuth tokove **končnemu uporabniku**, katerega identiteta se posreduje.
- **Centralizirane poverilnice.** Poverilnice orodij živijo v Foundry **povezavah**, ne v kodi agenta
  ali v datotekah `.env`. Platforma jih vbrizga in osvežuje žetone med izvajanjem.
- **Varovala (RAI politika).** Pripnite poimenovano politiko odgovorne umetne inteligence na različico orodjarne preko
  `policies.rai_config.rai_policy_name`. Deluje na **plasti orodjarne**, neodvisno od
  modelskega filtra vsebin in preverja vhode ter izhode orodja.
- **MCP odobritev.** Na ravni posameznega orodja `require_approval` določa, ali klic orodja MCP potrebuje odobritev —
  enak koncept odobritvenega poteka, kot ste ga videli v [Lekcija 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Zasebno omrežje.** Toolbox podpira konfiguracije virtualnih omrežij za podjetja, ki
  ohranjajo promet znotraj svojega omrežja.
- **Vidnost.** Ker so orodja katalogizirana osrednje, imate končno inventar, kaj
  obstaja in kdo jih uporablja.

---

## Praktične vaje

1. **Prenovite Lekcijo 4.** Agent iz Lekcije 4 trdo kodira Microsoft Learn MCP orodje. Narišite načrt, kako
   to orodje preseliti v `agent-tools` orodjarno in usmeriti `main.py` na porabniški
   konektor orodjarne. Kaj se spremeni v `main.py`? Kaj tam več ne živi?
2. **Zasnova posodobitve verzije.** Potrebno je dodati orodje Web Search k živo orodjarni, ki jo uporablja pet
   agentov. Opisati zaporedje ustvarjanja → testiranja → promoviranja in pojasniti, zakaj nobeden izmed petih agentov
   ne potrebuje ponovnega nameščanja.
3. **Izberite identitete za avtentikacijo.** Za gostovanega agenta, ki kliče MCP orodje na osnovi OAuth preko
   orodjarne, navedite, kateri identiteti potrebujeta vlogo **Foundry User** in zakaj.
4. **Postavitev varoval.** Razložite razliko med modelskim filtrom vsebin in varovalom orodjarne,
   ter navedite en primer, kje je varovalo orodjarne specifično potrebno.

---

## Viri

- [Ustvarite, preizkusite in namestite orodjarno v Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog orodij — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry ponudnik (orodja)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Pregled varoval](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Začnite z Foundry v VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Prejšnje:** [Lekcija 5 — Gostovani agenti v produkciji](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Naslednje:** [Lekcija 7 — Več agentov & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->