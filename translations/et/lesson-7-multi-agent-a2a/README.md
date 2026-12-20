# Õppetund 7: Mitme agendi orkestreerimine ja agentidevaheline suhtlus (A2A)

Autor [Õppetund 6](../lesson-6-toolbox/README.md) abil saad luua hallatavaid tööriistu ja majutatud agente.
Kuid päris süsteemides kasutatakse harva **ühte** agenti. Süsteemi laiendades ühendad **palju** agenti — osa neist
kuulub sulle, osa teistele tiimidele ja osa tegutseb täiesti teistes organisatsioonides. See õppetund räägib sellest,
kuidas agendid töötavad **koos**.

Tutvusid juba ühe mitme agendiga lahenduse vormiga
[õppetunnis 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): ehk **üleandmise**
mustriga, kus triaažiagent suunab päringud spetsialistidele **ühe protsessi**. sees. See õppetund liigub
ühe taseme võrra ülespoole — käsitledes **agentidevahelist suhtlust (A2A)**, ehk avatud protokolli agentidele, mis töötavad sõltumatute
**võrguteenustena** ja kutsuvad üksteist protsesside, tiimide ja organisatsioonide piiride üleselt.

## Õpieesmärgid

Selle õppetunni lõpuks oskad:

- Selgitada erinevust **samas protsessis toimuva orkestreerimise** (üleandmise/töövoogude) ja
  **agentidevahelise (A2A)** suhtluse vahel ning valida sobiva lahenduse.
- Kirjeldada A2A põhikomponente: **agendikaart**, **oskused**, **ülesanded**, ja **avastamine**.
- **Avaldada** Microsoft Agent Frameworki agendi A2A-teenusena, kasutades `A2AExecutor`.
- **Tarbida** kaugagenti võrgupõhise partnerina, kasutades `A2AAgent`.
- Rakendada A2A puhul ettevõtte vajadusi: **turve, identiteet, haldus, jälgitavus ja kulu**.

---

## Eeltingimused

1. Läbitud [õppetund 2](../lesson-2-agent-development/README.md) (agentide arendus ja orkestreerimine).
2. Serveri **jaoks**, on vaja **Microsoft Foundry** projekti koos `gpt-5-codex` juurutusega ning
   **Azure CLI-d** autenditud käsuga `az login`. Kohalik klient ei vaja Azure'i mandaate.
3. **Python 3.12+** koos kursuse sõltuvustega (`python -m pip install -r requirements.txt`
   hoidla juurkataloogist). `agent-framework-a2a` **adapter** on eelväljalaske versioon; näidis kasutab
   A2A Python SDK 1.x versiooni koos selle `http-server` lisaga ja Uvicorni HTTP-teenuse pakkumiseks.
4. Määra `FOUNDRY_PROJECT_ENDPOINT` juurkataloogis `.env`. Kui sinu koodimudelil on kohandatud
   nimi, määra `FOUNDRY_CODING_MODEL` selleks see nimi; vaikeväärtus on `gpt-5-codex`.

---

## 1. Kaks viisi agentide koostööks

Ühtainsat „mitme agendi“ mustrit pole. Vali oma **piiriga**:

| Muster | Kus agendid töötavad | Kuidas nad ühenduvad | Millal kasutada |
|---------|------------------|------------------|----------|
| **Üleandmine / Töövoog** (õppetund 2) | Üks protsess, üks koodibaas | Mälusisene graaf (`HandoffBuilder`, `WorkflowBuilder`) | Sulle kuuluvad kõik agendid ja juurutad need koos. |
| **Agentidevaheline suhtlus (A2A)** (see õppetund) | Eraldi teenused, eraldi elutsüklid | Avatud **A2A-protokoll** HTTP kaudu, avastamine toimub **agendikaartide abil** | Agendid kuuluvad eri tiimidele/või organisatsioonidele, skaleeruvad iseseisvalt või on loodud eri raamistikes. |

Üleandmine tähendab **rakendusesisest suunamist**. A2A tähendab **agentide kombineerimist
sõltumatute teenustena** — agentide puhul sama, mis funktsioonikutsetelt mikroteenustele üleminek.

Sinu loodud kohandatud mitme agendi orkestreerimine ja võrku ühendatud A2A partnerid sobituvad
**majutatud agendi** teekonnaga Foundrys; Microsoft 365 Copiloti **kohandatud mootoriga agendid** toetavad samuti
agentidevahelisi stsenaariume.
Microsoft Copiloti käituskeskkond **(eelvaates)** Foundrys saab ülesandeid delegeerida sisseehitatud alamagentidele, kuid
see pole sama piir kui sõltumatult juurutatud, võrku ühendatud A2A partneritel.
Foundry [hallatav A2A-tööriist](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
on eraldi viis **kutsuda** kaugagente: `a2a` protokolli versioon 1.0 jaoks on üldiselt saadaval;
`a2a_preview` protokolli versiooni 0.3 jaoks on endiselt eelvaates. Siin käivitad **serveri ja kliendi ise**;
näidis ei juuruta kumbagi.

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

> **Need sobituvad kokku.** Orkestreerija, mille lood rakendusega `HandoffBuilder` võib kasutada **kaug-A2A agente**
> osalistena — protsessisisene suunamine teenustesse, mis võivad töötada ükskõik kus.

---

## 2. A2A põhikomponendid

A2A on **avatud protokoll** (ega ole Microsofti-spetsiifiline), seega saab A2A agenti kasutada Microsofti
Agent Framework, LangGraph, kohandatud kood või mõne muu ettevõtte tehnoloogiapinu. Olulised on neli mõistet:

- **Agendikaart** — väike JSON-dokument, mis avaldatakse aadressil
  `/.well-known/agent-card.json`ja mis sisaldab agendi **nime, kirjeldust, URL-i, versiooni,
  oskusi ja võimalusi**. Selle abil saab klient teada, **mida** kaugagent teha suudab.
- **Oskused** — agendi deklareeritud võimed (`id`, `name`, `description`, `tags`,
  `examples`). Kliendid (ja mudelid) kasutavad neid otsustamaks, kas agenti kutsuda.
- **Ülesanded** — teenus saab tagastada sõnumi otse või jälgida päringut kui **ülesannet** (esitatud →
  töös → lõpetatud/ebaõnnestunud). See server jälgib ülesandeid mälus ja avaldab agendi
  voogedastatud teksti **artefaktina**: — väljundina, mida klient loeb lõpetatud ülesandest.
- **Avastamine** — ainult URL-i saanud klient hangib agendikaardi ja saab teada, kuidas agenti kutsuda.

---

## 3. Avalda agent A2A-teenusena — `a2a_server.py`

Käivitamise **ja teenindamise/pool ühendab koodiassistendi** abil `A2AExecutor`.
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Agendikaart
määratleb `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
saab teada nii selle, kuhu sõnum saata, kui ka selle, kuidas see kodeerida. Lisaks ühendab server kaks marsruuti:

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

Pane tähele, et agendi kood jääb **muutmata** — `A2AExecutor` kohandab sinu olemasoleva agendi protokolliga.
Näidis `FoundryTextExecutor` säilitab Responses-voo ühe omaduse: lõplik
teksti hetktõmmis **asendab** voogedastatud fragmendid, selle asemel et vastust teist korda juurde lisada.
Agendikaart teeb selle **avastatavaks** mis tahes A2A kliendile.

---

## 4. Kasuta kaugagenti — `a2a_client.py`

Kasutamise **pool ühendub** kaugagendiga **URL-i kaudu**, hangib selle agendikaardi ja kutsub agenti
täpselt nagu kohalikku agenti. Vaata [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Siin `url` on usaldatud serveri baasaadress. Ainult `url` edastades `A2AAgent` loodaks
minimaalne kaart, selle asemel et avaldatud kaart hankida.

See ongi A2A mõte: kutsuja poolelt käitub kaugagent nagu iga teinegi
`agent_framework` agent, nii et saad selle töövoogu lisada või anda talle ülesande üle — ehkki see töötab
teises protsessis, teises masinas ja kuulub teisele tiimile.

### Käivita algusest lõpuni

Käivita need käsud **hoidla juurkataloogist**, kasutades mõlemas terminalis kursuse keskkonda.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Näed, kuidas koodiassistendi vastus saabub A2A-protokolli kaudu. Ava brauseris
`http://localhost:9000/.well-known/agent-card.json` avaldatud agendikaardi vaatamiseks.
Kui port 9000 on hõivatud, muuda mõlemat `A2A_PORT` ja `A2A_SERVER_URL` failis `.env`. Jäta `A2A_HOST`
loopback-liidesele: demol puudub **autentimine**. Peata server klahvikombinatsiooniga Ctrl+C.

**Ilma Azure'ita:** käivita `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
test käivitab serveri saadaval oleval loopback-pordil, avastab agendikaardi ja saadab päris
JSON-RPC-päringu läbi `A2AAgent`. Deterministlik agent asendab ainult mudelipõhise agendi.

---

## 5. Ettevõtte vajadused

Agentide võrguteenusteks muutmine toob kaasa samad probleemid nagu igas hajussüsteemis —
ning lisaks mõned AI-spetsiifilised:

- **Identiteet ja autentimine.** Agendikaardi väljad `security_schemes` ja `security_requirements`
  **kirjeldavad**, autentimist, kuid ei jõusta seda. Enne juurutamist jõusta autentimine ja
  kontrolli iga kutsuja ülesande- ja konteksti-ID-de õigusi. Kliendid saavad mandaadid lisada päisega
  `auth_interceptor`; kasuta võrku ühendatud partnerite puhul HTTPS-i ja usaldusväärseid agendi URL-e.
- **Haldus.** Ühenda A2A [õppetunni 6 Toolboxiga](../lesson-6-toolbox/README.md): kaug
  agendi saab avaldada **A2A-tööriistana** hallatavas tööriistakastis, nii et RBAC, mandaatide sisestamine
  ja kaitsemeetmete eeskirjad rakenduvad tsentraalselt.
- **Jälgitavus.** Päring ületab nüüd protsessipiire, seega edasta jälitusteave kogu kutse ulatuses.
  Luba [Foundry jälgitavus / OpenTelemetry](../lesson-3-agent-evals/README.md) nii **orkestreerijal** kui ka
  igal kaugagendil, et saada üks algusest lõpuni jälitus.
- **Versioonimine.** Agendikaardil on `version`. Käsitle seda nagu API-t: lisavad muudatused on ohutud;
  oskuse lepingu rikkumine nõuab uut versiooni ja tarbijatele üleminekuaega.
- **Töökindlus.** Kaugagendid võivad üksteisest sõltumatult tõrkuda. Määra aegumistähtajad (`A2AAgent(timeout=...)`) ja
  käsitle osalisi tõrkeid. `InMemoryTaskStore` kaotab taaskäivitamisel ülesanded; tootmiskeskkonna koopiad vajavad
  ühist püsivat andmehoidlat koos omandiõiguse kontrolliga.
- **Kulu.** Kaugagent võib teha null, ühe või mitu mudelikõnet. Päringute laialisaatmine võib tokenite
  kulu mitmekordistada; eelista suunamist **ühele** sobivale agendile, selle asemel et päringut paljudele edastada.

Kui agent peaks partneri kohe kutsumise asemel töötama hiljem ajakava või sündmuse alusel, vaata
[õppetund 10: rutiinid](../lesson-10-routines/README.md) (eelvaade).

---

## Praktilised harjutused

1. **Lisa teine teenus.** Kopeeri `a2a_server.py` fail, et avaldada **employee-search** agent pordil
   9001, millel on oma agendikaart ja oskused. Käivita mõlemad teenused ning lase kliendil kutsuda kumbagi.
2. **Orkestreeri kaugpartnereid.** Loo väike `HandoffBuilder` (või lihtne suunaja,) mille osaliste hulka
   kuulub kaks `A2AAgent`s-i, mis osutavad sinu kahele teenusele. Suuna päring sobivale teenusele.
3. **Turva see.** Lisa kliendile `auth_interceptor` ja nõua serveris kandjatõendit.
   Mis juhtub, kui tõend puudub? Kus hoiaksid tõendit tootmiskeskkonnas?
4. **Üleandmine või A2A.** Kirjuta kaks lühikest lõiku: millal jätaksid alles õppetunni 2 protsessisisese
   üleandmise ja millal on A2A lisakeerukus õigustatud? Too kummagi kohta konkreetne näide.

---

## Ressursid

- [Ise majutatavad A2A agendid — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Töövoo võimalused ja mitme agendi orkestreerimine — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokolli spetsifikatsioon](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service'ist A2A lõpp-punktiga ühenduse loomine](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti käituskeskkonna kasutamine prompt-agentidega (eelvaade)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti käituskeskkonna teadaanne ja majutatud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti käituskeskkonnal põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ühendumine kaug-A2A agentidega Microsoft Agent Frameworki abil](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Eelmine:** [Õppetund 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->