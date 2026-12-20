# Lekce 7: Orchestrace více agentů a komunikace Agent-to-Agent (A2A)

Od [Lekce 6](../lesson-6-toolbox/README.md) můžete vytvářet řízené nástroje a hostované agenty.
Skutečné systémy však zřídka používají **jednoho** agenta. S rostoucím rozsahem kombinujete **mnoho** agentů — některé
vlastníte vy, některé jiné týmy a některé běží zcela v jiných organizacích. Tato lekce se věnuje tomu,
jak agenti pracují **spolu**.

S jednou podobou návrhu s více agenty jste se již setkali v
[Lekci 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): vzor **předání**
, kdy třídicí agent předává požadavky specialistům **v rámci jediného procesu**. Tato lekce jde
o úroveň výš — ke **komunikaci Agent-to-Agent (A2A)**, , otevřenému protokolu pro agenty, kteří běží jako nezávislé
**síťové služby** a vzájemně se volají napříč hranicemi procesů, týmů i organizací.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit rozdíl mezi **orchestrací v rámci procesu** (předávacími/pracovními postupy) a
  **komunikací Agent-to-Agent (A2A)** a zvolit správnou variantu.
- Popsat stavební prvky A2A: **kartu agenta**, **dovednosti**, **úlohy**, a **zjišťování**.
- **Zpřístupnit** agenta Microsoft Agent Framework jako službu A2A pomocí `A2AExecutor`.
- **Používat** vzdáleného agenta jako síťového partnera pomocí `A2AAgent`.
- Uplatňovat na A2A podnikové požadavky: **zabezpečení, identitu, správu, observabilitu a náklady**.

---

## Předpoklady

1. Dokončenou [Lekci 2](../lesson-2-agent-development/README.md) (vývoj agentů a orchestrace).
2. Pro **server**, projekt **Microsoft Foundry** s nasazením `gpt-5-codex` a
   **Azure CLI** ověřeným uživatelem `az login`. Místní klient nepotřebuje přihlašovací údaje Azure.
3. **Python 3.12+** s nainstalovanými závislostmi kurzu (`python -m pip install -r requirements.txt`
   z kořenového adresáře úložiště)Tento `agent-framework-a2a` **adaptér** je ve verzi prerelease; ukázka používá
   Python SDK A2A 1.x s doplňkem `http-server` a Uvicornem pro obsluhu HTTP.
4. Nastavte `FOUNDRY_PROJECT_ENDPOINT` v kořenovém adresáři `.env`. Pokud má vaše nasazení kódovacího agenta vlastní
   název, nastavte `FOUNDRY_CODING_MODEL` na tento název; výchozí hodnota je `gpt-5-codex`.

---

## 1. Dva způsoby spolupráce agentů

Neexistuje jediný vzor „s více agenty“. Vyberte ten, který odpovídá vaší **hranici**:

| Vzor | Kde agenti běží | Jak se propojují | Použijte, když |
|---------|------------------|------------------|----------|
| **Předání / pracovní postup** (Lekce 2) | Jeden proces, jedna kódová základna | Graf v paměti (`HandoffBuilder`, `WorkflowBuilder`) | Vlastníte všechny agenty a nasazujete je společně. |
| **Agent-to-Agent (A2A)** (této lekce) | Oddělené služby, oddělené životní cykly | Otevřený **protokol A2A** přes HTTP, vyhledávaný prostřednictvím **karet agentů** | Agenty vlastní různé týmy/nebo organizace, fungují nezávisle ve velkém měřítku nebo jsou vytvořeny v různých frameworcích. |

Předání se týká **směrování uvnitř aplikace**. A2A se týká **skládání agentů jako
nezávislých služeb** — obdoba přechodu od volání funkcí k mikroslužbám.

Vlastní orchestraci více agentů a síťové partnery A2A, které zde vytvoříte, lze zařadit do
**cesty hostovaného agenta** ve Foundry; Microsoft 365 Copilot **agenti vlastního enginu** také podporují
scénáře komunikace mezi agenty.
Microsoft Copilot harness **(ve verzi preview)** ve Foundry může delegovat na vestavěné dílčí agenty, ale
nejde o stejné uspořádání jako u nezávisle nasazených síťových partnerů A2A.
Nástroj Foundry [A2A pro spravované agenty](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
je samostatný způsob, jak **volat** vzdálené agenty: `a2a` protokol 1.0 je obecně dostupný;
`a2a_preview` pro protokol 0.3 zůstává ve verzi preview. Zde si sami spustíte **server i klienta**;
; ukázka nenasazuje ani jedno.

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

> **Lze je kombinovat.** Orchestrátor vytvořený pomocí `HandoffBuilder` může mít **vzdálené agenty A2A**
> jako účastníky — směrování v rámci procesu ke službám, které mohou běžet kdekoli.

---

## 2. Stavební prvky A2A

A2A je **otevřený protokol** (, který není specifický pro Microsoft), takže agenta A2A mohou využívat Microsoft
Agent Framework, LangGraph, vlastní kód nebo platforma jiné společnosti. Důležité jsou čtyři pojmy:

- **Karta agenta** — malý dokument JSON publikovaný na adrese
  `/.well-known/agent-card.json`, který uvádí **název, popis, adresu URL, verzi,
  dovednosti a schopnosti**. Takto klient **zjišťuje** , co vzdálený agent umí.
- **Dovednosti** — deklarované činnosti, které agent umí (`id`, `name`, `description`, `tags`,
  `examples`). Klienti (a modely) podle nich rozhodují, zda agenta zavolat.
- **Úlohy** — služba může vrátit zprávu přímo nebo sledovat požadavek jako **úlohu** (odesláno →
  probíhá → dokončeno/selhalo). Tento server uchovává úlohy v paměti a zveřejňuje
  streamovaný text agenta jako **artefakt**: — výstup, který klient čte z dokončené úlohy.
- **Zjišťování** — klient, který zná pouze adresu URL, načte kartu agenta a zjistí, jak agenta volat.

---

## 3. Zpřístupnění agenta jako služby A2A — `a2a_server.py`

Část **Build/serve** obaluje kódovacího asistenta pomocí `A2AExecutor`. V
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` se dějí dvě věci. Za prvé, karta agenta
deklaruje `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
zjistí, kam odeslat zprávu i jak ji zakódovat. Za druhé, server připojí dvě trasy:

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

Všimněte si, že kód agenta je **nezměněný** — `A2AExecutor` přizpůsobí vašeho stávajícího agenta protokolu.
Ukázka `FoundryTextExecutor` zachovává jeden detail streamu Responses: konečný
textový snímek **nahrazuje** streamované části, místo aby odpověď připojil podruhé.
Díky kartě agenta je agent **zjistitelný** pro libovolného klienta A2A.

---

## 4. Použití vzdáleného agenta — `a2a_client.py`

Část **Consume** se připojí ke vzdálenému agentovi **podle adresy URL**, , načte jeho kartu agenta a zavolá jej
přesně jako místního agenta. Viz [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Zde `url` je základní adresa URL důvěryhodného serveru. Předání pouze `url` hodnoty `A2AAgent` by vytvořilo
minimální kartu namísto načtení publikované karty.

V tom spočívá smysl A2A: z pohledu volajícího se vzdálený agent chová jako každý jiný
`agent_framework` agent, takže jej můžete vložit do pracovního postupu nebo mu předat požadavek — i když běží
v jiném procesu, na jiném počítači a patří jinému týmu.

### Spuštění od začátku do konce

Spusťte tyto příkazy z **kořenového adresáře úložiště**, s prostředím kurzu v obou terminálech.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Uvidíte, jak odpověď kódovacího asistenta přichází přes protokol A2A. Otevřete
`http://localhost:9000/.well-known/agent-card.json` v prohlížeči a zobrazte publikovanou kartu agenta.
Pokud je port 9000 obsazený, změňte obě hodnoty `A2A_PORT` a `A2A_SERVER_URL` v `.env`. Ponechte `A2A_HOST`
na loopbacku: ukázka nemá **žádné ověřování**. . Zastavte server stisknutím Ctrl+C.

**Bez Azure:** spusťte `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
spustí server na dostupném portu loopbacku, zjistí kartu agenta a odešle skutečný požadavek
JSON-RPC přes `A2AAgent`. Modelového agenta nahrazuje deterministický agent.

---

## 5. Podnikové požadavky

Přeměna agentů na síťové služby přináší stejné požadavky jako každý distribuovaný systém —
a navíc několik specifických pro AI:

- **Identita a ověřování.** Pole karty agenta `security_schemes` a `security_requirements`
  **popisují**, ověřování, ale nevynucují je. Před nasazením ověřování vynucujte a
  autorizujte úlohu a ID kontextu každého volajícího. Klienti mohou připojit přihlašovací údaje pomocí
  `auth_interceptor`; pro síťové partnery používejte HTTPS a důvěryhodné adresy URL agentů.
- **Správa.** Kombinujte A2A s [Toolboxem z Lekce 6](../lesson-6-toolbox/README.md): vzdáleného
  agenta lze publikovat jako **nástroj A2A** uvnitř řízeného toolboxu, takže se RBAC, vkládání přihlašovacích údajů
  a zásady ochranných opatření uplatňují centrálně.
- **Observabilita.** Požadavek nyní překračuje hranice procesů, proto přenášejte trasování napříč voláním.
  Povolte [observabilitu Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) v **obou** —
  orchestrátoru i každém vzdáleném agentovi, abyste získali jednu trasu od začátku do konce.
- **Správa verzí.** Karta agenta obsahuje `version`. Přistupujte k ní jako k API: doplňující změny jsou bezpečné;
  změna kontraktu dovednosti narušující kompatibilitu vyžaduje novou verzi a migrační období pro uživatele.
- **Spolehlivost.** Vzdálení agenti mohou nezávisle selhat. Nastavte časové limity (`A2AAgent(timeout=...)`) a
  ošetřete částečné selhání. `InMemoryTaskStore` Při restartu se úlohy ztratí; produkční repliky potřebují
  sdílené trvalé úložiště s kontrolami vlastnictví.
- **Náklady.** Vzdálený agent může provést nula, jedno nebo několik volání modelu. Rozeslání požadavku může znásobit spotřebu tokenů
  ; upřednostněte směrování k **jednomu** vhodnému agentovi před rozesíláním mnoha agentům.

Informace o agentovi, který se má spustit později podle plánu nebo události, namísto okamžitého volání jiného agenta, najdete v
[Lekci 10: rutiny](../lesson-10-routines/README.md) (preview).

---

## Praktická cvičení

1. **Přidání druhé služby.** Zkopírujte `a2a_server.py` a zpřístupněte agenta **employee-search** na portu
   9001 s vlastní kartou agenta a dovednostmi. Spusťte oba a nechte klienta zavolat každého z nich.
2. **Orchestrace vzdálených partnerů.** Vytvořte malý `HandoffBuilder` (nebo jednoduchý směrovač) , jehož účastníci
   zahrnují dva `A2AAgent`s odkazem na vaše dvě služby. Směrujte dotaz ke správné službě.
3. **Zabezpečení.** Přidejte `auth_interceptor` klientovi a na serveru vyžadujte token bearer.
   Co se stane, když token chybí? Kde byste token uložili v produkčním prostředí?
4. **Předání vs. A2A.** Napište dva krátké odstavce: kdy byste ponechali předání v rámci procesu z Lekce 2
   a kdy je složitost A2A navíc opodstatněná? Uveďte konkrétní příklad každého případu.

---

## Zdroje

- [Agenti A2A hostovaní samostatně — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Možnosti pracovních postupů a orchestrace více agentů — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikace protokolu A2A](https://a2a-protocol.org/)
- [Python SDK A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Připojení ke koncovému bodu A2A ze služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Přehled služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti promptů ve službě Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s agenty promptů (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů vlastního enginu pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Připojení ke vzdáleným agentům A2A pomocí Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Předchozí:** [Lekce 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->