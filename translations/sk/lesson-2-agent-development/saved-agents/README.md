# Spustite tú istú úlohu úvodného nastavenia s dvoma prostrediami na spúšťanie promptov Foundry

Agent [s uloženým promptom](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) má názov a verziu vo vašom projekte Foundry. Foundry vykonáva jeho pokyny. To sa líši od ukážky DevUI z lekcie 2, kde volania modelu orchestruje Python, a od [agenta hostovaného v lekcii 4](../../lesson-4-agentdeployment/README.md), kde Foundry spúšťa **váš kód**.

| Vyskúšajte | Na čo sa zamerať |
| --- | --- |
| [Predvolené prostredie na spúšťanie promptov](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent s verziou odpovedá na otázku z kontrolného zoznamu. Bez kontajnera, vlastnej orchestrácie alebo nástrojov harnessu. |
| [Microsoft Copilot harness (verejná ukážka)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Stále ide o agenta promptu. Môže zapísať kontrolný zoznam do spravovaného pracovného priestoru a prečítať ho v nasledujúcom ťahu. Na spustenie nie je potrebný obraz Dockeru ani lokálny harness. |

## 1. Vytvorenie predvoleného agenta promptu

Nainštalujte [závislosti z koreňového adresára](../../../../requirements.txt), prihláste sa pomocou `az login`a skopírujte [`.env.example`](../../../../.env.example) do `.env` v koreňovom adresári repozitára. Nastavte `FOUNDRY_PROJECT_ENDPOINT` a `FOUNDRY_MODEL` na svoj **projekt** koncový bod a **názov nasadenia**. Vaša identita potrebuje **Foundry User** prístup k tomuto projektu.

V koreňovom adresári repozitára spustite:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Očakávajte `Created onboarding-…, version …` a za ním neprázdny kontrolný zoznam. Skript vytvorí agenta s jedinečným názvom, začne konverzáciu, zavolá koncový bod Responses agenta a pri ukončení odstráni konverzáciu aj ukážkového agenta. SDK `allow_preview=True` umožňuje **klienta s obmedzením na agenta**; ; neumožňuje však Copilot harness. Toto volanie spotrebúva modelové zdroje. Ak proces prerušíte pred vyčistením, odstráňte vo Foundry iba vypísaného ukážkového agenta.

## 2. Vyskúšanie spravovaného Copilot harnessu (verejná ukážka)

Použite **nový názov agenta**: počas tejto ukážky nemôžete pridať ani odstrániť harness zmenou existujúcej verzie agenta. Najprv skontrolujte [podporované oblasti a modely](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Nasadenie musí podporovať uvažovanie a volanie nástrojov; nasadenia s vlastným modelom nie sú podporované. Táto ukážka nemá produkčnú SLA.

Použite **existujúci vzdelávací projekt** a nasadenie modelu. Nainštalujte [azd a rozšírenia Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prihláste sa pomocou `azd auth login`, a otvorte `managed-harness` v termináli. Povoľte ukážkovú funkciu pre túto shellovú reláciu:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

V Bash použite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Explicitne nastavte prostredie azd: je oddelené od Pythonu v repozitári `.env`. Nižšie uvedené zástupné hodnoty nahraďte svojimi existujúcimi hodnotami. Ak `onboarding-checklist` sa už používa, zmeňte `name` služby v `azure.yaml` na nový názov pred nasadením.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Skontrolujte publikovanú verziu: jej definícia by mala obsahovať `kind: prompt`, `harness.type: microsoft_copilot_preview`, a mať povolené iba čítanie súborov/a zápis v sade nástrojov harnessu. Príklad nepotrebuje shell, webový prístup, podagentov ani pripojenie k nástroju.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Sledujte operácie so súbormi v stope odpovede, nielen tvrdenie, že súbor bol zapísaný. Vo výstupe SDK ide o `function_call` položky, ako sú `create` a `view`, za ktorými nasleduje `function_call_output`. Druhý ťah musí používať tú istú **konverzáciu**. Nová konverzácia dostane samostatný pracovný priestor a súbor nevidí; nejde o trvalé úložisko dokumentov. V kóde SDK použite **agenta** koncový bod Responses a explicitnú konverzáciu pri každej požiadavke. Koncový bod Responses na úrovni projektu tu nie je zameniteľný.

Prečítanie kontrolného zoznamu späť ako textu sa líši od vrátenia súboru na stiahnutie. Ak chcete vracať vygenerované súbory alebo používať Toolbox, **identita agenta** tiež potrebuje Foundry User v projekte; udelenie prístupu iba vývojárovi nestačí. Tento praktický postup nepotrebuje ani jednu z týchto možností.

Po dokončení spustite `azd ai agent delete` v adresári tohto príkladu. Vo výzve na potvrdenie skontrolujte názov cieľa; nikdy **ne** odstraňujte zdieľaný projekt ani skupinu prostriedkov. V skripte `--no-prompt` tiež vyžaduje `--force` ako výslovný súhlas. Pozrite si [Používanie Copilot harnessu](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) aktuálne obmedzenia nástrojov, súborov, identity a ukážkovej verzie.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->