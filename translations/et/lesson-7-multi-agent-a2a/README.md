# Õppetund 7: Mitme agendi orkestreerimine ja agentidevaheline (A2A)

Autor [Õppetund 6](../lesson-6-toolbox/README.md) abil saate luua hallatud tööriistu ja majutatud agente.
Kuid päris süsteemides kasutatakse harva **ühte** agenti. Süsteemi laiendamisel ühendate **mitu** agenti — mõned on teie
hallata, mõned teiste meeskondade hallata ja mõned töötavad hoopis teistes organisatsioonides. Selles õppetunnis käsitleme seda,
kuidas agendid töötavad **koos**.

Olete juba tutvunud ühe mitme agendi lahendusega
[õppetunnis 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): üleandmis- **muster**
kus triaažiagent suunab päringud spetsialistidele **ühes protsessis**. See õppetund liigub
ühe taseme võrra ülespoole — käsitledes **agentidevahelist suhtlust (A2A)**, , mis on avatud protokoll eraldiseisvate agentide jaoks, mis töötavad
**võrguteenustena** ning kutsuvad üksteist protsesside, meeskondade ja organisatsioonide piiride üleselt.

## Õpieesmärgid

Selle õppetunni lõpuks oskate:

- Selgitada erinevust **protsessisisese orkestreerimise** (üleandmis-/töövoogude) ja
  **agentidevahelise (A2A)** suhtluse vahel ning valida sobiva lahenduse.
- Kirjeldada A2A ehitusplokke: **Agent Card**, **oskused**, **ülesanded**, ja **avastamine**.
- **Avaldada** Microsoft Agent Frameworki agendi A2A teenusena, kasutades `A2AExecutor`.
- **Kasutada** kaugagenti võrgupõhise partnerina, kasutades `A2AAgent`.
- Rakendada A2A-le ettevõtte vajadusi: **turve, identiteet, haldus, jälgitavus ja kulu**.

---

## Eeltingimused

1. Läbitud [Õppetund 2](../lesson-2-agent-development/README.md) (agentide arendamine ja orkestreerimine).
2. Serveri jaoks on vaja **serveri jaoks**, Microsoft Foundry **projekti** koos `gpt-5-codex` juurutusega ning
   **Azure CLI** autendituna `az login`. Kohalik klient ei vaja Azure'i identimisteavet.
3. **Python 3.12+** koos paigaldatud kursuse sõltuvustega (`python -m pip install -r requirements.txt`
   hoidla juurkataloogist). Adapter on eelversioonis; näites kasutatakse `agent-framework-a2a` **adapterit** on eelversioonis; näites kasutatakse
   A2A Python SDK versiooni 1.x koos selle `http-server` lisandmooduli ja Uvicorniga HTTP-teenuse käitamiseks.
4. Määrake `FOUNDRY_PROJECT_ENDPOINT` juurkataloogis `.env`. Kui teie koodimudeli juurutusel on kohandatud nimi, määrake
   selleks see nimi; vaikeväärtus on `FOUNDRY_CODING_MODEL` selleks see nimi; vaikeväärtus on `gpt-5-codex`.

---

## 1. Kaks viisi, kuidas agendid koos töötavad

Ühtainsat „mitme agendi” mustrit pole. Valige oma **piirile**:

| Muster | Kus agendid töötavad | Kuidas nad ühenduvad | Kasutage, kui |
|---------|------------------|------------------|----------|
| **Üleandmistöövoog / Töövoog** (Õppetund 2) | Üks protsess, üks koodibaas | Mälusisene graaf (`HandoffBuilder`, `WorkflowBuilder`) | Teie hallata on kõik agendid ja paigaldate need koos. |
| **Agentidevaheline suhtlus (A2A)** (see õppetund) | Eraldi teenused, eraldi elutsüklid | Avatud **A2A-protokoll** HTTP kaudu, leitavad **Agent Cardide kaudu** | Agendid kuuluvad eri meeskondadele/või organisatsioonidele, skaleeruvad iseseisvalt või on kirjutatud eri raamistikega. |

Üleandmine puudutab **rakendusesisest suunamist**. A2A aga puudutab **agentide kokkupanemist
eraldiseisvate teenustena** — agentide puhul on see nagu funktsioonikutsetelt mikroteenustele üleminek.

Siin loodud kohandatud mitme agendi orkestreerimine ja võrgupõhised A2A partnerid sobivad Foundry
**majutatud agendi** teega; Microsoft 365 Copiloti **kohandatud mootoriga agendid** toetavad samuti
agentidevahelisi stsenaariume.
Microsoft Copiloti keskkond **(eelversioon)** Foundrys saab delegeerida sisseehitatud alamagentidele, kuid
see pole sama piir nagu iseseisvalt juurutatud võrgupõhistel A2A partneritel.
Foundry [hallatav A2A tööriist](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
on eraldi viis **kutsuda** kaugagente: `a2a` protokolli 1.0 jaoks on üldiselt saadaval;
`a2a_preview` protokolli 0.3 jaoks on endiselt eelversioon. Siin käitate **serverit ja klienti ise**;
kumbagi ei juurutata näite abil.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Need töötavad koos.** Orkestreerija, mille loote kasutades `HandoffBuilder` saab kaasata **kaug-A2A-agendid**
> osalistena — protsessisisene suunamine teenustele, mis võivad ise töötada ükskõik kus.

---

## 2. A2A ehitusplokid

A2A on **avatud protokoll** (mitte Microsofti-spetsiifiline), seega saavad A2A agenti kasutada Microsoft
Agent Framework, LangGraph, kohandatud kood või mõne teise ettevõtte tehnoloogiapinu. Olulised on neli mõistet:

- **Agent Card** — väike JSON-dokument, mis avaldatakse aadressil
  `/.well-known/agent-card.json`ning tutvustab agendi **nime, kirjeldust, URL-i, versiooni,
  oskusi ja võimalusi**. Nii saab klient **avastada** mida kaugagent teha suudab.
- **Oskused** — agendi deklareeritud võimalused (`id`, `name`, `description`, `tags`,
  `examples`). Kliendid (ja mudelid) kasutavad neid otsustamaks, kas agenti kutsuda.
- **Ülesanded** — teenus võib tagastada sõnumi otse või jälgida päringut kui **ülesannet** (esitatud →
  töötlemisel → lõpetatud/nurjunud). See server hoiab ülesandeid mälus ja avaldab agendi
  voogedastatud teksti artefaktina **artefaktina**: väljundi, mida klient lõpetatud ülesandest loeb.
- **Avastamine** — ainult URL-i saanud klient hangib Agent Cardi ja saab teada, kuidas agenti kutsuda.

---

## 3. Agendi avaldamine A2A teenusena — `a2a_server.py`

Koodi **Loo/serveeri** pool seob koodiassistendi kokku kasutades `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` teeb kaks asja. Esiteks
deklareerib `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
saab teada nii, kuhu sõnum saata, kui ka seda, kuidas see kodeerida. Teiseks lisab server kaks marsruuti:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Pange tähele, et agendi kood on **muutmata** — `A2AExecutor` kohandab teie olemasoleva agendi protokolliga.
Näite `FoundryTextExecutor` säilitab Responses-voo ühe üksikasja: lõplik
teksti hetktõmmis **asendab** voogedastatud osad, selle asemel et vastust teist korda lisada.
Agent Card muudab agendi **leitavaks** iga A2A kliendi jaoks.

---

## 4. Kaugagendi kasutamine — `a2a_client.py`

Kasutamise **Kasuta** pool loob ühenduse kaugagendiga **URL-i kaudu**, hangib selle Agent Cardi ja kutsub agenti
täpselt nagu kohalikku agenti. Vaadake [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Siin `url` on usaldatud serveri põhi-URL. Ainult `url` edastamine `A2AAgent` looks
minimaalse kaardi, mitte ei hangiks avaldatud kaarti.

See ongi A2A mõte: kutsuja poolelt käitub kaugagent nagu iga teinegi
`agent_framework` agent, nii et saate selle lisada töövoogu või anda talle ülesande üle — kuigi see töötab
teises protsessis ja teises masinas ning kuulub teisele meeskonnale.

### Käivitage algusest lõpuni

Käivitage need käsud **hoidla juurkataloogist**, kasutades mõlemas terminalis kursuse keskkonda.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Näete, kuidas koodiassistendi vastus saabub A2A-protokolli kaudu. Avage
`http://localhost:9000/.well-known/agent-card.json` avaldatud Agent Cardi vaatamiseks brauseris.
Kui port 9000 on hõivatud, muutke mõlemat `A2A_PORT` ja `A2A_SERVER_URL` jaotises `.env`. Jätke `A2A_HOST`
loopback-aadressile: demol puudub **autentimine**. Peatage server klahvikombinatsiooniga Ctrl+C.

**Ilma Azure'ita:** käivitage `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
test käivitab saadaoleval loopback-pordil serveri, leiab Agent Cardi ja saadab päris
JSON-RPC päringu läbi `A2AAgent`. Ainult mudelipõhine agent asendatakse deterministliku agendiga.

---

## 5. Ettevõtte vajadused

Agentide muutmine võrguteenusteks tekitab samu probleeme mis iga hajussüsteemi puhul —
lisaks mõnele AI-spetsiifilisele probleemile:

- **Identiteet ja autentimine.** Agent Cardi väljad `security_schemes` ja `security_requirements`
  **kirjeldavad**, autentimist, kuid ei jõusta seda. Enne juurutamist jõustage autentimine ja
  volitage iga kutsuja ülesanne ja konteksti ID-d. Kliendid saavad lisada identimisteabe kasutades
  `auth_interceptor`; kasutage võrgupõhiste partnerite jaoks HTTPS-i ja usaldatud agentide URL-e.
- **Haldus.** Kasutage A2A-d koos [6. õppetunni Toolboxiga](../lesson-6-toolbox/README.md): kaug
  agendi saab avaldada **A2A tööriistana** hallatud tööriistakastis, nii et RBAC, identimisteabe lisamine
  ja kaitsepiirete eeskirjad rakenduvad tsentraalselt.
- **Jälgitavus.** Päring ületab nüüd protsessipiire, seega edastage jälitusteave kogu kutse ulatuses.
  Lubage [Foundry jälgitavus / OpenTelemetry](../lesson-3-agent-evals/README.md) funktsioonis **mõlemal** nii
  orkestreerijal kui ka igal kaugagendil, et saada üks algusest lõpuni ulatuv jälg.
- **Versioonimine.** Agent Cardil on `version`. Käsitlege seda nagu API-t: täiendavad muudatused on ohutud;
  oskuse lepingu rikkumine vajab uut versiooni ja kasutajatele üleminekuaega.
- **Töökindlus.** Kaugagendid võivad üksteisest sõltumatult tõrkuda. Määrake ajalõpud (`A2AAgent(timeout=...)`) ja
  käsitlege osalisi tõrkeid. `InMemoryTaskStore` kaotab taaskäivitamisel ülesanded; tootmiskeskkonna koopiad vajavad
  ühist püsivat andmesalvestit koos omandiõiguse kontrolliga.
- **Kulu.** Kaugagent võib teha null, ühe või mitu mudelikõnet. Päringute hargnemine võib tokenite
  kulu mitmekordistada; eelistage suunamist **ühele** sobivale agendile, mitte päringu levitamist paljudele.

Kui agent peaks käivituma hiljem ajakava või sündmuse järgi, mitte kutsuma kohe teist agenti, vaadake
[Õppetund 10: rutiinid](../lesson-10-routines/README.md) (eelversioon).

---

## Praktilised harjutused

1. **Lisage teine teenus.** Kopeerige `a2a_server.py` et avaldada **employee-search** agendi pordil
   9001, kasutades selle enda Agent Cardi ja oskusi. Käivitage mõlemad ning laske kliendil kumbagi kutsuda.
2. **Orkestreerige kaugpartnereid.** Looge väike `HandoffBuilder` (või lihtne suunaja) mille osaliste hulka
   kuuluvad kaks `A2AAgent`s-i, mis osutavad teie kahele teenusele. Suunake päring sobivale agendile.
3. **Turvake see.** Lisage kliendile `auth_interceptor` ja nõudke serveris kandja luba.
   Mis juhtub, kui luba puudub? Kus salvestaksite loa tootmiskeskkonnas?
4. **Üleandmine vs A2A.** Kirjutage kaks lühikest lõiku: millal kasutaksite 2. õppetunni protsessisisest
   üleandmist ja millal on A2A lisakeerukus põhjendatud? Tooge kummagi kohta konkreetne näide.

---

## Materjalid

- [Ise hostitavad A2A agendid — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Töövoo võimalused ja mitme agendi orkestreerimine — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokolli spetsifikatsioon](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Ühenduse loomine A2A lõpp-punktiga Foundry Agent Service'ist](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti keskkonna kasutamine prompt-agentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti keskkonna teadaanne ja majutatud agentide vastupidavus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti keskkonna toel töötavad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ühenduse loomine kaug-A2A-agentidega Microsoft Agent Frameworki abil](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Eelmine:** [Õppetund 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->