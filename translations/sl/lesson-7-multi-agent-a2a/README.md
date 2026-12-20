# Lekcija 7: Orkestracija več agentov in komunikacija med agenti (A2A)

Po [Lekciji 6](../lesson-6-toolbox/README.md) lahko ustvarite upravljana orodja in gostovane agente.
Toda resnični sistemi le redko uporabljajo **enega** agenta. Ko se obseg povečuje, povezujete **številne** agente — nekatere
imate v lasti vi, nekatere druge ekipe, nekateri pa delujejo v povsem drugih organizacijah. Ta lekcija obravnava
kako agenti delujejo **skupaj**.

Z eno obliko zasnove z več agenti ste se že srečali v
[lekciji 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): vzorcu **predaje**
, pri katerem agent za triažo zahteve usmerja k specialistom **znotraj enega procesa**. Ta lekcija gre
raven višje — k **komunikaciji med agenti (A2A)**, odprtemu protokolu za agente, ki delujejo kot neodvisne
**omrežne storitve** in med seboj komunicirajo prek meja procesov, ekip in organizacij.

## Učni cilji

Ob koncu te lekcije boste znali:

- Pojasniti razliko med **orkestracijo znotraj procesa** (predajnimi/poteki dela) in
  **komunikacijo med agenti (A2A)** ter izbrati ustrezno možnost.
- Opisati gradnike A2A: **kartico agenta**, **spretnosti**, **opravila**, in **odkrivanje**.
- **Izpostaviti** agenta Microsoft Agent Framework kot storitev A2A z uporabo `A2AExecutor`.
- **Uporabiti** oddaljenega agenta kot omrežnega enakovrednega člana z uporabo `A2AAgent`.
- Upoštevati pomisleke podjetij pri A2A: **varnost, identiteto, upravljanje, opazljivost in stroške**.

---

## Predpogoji

1. Opravljena [lekcija 2](../lesson-2-agent-development/README.md) (razvoj in orkestracija agentov).
2. Za **strežnik**, projekt **Microsoft Foundry** z `gpt-5-codex` uvedbo, in
   **Azure CLI** z overjeno prijavo `az login`. Lokalni odjemalec ne potrebuje poverilnic Azure.
3. **Python 3.12+** z nameščenimi odvisnostmi za tečaj (`python -m pip install -r requirements.txt`
   iz korenske mape repozitorija). `agent-framework-a2a` **Prilagojevalnik** je v predizdajni različici; vzorec uporablja
   SDK za A2A Python 1.x z dodatkom `http-server` in Uvicorn za streženje HTTP.
4. Nastavite `FOUNDRY_PROJECT_ENDPOINT` v korenski mapi `.env`. Če ima vaša uvedba modela za kodiranje ime po meri, nastavite
   na to ime; privzeto je `FOUNDRY_CODING_MODEL` 75 `gpt-5-codex`.

---

## 1. Dva načina sodelovanja agentov

Ne obstaja en sam vzorec za »več agentov«. Izberite tistega, ki ustreza vaši **meji**:

| Vzorec | Kje se izvajajo agenti | Kako se povezujejo | Uporabite, kadar |
|---------|------------------|------------------|----------|
| **Predaja / poteka dela** (lekcija 2) | En proces, ena kodna zbirka | Graf v pomnilniku (`HandoffBuilder`, `WorkflowBuilder`) | Vsi agenti so vaši in jih uvajate skupaj. |
| **Komunikacija med agenti (A2A)** (ta lekcija) | Ločene storitve, ločeni življenjski cikli | Odprti **protokol A2A** prek HTTP, odkrivanje pa poteka prek **kartic agentov** | Agenti so v lasti različnih ekip/organizacij, se neodvisno prilagajajo obsegu ali so napisani v različnih ogrodjih. |

Predaja obravnava **usmerjanje znotraj aplikacije**. A2A pa **povezovanje agentov kot
neodvisnih storitev** — enakovredno prehodu od klicev funkcij k mikrostoritvam.

Orkestracija več agentov po meri in omrežni enakovredni agenti A2A, ki jih ustvarite tukaj, spadajo na pot
**gostovanih agentov** v Foundryju; Microsoft 365 Copilot **agenti z mehanizmom po meri** prav tako podpirajo
scenarije komunikacije med agenti.
Orodje Microsoft Copilot harness **(v predogledu)** v Foundryju lahko delegira opravila vgrajenim podagentom, vendar
to ni enaka meja kot pri neodvisno uvedenih omrežnih enakovrednih agentih A2A.
Orodje [upravljani A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
v Foundryju je ločen način za **klicanje** oddaljenih agentov: `a2a` za protokol 1.0 je splošno razpoložljivo;
`a2a_preview` za protokol 0.3 je še vedno v predogledu. Tukaj sami zaženete **strežnik in odjemalca**;
nobenega od njiju vzorec ne uvede.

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

> **Povezovanje.** Orkestrator, ki ga ustvarite z uporabo `HandoffBuilder` lahko vključuje **oddaljene agente A2A**
> kot udeležence — usmerjanje znotraj procesa do storitev, ki lahko delujejo kjer koli.

---

## 2. Gradniki A2A

A2A je **odprt protokol** (ki ni specifičen za Microsoft), zato lahko agenta A2A uporabljajo Microsoft
Agent Framework, LangGraph, koda po meri ali nabor orodij drugega podjetja. Pomembni so štirje pojmi:

- **Kartica agenta** — majhen dokument JSON, objavljen na naslovu
  `/.well-known/agent-card.json`, ki oglašuje agentovo **ime, opis, URL, različico,
  spretnosti in zmožnosti**. Tako odjemalec **odkrije** zmogljivosti oddaljenega agenta.
- **Spretnosti** — navedena opravila, ki jih agent lahko izvaja (`id`, `name`, `description`, `tags`,
  `examples`). Odjemalci (in modeli) jih uporabljajo pri odločitvi, ali bodo agenta poklicali.
- **Opravila** — storitev lahko vrne sporočilo neposredno ali pa zahtevo spremlja kot **opravilo** (oddano →
  v teku → dokončano/neuspešno). Ta strežnik opravila spremlja v pomnilniku in objavi agentovo
  pretočno besedilo kot **artefakt**: — izhod, ki ga odjemalec prebere iz dokončanega opravila.
- **Odkrivanje** — odjemalec, ki pozna samo URL, pridobi kartico agenta in izve, kako ga poklicati.

---

## 3. Izpostavite agenta kot storitev A2A — `a2a_server.py`

Stran **Build/serve** ovije pomočnika za kodiranje z uporabo `A2AExecutor`. V
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` sta dve nalogi. Prvič, njegova kartica agenta
deklarira `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: odjemalec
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

Opazite, da je koda agenta **nespremenjena** — `A2AExecutor` obstoječega agenta prilagodi protokolu.
Vzorec `FoundryTextExecutor` ohrani eno podrobnost toka Responses: končni
posnetek besedila **nadomesti** pretočne delce, namesto da bi odgovor dodal še enkrat.
Kartica agenta omogoča, da ga je mogoče **odkriti** z vsakim odjemalcem A2A.

---

## 4. Uporabite oddaljenega agenta — `a2a_client.py`

Stran **Consume** se poveže z oddaljenim agentom **prek URL-ja**, , pridobi njegovo kartico agenta in ga pokliče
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

Tukaj `url` je osnovni URL zaupanja vrednega strežnika. Če podate samo `url` v `A2AAgent` , bi ustvarili
minimalno kartico namesto pridobitve objavljene kartice.

To je bistvo A2A: z vidika klicatelja se oddaljeni agent vede kot kateri koli drug
`agent_framework` agent, zato ga lahko vključite v potek dela ali mu predate opravilo — čeprav deluje
v drugem procesu, na drugem računalniku in je v lasti druge ekipe.

### Zaženite od začetka do konca

Te ukaze zaženite iz **korenske mape repozitorija**, z uporabo okolja za tečaj v obeh terminalih.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Odgovor pomočnika za kodiranje bo prikazan prek protokola A2A. Odprite
`http://localhost:9000/.well-known/agent-card.json` v brskalniku, da si ogledate objavljeno kartico agenta.
Če je vrata 9000 zasedena, spremenite oba `A2A_PORT` in `A2A_SERVER_URL` v `.env`. Ohranite `A2A_HOST`
na naslovu povratne zanke: predstavitev nima **preverjanja pristnosti**. Strežnik ustavite s Ctrl+C.

**Brez Azure:** zaženite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Preizkus A2A
zažene strežnik na razpoložljivih vratih povratne zanke, odkrije kartico agenta in pošlje pravi
zahtevek JSON-RPC prek `A2AAgent`. Agenta, ki uporablja model, zamenja deterministični agent.

---

## 5. Pomisleki v podjetjih

Pretvorba agentov v omrežne storitve prinaša enake pomisleke kot vsak porazdeljeni sistem —
in še nekaj takih, ki so značilni za umetno inteligenco:

- **Identiteta in preverjanje pristnosti.** Polji kartice agenta `security_schemes` in `security_requirements`
  **opisujeta**, , vendar ne uveljavljata preverjanja pristnosti. Pred uvedbo uveljavite preverjanje pristnosti in
  odobrite opravila in kontekstne ID-je vsakega klicatelja. Odjemalci lahko poverilnice priložijo z uporabo
  `auth_interceptor`; za omrežne enakovredne agente uporabljajte HTTPS in zaupanja vredne URL-je agentov.
- **Upravljanje.** Združite A2A z [orodjarno iz lekcije 6](../lesson-6-toolbox/README.md): oddaljenega
  agenta je mogoče objaviti kot **orodje A2A** znotraj upravljane orodjarne, tako da se RBAC, vstavljanje poverilnic
  in pravilniki varovalnih mehanizmov uporabljajo centralno.
- **Opazljivost.** Zahteva zdaj prečka meje procesov, zato med klicem posredujte podatke sledenja.
  Omogočite [opazljivost v Foundryju / in OpenTelemetry](../lesson-3-agent-evals/README.md) na **obeh** sistemih: v
  orkestratorju in vsakem oddaljenem agentu, da dobite en sam sled od začetka do konca.
- **Različice.** Kartica agenta vsebuje `version`. Obravnavajte jo kot API: dodajanje je varno;
  za spremembo pogodbe spretnosti, ki ni združljiva za nazaj, pa potrebujete novo različico in obdobje za prehod uporabnikov.
- **Zanesljivost.** Oddaljeni agenti lahko odpovejo neodvisno drug od drugega. Nastavite časovne omejitve (`A2AAgent(timeout=...)`) in
  poskrbite za delne napake. `InMemoryTaskStore` ob ponovnem zagonu izgubi opravila; produkcijske replike potrebujejo
  skupno trajno shrambo s preverjanjem lastništva.
- **Stroški.** Oddaljeni agent lahko izvede nič, enega ali več klicev modela. Razvejanje lahko pomnoži porabo žetonov;
  raje usmerite zahtevo k **enemu** ustreznemu agentu, namesto da jo razpošljete številnim.

Za agente, ki naj se zaženejo pozneje po urniku ali dogodku, namesto da bi takoj poklicali drugega agenta, glejte
[lekcijo 10: rutine](../lesson-10-routines/README.md) (predogled).

---

## Praktične vaje

1. **Dodajte drugo storitev.** Kopirajte `a2a_server.py` za izpostavitev agenta **employee-search** na vratih
   9001 z lastno kartico agenta in spretnostmi. Zaženite oba agenta in poskrbite, da odjemalec pokliče vsakega.
2. **Orkestrirajte oddaljene enakovredne agente.** Ustvarite majhen `HandoffBuilder` (ali preprost usmerjevalnik) z udeleženci, ki
   vključujejo dva `A2AAgent`s, usmerjena na vaši storitvi. Poizvedbo usmerite k ustrezni storitvi.
3. **Zavarujte sistem.** Odjemalcu dodajte `auth_interceptor` in na strežniku zahtevajte žeton nosilca.
   Kaj se zgodi, če žeton manjka? Kje bi žeton shranili v produkcijskem okolju?
4. **Predaja ali A2A.** Napišite dva kratka odstavka: kdaj bi obdržali predajo znotraj procesa iz
   lekcije 2 in kdaj je dodatna zapletenost A2A upravičena? Za vsako možnost navedite konkreten primer.

---

## Viri

- [Samostojno gostovanje agentov A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Zmožnosti potekov dela in orkestracija več agentov — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikacija protokola A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Povezava z vstopno točko A2A iz Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents pozivov v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba orodja Microsoft Copilot harness z agents pozivov (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Obvestilo o orodju Microsoft Copilot harness in odpornosti gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki uporabljajo Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov z mehanizmom po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Povezovanje z oddaljenimi agenti A2A z Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Prejšnja stran:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->