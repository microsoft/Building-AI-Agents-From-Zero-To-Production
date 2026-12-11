# Lekcia 7: Orchestrácia viacerých agentov a komunikácia agent-to-agent (A2A)

Autor: [Lekcia 6](../lesson-6-toolbox/README.md) môžete vytvárať riadené nástroje a hostované agenty.
Skutočné systémy však zriedka používajú **jedného** agenta. Pri rozširovaní systému skladáte dohromady **mnoho** agentov — niektorých
vlastníte vy, niektorí patria iným tímom a niektorí bežia v úplne iných organizáciách. Táto lekcia sa zaoberá tým,
ako agenti spolupracujú **navzájom**.

S jednou podobou návrhu systému s viacerými agentmi ste sa už stretli v
[Lekcii 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): vzorom **odovzdania**
, pri ktorom agent na triedenie požiadaviek smeruje úlohy špecialistom **v rámci jedného procesu**. Táto lekcia ide
o úroveň vyššie — ku komunikácii **agent-to-agent (A2A)**, , otvorenému protokolu pre agentov, ktorí fungujú ako nezávislé
**sieťové služby** a volajú jeden druhého naprieč hranicami procesov, tímov a organizácií.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Vysvetliť rozdiel medzi **orchestráciou v rámci procesu** (odovzdávaním/úloh) a
  **komunikáciou agent-to-agent (A2A)** a vybrať si vhodný prístup.
- Opísať základné stavebné prvky A2A: **kartu agenta**, **schopnosti**, **úlohy**, a **zisťovanie**.
- **Sprístupniť** agenta Microsoft Agent Framework ako službu A2A pomocou `A2AExecutor`.
- **Použiť** vzdialeného agenta ako sieťového partnera pomocou `A2AAgent`.
- Uplatniť podnikové požiadavky na A2A: **zabezpečenie, identita, riadenie, pozorovateľnosť a náklady**.

---

## Predpoklady

1. Dokončili ste [Lekciu 2](../lesson-2-agent-development/README.md) (vývoj a orchestrácia agentov).
2. Pre **server**, potrebujete **projekt Microsoft Foundry** s `gpt-5-codex` nasadením a
   **Azure CLI** overené pomocou `az login`. Lokálny klient nepotrebuje poverenia Azure.
3. **Python 3.12+** s nainštalovanými závislosťami kurzu (`python -m pip install -r requirements.txt`
   z koreňového adresára úložiska). Adaptér `agent-framework-a2a` **je** v predbežnej verzii; ukážka používa
   Python SDK A2A verzie 1.x s doplnkom `http-server` a Uvicorn na poskytovanie HTTP.
4. Nastavte `FOUNDRY_PROJECT_ENDPOINT` v koreňovom adresári `.env`. Ak má vaše nasadenie kódovacieho modelu vlastný
   názov, nastavte `FOUNDRY_CODING_MODEL` na tento názov; predvolená hodnota je `gpt-5-codex`.

---

## 1. Dva spôsoby spolupráce agentov

Neexistuje jediný vzor pre „systém s viacerými agentmi“. Vyberte si taký, ktorý zodpovedá vašej **hranici**:

| Vzor | Kde bežia agenti | Ako sa prepájajú | Kedy použiť |
|---------|------------------|------------------|----------|
| **Odovzdanie / úlohy** (Lekcia 2) | Jeden proces, jedna kódová základňa | Graf v pamäti (`HandoffBuilder`, `WorkflowBuilder`) | Vlastníte všetkých agentov a nasadzujete ich spoločne. |
| **Agent-to-agent (A2A)** (táto lekcia) | Samostatné služby, samostatné životné cykly | Otvorený **protokol A2A** cez HTTP, pričom sa zisťujú prostredníctvom **kariet agentov** | Agenti patria rôznym tímom/alebo organizáciám, škálujú sa nezávisle alebo sú vytvorení v rôznych frameworkoch. |

Odovzdanie sa týka **smerovania v rámci aplikácie**. A2A sa týka **skladania agentov ako
nezávislých služieb** — ekvivalentu prechodu od volaní funkcií k mikroslužbám v prípade agentov.

Vlastná orchestrácia viacerých agentov a sieťoví partneri A2A, ktoré tu vytvoríte, patria do cesty
**hostovaného agenta** vo Foundry; agenti vlastného nástroja Microsoft 365 Copilot **vlastného nástroja** tiež podporujú
scenáre agent-to-agent.
Harnes Microsoft Copilot **(v predbežnej verzii)** vo Foundry môže delegovať úlohy vstavaným podagentom, ale
nejde o rovnakú hranicu ako pri nezávisle nasadených sieťových partneroch A2A.
Nástroj A2A služby Foundry [spravovaný nástroj A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
je samostatný spôsob, ako **volať** vzdialených agentov: `a2a` pre protokol 1.0 je všeobecne dostupný;
`a2a_preview` pre protokol 0.3 je stále v predbežnej verzii. Tu si sami spustíte **server aj klienta**;
ukážka nenasadzuje ani jeden z nich.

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

> **Spájajú sa.** Orchestrátor, ktorý vytvoríte pomocou `HandoffBuilder` môže mať **vzdialených agentov A2A**
> ako účastníkov — smerovanie v rámci procesu k službám, ktoré môžu bežať kdekoľvek.

---

## 2. Základné stavebné prvky A2A

A2A je **otvorený protokol** (ktorý nie je špecifický pre Microsoft), takže agenta A2A môžu používať Microsoft
Agent Framework, LangGraph, vlastný kód alebo platforma inej spoločnosti. Dôležité sú štyri pojmy:

- **Karta agenta** — malý dokument JSON zverejnený na adrese
  `/.well-known/agent-card.json`, ktorý uvádza **názov, popis, URL, verziu,
  schopnosti a funkcie**. Klient tak môže **zistiť** , čo vzdialený agent dokáže.
- **Schopnosti** — deklarované činnosti, ktoré agent dokáže vykonávať (`id`, `name`, `description`, `tags`,
  `examples`). Klienti (a modely) ich používajú na rozhodnutie, či agenta zavolajú.
- **Úlohy** — služba môže vrátiť správu priamo alebo sledovať požiadavku ako **úlohu** (odoslaná →
  prebieha → dokončená/zlyhala). Tento server sleduje úlohy v pamäti a zverejňuje agentov
  streamovaný text ako **artefakt**: — výstup, ktorý klient načíta z dokončenej úlohy.
- **Zisťovanie** — klientovi stačí URL, aby načítal kartu agenta a zistil, ako agenta volať.

---

## 3. Sprístupnenie agenta ako služby A2A — `a2a_server.py`

Strana **vytvárania/a poskytovania** obaľuje asistenta na kódovanie pomocou `A2AExecutor`. V
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` sa vykonávajú dve činnosti. Po prvé, karta agenta
deklaruje `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
zistí, kam odoslať správu aj ako ju zakódovať. Po druhé, server pridáva dve trasy:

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

Všimnite si, že kód agenta zostáva **nezmenený** — `A2AExecutor` — prispôsobí vášho existujúceho agenta protokolu.
Ukážka `FoundryTextExecutor` zachováva jeden detail streamu Responses: konečný
textový výrez **nahrádza** streamované časti, aby sa odpoveď nepridala druhýkrát.
Karta agenta umožňuje **zistiť jeho údaje** každému klientovi A2A.

---

## 4. Použitie vzdialeného agenta — `a2a_client.py`

Strana **použitia** sa pripája k vzdialenému agentovi **pomocou URL**, , načíta jeho kartu agenta a zavolá ho
rovnako ako lokálneho agenta. Pozrite si [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Tu `url` je základná URL dôveryhodného servera. Ak zadáte iba `url` , `A2AAgent` vytvorí sa
minimálna karta namiesto načítania zverejnenej karty.

V tom spočíva celý zmysel A2A: zo strany volajúceho sa vzdialený agent správa ako ktorýkoľvek iný
`agent_framework` agent, takže ho môžete vložiť do pracovného postupu alebo mu odovzdať úlohu — hoci beží
v inom procese, na inom počítači a patrí inému tímu.

### Spustenie od začiatku do konca

Tieto príkazy spúšťajte z **koreňového adresára úložiska**, a v oboch termináloch použite prostredie kurzu.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Uvidíte, ako odpoveď asistenta na kódovanie prichádza cez protokol A2A. Otvorte
`http://localhost:9000/.well-known/agent-card.json` v prehliadači a zobrazte zverejnenú kartu agenta.
Ak sa port 9000 používa, zmeňte oba výskyty `A2A_PORT` a `A2A_SERVER_URL` v `.env`. Ponechajte `A2A_HOST`
na rozhraní loopback: ukážka nemá **žiadne overovanie**. Server zastavíte stlačením Ctrl+C.

**Bez Azure:** spustite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
spustí server na dostupnom porte rozhrania loopback, zistí kartu agenta a odošle skutočnú
požiadavku JSON-RPC cez `A2AAgent`. Namiesto agenta využívajúceho model sa použije deterministický agent.

---

## 5. Podnikové požiadavky

Premena agentov na sieťové služby prináša rovnaké požiadavky ako každý distribuovaný systém —
a navyše niekoľko špecifických pre AI:

- **Identita a overovanie.** Polia karty agenta `security_schemes` a `security_requirements`
  **opisujú**, overovanie, ale nevynucujú ho. Pred nasadením vynucujte overovanie a
  oprávnenia každého volajúceho pre ID úloh a kontextov. Klienti môžu pripájať poverenia pomocou
  `auth_interceptor`; pre sieťových partnerov používajte HTTPS a dôveryhodné URL agentov.
- **Riadenie.** Skombinujte A2A s [Toolboxom z Lekcie 6](../lesson-6-toolbox/README.md): vzdialeného
  agenta možno zverejniť ako **nástroj A2A** v rámci riadeného toolboxu, aby sa centrálne uplatňovali RBAC, vkladanie poverení
  a pravidlá ochranných bariér.
- **Pozorovateľnosť.** Požiadavka teraz prekračuje hranice procesov, preto počas volania prenášajte trasovanie.
  Povoľte [pozorovateľnosť Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) v **orchestrátore aj** v
  každom vzdialenom agentovi, aby ste získali jedno trasovanie od začiatku do konca.
- **Verziovanie.** Karta agenta obsahuje `version`. Považujte ju za API: aditívne zmeny sú bezpečné;
  zmena kontraktu schopnosti, ktorá naruší kompatibilitu, si vyžaduje novú verziu a obdobie na migráciu pre používateľov.
- **Spoľahlivosť.** Vzdialené agenty zlyhávajú nezávisle. Nastavte časové limity (`A2AAgent(timeout=...)`) a
  spracujte čiastočné zlyhania. `InMemoryTaskStore` stráca úlohy pri reštarte; produkčné repliky potrebujú
  zdieľané trvalé úložisko s kontrolami vlastníctva.
- **Náklady.** Vzdialený agent môže vykonať nula, jedno alebo viac volaní modelu. Rozvetvenie môže znásobiť náklady na
  tokeny; uprednostnite smerovanie k **jednému** vhodnému agentovi pred rozosielaním požiadavky mnohým agentom.

Ak má agent bežať neskôr podľa plánu alebo udalosti, a nie okamžite volať iného agenta, pozrite si
[Lekciu 10: rutiny](../lesson-10-routines/README.md) (v predbežnej verzii).

---

## Praktické cvičenia

1. **Pridajte druhú službu.** Skopírujte `a2a_server.py` a sprístupnite tak agenta **employee-search** na porte
   9001 s vlastnou kartou agenta a schopnosťami. Spustite obe služby a nechajte klienta zavolať každú z nich.
2. **Orchestrujte vzdialených partnerov.** Vytvorte malý `HandoffBuilder` (alebo jednoduchý smerovač) s účastníkmi, ktorí
   zahŕňajú dva `A2AAgent`s smerujúce na vaše dve služby. Smerujte požiadavku k správnemu agentovi.
3. **Zabezpečte ho.** Pridajte do klienta `auth_interceptor` a na serveri vyžadujte token nositeľa.
   Čo sa pokazí, ak token chýba? Kde by ste token uložili v produkčnom prostredí?
4. **Odovzdanie verzus A2A.** Napíšte dva krátke odseky: kedy by ste ponechali odovzdanie v rámci procesu z Lekcie 2
   a kedy je zložitosť A2A opodstatnená? Uveďte konkrétny príklad každého prípadu.

---

## Zdroje

- [Agenti A2A hostovaní vo vlastnom prostredí — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Možnosti pracovných postupov a orchestrácia viacerých agentov — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Špecifikácia protokolu A2A](https://a2a-protocol.org/)
- [Python SDK A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Pripojenie ku koncovému bodu A2A zo služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s výzvami v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie harnesu Microsoft Copilot s agentmi s výzvami (v predbežnej verzii)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie harnesu Microsoft Copilot a odolnosť hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci harness Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným modulom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pripojenie k vzdialeným agentom A2A pomocou Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Predchádzajúca:** [Lekcia 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->