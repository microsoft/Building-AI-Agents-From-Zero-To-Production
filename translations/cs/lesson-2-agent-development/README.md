# Lekce 2: Vývoj agentů

Vítejte ve druhé lekci kurzu „Tvorba AI agentů od nuly až po produkční nasazení“!

V této lekci se budeme věnovat:

- Nástrojům pro tvorbu našich AI agentů
  
- Pokynům k nastavení vývojových prostředků

- Osvědčeným postupům při vývoji AI agentů
  
- Podrobnému průchodu kódem pro tvorbu našich AI agentů
  
Začněme tím, že se podíváme na nástroje, které použijeme k tvorbě našich AI agentů.

## Nástroje a pokyny k nastavení

### Microsoft Foundry

Pro přístup k velkým jazykovým modelům (LLM) budeme používat [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). Používání Foundry je zpoplatněné, proto pokud k němu ještě nemáte přístup, postupujte podle pokynů k nastavení účtu.

### Modely OpenAI

Ukázky kódu agentů v tomto kurzu jsou nastavené tak, aby používaly modely OpenAI prostřednictvím [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

V tomto průvodci se dozvíte, jak nasadit model pomocí Foundry: [Nasazení modelů Microsoft Foundry na portálu Foundry](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Vyberte jeden model řady GPT-5 (například `gpt-5.1`) pro tento kurz. Nepoužívejte vyřazené modely, jako jsou GPT-4o a GPT-4.1, jejichž životní cyklus končí v roce 2026.

### Microsoft Agent Framework

Jak už bylo zmíněno, budeme používat [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) k vytváření i orchestraci našich AI agentů.

Budete potřebovat **Python 3.12 nebo novější**. Chcete-li nainstalovat Microsoft Agent Framework a další požadované balíčky, spusťte následující příkaz v kořenovém adresáři tohoto projektu:

```bash
pip install -r requirements.txt
```

### Ověření v Azure

Agenti se ověřují v Microsoft Foundry pomocí vašich přihlašovacích údajů Azure CLI
(`AzureCliCredential`), proto se před spuštěním jakékoli ukázky musíte přihlásit:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Ujistěte se, že váš účet má přiřazenou roli **Azure AI User** roli (nebo ekvivalentní roli) v projektu Foundry
aby mohl volat rozhraní API modelů a agentů.

### Nastavení proměnných .env

Chcete-li spustit ukázky kódu v tomto kurzu, musíte vytvořit `.env` soubor v kořenovém adresáři tohoto projektu. 

Pro usnadnění můžete zkopírovat poskytnutý `.env.example` soubor:

```bash
cp .env.example .env
``` 

Pak vyplňte dvě proměnné, které agenti načítají (ze souboru `FoundryChatClient` se načtou
automaticky):

| Proměnná | Co označuje | Kde ji najít |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Váš **projekt** koncový bod končící na `/api/projects/<project>` | portál Foundry → váš projekt → **Přehled** → *Koncové body* |
| `FOUNDRY_MODEL` | Název nasazení modelu, na kterém běží vaši agenti (například `gpt-5.1`) | portál Foundry → **Modely + koncové body** |

### Vytvoření vektorového úložiště zaměstnanců

Jedna ukázka — **Agent pro vyhledávání zaměstnanců** — prohledává adresář zaměstnanců uložený ve
Microsoft Foundry **vektorovém úložišti**. Vytvořte jej jednou a zkopírujte vypsané ID do svého `.env`
jako `VECTOR_STORE_ID` (Spusťte z kořenového adresáře úložiště, aby načetl váš `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Spuštění ukázky

Každý agent spouští vlastní místní DevUI. Například:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Poté otevřete vypsanou `http://localhost:<port>` adresu URL v prohlížeči a chatujte s agentem.

## Agenti v této lekci

Každá ukázka je samostatný agent vytvořený pomocí Microsoft Agent Framework. Dohromady
implementují scénáře, které jste navrhli v [Lekci 1](../lesson-1-agent-design/README.md):

| Ukázka | Scénář z lekce 1 | Použitý nástroj | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scénář 1 — Vyhledávání zaměstnanců | Hostované ve Foundry **vyhledávání souborů** nad vektorovým úložištěm | 8090 |
| `task-recommendation-agent.py` | Scénář 2 — Doporučení úkolů | **GitHub MCP** server (hostovaný nástroj MCP) | 8095 |
| `azure-learning-agent.py` | Scénář 3 — Asistent pro práci s kódem (výzkum) | **Microsoft Learn MCP** server (hostovaný nástroj MCP) | 8092 |
| `coding-agent.py` | Scénář 3 — Asistent pro práci s kódem (kód) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Podpůrný agent | Learn MCP + uvažování | 8091 |
| `agent-orchestration.py` | Propojuje scénáře | Víceagentní **předávání** orchestrace | 8094 |

> **Poznámka k agentovi pro doporučování úkolů.** `task-recommendation-agent.py` potřebuje
> `GITHUB_PERSONAL_ACCESS_TOKEN` ve vašem `.env` (vytvořte jej na
> <https://github.com/settings/personal-access-tokens/new>). Čte nedávnou
> aktivitu vývojáře na GitHubu a doporučuje 1–3 otevřené issues, které odpovídají požadavkům — přesně podle návrhu scénáře 2.
> Toto je jediná ukázka, která volá GitHub; ostatním stačí váš projekt Foundry.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->