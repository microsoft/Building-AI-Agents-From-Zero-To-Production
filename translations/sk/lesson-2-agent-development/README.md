# Lekcia 2 Vývoj agenta

V lekcii 1 ste priradili otázky pri zaškoľovaní k nástrojom. Teraz nakonfigurujete svojho prvého lokálneho agenta, overíte odpoveď v adresári zamestnancov a uvidíte, ako koordinátor odovzdá požiadavku špecialistovi.

## Nástroje a inštrukcie na nastavenie

### Microsoft Foundry

Ukážky sa spúšťajú vo vašom procese Pythonu a používajú [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) na inferenciu modelov a hosťované nástroje. Otvorenie ich DevUI nenasadí agenta. Odosielanie správ a ukladanie súborov môže byť spoplatnené.

### OpenAI modely

Ukážky kódu agentov v tomto kurze sú nastavené tak, aby používali modely OpenAI prostredníctvom [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Postupujte podľa [Nastavte zdroje Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) a nasaďte `gpt-5.1` pre chat. V prípade požiadaviek na programovanie nasaďte aj `gpt-5-codex` v tom istom projekte. Poznačte si **názvy nasadení**, ktoré nemusia byť názvami modelov.

### Microsoft Agent Framework

Ako bolo spomenuté skôr, budeme používať [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) na vytváranie a orchestráciu našich AI agentov.

V koreňovom adresári repozitára vytvorte virtuálne prostredie pomocou **Pythonu 3.12 alebo novšej verzie** a aktivujte ho. Potom nainštalujte balíky kurzu s pevne určenými verziami:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Overenie identity s Azure

Agenti sa overujú v Microsoft Foundry pomocou vašich Azure CLI poverení
(`AzureCliCredential`), preto sa musíte prihlásiť pred spustením ľubovoľnej ukážky:

```bash
az login
# Ak máte viac ako jedno predplatné, vyberte to, ktoré obsahuje váš projekt Foundry:
az account set --subscription "<your-subscription-id>"
```

Uistite sa, že vaše konto má **Foundry User** v projekte Foundry, aby mohlo vytvárať
a testovať agentov. Táto rola sa predtým nazývala **Azure AI User**; ; jej ID roly a základné
oprávnenia zostávajú nezmenené. Pozrite si [riadenie prístupu na základe rolí vo Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ak sa na portáli počas postupného premenovania stále zobrazuje starý názov.

### Nastavenie premenných v .env

Na spustenie ukážok kódu v tomto kurze budete potrebovať vytvoriť súbor `.env` v koreňovom adresári tohto projektu.

Pre ľahšie nastavenie môžete skopírovať poskytnutý súbor `.env.example`:

```bash
cp .env.example .env
``` 

Vyplňte tieto nastavenia nasadenia:

| Premenná | Čo to je | Kde ju nájsť |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod vášho Foundry **projektu** končiaci na `/api/projects/<project>` | Portál Foundry → váš projekt → **Prehľad** → *Koncové body* |
| `FOUNDRY_MODEL` | Názov nasadenia modelu, na ktorom bežia vaši agenti (napríklad `gpt-5.1`) | Portál Foundry → **Modely + koncové body** |
| `FOUNDRY_CODING_MODEL` | Nasadenie používané na programovanie (predvolene nastavené na `gpt-5-codex`) | Rovnaký projekt → **Modely + koncové body** |

### Vytvorenie vektorového úložiska pre zamestnancov

Agent zamestnanca, pracovný postup odovzdania a Lekcia 3 vyhľadávajú v adresári zamestnancov uloženom v
Microsoft Foundry **vektorovom úložisku**. Vytvorte ho raz a skopírujte ID, ktoré vypíše, do svojho `.env`
ako `VECTOR_STORE_ID` (spustite z koreňového adresára repozitára, aby načítal vaše `.env`):

```bash
python setup_vector_store.py
```

Oba vstupné body nastavenia nahrajú rovnaký [`data/employees.md`](../data/employees.md) do nového úložiska; spustite iba jeden. Ak používate vlastný účet úložiska, skontrolujte [povolenia na vyhľadávanie súborov](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), a to aj **Storage Blob Data Contributor** na nahrávanie.

### Spustenie ukážky

Každý agent spúšťa svoje vlastné lokálne DevUI. Napríklad:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otvorte `http://localhost:8090`. Ak DevUI požaduje token typu bearer, vložte **miestny token DevUI** z terminálu, nie svoje prihlasovacie údaje do Azure ani GitHubu. Skúste otázku „Kto vedie tím AI Engineering?“ a porovnajte odpoveď s [`data/employees.md`](../data/employees.md). Server zastavte stlačením Ctrl+C. Vektorové úložisko znova použite v lekcii 3; po dokončení kurzu ho spolu s nahraným súborom odstráňte z projektu.

## Agenti v tejto lekcii

Každá ukážka je samostatný agent vytvorený s Microsoft Agent Framework. Spoločne
implementujú scenáre, ktoré ste navrhli v [Lekcii 1](../lesson-1-agent-design/README.md):

| Ukážka | Scenár lekcie 1 | Použitý nástroj | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenár 1 — Vyhľadávanie zamestnancov | hostované v Foundry **vyhľadávanie súborov** nad vektorovým úložiskom | 8090 |
| `task-recommendation-agent.py` | Scenár 2 — Odporúčanie úloh | **GitHub MCP** server (hostovaný nástroj MCP) | 8095 |
| `azure-learning-agent.py` | Scenár 3 — Asistent na programovanie (výskum) | **Microsoft Learn MCP** server (hostovaný nástroj MCP) | 8092 |
| `coding-agent.py` | Scenár 3 — Asistent na programovanie (programovanie) | priamo model na programovanie; bez nástroja Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Podporný agent | Learn MCP + uvažovanie | 8091 |
| `agent-orchestration.py` | Smeruje otázky o ľuďoch, vzdelávaní a programovaní (nevolá GitHub) | viacagentová **odovzdávanie** orchestrácia | 8094 |

Ak chcete vyskúšať odovzdanie, spustite `python lesson-2-agent-development/agent-orchestration.py` a otvorte port 8094. Opýtajte sa: „Ukáž mi príklad funkcie Azure spúšťanej požiadavkou HTTP v jazyku Python.“ Sledujte, či triáž odovzdá požiadavku vzdelávaciemu agentovi, aby vyhľadal dokumentáciu, a potom kódovaciemu agentovi, aby pripravil ukážku kódu. Vygenerovaný kód si pred spustením sami skontrolujte.

> **Poznámka k agentovi odporúčajúcemu úlohy.** `task-recommendation-agent.py` vyžaduje
> `GITHUB_PERSONAL_ACCESS_TOKEN` vo vašom `.env` (vytvorte si ho na
> <https://github.com/settings/personal-access-tokens/new>). Číta nedávne commity vývojára
> na GitHube a otvorené problémy v úložisku, ktoré určíte. Použite jemne odstupňovaný, krátkodobý
> token s prístupom iba na čítanie k **obsahu** a **problémom** s prístupom iba k požadovaným úložiskám.
> Agent posiela token cez Foundry do GitHubu. Nevkladajte ho do DevUI.

Ak chcete porovnať týchto agentov spustených v procese s verzovaným zdrojom vo Foundry, pokračujte na [príklady agenta s uloženým promptom a testovacieho rámca Microsoft Copilot](./saved-agents/README.md). Ak chcete používateľovi umožniť rozprávať sa s agentom namiesto písania, pozrite si [Lekcia 11: hlasoví agenti](../lesson-11-voice-agents/README.md).

## Zdroje

- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s výzvami v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie prostredia Microsoft Copilot s agentmi s výzvami (ukážka)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o prostredí Microsoft Copilot a odolnosť hosťovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci prostredie Microsoft Copilot v službe Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným modulom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Riadenie prístupu na základe rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->