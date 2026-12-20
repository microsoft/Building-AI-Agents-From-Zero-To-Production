# Lekcija 7: Orkestracija više agenata i komunikacija agent-agent (A2A)

Nakon [Lekcija 6](../lesson-6-toolbox/README.md) možete izraditi upravljane alate i hostane agente.
No stvarni sustavi rijetko koriste **jednog** agenta. Kako se širite, povezujete **mnogo** agenata — neke
posjedujete, neke druge timove, a neki rade u drugim organizacijama. Ova je lekcija o
tome kako agenti rade **zajedno**.

Već ste upoznali jedan oblik dizajna s više agenata u
[Lekcija 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): uzorak **predaje**
u kojem agent za trijažu usmjerava zahtjeve stručnjacima **unutar jednog procesa**. Ova lekcija ide
jednu razinu više — na **Agent-agent (A2A)**, otvoreni protokol za agente koji rade kao neovisne
**umrežene usluge** i pozivaju jedni druge preko granica procesa, timova i organizacija.

## Ciljevi učenja

Na kraju ove lekcije moći ćete:

- Objasniti razliku između **orkestracije unutar procesa** (predajnih/tijekova rada) i
  **komunikacije agent-agent (A2A)** te odabrati odgovarajući pristup.
- Opisati gradivne elemente A2A-a: **kartice agenta**, **vještine**, **zadatke**, i **otkrivanje**.
- **Izložiti** agenta Microsoft Agent Framework kao uslugu A2A pomoću `A2AExecutor`.
- **Koristiti** udaljenog agenta kao umreženog ravnopravnog sudionika pomoću `A2AAgent`.
- Primijeniti aspekte poslovnog okruženja na A2A: **sigurnost, identitet, upravljanje, vidljivost i troškove**.

---

## Preduvjeti

1. Završena [Lekcija 2](../lesson-2-agent-development/README.md) (razvoj i orkestracija agenata).
2. Za **poslužitelj**, projekt **Microsoft Foundry** s `gpt-5-codex` implementacijom i
   **Azure CLI** s autentificiranim korisnikom `az login`. Lokalni klijent ne treba vjerodajnice za Azure.
3. **Python 3.12+** s instaliranim ovisnostima kolegija (`python -m pip install -r requirements.txt`
   iz korijenske mape repozitorija). `agent-framework-a2a` **adapter** je pretpregledna verzija; primjer koristi
   Python SDK za A2A 1.x s dodatkom `http-server` i Uvicorn za posluživanje HTTP-a.
4. Postavite `FOUNDRY_PROJECT_ENDPOINT` u korijenskoj mapi `.env`. Ako vaša implementacija za kodiranje ima prilagođeni
   naziv, postavite `FOUNDRY_CODING_MODEL` na taj naziv; zadana je vrijednost `gpt-5-codex`.

---

## 1. Dva načina suradnje agenata

Ne postoji jedan jedini obrazac za „više agenata”. Odaberite onaj koji odgovara vašoj **granici**:

| Obrazac | Mjesto izvođenja agenata | Način povezivanja | Koristite kada |
|---------|------------------|------------------|----------|
| **Predaja / tijek rada** (Lekcija 2) | Jedan proces, jedna baza koda | Graf u memoriji (`HandoffBuilder`, `WorkflowBuilder`) | Vi ste vlasnik svih agenata i implementirate ih zajedno. |
| **Agent-agent (A2A)** (ova lekcija) | Zasebne usluge, zasebni životni ciklusi | Otvoreni **protokol A2A** putem HTTP-a, uz otkrivanje preko **kartica agenata** | Agenti su u vlasništvu različitih timova/ili organizacija, skaliraju se neovisno ili su izrađeni u različitim okvirima. |

Predaja se odnosi na **usmjeravanje unutar aplikacije**. A2A se odnosi na **povezivanje agenata kao
neovisnih usluga** — ekvivalent prelaska s poziva funkcija na mikrousluge za agente.

Prilagođena orkestracija više agenata i umreženi A2A ravnopravni sudionici koje ovdje izrađujete pripadaju
**putu hostanih agenata** u Foundryju; Microsoft 365 Copilot **agenti prilagođenog mehanizma** također podržavaju
scenarije agent-agent.
Microsoft Copilot harness **(pretpregledu)** u Foundryju može delegirati ugrađenim podagentima, ali
to nije isto što i neovisno implementirani, umreženi A2A ravnopravni sudionici.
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

> **Oni se mogu povezati.** Orkestrator koji izradite pomoću `HandoffBuilder` može uključivati **udaljene A2A agente**
> kao sudionike — usmjeravanje unutar procesa prema uslugama koje se mogu izvoditi bilo gdje.

---

## 2. Gradivni elementi A2A-a

A2A je **otvoreni protokol** (koji nije specifičan za Microsoft), pa agent A2A može koristiti Microsoft
Agent Framework, LangGraph, prilagođeni kod ili skup tehnologija neke druge tvrtke. Važna su četiri koncepta:

- **Kartica agenta** — mali JSON dokument, objavljen na adresi
  `/.well-known/agent-card.json`, koji oglašava agentov **naziv, opis, URL, verziju,
  vještine i mogućnosti**. Tako klijent **otkriva** što udaljeni agent može učiniti.
- **Vještine** — deklarirane mogućnosti agenta (`id`, `name`, `description`, `tags`,
  `examples`). Klijenti (i modeli) na temelju njih odlučuju hoće li pozvati agenta.
- **Zadaci** — usluga može izravno vratiti poruku ili pratiti zahtjev kao **zadatak** (poslan →
  u tijeku → dovršen/neuspješan). Ovaj poslužitelj prati zadatke u memoriji i objavljuje agentov
  preneseni tekst kao **artefakt**: izlaz koji klijent čita iz dovršenog zadatka.
- **Otkrivanje** — klijent kojem je poznat samo URL dohvaća karticu agenta i saznaje kako pozvati agenta.

---

## 3. Izlaganje agenta kao A2A usluge — `a2a_server.py`

Strana za **izgradnju/i posluživanje** obavija pomoćnika za kodiranje pomoću `A2AExecutor`. U
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` se rade dvije stvari. Prvo, njegova kartica agenta
deklarira `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klijent
saznaje kamo poslati poruku i kako je kodirati. Drugo, poslužitelj postavlja dvije rute:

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

Primijetite da je kod agenta **neizmijenjen** — `A2AExecutor` prilagođava vaš postojeći agent protokolu.
Uzorak `FoundryTextExecutor` čuva jedan detalj toka Responses: konačna
snimka teksta **zamjenjuje** dijelove toka umjesto da drugi put doda odgovor.
Kartica agenta omogućuje da ga **otkrije** svaki A2A klijent.

---

## 4. Korištenje udaljenog agenta — `a2a_client.py`

Strana za **korištenje** povezuje se s udaljenim agentom **preko URL-a**, dohvaća njegovu karticu agenta i poziva ga
jednako kao lokalnog agenta. Pogledajte [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Ovdje `url` je osnovni URL pouzdanog poslužitelja. Ako proslijedite samo `url` funkciji `A2AAgent` izradila bi se
minimalna kartica umjesto dohvaćanja objavljene kartice.

Upravo je to bit A2A-a: iz perspektive pozivatelja udaljeni agent ponaša se kao bilo koji drugi
`agent_framework` agent, pa ga možete umetnuti u tijek rada ili mu predati zadatak — iako se izvodi
u drugom procesu, na drugom računalu i u vlasništvu je drugog tima.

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
na loopback sučelju: demonstracija nema **autentifikaciju**. Zaustavite poslužitelj pomoću Ctrl+C.

**Bez Azurea:** pokrenite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
test pokreće poslužitelj na dostupnom loopback priključku, otkriva karticu agenta i šalje stvarni
zahtjev JSON-RPC putem `A2AAgent`. Modelom upravljani agent zamijenjen je determinističkim agentom.

---

## 5. Aspekti poslovnog okruženja

Pretvaranje agenata u umrežene usluge uvodi iste probleme kao i svaki distribuirani sustav —
uz nekoliko dodatnih, specifičnih za AI:

- **Identitet i autentifikacija.** Kartica agenta sadrži `security_schemes` i `security_requirements`
  **opisuju**, , ali ne provode autentifikaciju. Prije implementacije nametnite autentifikaciju i
  autorizirajte zadatak i kontekstne ID-jeve svakog pozivatelja. Klijenti mogu priložiti vjerodajnice pomoću
  `auth_interceptor`; za umrežene ravnopravne sudionike koristite HTTPS i pouzdane URL-ove agenata.
- **Upravljanje.** Kombinirajte A2A s [alatnim okvirom iz Lekcije 6](../lesson-6-toolbox/README.md): udaljeni
  agent može se objaviti kao **A2A alat** unutar upravljanog alatnog okvira, tako da se RBAC, umetanje vjerodajnica
  i pravila zaštitnih ograda primjenjuju centralno.
- **Vidljivost.** Zahtjev sada prelazi granice procesa, stoga propagirajte praćenje kroz cijeli poziv.
  Omogućite [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) na **orkestratoru** i na
  svakom udaljenom agentu kako biste dobili jedno praćenje od početka do kraja.
- **Verzioniranje.** Kartica agenta sadrži `version`. Tretirajte je kao API: dodatne su promjene sigurne;
  promjena ugovora vještine koja narušava kompatibilnost zahtijeva novu verziju i razdoblje za migraciju korisnika.
- **Pouzdanost.** Udaljeni agenti otkazuju neovisno jedni o drugima. Postavite vremenska ograničenja (`A2AAgent(timeout=...)`) i
  obradite djelomične pogreške. `InMemoryTaskStore` pri ponovnom pokretanju gubi zadatke; produkcijske replike trebaju
  zajedničku, trajnu pohranu s provjerama vlasništva.
- **Troškovi.** Udaljeni agent može izvršiti nula, jedan ili više poziva modelu. Paralelno slanje zahtjeva može umnožiti potrošnju
  tokena; radije usmjerite zahtjev prema **jednom** prikladnom agentu nego da ga emitira prema mnogima.

Za agenta koji bi se trebao pokrenuti kasnije prema rasporedu ili događaju, umjesto da odmah pozove drugog agenta, pogledajte
[Lekcija 10: rutine](../lesson-10-routines/README.md) (pretpregled).

---

## Praktične vježbe

1. **Dodajte drugu uslugu.** Kopirajte `a2a_server.py` kako biste izložili agenta **employee-search** na priključku
   9001, s vlastitom karticom agenta i vještinama. Pokrenite obje usluge i neka ih klijent pozove.
2. **Orkestrirajte udaljene ravnopravne sudionike.** Izradite mali `HandoffBuilder` (ili obični usmjerivač) čiji sudionici
   uključuju dva `A2AAgent`agenta usmjerena na vaše dvije usluge. Usmjerite upit odgovarajućem agentu.
3. **Osigurajte ga.** Dodajte `auth_interceptor` klijentu i zahtijevajte token nositelja na poslužitelju.
   Što se pokvari ako token nedostaje? Gdje biste pohranili token u produkciji?
4. **Predaja u odnosu na A2A.** Napišite dva kratka odlomka: kada biste zadržali predaju unutar procesa iz
   Lekcije 2, a kada je opravdana dodatna složenost A2A-a? Navedite konkretan primjer za svaki slučaj.

---

## Resursi

- [Samostalno hostani agenti A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Mogućnosti tijeka rada i orkestracija više agenata — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikacija protokola A2A](https://a2a-protocol.org/)
- [Python SDK za A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Povezivanje s krajnjom točkom A2A iz Foundry Agent Servicea](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s upitima u Foundry Agent Serviceu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje Microsoft Copilot harnessa s agentima s upitima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harnessa i otpornost hostanih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće Microsoft Copilot harness u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata prilagođenog mehanizma za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s Foundry Agent Serviceom](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Povezivanje s udaljenim agentima A2A pomoću Microsoft Agent Frameworka](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Prethodno:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->