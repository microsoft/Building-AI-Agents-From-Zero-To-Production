# Lekce 7: Orchestrace více agentů a komunikace agent-agent (A2A)

Autor: [Lekce 6](../lesson-6-toolbox/README.md) můžete vytvářet řízené nástroje a hostované agenty.
Skutečné systémy ale zřídka používají **jednoho** agenta. S rostoucím měřítkem kombinujete **mnoho** agentů — některé
vlastníte vy, některé jiné týmy a některé běží v úplně jiných organizacích. Tato lekce se věnuje tomu,
jak agenti spolupracují **společně**.

S jednou formou návrhu s více agenty jste se již setkali v
[lekci 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): se vzorem **předání**
, kdy třídicí agent předává požadavek specializovaným agentům **v rámci jediného procesu**. V této lekci se posuneme
o úroveň výš — ke komunikaci **agent-agent (A2A)**, , otevřenému protokolu pro agenty, kteří běží jako nezávislé
**síťové služby** a vzájemně se volají napříč hranicemi procesů, týmů a organizací.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit rozdíl mezi **orchestrací v rámci procesu** (předávacími/pracovními postupy) a komunikací
  **agent-agent (A2A)** a zvolit správnou možnost.
- Popsat stavební prvky A2A: **kartu agenta**, **dovednosti**, **úlohy**, a **zjišťování**.
- **Zpřístupnit** agenta Microsoft Agent Framework jako službu A2A pomocí `A2AExecutor`.
- **Využít** vzdáleného agenta jako síťového partnera pomocí `A2AAgent`.
- Uplatnit na A2A podnikové požadavky: **zabezpečení, identitu, správu, pozorovatelnost a náklady**.

---

## Předpoklady

1. Dokončena [lekce 2](../lesson-2-agent-development/README.md) (vývoj agentů a orchestrace).
2. Pro **server**, projekt **Microsoft Foundry** s nasazením `gpt-5-codex` a
   **Azure CLI** ověřený `az login`. Místní klient nepotřebuje přihlašovací údaje Azure.
3. **Python 3.12+** s nainstalovanými závislostmi kurzu (`python -m pip install -r requirements.txt`
   z kořenového adresáře úložiště). Adaptér `agent-framework-a2a` **je ve verzi před vydáním; ukázka používá** Python SDK A2A verze 1.x s doplňkem
   a Uvicornem pro poskytování HTTP. `http-server` doplňkem
4. Nastavte `FOUNDRY_PROJECT_ENDPOINT` v kořenovém adresáři `.env`. Pokud má vaše nasazení pro generování kódu vlastní název, nastavte
   na tento název; výchozí hodnota je `FOUNDRY_CODING_MODEL` . `gpt-5-codex`.

---

## 1. Dva způsoby spolupráce agentů

Neexistuje jediný vzor pro práci s více agenty. Vyberte ten, který odpovídá vaší **hranici**:

| Vzor | Kde agenti běží | Jak se propojují | Použijte, když |
|---------|------------------|------------------|----------|
| **Předání / pracovní postup** (lekce 2) | Jeden proces, jedna kódová základna | Graf v paměti (`HandoffBuilder`, `WorkflowBuilder`) | Vlastníte všechny agenty a nasazujete je společně. |
| **Agent-agent (A2A)** (této lekce) | Samostatné služby, samostatné životní cykly | Otevřený **protokol A2A** přes HTTP, vyhledávaný prostřednictvím **karet agentů** | Agenty vlastní různé týmy/organizace, škálují nezávisle nebo jsou vytvořeny v různých rámcích. |

Předání řeší **směrování uvnitř aplikace**. A2A řeší **skládání agentů jako
nezávislých služeb** — obdoba přechodu od volání funkcí k mikroslužbám ve světě agentů.

Vlastní orchestrace více agentů a síťoví partneři A2A, které zde vytvoříte, patří do cesty
**hostovaného agenta** ve Foundry; Microsoft 365 Copilot **agenti vlastního modulu** také podporují
scénáře agent-agent.
Prostředí Microsoft Copilot **(ve verzi Preview)** ve Foundry může delegovat na vestavěné podřízené agenty, ale
to není totéž jako hranice mezi nezávisle nasazenými síťovými partnery A2A.
Nástroj [spravovaný nástroj A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ve Foundry představuje samostatný způsob, jak **volat** vzdálené agenty: `a2a` protokol 1.0 je obecně dostupný;
`a2a_preview` protokol 0.3 je stále ve verzi Preview. Zde sami spustíte **server i klienta**;
ukázka nenasazuje ani jedno z nich.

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

> **Lze je kombinovat.** Orchestrátor, který vytvoříte pomocí `HandoffBuilder` může mít jako účastníky **vzdálené agenty A2A**
> — směrování v rámci procesu k službám, které mohou samy běžet kdekoli.

---

## 2. Stavební prvky A2A

A2A je **otevřený protokol** (specifický pro Microsoft), takže agenta A2A mohou využívat Microsoft
Agent Framework, LangGraph, vlastní kód nebo technologie jiné společnosti. Důležité jsou čtyři pojmy:

- **Karta agenta** — malý dokument JSON zveřejněný na adrese
  `/.well-known/agent-card.json`, který poskytuje informace o **názvu, popisu, adrese URL, verzi
  dovednostech a možnostech agenta**. Klient tak může **zjistit** , co vzdálený agent umí.
- **Dovednosti** — deklarované činnosti, které agent umí provádět (`id`, `name`, `description`, `tags`,
  `examples`). Klienti (a modely) je používají při rozhodování, zda agenta zavolat.
- **Úlohy** — služba může vrátit zprávu přímo nebo sledovat požadavek jako **úlohu** (odesláno →
  probíhá → dokončeno/selhalo). Tento server sleduje úlohy v paměti a zveřejňuje agentův
  průběžně odesílaný text jako **artefakt**: — výstup, který klient čte z dokončené úlohy.
- **Zjišťování** — klientovi stačí adresa URL; načte kartu agenta a zjistí, jak agenta volat.

---

## 3. Zpřístupnění agenta jako služby A2A — `a2a_server.py`

Strana **sestavení/služby** obalí asistenta pro generování kódu pomocí `A2AExecutor`. V
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` dělá dvě věci. Zaprvé jeho karta agenta
deklaruje `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
se dozví, kam poslat zprávu i jak ji zakódovat. Zadruhé server připojí dvě trasy:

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

Všimněte si, že kód agenta zůstává **nezměněný** — `A2AExecutor` přizpůsobí váš stávající agent protokolu.
Ukázka `FoundryTextExecutor` zachovává jeden detail proudu Responses: konečný
snímek textu **nahrazuje** průběžně odesílané části, místo aby odpověď připojil podruhé.
Karta agenta umožňuje, aby byl agent **vyhledatelný** pro každého klienta A2A.

---

## 4. Využití vzdáleného agenta — `a2a_client.py`

Strana **využití** se připojí ke vzdálenému agentovi **podle adresy URL**, , načte jeho kartu agenta a zavolá jej
stejně jako místního agenta. Viz [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Zde `url` je základní adresa URL důvěryhodného serveru. Pokud předáte pouze `url` parametr `A2AAgent` , vytvoří se
minimální karta namísto načtení zveřejněné karty.

V tom spočívá smysl A2A: z pohledu volajícího se vzdálený agent chová jako kterýkoli jiný
`agent_framework` agent, takže ho můžete zařadit do pracovního postupu nebo mu předat úlohu — přestože běží
v jiném procesu, na jiném počítači a vlastní ho jiný tým.

### Spusťte celý postup

Tyto příkazy spusťte z **kořenového adresáře úložiště**, v prostředí kurzu, které bude otevřené v obou terminálech.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Uvidíte, jak odpověď asistenta pro generování kódu přichází přes protokol A2A. Otevřete
`http://localhost:9000/.well-known/agent-card.json` v prohlížeči a zobrazte zveřejněnou kartu agenta.
Pokud je port 9000 obsazený, změňte obě hodnoty `A2A_PORT` a `A2A_SERVER_URL` v `.env`. Ponechte `A2A_HOST`
na rozhraní loopback: ukázka nemá **žádné ověřování**. Server zastavíte stisknutím Ctrl+C.

**Bez Azure:** spusťte `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
spustí server na dostupném portu rozhraní loopback, vyhledá kartu agenta a odešle skutečný požadavek
JSON-RPC prostřednictvím `A2AAgent`. Agenta založeného na modelu nahrazuje pouze deterministický agent.

---

## 5. Podnikové požadavky

Přeměna agentů na síťové služby přináší stejné požadavky jako jakýkoli distribuovaný systém —
a navíc několik specifických pro AI:

- **Identita a ověřování.** Pole karty agenta `security_schemes` a `security_requirements`
  **popisují**, , ale nevynucují ověřování. Před nasazením vynucujte ověřování a
  autorizujte úlohu a ID kontextu každého volajícího. Klienti mohou připojit přihlašovací údaje pomocí
  `auth_interceptor`; pro síťové partnery používejte HTTPS a důvěryhodné adresy URL agentů.
- **Správa.** Kombinujte A2A s [Toolboxem z lekce 6](../lesson-6-toolbox/README.md): vzdáleného
  agenta lze publikovat jako **nástroj A2A** v rámci řízeného toolboxu, aby se centrálně uplatňovaly RBAC, vkládání přihlašovacích údajů
  a zásady ochranných opatření.
- **Pozorovatelnost.** Požadavek nyní překračuje hranice procesů, proto přenášejte trasování napříč voláním.
  Povolte [pozorovatelnost ve Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) pro **oba** —
  orchestrátor i každého vzdáleného agenta — a získáte jednu trasu od začátku do konce.
- **Správa verzí.** Karta agenta obsahuje `version`. Přistupujte k ní jako k rozhraní API: rozšíření jsou bezpečná;
  změna kontraktu dovednosti, která naruší kompatibilitu, vyžaduje novou verzi a období pro migraci uživatelů.
- **Spolehlivost.** Vzdálení agenti selhávají nezávisle na sobě. Nastavte časové limity (`A2AAgent(timeout=...)`) a
  ošetřete částečné selhání. `InMemoryTaskStore` při restartu ztratí úlohy; produkční repliky potřebují
  sdílené trvalé úložiště s kontrolou vlastnictví.
- **Náklady.** Vzdálený agent může provést nula, jedno nebo několik volání modelu. Rozvětvení může znásobit spotřebu
  tokenů; upřednostněte směrování k **jednomu** vhodnému agentovi před rozesíláním požadavku mnoha agentům.

Informace o agentovi, který se má spustit později podle plánu nebo události, nikoli ihned zavolat jiného agenta, najdete v
[lekci 10: rutiny](../lesson-10-routines/README.md) (verze Preview).

---

## Praktická cvičení

1. **Přidejte druhou službu.** Zkopírujte `a2a_server.py` a zpřístupněte agenta **employee-search** na portu
   9001 s vlastní kartou agenta a dovednostmi. Spusťte obě služby a nechte klienta zavolat každou z nich.
2. **Orchestrace vzdálených partnerů.** Vytvořte jednoduchý `HandoffBuilder` (nebo běžný směrovač) s účastníky, kteří
   zahrnují dva `A2AAgent`mířící na vaše dvě služby. Směrujte dotaz ke správnému agentovi.
3. **Zabezpečte jej.** Přidejte do klienta `auth_interceptor` a na serveru vyžadujte token bearer.
   Co se pokazí, pokud token chybí? Kde byste token uložili v produkčním prostředí?
4. **Předání vs. A2A.** Napište dva krátké odstavce: kdy byste ponechali předání v rámci procesu z lekce 2
   a kdy je další složitost A2A opodstatněná? Uveďte konkrétní příklad pro každou možnost.

---

## Zdroje

- [Vlastní hostování agentů A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Možnosti pracovních postupů a orchestrace více agentů — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikace protokolu A2A](https://a2a-protocol.org/)
- [Python SDK A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Připojení ke koncovému bodu A2A ze služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Přehled služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s výzvami ve službě Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití prostředí Microsoft Copilot s agenty s výzvami (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení prostředí Microsoft Copilot a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající prostředí Microsoft Copilot ve službě Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů vlastního modulu pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Připojení ke vzdáleným agentům A2A pomocí Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Předchozí:** [Lekce 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->