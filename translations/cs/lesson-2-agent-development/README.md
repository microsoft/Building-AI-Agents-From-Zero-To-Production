# Lekce 2: Vývoj agentů

V lekci 1 jste přiřadili otázky při zaškolování k nástrojům. Zde nakonfigurujete svého prvního lokálního agenta, ověříte odpověď v adresáři zaměstnanců a zjistíte, jak koordinátor předává požadavek specialistovi.

## Nástroje a pokyny k nastavení

### Microsoft Foundry

Ukázky běží ve vašem procesu Pythonu a používají [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) k odvozování modelu a hostovaným nástrojům. Otevření jejich DevUI agenta nenasadí. Odesílání zpráv a ukládání souborů může být zpoplatněno.

### Modely OpenAI

Ukázky kódu agentů v tomto kurzu jsou nastaveny tak, aby používaly modely OpenAI prostřednictvím [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Postupujte podle pokynů: [Nastavení prostředků Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) a nasaďte `gpt-5.1` pro chat. Pro požadavky na programování nasaďte ve stejném projektu také `gpt-5-codex` Zaznamenejte si **názvy nasazení**, které se nemusí shodovat s názvy modelů.

### Microsoft Agent Framework

Jak už bylo zmíněno, budeme používat [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) k vytváření i orchestraci našich agentů AI.

V kořenovém adresáři úložiště vytvořte virtuální prostředí s **Pythonem 3.12 nebo novějším** a aktivujte ho. Poté nainstalujte konkrétní verze balíčků pro tento kurz:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Ověření pomocí Azure

Agenti se ověřují v Microsoft Foundry pomocí vašich přihlašovacích údajů Azure CLI
(`AzureCliCredential`), proto se před spuštěním ukázek musíte přihlásit:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Zkontrolujte, že váš účet má v projektu Foundry roli **Foundry User** aby mohl vytvářet
a testovat agenty. Tato role se dříve nazývala **Azure AI User**; její ID role a základní
oprávnění se nezměnila. Viz [Řízení přístupu na základě rolí ve Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
pokud se během zavádění změny názvu na portálu stále zobrazuje starý název.

### Nastavení proměnných .env

Chcete-li spustit ukázky kódu v tomto kurzu, musíte vytvořit `.env` soubor v kořenovém adresáři tohoto projektu. 

Pro usnadnění můžete zkopírovat poskytnutý `.env.example` soubor:

```bash
cp .env.example .env
``` 

Vyplňte tato nastavení nasazení:

| Proměnná | Co to je | Kde ji najít |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod vašeho projektu **Foundry** končící na `/api/projects/<project>` | Portál Foundry → váš projekt → **Přehled** → *Koncové body* |
| `FOUNDRY_MODEL` | Název nasazení modelu, který agenti používají (například `gpt-5.1`) | Portál Foundry → **Modely a koncové body** |
| `FOUNDRY_CODING_MODEL` | Nasazení používané pro programování (výchozí hodnota je `gpt-5-codex`) | Stejný projekt → **Modely a koncové body** |

### Vytvoření vektorového úložiště zaměstnanců

Agent pro zaměstnance, pracovní postup předávání a Lekce 3 vyhledávají v adresáři zaměstnanců uloženém ve
Microsoft Foundry **vektorovém úložišti**. Vytvořte ho jednou a zkopírujte ID, které vypíše, do svého `.env`
jako `VECTOR_STORE_ID` (spusťte z kořenového adresáře úložiště, aby načetl váš `.env`):

```bash
python setup_vector_store.py
```

Oba způsoby nastavení nahrají stejný [`data/employees.md`](../data/employees.md) do nového úložiště; spusťte pouze jeden z nich. Pokud používáte vlastní účet úložiště, zkontrolujte [oprávnění pro vyhledávání v souborech](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), včetně oprávnění **Storage Blob Data Contributor** pro nahrávání.

### Spuštění ukázky

Každý agent má vlastní lokální DevUI. Například:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otevřete `http://localhost:8090`. Pokud DevUI požaduje nosný token, vložte **lokální token DevUI** z terminálu, nikoli přihlašovací údaje Azure nebo GitHub. Zkuste se zeptat „Kdo vede tým AI Engineering?“ a ověřte odpověď v [`data/employees.md`](../data/employees.md). Zastavte server pomocí Ctrl+C. Vektorové úložiště znovu použijte pro Lekci 3; po dokončení kurzu ho i nahraný soubor odstraňte z projektu.

## Agenti v této lekci

Každá ukázka je samostatný agent vytvořený pomocí Microsoft Agent Framework. Společně
implementují scénáře, které jste navrhli v [Lekci 1](../lesson-1-agent-design/README.md):

| Ukázka | Scénář z Lekce 1 | Použitý nástroj | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scénář 1 — Vyhledávání zaměstnanců | Hostované ve Foundry **vyhledávání v souborech** ve vektorovém úložišti | 8090 |
| `task-recommendation-agent.py` | Scénář 2 — Doporučení úkolů | **GitHub MCP** server (hostovaný nástroj MCP) | 8095 |
| `azure-learning-agent.py` | Scénář 3 — Asistent pro programování (výzkum) | **Microsoft Learn MCP** server (hostovaný nástroj MCP) | 8092 |
| `coding-agent.py` | Scénář 3 — Asistent pro programování (programování) | Přímo model pro programování; bez nástroje Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Podpůrný agent | Learn MCP + uvažování | 8091 |
| `agent-orchestration.py` | Směruje dotazy týkající se lidí, vzdělávání a programování (nevolá GitHub) | předávání mezi **agenty** a orchestraci | 8094 |

Chcete-li vyzkoušet předání, spusťte `python lesson-2-agent-development/agent-orchestration.py` a otevřete port 8094. Zeptejte se: „Ukaž mi příklad v Pythonu pro funkci Azure s triggerem HTTP.“ Sledujte, jak se po prvotním vyhodnocení požadavek předá vzdělávacímu agentovi kvůli dokumentaci a poté programovacímu agentovi, který připraví ukázku kódu. Než vygenerovaný kód sami spustíte, zkontrolujte ho.

> **Poznámka k agentovi pro doporučování úkolů.** `task-recommendation-agent.py` vyžaduje
> `GITHUB_PERSONAL_ACCESS_TOKEN` ve vašem `.env` (vytvořte ho na adrese
> <https://github.com/settings/personal-access-tokens/new>). Čte nedávné
> commity GitHubu vývojáře a otevřené problémy v zadaném úložišti. Použijte podrobně nastavený token s krátkou platností, který má oprávnění pouze ke čtení
> a má přístup pouze k **Contents** a **Issues** v požadovaných úložištích.
> Agent předává token přes Foundry službě GitHub. Nevkládejte ho do DevUI.

Chcete-li tyto agenty běžící v procesu porovnat s verzovaným prostředkem ve Foundry, pokračujte k příkladům [agenta s uloženou výzvou a ukázek s Microsoft Copilot harness](./saved-agents/README.md). Chcete-li uživateli umožnit mluvit s agentem místo psaní, přečtěte si [Lekci 11: hlasoví agenti](../lesson-11-voice-agents/README.md).

## Zdroje

- [Přehled služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s výzvami ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s agenty s výzvami (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Řízení přístupu na základě rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->