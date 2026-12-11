# Spusťte stejnou úlohu při úvodním nastavení se dvěma běhovými prostředími promptů Foundry

Uložený [agent s promptem](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) má ve vašem projektu Foundry název a verzi. Foundry vykonává jeho pokyny. To se liší od ukázky DevUI z lekce 2, kde Python řídí volání modelu, a od [hostovaného agenta z lekce 4](../../lesson-4-agentdeployment/README.md), u kterého Foundry spouští **váš kód**.

| Vyzkoušejte toto | Na co se zaměřit |
| --- | --- |
| [Výchozí běhové prostředí promptů](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent s verzí odpoví na otázku z kontrolního seznamu. Bez kontejneru, vlastní orchestrace nebo nástrojů harnessu. |
| [Harness Microsoft Copilot (verze Preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Stále jde o agenta s promptem. Dokáže zapsat kontrolní seznam do svého spravovaného pracovního prostoru a přečíst ho v dalším tahu. Není potřeba spouštět obraz Dockeru ani lokální harness. |

## 1. Vytvořte výchozího agenta s promptem

Nainstalujte [závislosti v kořenovém adresáři](../../../../requirements.txt), přihlaste se pomocí `az login`, a zkopírujte [`.env.example`](../../../../.env.example) do `.env` v kořenovém adresáři úložiště. Nastavte `FOUNDRY_PROJECT_ENDPOINT` a `FOUNDRY_MODEL` na hodnoty svého **projektu** a **názvu nasazení**. Vaše identita potřebuje oprávnění **Foundry User** k tomuto projektu.

Z kořenového adresáře úložiště spusťte:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Hledejte `Created onboarding-…, version …` a za ním neprázdný kontrolní seznam. Skript vytvoří agenta s jedinečným názvem, zahájí konverzaci, zavolá koncový bod Responses agenta a při ukončení odstraní konverzaci i ukázkového agenta. Funkce SDK `allow_preview=True` umožňuje **klienta vymezeného pro agenta**; neumožňuje harness Copilot. Toto volání využívá model. Pokud proces přerušíte před úklidem, odstraňte ve Foundry pouze vypsaného ukázkového agenta.

## 2. Vyzkoušejte spravovaný harness Copilot (ve veřejné verzi Preview)

Použijte **nový název agenta**: během této verze Preview nelze přidávat ani odebírat harness změnou existující verze agenta. Nejprve zkontrolujte [podporované oblasti a modely](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Nasazení musí podporovat uvažování a volání nástrojů; nasazení modelů typu bring-your-own-model nejsou podporována. Tato verze Preview nemá produkční SLA.

Použijte **existující výukový projekt** a nasazení modelu. Nainstalujte [azd a rozšíření Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), přihlaste se pomocí `azd auth login`, a otevřete `managed-harness` v terminálu. Povolte verzi Preview pro toto prostředí shellu:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

V Bash použijte `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Nastavte prostředí azd výslovně: je oddělené od Pythonu v úložišti `.env`. Nahraďte zástupné symboly níže svými stávajícími hodnotami. Pokud se `onboarding-checklist` již používá, změňte `name` služby v `azure.yaml` na nový název před nasazením.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Zkontrolujte publikovanou verzi: její definice by měla obsahovat `kind: prompt`, `harness.type: microsoft_copilot_preview`a v sadě nástrojů harnessu mít povolené pouze čtení souborů/a zápis. Příklad nepotřebuje shell, webový přístup, podagenty ani připojení k nástroji.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Hledejte operace se soubory v trasování odpovědi, nejen tvrzení, že byl soubor zapsán. Ve výstupu SDK jde o `function_call` položky, jako jsou `create` a `view`, po každé z nich následuje `function_call_output`. Druhý tah musí použít **stejnou konverzaci**. Nová konverzace má samostatný pracovní prostor a k souboru nemá přístup; nejde o trvalé úložiště dokumentů. V kódu SDK použijte koncový bod Responses **agenta** a v každém požadavku výslovně uveďte konverzaci. Koncový bod Responses na úrovni projektu zde nelze použít jako náhradu.

Přečíst kontrolní seznam zpět jako text není totéž jako vrátit soubor ke stažení. Pokud chcete vracet vygenerované soubory nebo používat Toolbox, **identita agenta** také potřebuje oprávnění Foundry User k projektu; udělit ho pouze vývojáři nestačí. Tato praktická úloha žádnou z těchto možností nepotřebuje.

Až skončíte, spusťte `azd ai agent delete` v adresáři tohoto příkladu. V potvrzovací výzvě zkontrolujte cílový název; **ne** odstraňujte sdílený projekt ani skupinu prostředků. Ve skriptu `--no-prompt` je také potřeba `--force` jako výslovný souhlas. Podrobnosti najdete v části [Použití harnessu Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) s aktuálními omezeními nástrojů, souborů, identit a verze Preview.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->