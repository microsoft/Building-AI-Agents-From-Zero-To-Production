# Lekcija 7: Orkestracija več agentov in komunikacija med agenti (A2A)

Po lekciji [Lekciji 6](../lesson-6-toolbox/README.md) lahko ustvarite upravljana orodja in gostovane agente.
Toda pravi sistemi le redko uporabljajo **enega** agenta. Ko sistem povečujete, povežete **več** agentov — nekatere
upravljate sami, nekatere druge ekipe, nekateri pa delujejo v povsem drugih organizacijah. Ta lekcija obravnava
sodelovanje agentov **med seboj**.

Z eno obliko zasnove z več agenti ste se že srečali v
[lekciji 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): vzorcu **predaje**
pri katerem usmerjevalni agent preusmeri zahtevo k specializiranim agentom **znotraj enega procesa**. Ta lekcija gre
raven višje — k **komunikaciji med agenti (A2A)**, odprtemu protokolu za agente, ki delujejo kot neodvisne
**omrežne storitve** in med seboj komunicirajo prek meja procesov, ekip in organizacij.

## Cilji učenja

Ob koncu te lekcije boste znali:

- Pojasniti razliko med **orkestracijo znotraj procesa** (predajnimi/poteki dela) in
  **komunikacijo med agenti (A2A)** ter izbrati pravo možnost.
- Opisati gradnike A2A: **kartico agenta**, **veščine**, **opravila**, in **odkrivanje**.
- **Izpostaviti** agenta ogrodja Microsoft Agent Framework kot storitev A2A z uporabo `A2AExecutor`.
- **Uporabiti** oddaljenega agenta kot omrežnega enakovrednega udeleženca z uporabo `A2AAgent`.
- Upoštevati vidike A2A, pomembne za podjetja: **varnost, identiteto, upravljanje, opazljivost in stroške**.

---

## Predpogoji

1. Opravljena [lekcija 2](../lesson-2-agent-development/README.md) (razvoj agentov in orkestracija).
2. Za **strežnik**, projekt **Microsoft Foundry** z nameščeno `gpt-5-codex` različico in
   **Azure CLI** z vzpostavljeno avtentikacijo prek `az login`. Lokalni odjemalec ne potrebuje poverilnic Azure.
3. **Python 3.12+** z nameščenimi odvisnostmi tečaja (`python -m pip install -r requirements.txt`
   iz korenske mape repozitorija). `agent-framework-a2a` **Prilagojevalnik** je v predizdaji; primer uporablja
   komplet za razvoj A2A za Python različice 1.x z dodatkom `http-server` in Uvicorn za streženje HTTP.
4. Nastavite `FOUNDRY_PROJECT_ENDPOINT` v korenski mapi `.env`. Če ima vaša namestitev modela za kodiranje ime po meri, nastavite
   na to ime; privzeto je `FOUNDRY_CODING_MODEL` ime. `gpt-5-codex`.

---

## 1. Dva načina sodelovanja agentov

Ni enega samega vzorca za »več agentov«. Izberite tistega, ki ustreza vaši **meji**:

| Vzorec | Kje delujejo agenti | Kako se povezujejo | Uporabite, kadar |
|---------|------------------|------------------|----------|
| **Predaja / poteka dela** (lekcija 2) | En proces, ena kodna zbirka | Graf v pomnilniku (`HandoffBuilder`, `WorkflowBuilder`) | Vsi agenti so vaši in jih uvajate skupaj. |
| **Komunikacija med agenti (A2A)** (ta lekcija) | Ločene storitve z ločenimi življenjskimi cikli | Odprti **protokol A2A** prek HTTP, odkrivanje prek **kartic agentov** | Agente upravljajo različne ekipe/ali organizacije, se neodvisno skalirajo ali so napisani v različnih ogrodjih. |

Predaja pomeni **usmerjanje znotraj aplikacije**. A2A pa pomeni **sestavljanje agentov kot
neodvisnih storitev** — za agente je to podobno prehodu s klicev funkcij na mikrostoritve.

Orkestracija z več agenti po meri in omrežni enakovredni udeleženci A2A, ki jih ustvarite tukaj, sodijo v pot
**gostovanih agentov** v Foundryju; agenti **po meri za mehanizem** Microsoft 365 Copilot
prav tako podpirajo scenarije komunikacije med agenti.
Orodje Microsoft Copilot harness **(v predogledu)** v Foundryju lahko delegira opravila vgrajenim podrejenim agentom, vendar
to ni enaka meja kot pri neodvisno uvedenih omrežnih enakovrednih agentih A2A.
Foundryjevo [upravljano orodje A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
je ločen način za **klicanje** oddaljenih agentov: `a2a` za protokol 1.0 je splošno razpoložljiv;
`a2a_preview` za protokol 0.3 je še vedno v predogledu. Tukaj sami zaženete **strežnik in odjemalca**;
vzorec pa ne uvede ne enega ne drugega.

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

> **Sestavljajo jih.** Orkestrator, ki ga ustvarite z uporabo `HandoffBuilder` lahko vključuje **oddaljene agente A2A**
> kot udeležence — od usmerjanja znotraj procesa do storitev, ki lahko delujejo kjer koli.

---

## 2. Gradniki A2A

A2A je **odprt protokol** (in ni specifičen za Microsoft), zato lahko agenta A2A uporabljajo Microsoft
Agent Framework, LangGraph, koda po meri ali nabor orodij drugega podjetja. Pomembni so štirje koncepti:

- **Kartica agenta** — majhen dokument JSON, objavljen na naslovu
  `/.well-known/agent-card.json`, ki vsebuje podatke o imenu agenta, **opisu, URL-ju, različici,
  veščinah in zmožnostih**. . Tako odjemalec **odkrije** zmogljivosti oddaljenega agenta.
- **Veščine** — navedena opravila, ki jih agent lahko izvaja (`id`, `name`, `description`, `tags`,
  `examples`). Odjemalci (in modeli) na podlagi njih presodijo, ali bodo poklicali agenta.
- **Opravila** — storitev lahko neposredno vrne sporočilo ali pa zahtevo spremlja kot **opravilo** (v čakanju →
  v izvajanju → dokončano/neuspešno). Ta strežnik opravila spremlja v pomnilniku in objavi agentovo
  pretakano besedilo kot **artefakt**: — izhod, ki ga odjemalec prebere iz dokončanega opravila.
- **Odkrivanje** — odjemalec, ki pozna samo URL, pridobi kartico agenta in izve, kako ga poklicati.

---

## 3. Izpostavitev agenta kot storitve A2A — `a2a_server.py`

Del **ustvarjanja/in streženja** ovije pomočnika za kodiranje z uporabo `A2AExecutor`. V
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` se izvedeta dve stvari. Prvič, njegova kartica agenta
opredeli `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: odjemalec
izve, kam poslati sporočilo in kako ga kodirati. Drugič, strežnik doda dve poti:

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

Upoštevajte, da je koda agenta **nespremenjena** — `A2AExecutor` obstoječega agenta prilagodi protokolu.
Vzorčna funkcija `FoundryTextExecutor` ohrani eno podrobnost toka Responses: končni
posnetek besedila **zamenja** pretakane dele, namesto da bi odgovor dodala še enkrat.
Kartica agenta omogoča, da je agent **odkrit** vsem odjemalcem A2A.

---

## 4. Uporaba oddaljenega agenta — `a2a_client.py`

Del **uporabe** se poveže z oddaljenim agentom **prek URL-ja**, , pridobi njegovo kartico agenta in ga pokliče
natanko tako kot lokalnega agenta. Oglejte si [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Tukaj `url` je osnovni URL zaupanja vrednega strežnika. Če podate samo `url` , bi `A2AAgent` ustvaril
minimalno kartico namesto pridobitve objavljene kartice.

To je bistvo A2A: z vidika klicatelja se oddaljeni agent obnaša kot vsak drug
`agent_framework` agent, zato ga lahko vključite v potek dela ali mu predate opravilo — čeprav deluje
v drugem procesu in na drugem računalniku ter ga upravlja druga ekipa.

### Zaženite vse od začetka do konca

Te ukaze zaženite iz **korenske mape repozitorija**, z okoljem tečaja v obeh terminalih.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Odziv pomočnika za kodiranje bo prispel prek protokola A2A. Odprite
`http://localhost:9000/.well-known/agent-card.json` v brskalniku, da si ogledate objavljeno kartico agenta.
Če so vrata 9000 zasedena, spremenite oba vnosa `A2A_PORT` in `A2A_SERVER_URL` v `.env`. Ohranite `A2A_HOST`
na povratni zanki: predstavitev nima **preverjanja pristnosti**. . Strežnik zaustavite s Ctrl+C.

**Brez Azure:** zaženite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Preizkus A2A
zažene strežnik na razpoložljivih vratih povratne zanke, odkrije kartico agenta in pošlje dejansko zahtevo
JSON-RPC prek `A2AAgent`. Modelnega agenta nadomesti deterministični agent.

---

## 5. Vidiki za podjetja

Pretvorba agentov v omrežne storitve prinaša enake izzive kot vsak porazdeljeni sistem —
in še nekaj posebnosti umetne inteligence:

- **Identiteta in preverjanje pristnosti.** Polji v kartici agenta `security_schemes` in `security_requirements`
  **opisujeta**, preverjanje pristnosti, vendar ga ne uveljavljata. Pred uvedbo uveljavite preverjanje pristnosti in
  pooblastite vsakega klicatelja za opravilo in ID-je konteksta. Odjemalci lahko poverilnice priložijo z
  `auth_interceptor`; za omrežne enakovredne agente uporabljajte HTTPS in zaupanja vredne URL-je agentov.
- **Upravljanje.** Združite A2A z [Toolboxom iz lekcije 6](../lesson-6-toolbox/README.md): oddaljeni
  agent je mogoče objaviti kot **orodje A2A** v upravljanem Toolboxu, tako da se RBAC, vstavljanje poverilnic
  in pravilniki zaščitnih mehanizmov uveljavljajo centralno.
- **Opazljivost.** Zahteva zdaj prečka meje procesov, zato med klicem posredujte podatke za sledenje.
  Omogočite [opazljivost Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) v **orkestratorju** in v vsakem
  oddaljenem agentu, da dobite enotno sled od začetka do konca.
- **Različice.** Kartica agenta vsebuje polje `version`. Obravnavajte jo kot API: dodatne spremembe so varne;
  za spremembo pogodbe veščine potrebujete novo različico in prehodno obdobje za uporabnike.
- **Zanesljivost.** Oddaljeni agenti lahko odpovedo neodvisno. Nastavite časovne omejitve (`A2AAgent(timeout=...)`) in
  poskrbite za delne odpovedi. `InMemoryTaskStore` ob ponovnem zagonu izgubi opravila; produkcijske replike potrebujejo
  skupno trajno shrambo s preverjanjem lastništva.
- **Stroški.** Oddaljeni agent lahko izvede nič, enega ali več klicev modela. Razpošiljanje lahko pomnoži porabo žetonov
  ; raje usmerite zahtevo k **enem** ustreznem agentu, kot da jo razpošljete mnogim.

Za agenta, ki naj se namesto takojšnjega klica drugega agenta zažene pozneje po urniku ali dogodku, glejte
[lekcijo 10: rutine](../lesson-10-routines/README.md) (predogled).

---

## Praktične vaje

1. **Dodajte drugo storitev.** Kopirajte `a2a_server.py` in izpostavite agenta **employee-search** na vratih
   9001 z lastno kartico agenta in veščinami. Zaženite oba agenta in poskrbite, da ju odjemalec pokliče.
2. **Orkestrirajte oddaljene enakovredne agente.** Ustvarite majhen `HandoffBuilder` (ali preprost usmerjevalnik) z udeleženci, ki
   vključujejo dve `A2AAgent`s, ki kažeta na vaši storitvi. Poizvedbo usmerite k ustreznemu agentu.
3. **Zavarujte ga.** Odjemalcu dodajte `auth_interceptor` in na strežniku zahtevajte žeton nosilca.
   Kaj se zgodi, če žeton manjka? Kje bi ga shranili v produkciji?
4. **Predaja ali A2A.** Napišite dva kratka odstavka: kdaj bi obdržali predajo znotraj procesa iz
   lekcije 2 in kdaj je upravičena dodatna zapletenost A2A? Za vsako možnost navedite konkreten primer.

---

## Viri

- [Gostovanje agentov A2A v lastni infrastrukturi — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Zmožnosti potekov dela in orkestracija več agentov — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikacija protokola A2A](https://a2a-protocol.org/)
- [Komplet za razvoj A2A za Python (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Povezovanje s končno točko A2A iz storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti na podlagi pozivov v storitvi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba orodja Microsoft Copilot harness z agenti na podlagi pozivov (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Objava orodja Microsoft Copilot harness in odpornost gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja Microsoft Copilot harness v Copilot Studiu](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov z mehanizmom po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija ogrodja Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Povezovanje z oddaljenimi agenti A2A z ogrodjem Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Prejšnja lekcija:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->