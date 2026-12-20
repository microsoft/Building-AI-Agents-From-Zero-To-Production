# Lekcia 2: Vývoj agentov

V lekcii 1 ste priradili otázky pri zaškoľovaní k nástrojom. Tu nakonfigurujete svojho prvého lokálneho agenta, overíte odpoveď v adresári zamestnancov a zistíte, ako koordinátor odovzdá požiadavku špecialistovi.

## Nástroje a pokyny na nastavenie

### Microsoft Foundry

Ukážky sa spúšťajú vo vašom procese Pythonu a používajú [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) na inferenciu modelu a hostované nástroje. Otvorením ich DevUI sa agent nenasadí. Odosielanie správ a ukladanie súborov môže byť spoplatnené.

### Modely OpenAI

Ukážky kódu agentov v tomto kurze sú nastavené tak, aby používali modely OpenAI prostredníctvom [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Postupujte podľa pokynov [Nastavenie prostriedkov Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) na nasadenie `gpt-5.1` na chat. V prípade požiadaviek na programovanie nasaďte v tom istom projekte aj `gpt-5-codex` Zaznamenajte si názvy **nasadení**, ktoré nemusia byť názvami modelov.

### Microsoft Agent Framework

Ako už bolo spomenuté, budeme používať [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) na vytváranie aj orchestráciu našich agentov AI.

V koreňovom priečinku úložiska vytvorte virtuálne prostredie s verziou **Pythonu 3.12 alebo novšou** a aktivujte ho. Potom nainštalujte pripnuté balíky kurzu:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentifikácia v Azure

Agenti sa autentifikujú v Microsoft Foundry pomocou vašich poverení Azure CLI
(`AzureCliCredential`), preto sa pred spustením ktorejkoľvek ukážky musíte prihlásiť:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Uistite sa, že váš účet má v projekte Foundry rolu **Foundry User** aby mohol vytvárať
a testovať agentov. Táto rola sa predtým volala **Azure AI User**; jej ID roly a základné
povolenia zostali nezmenené. Pozrite si [Riadenie prístupu na základe rolí vo Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ak sa počas zavádzania nového názvu na portáli stále zobrazuje starý názov.

### Nastavenie premenných .env

Ak chcete spúšťať ukážky kódu v tomto kurze, musíte vytvoriť `.env` súbor v koreňovom priečinku tohto projektu. 

Na uľahčenie práce môžete skopírovať poskytnutý `.env.example` súbor:

```bash
cp .env.example .env
``` 

Vyplňte tieto nastavenia nasadenia:

| Premenná | Čo označuje | Kde ju nájdete |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod **vášho projektu** Foundry s koncovkou `/api/projects/<project>` | Portál Foundry → váš projekt → **Prehľad** → *Koncové body* |
| `FOUNDRY_MODEL` | Názov nasadenia modelu, ktorý používajú vaši agenti (napríklad `gpt-5.1`) | Portál Foundry → **Modely a koncové body** |
| `FOUNDRY_CODING_MODEL` | Nasadenie používané na programovanie (predvolene `gpt-5-codex`) | Ten istý projekt → **Modely a koncové body** |

### Vytvorenie vektorového úložiska zamestnancov

Agent pre zamestnancov, pracovný postup odovzdávania a vyhľadávanie v lekcii 3 používajú adresár zamestnancov uložený vo
Microsoft Foundry **vektorovom úložisku**. Vytvorte ho raz a skopírujte jeho ID do `.env`
ako `VECTOR_STORE_ID` (spúšťajte z koreňového priečinka úložiska, aby načítal váš `.env`):

```bash
python setup_vector_store.py
```

Oba postupy nastavenia nahrajú rovnaký [`data/employees.md`](../data/employees.md) do nového úložiska; spustite iba jeden z nich. Ak používate vlastný účet úložiska, skontrolujte [povolenia vyhľadávania v súboroch](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), vrátane povolenia **Storage Blob Data Contributor** na nahrávanie.

### Spustenie ukážky

Každý agent spúšťa vlastné lokálne DevUI. Napríklad:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otvorte `http://localhost:8090`. Ak DevUI požiada o nosný token, vložte **lokálny token DevUI** z terminálu, nie svoje poverenia Azure ani GitHub. Skúste otázku „Kto vedie tím AI Engineering?“ a porovnajte odpoveď s [`data/employees.md`](../data/employees.md). Server zastavte stlačením Ctrl+C. Vektorové úložisko znova použite v lekcii 3; po dokončení kurzu ho spolu s nahratým súborom odstráňte z projektu.

## Agenti v tejto lekcii

Každá ukážka je samostatný agent vytvorený pomocou Microsoft Agent Framework. Spoločne
implementujú scenáre, ktoré ste navrhli v [lekcii 1](../lesson-1-agent-design/README.md):

| Ukážka | Scenár z lekcie 1 | Použitý nástroj | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenár 1 — Vyhľadávanie zamestnancov | Hostované vo Foundry **vyhľadávanie v súboroch** vo vektorovom úložisku | 8090 |
| `task-recommendation-agent.py` | Scenár 2 — Odporúčanie úloh | **GitHub MCP** server (hostovaný nástroj MCP) | 8095 |
| `azure-learning-agent.py` | Scenár 3 — Asistent pre kód (výskum) | **Microsoft Learn MCP** server (hostovaný nástroj MCP) | 8092 |
| `coding-agent.py` | Scenár 3 — Asistent pre kód (kód) | Model na programovanie priamo; bez nástroja Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Podporný agent | Learn MCP + uvažovanie | 8091 |
| `agent-orchestration.py` | Smeruje otázky o ľuďoch, vzdelávaní a programovaní (nevolá GitHub) | odovzdávanie **viacerým agentom** orchestrácia | 8094 |

Ak chcete vyskúšať odovzdanie, spustite `python lesson-2-agent-development/agent-orchestration.py` a otvorte port 8094. Opýtajte sa: „Ukáž mi príklad v Pythone pre Azure Function spúšťanú požiadavkou HTTP.“ Sledujte, ako triedenie požiadavky odovzdá vzdelávaciemu agentovi, ktorý vyhľadá dokumentáciu, a potom programovaciemu agentovi, ktorý vytvorí úryvok kódu. Vygenerovaný kód si pred vlastným spustením skontrolujte.

> **Poznámka k agentovi na odporúčanie úloh.** `task-recommendation-agent.py` potrebuje
> `GITHUB_PERSONAL_ACCESS_TOKEN` vo vašom `.env` (vytvorte si ho na adrese
> <https://github.com/settings/personal-access-tokens/new>). Číta nedávne
> potvrdenia GitHub a otvorené problémy v zadanom úložisku. Použite krátkodobý token s podrobnými oprávneniami
> iba na čítanie pre **Obsah** a **Problémy** len pre požadované úložiská.
> Agent preposiela token cez Foundry do GitHubu. Nevkladajte ho do DevUI.

Ak chcete porovnať týchto agentov bežiacich v procese s verzovaným prostriedkom vo Foundry, pokračujte na príklady [uloženého agenta s výzvou a Microsoft Copilot harness](./saved-agents/README.md). Ak chcete používateľovi umožniť rozprávať sa s agentom namiesto písania, pozrite si [Lekciu 11: hlasoví agenti](../lesson-11-voice-agents/README.md).

## Zdroje

- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s výzvou v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie Microsoft Copilot harness s agentmi s výzvou (verzia Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie Microsoft Copilot harness a odolnosť hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným enginom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Riadenie prístupu na základe rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->