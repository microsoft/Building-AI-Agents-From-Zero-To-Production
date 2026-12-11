# Lekcija 7: Orkestracija više agenata i komunikacija agentu s agentom (A2A)

Nakon [Lekcije 6](../lesson-6-toolbox/README.md) možete izrađivati upravljane alate i hostirane agente.
No stvarni sustavi rijetko koriste **jednog** agenta. Kako sustav raste, povezujete **mnogo** agenata — neke
posjedujete vi, neke drugi timovi, a neki rade u drugim organizacijama. Ova je lekcija posvećena tome
kako agenti rade **zajedno**.

Već ste upoznali jedan oblik dizajna s više agenata u
[Lekciji 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): uzorak **predaje**
, u kojem agent za trijažu usmjerava zahtjeve specijalistima **unutar jednog procesa**. U ovoj lekciji idemo
jednu razinu više — na **komunikaciju agentu s agentom (A2A)**, , otvoreni protokol za agente koji rade kao neovisne
**umrežene usluge** i međusobno komuniciraju preko granica procesa, timova i organizacija.

## Ciljevi učenja

Na kraju ove lekcije moći ćete:

- Objasniti razliku između **orkestracije unutar procesa** (tijekova rada s/predajom) i
  **komunikacije agentu s agentom (A2A)** te odabrati odgovarajući pristup.
- Opisati temeljne gradivne elemente A2A-a: **karticu agenta**, **vještine**, **zadatke**, i **otkrivanje**.
- **Izložiti** agenta Microsoft Agent Framework kao A2A uslugu pomoću `A2AExecutor`.
- **Koristiti** udaljenog agenta kao umreženog ravnopravnog sudionika pomoću `A2AAgent`.
- Primijeniti na A2A pitanja važna za poduzeća: **sigurnost, identitet, upravljanje, vidljivost i troškove**.

---

## Preduvjeti

1. Dovršena [Lekcija 2](../lesson-2-agent-development/README.md) (razvoj agenata i orkestracija).
2. Za **poslužitelj**, vam je potreban projekt **Microsoft Foundry** s implementacijom `gpt-5-codex` i
   **Azure CLI** s autentificiranom sesijom `az login`. Lokalni klijent ne treba vjerodajnice za Azure.
3. **Python 3.12+** s instaliranim ovisnostima kolegija (`python -m pip install -r requirements.txt`
   iz korijenske mape repozitorija). Adapter `agent-framework-a2a` **je** u pretpregledu; primjer koristi
   Python SDK za A2A 1.x s dodatkom `http-server` i Uvicornom za posluživanje HTTP-a.
4. Postavite `FOUNDRY_PROJECT_ENDPOINT` u korijenskoj mapi `.env`. Ako vaša implementacija za kodiranje ima prilagođeni naziv, postavite
   na taj naziv; zadana je vrijednost `FOUNDRY_CODING_MODEL` . `gpt-5-codex`.

---

## 1. Dva načina na koja agenti surađuju

Ne postoji jedinstveni uzorak za „više agenata”. Odaberite onaj koji odgovara vašoj **granici**:

| Uzorak | Mjesto izvođenja agenata | Način povezivanja | Primjena |
|---------|------------------|------------------|----------|
| **Predaja / tijek rada** (Lekcija 2) | Jedan proces, jedna baza koda | Graf u memoriji (`HandoffBuilder`, `WorkflowBuilder`) | Vi upravljate svim agentima i zajedno ih implementirate. |
| **Komunikacija agentu s agentom (A2A)** (ova lekcija) | Zasebne usluge, zasebni životni ciklusi | Otvoreni **protokol A2A** putem HTTP-a, uz otkrivanje pomoću **kartica agenata** | Agenti su u vlasništvu različitih timova/ili organizacija, neovisno se skaliraju ili su izrađeni u različitim okvirima. |

Predaja se odnosi na **usmjeravanje unutar aplikacije**. A2A se odnosi na **povezivanje agenata kao
neovisnih usluga** — ekvivalent prelaska s poziva funkcija na mikrousluge za agente.

Prilagođena orkestracija više agenata i umreženi A2A ravnopravni sudionici koje ovdje izrađujete pripadaju putu
**hostiranih agenata** u Foundryju; Microsoft 365 Copilot **agenti prilagođenog mehanizma** također podržavaju
scenarije komunikacije agentu s agentom.
Okruženje Microsoft Copilot **(u pretpregledu)** u Foundryju može delegirati zadatke ugrađenim podagentima, ali
to nije isto što i granica između neovisno implementiranih, umreženih A2A ravnopravnih agenata.
Foundryjev [upravljani A2A alat](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
zaseban je način za **pozivanje** udaljenih agenata: `a2a` za protokol 1.0 općenito je dostupan;
`a2a_preview` za protokol 0.3 i dalje je u pretpregledu. Ovdje sami pokrećete **poslužitelj i klijent**;
nijedno od njih primjer ne implementira.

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

> **Sastavljaju se.** Orkestrator koji izradite pomoću `HandoffBuilder` može uključivati **udaljene A2A agente**
> kao sudionike — usmjeravanje unutar procesa prema uslugama koje mogu raditi bilo gdje.

---

## 2. Temeljni gradivni elementi A2A-a

A2A je **otvoreni protokol** (koji nije specifičan za Microsoft), pa agenta A2A mogu koristiti Microsoft
Agent Framework, LangGraph, prilagođeni kod ili platforma neke druge tvrtke. Važna su četiri pojma:

- **Kartica agenta** — mali JSON dokument, objavljen na adresi
  `/.well-known/agent-card.json`, koji oglašava **naziv, opis, URL, verziju,
  vještine i mogućnosti agenta**. Tako klijent **otkriva** što udaljeni agent može učiniti.
- **Vještine** — deklarirane mogućnosti agenta (`id`, `name`, `description`, `tags`,
  `examples`). Klijenti (i modeli) na temelju njih odlučuju hoće li pozvati agenta.
- **Zadaci** — usluga može izravno vratiti poruku ili pratiti zahtjev kao **zadatak** (poslan →
  u tijeku → dovršen/neuspješan). Ovaj poslužitelj prati zadatke u memoriji i objavljuje agentov
  tekst kao **artefakt**: — rezultat koji klijent čita iz dovršenog zadatka.
- **Otkrivanje** — klijent kojem je zadan samo URL dohvaća karticu agenta i saznaje kako ga pozvati.

---

## 3. Izložite agenta kao A2A uslugu — `a2a_server.py`

Strana za **izgradnju i/posluživanje** omata pomoćnika za kodiranje pomoću `A2AExecutor`. U
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` se rade dvije stvari. Prvo, kartica agenta
deklarira `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klijent
saznaje kamo poslati poruku i kako je kodirati. Drugo, poslužitelj registrira dvije rute:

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

Primijetite da je kod agenta **nepromijenjen** — `A2AExecutor` prilagođava vaš postojeći agent protokolu.
Uzorak `FoundryTextExecutor` zadržava jedan detalj toka Responses: konačna
tekstna snimka **zamjenjuje** dijelove toka umjesto da odgovor doda još jednom.
Kartica agenta omogućuje njegovo **otkrivanje** svakom A2A klijentu.

---

## 4. Korištenje udaljenog agenta — `a2a_client.py`

Strana za **korištenje** povezuje se s udaljenim agentom **putem URL-a**, dohvaća njegovu karticu agenta i poziva ga
baš kao lokalnog agenta. Pogledajte [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Ovdje `url` je osnovni URL pouzdanog poslužitelja. Ako proslijedite samo `url` u `A2AAgent` izradila bi se
minimalna kartica umjesto dohvaćanja objavljene kartice.

Upravo je to smisao A2A-a: za pozivatelja se udaljeni agent ponaša kao bilo koji drugi
`agent_framework` agent, pa ga možete uključiti u tijek rada ili mu predati zadatak — iako radi
u drugom procesu, na drugom računalu i u vlasništvu drugog tima.

### Pokrenite sve od početka do kraja

Pokrenite ove naredbe iz **korijenske mape repozitorija**, uz okruženje kolegija u oba terminala.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Vidjet ćete kako odgovor pomoćnika za kodiranje stiže putem protokola A2A. Otvorite
`http://localhost:9000/.well-known/agent-card.json` u pregledniku da biste vidjeli objavljenu karticu agenta.
Ako je priključak 9000 zauzet, promijenite i `A2A_PORT` i `A2A_SERVER_URL` u `.env`. Ostavite `A2A_HOST`
na loopback sučelju: demonstracija nema **autentifikaciju**. . Zaustavite poslužitelj pomoću Ctrl+C.

**Bez Azurea:** pokrenite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
pokreće poslužitelj na dostupnom loopback priključku, otkriva karticu agenta i šalje stvarni
JSON-RPC zahtjev putem `A2AAgent`. Modelom upravljani agent zamjenjuje se determinističkim agentom.

---

## 5. Pitanja važna za poduzeća

Pretvaranje agenata u umrežene usluge uvodi ista pitanja kao i svaki distribuirani sustav —
uz nekoliko posebnosti povezanih s umjetnom inteligencijom:

- **Identitet i autentifikacija.** Polja kartice agenta `security_schemes` i `security_requirements`
  **opisuju**, autentifikaciju, ali je ne provode. Prije implementacije nametnite autentifikaciju i
  ovlastite svakog pozivatelja za zadatak i kontekstne ID-ove. Klijenti mogu priložiti vjerodajnice pomoću
  `auth_interceptor`; za umrežene agente koristite HTTPS i pouzdane URL-ove.
- **Upravljanje.** Kombinirajte A2A s [Toolboxom iz Lekcije 6](../lesson-6-toolbox/README.md): udaljeni
  agent može se objaviti kao **A2A alat** unutar upravljanog toolboxa, tako da se RBAC, umetanje vjerodajnica
  i pravila zaštitnih ograda primjenjuju centralno.
- **Vidljivost.** Zahtjev sada prelazi granice procesa, zato prenesite praćenje kroz cijeli poziv.
  Omogućite [Foundry Observability / i OpenTelemetry](../lesson-3-agent-evals/README.md) na **orkestratoru** i na
  svakom udaljenom agentu kako biste dobili jedno praćenje od početka do kraja.
- **Verzioniranje.** Kartica agenta sadrži `version`. Tretirajte je kao API: dodatne promjene su sigurne;
  promjena ugovora neke vještine koja narušava kompatibilnost zahtijeva novu verziju i razdoblje za migraciju korisnika.
- **Pouzdanost.** Udaljeni agenti mogu otkazati neovisno jedni o drugima. Postavite vremenska ograničenja (`A2AAgent(timeout=...)`) i
  obradite djelomične kvarove. `InMemoryTaskStore` pri ponovnom pokretanju gubi zadatke; produkcijske replike trebaju
  zajedničku trajnu pohranu s provjerama vlasništva.
- **Troškovi.** Udaljeni agent može uputiti nula, jedan ili više poziva modelu. Razgranavanje može umnožiti potrošnju
  tokena; radije usmjerite zahtjev prema **jednom** prikladnom agentu nego da ga šaljete svima.

Za agenta koji se treba pokrenuti kasnije prema rasporedu ili događaju, umjesto da odmah pozove drugog agenta, pogledajte
[Lekciju 10: rutine](../lesson-10-routines/README.md) (u pretpregledu).

---

## Praktične vježbe

1. **Dodajte drugu uslugu.** Kopirajte `a2a_server.py` kako biste izložili agenta **employee-search** na priključku
   9001, s vlastitom karticom agenta i vještinama. Pokrenite obje usluge i neka ih klijent pozove.
2. **Orkestrirajte udaljene ravnopravne agente.** Izradite mali `HandoffBuilder` (ili obični usmjerivač) čiji
   sudionici `A2AAgent`uključuju dva agenta koji upućuju na vaše dvije usluge. Usmjerite upit odgovarajućem agentu.
3. **Osigurajte ga.** Dodajte `auth_interceptor` klijentu i na poslužitelju zahtijevajte token nositelja.
   Što se pokvari ako token nedostaje? Gdje biste token pohranili u produkciji?
4. **Predaja nasuprot A2A-u.** Napišite dva kratka odlomka: kada biste zadržali predaju unutar procesa iz
   Lekcije 2, a kada je opravdana dodatna složenost A2A-a? Navedite konkretan primjer za svaki slučaj.

---

## Resursi

- [Samostalno hostiranje agenata A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Mogućnosti tijekova rada i orkestracija više agenata — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikacija protokola A2A](https://a2a-protocol.org/)
- [Python SDK za A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Povezivanje s krajnjom točkom A2A iz Foundry Agent Servicea](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti promptova u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje okruženja Microsoft Copilot s agentima promptova (u pretpregledu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava okruženja Microsoft Copilot i otpornost hostiranih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće okruženje Microsoft Copilot u usluzi Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata prilagođenog mehanizma za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Povezivanje s udaljenim A2A agentima pomoću Microsoft Agent Frameworka](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Prethodno:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->