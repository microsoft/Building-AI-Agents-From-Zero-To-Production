# Spusťte stejný onboardingový úkol se dvěma běhovými prostředími promptů Foundry

Jeden [uložený agent s promptem](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) má ve vašem projektu Foundry název a verzi. Foundry spouští jeho instrukce. To se liší od ukázky DevUI v lekci 2, kde volání modelu řídí Python, a od [hostovaného agenta z lekce 4](../../lesson-4-agentdeployment/README.md), kde Foundry spouští **váš kód**.

| Vyzkoušejte toto | Co sledovat |
| --- | --- |
| [Výchozí běhové prostředí promptů](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent s přiřazenou verzí odpoví na otázku z kontrolního seznamu. Bez kontejneru, vlastní orchestrace nebo nástrojů harnessu. |
| [Harness Microsoft Copilot (veřejná preview verze)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Stále jde o agenta s promptem. Může zapsat kontrolní seznam do svého spravovaného pracovního prostoru a přečíst ho v následujícím tahu. Ke spuštění není potřeba obraz Dockeru ani lokální harness. |

## 1. Vytvoření výchozího agenta s promptem

Nainstalujte [závislosti z kořenového souboru requirements](../../../../requirements.txt), přihlaste se pomocí `az login`a zkopírujte [`.env.example`](../../../../.env.example) do `.env` v kořenovém adresáři repozitáře. Nastavte `FOUNDRY_PROJECT_ENDPOINT` a `FOUNDRY_MODEL` na svůj **projektový** koncový bod a **název nasazení**. Vaše identita potřebuje **Foundry User** přístup k tomuto projektu.

Z kořenového adresáře repozitáře:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Hledejte `Created onboarding-…, version …` a za ním neprázdný kontrolní seznam. Skript vytvoří agenta s jedinečným názvem, zahájí konverzaci, zavolá koncový bod Responses agenta a při ukončení odstraní konverzaci i ukázkového agenta. SDK `allow_preview=True` umožňuje **klienta vymezeného agentem**; nepovoluje harness Copilot. Toto volání se započítává do využití modelu. Pokud proces přerušíte před úklidem, odstraňte ve Foundry pouze vytištěného ukázkového agenta.

## 2. Vyzkoušejte spravovaný harness Copilot (veřejná preview verze)

Použijte **nový název agenta**: během této preview verze nemůžete přidat ani odebrat harness změnou existující verze agenta. Nejprve zkontrolujte [podporované oblasti a modely](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Nasazení musí podporovat uvažování a volání nástrojů; nasazení s vlastním modelem nejsou podporována. Tato preview verze nemá produkční SLA.

Použijte **existující výukový projekt** a nasazení modelu. Nainstalujte [azd a rozšíření Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), přihlaste se pomocí `azd auth login`a otevřete `managed-harness` v terminálu. Povolte preview pro toto shellové prostředí:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

V Bash použijte `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Prostředí azd nastavte výslovně: je oddělené od prostředí Pythonu v repozitáři `.env`Níže uvedené zástupné symboly nahraďte svými existujícími hodnotami. Pokud je `onboarding-checklist` už použito, změňte u služby `name` v `azure.yaml` před nasazením na nový název.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Zkontrolujte publikovanou verzi: její definice by měla obsahovat `kind: prompt`, `harness.type: microsoft_copilot_preview`a v sadě nástrojů harnessu povolovat pouze operace čtení souborů/zápisu. Ukázka nepotřebuje shell, přístup k webu, podřízené agenty ani připojení nástroje.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

V trasování odpovědi hledejte operace se soubory, nejen tvrzení, že byl soubor zapsán. Ve výstupu SDK jde o `function_call` položky, jako jsou `create` a `view`, přičemž za každou následuje `function_call_output`Druhý tah musí používat **stejnou konverzaci**. Nová konverzace dostane samostatný pracovní prostor a nevidí soubor; nejde o trvalé úložiště dokumentů. V kódu SDK použijte **agenta** koncový bod Responses a v každém požadavku výslovně uveďte konverzaci. Koncový bod Responses na úrovni projektu zde nelze použít jako náhradu.

Přečíst kontrolní seznam zpět jako text se liší od vrácení souboru ke stažení. Chcete-li vracet vygenerované soubory nebo používat Toolbox, **identita agenta** také potřebuje v projektu oprávnění Foundry User; udělit ho pouze vývojáři nestačí. Tato laboratorní úloha žádnou z těchto možností nepotřebuje.

Až budete hotovi, spusťte `azd ai agent delete` v adresáři tohoto příkladu. Zkontrolujte název cíle v potvrzovací výzvě; **ne** odstraňujte sdílený projekt ani skupinu prostředků. Ve skriptu `--no-prompt` je také nutné uvést `--force` jako výslovný souhlas. Viz [Použití harnessu Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) aktuální omezení nástrojů, souborů, identit a preview verze.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->