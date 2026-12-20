# Lekcia 7: Orchestrácia viacerých agentov a komunikácia medzi agentmi (A2A)

Vďaka [lekcii 6](../lesson-6-toolbox/README.md) môžete vytvárať spravované nástroje a hostované agentov.
Skutočné systémy však zriedka používajú **jedného** agenta. Pri rozširovaní systému kombinujete **mnoho** agentov — niektorých
vlastníte vy, niektorých vlastnia iné tímy a niektorí fungujú v úplne iných organizáciách. Táto lekcia sa venuje
tomu, ako agenti spolupracujú **navzájom**.

S jednou podobou návrhu s viacerými agentmi ste sa už stretli v
[lekcii 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): ide o vzor **odovzdania**
úlohy, pri ktorom agent na triedenie požiadaviek presmeruje požiadavku na špecialistov **v rámci jedného procesu**. Táto lekcia ide
o úroveň vyššie — k **komunikácii medzi agentmi (A2A)**, otvorenému protokolu pre agentov, ktorí fungujú ako nezávislé
**sieťové služby** a navzájom sa volajú naprieč hranicami procesov, tímov a organizácií.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Vysvetliť rozdiel medzi **orches­tráciou v rámci procesu** (odovzdania/úloh) a
  **komunikáciou medzi agentmi (A2A)** a vybrať si vhodný prístup.
- Opísať stavebné prvky A2A: **kartu agenta**, **zručnosti**, **úlohy**, a **vyhľadávanie**.
- **Sprístupniť** agenta Microsoft Agent Framework ako službu A2A pomocou `A2AExecutor`.
- **Použiť** vzdialeného agenta ako sieťového partnera pomocou `A2AAgent`.
- Uplatniť na A2A podnikové požiadavky: **zabezpečenie, identita, správa, pozorovateľnosť a náklady**.

---

## Požiadavky

1. Dokončená [lekcia 2](../lesson-2-agent-development/README.md) (vývoj a orchestrácia agentov).
2. Pre **server**, projekt **Microsoft Foundry** s `gpt-5-codex` nasadením a
   **Azure CLI** overený pomocou `az login`. Lokálny klient nepotrebuje poverenia Azure.
3. **Python 3.12+** s nainštalovanými závislosťami kurzu (`python -m pip install -r requirements.txt`
   z koreňového adresára úložiska). `agent-framework-a2a` **Adaptér** je v predbežnej verzii; ukážka používa
   sadu A2A Python SDK verzie 1.x s doplnkom `http-server` a Uvicorn na poskytovanie HTTP.
4. Nastavte `FOUNDRY_PROJECT_ENDPOINT` v koreňovom adresári `.env`. Ak má vaše nasadenie na generovanie kódu vlastný
   názov, nastavte `FOUNDRY_CODING_MODEL` na tento názov; predvolená hodnota je `gpt-5-codex`.

---

## 1. Dva spôsoby spolupráce agentov

Neexistuje jediný vzor „viacerých agentov“. Vyberte si ten, ktorý zodpovedá vašej **hranici**:

| Vzor | Kde agenti fungujú | Ako sa pripájajú | Použite, keď |
|---------|------------------|------------------|----------|
| **Odovzdanie / úlohy** (lekcia 2) | Jeden proces, jedna kódová základňa | Graf v pamäti (`HandoffBuilder`, `WorkflowBuilder`) | Všetkých agentov vlastníte vy a nasadzujete ich spoločne. |
| **Komunikácia medzi agentmi (A2A)** (táto lekcia) | Samostatné služby s nezávislými životnými cyklami | Otvorený **protokol A2A** cez HTTP, pričom sa vyhľadávajú pomocou **kariet agentov** | Agentov vlastnia rôzne tímy/organizácie, škálujú sa nezávisle alebo sú vytvorení v rôznych frameworkoch. |

Odovzdanie sa týka **smerovania v rámci aplikácie**. A2A sa týka **skladania agentov ako
nezávislých služieb** — prechod od volaní funkcií k mikroslužbám, ale v podaní agentov.

Vlastná orchestrácia viacerých agentov a sieťoví partneri A2A, ktorých tu vytvoríte, patria do
**cesty hostovaného agenta** vo Foundry; Microsoft 365 Copilot **podporuje aj agentov vlastných nástrojov** a podporuje aj
scenáre komunikácie medzi agentmi.
Hostiteľ Microsoft Copilot **(v predbežnej verzii)** vo Foundry môže delegovať úlohy vstavaným podagentom, ale
nejde o rovnakú hranicu ako pri nezávisle nasadených sieťových partneroch A2A.
Nástroj A2A [spravovaný službou Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
predstavuje samostatný spôsob, ako **volať** vzdialených agentov: `a2a` pre protokol 1.0 je všeobecne dostupný;
`a2a_preview` pre protokol 0.3 je stále v predbežnej verzii. Tu sami spúšťate **server aj klienta**;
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

> **Spolupracujú.** Orchestrátor vytvorený pomocou `HandoffBuilder` môže mať **vzdialených agentov A2A**
> ako účastníkov — smerovanie v rámci procesu k službám, ktoré môžu fungovať kdekoľvek.

---

## 2. Stavebné prvky A2A

A2A je **otvorený protokol** (špecifický pre Microsoft), takže agenta A2A môžu využívať Microsoft
Agent Framework, LangGraph, vlastný kód alebo technológie inej spoločnosti. Dôležité sú štyri pojmy:

- **Karta agenta** — malý dokument JSON zverejnený na adrese
  `/.well-known/agent-card.json`, ktorý informuje o **názve, popise, URL adrese, verzii
  , zručnostiach a možnostiach agenta**. Klient tak môže **zistiť** čo vzdialený agent dokáže.
- **Zručnosti** — deklarované činnosti, ktoré agent dokáže vykonávať (`id`, `name`, `description`, `tags`,
  `examples`). Klienti (a modely) na základe nich rozhodujú, či agenta zavolajú.
- **Úlohy** — služba môže vrátiť správu priamo alebo sledovať požiadavku ako **úlohu** (odoslaná →
  spracúva sa → dokončená/zlyhala). Tento server sleduje úlohy v pamäti a zverejňuje agentov
  prúd textu ako **artefakt**: výstup, ktorý klient načíta z dokončenej úlohy.
- **Vyhľadávanie** — klient, ktorému poskytnete iba URL adresu, načíta kartu agenta a zistí, ako agenta zavolať.

---

## 3. Sprístupnenie agenta ako služby A2A — `a2a_server.py`

Strana na **vytváranie/a poskytovanie** obaľuje asistenta na písanie kódu pomocou `A2AExecutor`. V
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` sa dejú dve veci. Po prvé, karta agenta
deklaruje `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
zistí, kam odoslať správu a v akom formáte ju zakódovať. Po druhé, server sprístupní dve trasy:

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

Všimnite si, že kód agenta zostal **nezmenený** — `A2AExecutor` prispôsobí vášho existujúceho agenta protokolu.
Ukážka `FoundryTextExecutor` zachováva jeden detail prúdu Responses: konečný
snímok textu **nahrádza** časti prúdu namiesto toho, aby odpoveď pridával druhýkrát.
Karta agenta umožňuje, aby bol agent **vyhľadateľný** pre každého klienta A2A.

---

## 4. Použitie vzdialeného agenta — `a2a_client.py`

Strana na **používanie** sa pripája k vzdialenému agentovi **pomocou URL adresy**, načíta jeho kartu agenta a zavolá ho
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

Tu `url` je základná URL adresa dôveryhodného servera. Ak zadáte iba `url` do `A2AAgent` , vytvorí sa
minimálna karta namiesto načítania zverejnenej karty.

V tom spočíva celý zmysel A2A: z pohľadu volajúceho sa vzdialený agent správa ako každý iný
`agent_framework` agent, takže ho môžete vložiť do pracovného postupu alebo mu odovzdať úlohu — hoci funguje
v inom procese, na inom počítači a vlastní ho iný tím.

### Spustenie od začiatku do konca

Tieto príkazy spúšťajte z **koreňového adresára úložiska**, v prostredí kurzu v oboch termináloch.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Uvidíte, ako odpoveď asistenta na písanie kódu prichádza cez protokol A2A. Otvorením
`http://localhost:9000/.well-known/agent-card.json` v prehliadači zobrazíte zverejnenú kartu agenta.
Ak sa port 9000 používa, zmeňte hodnoty oboch `A2A_PORT` a `A2A_SERVER_URL` v `.env`. Ponechajte `A2A_HOST`
na loopback rozhraní: ukážka nemá **žiadne overovanie**. Server zastavíte stlačením Ctrl+C.

**Bez Azure:** spustite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
spustí server na dostupnom porte loopback rozhrania, vyhľadá kartu agenta a odošle skutočnú požiadavku
JSON-RPC cez `A2AAgent`. Agenta využívajúceho model nahrádza deterministický agent.

---

## 5. Podnikové požiadavky

Premena agentov na sieťové služby prináša rovnaké požiadavky ako každý distribuovaný systém —
a okrem toho niekoľko špecifických pre AI:

- **Identita a overovanie.** Polia karty agenta `security_schemes` a `security_requirements`
  **opisujú**, , ale nevynucujú overovanie. Pred nasadením vynucujte overovanie a
  oprávnenia pre úlohu a identifikátory kontextu každého volajúceho. Klienti môžu pripojiť poverenia pomocou
  `auth_interceptor`; pre sieťových partnerov používajte HTTPS a dôveryhodné URL adresy agentov.
- **Správa.** Skombinujte A2A s [nástrojovou súpravou z lekcie 6](../lesson-6-toolbox/README.md): vzdialeného
  agenta možno zverejniť ako **nástroj A2A** v rámci spravovanej nástrojovej súpravy, takže RBAC, vkladanie poverení
  a pravidlá ochranných mechanizmov sa uplatňujú centrálne.
- **Pozorovateľnosť.** Požiadavka teraz prekračuje hranice procesov, preto pri volaní prenášajte údaje o trasovaní.
  Povoľte [pozorovateľnosť Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) pre **orchestrátor aj** pre
  každého vzdialeného agenta, aby ste získali jedno trasovanie od začiatku do konca.
- **Správa verzií.** Karta agenta obsahuje `version`. Považujte ju za API: spätné, rozširujúce zmeny sú bezpečné;
  zmena kontraktu zručnosti, ktorá narúša kompatibilitu, si vyžaduje novú verziu a obdobie na migráciu pre používateľov.
- **Spoľahlivosť.** Vzdialení agenti môžu zlyhať nezávisle od seba. Nastavte časové limity (`A2AAgent(timeout=...)`) a
  ošetrite čiastočné zlyhania. `InMemoryTaskStore` pri reštarte stráca úlohy; produkčné repliky potrebujú
  zdieľané trvalé úložisko s kontrolami vlastníctva.
- **Náklady.** Vzdialený agent môže vykonať nula, jedno alebo viacero volaní modelu. Rozvetvenie môže znásobiť spotrebu
  tokenov; uprednostnite smerovanie k **jednému** vhodnému agentovi pred rozosielaním požiadavky mnohým agentom.

Ak sa má agent spustiť neskôr podľa plánu alebo udalosti namiesto okamžitého volania iného agenta, pozrite si
[lekciu 10: rutiny](../lesson-10-routines/README.md) (v predbežnej verzii).

---

## Praktické cvičenia

1. **Pridajte druhú službu.** Skopírujte `a2a_server.py` a sprístupnite tak agenta **employee-search** na porte
   9001 s vlastnou kartou agenta a zručnosťami. Spustite obe služby a nechajte klienta zavolať každú z nich.
2. **Orchestrujte vzdialených partnerov.** Vytvorte jednoduchý `HandoffBuilder` (alebo obyčajný smerovač) ktorého účastníkmi
   budú dve `A2AAgent`smerujúce na vaše dve služby. Nasmerujte požiadavku na správnu službu.
3. **Zabezpečte ho.** Pridajte `auth_interceptor` do klienta a na serveri vyžadujte token nositeľa.
   Čo sa stane, ak token chýba? Kde by ste token uložili v produkčnom prostredí?
4. **Odovzdanie úlohy a A2A.** Napíšte dva krátke odseky: kedy by ste ponechali odovzdanie úlohy v rámci procesu z lekcie 2
   a kedy je zložitosť navyše, ktorú prináša A2A, opodstatnená? Uveďte konkrétny príklad pre každý prípad.

---

## Zdroje

- [Agenti A2A hostovaní samostatne — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Možnosti pracovných postupov a orchestrácia viacerých agentov — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Špecifikácia protokolu A2A](https://a2a-protocol.org/)
- [Sada A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Pripojenie ku koncovému bodu A2A zo služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s promptmi v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie hostiteľa Microsoft Copilot s agentmi s promptmi (v predbežnej verzii)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie hostiteľa Microsoft Copilot a odolnosť hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci hostiteľa Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov vlastných nástrojov pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pripojenie k vzdialeným agentom A2A pomocou Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Predchádzajúce:** [Lekcia 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->