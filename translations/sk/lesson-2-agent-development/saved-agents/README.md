# Spustite rovnakú úlohu pri úvodnom nastavení s dvoma prostrediami Foundry na vykonávanie výziev

Jeden [uložený agent výziev](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) má názov a verziu vo vašom projekte Foundry. Foundry vykonáva jeho pokyny. To sa líši od ukážky DevUI z lekcie 2, kde Python orchestruje volania modelu, a od [agenta hostovaného v lekcii 4](../../lesson-4-agentdeployment/README.md), kde Foundry spúšťa **váš kód**.

| Vyskúšajte toto | Čo sledovať |
| --- | --- |
| [Predvolené prostredie na vykonávanie výziev](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Verziovaný agent odpovie na otázku z kontrolného zoznamu. Netreba kontajner, vlastnú orchestráciu ani nástroje harness. |
| [Harness Microsoft Copilot (verejná ukážka)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Stále ide o agenta výziev. Môže zapísať kontrolný zoznam do svojho spravovaného pracovného priestoru a prečítať ho v ďalšom ťahu. Netreba spúšťať obraz Dockeru ani lokálny harness. |

## 1. Vytvorte predvoleného agenta výziev

Nainštalujte [požiadavky v koreňovom adresári](../../../../requirements.txt), prihláste sa pomocou `az login`a skopírujte [`.env.example`](../../../../.env.example) do `.env` v koreňovom adresári repozitára. Nastavte `FOUNDRY_PROJECT_ENDPOINT` a `FOUNDRY_MODEL` na svoj **projekt** koncový bod a **názov nasadenia**. Vaša identita potrebuje **Foundry User** prístup k tomuto projektu.

Vykonajte z koreňového adresára repozitára:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Hľadajte `Created onboarding-…, version …` a za ním neprázdny kontrolný zoznam. Skript vytvorí agenta s jedinečným názvom, spustí konverzáciu, zavolá koncový bod Responses agenta a pri ukončení odstráni konverzáciu aj ukážkového agenta. SDK `allow_preview=True` aktivuje **klienta v rozsahu agenta**; neaktivuje však harness Copilot. Toto volanie spotrebúva zdroje modelu. Ak proces prerušíte pred vyčistením, odstráňte vo Foundry iba vypísaného ukážkového agenta.

## 2. Vyskúšajte spravovaný harness Copilot (verejná ukážka)

Použite **nový názov agenta**: počas tejto ukážky nemôžete pridať ani odstrániť harness zmenou existujúcej verzie agenta. Najprv skontrolujte [podporované oblasti a modely](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Nasadenie musí podporovať uvažovanie a volanie nástrojov; nasadenia modelov typu bring-your-own-model nie sú podporované. Táto ukážka nemá produkčnú zmluvu SLA.

Použite **existujúci výučbový projekt** a nasadenie modelu. Nainštalujte [azd a rozšírenia Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prihláste sa pomocou `azd auth login`a otvorte `managed-harness` v termináli. V danom prostredí shellu povoľte ukážkovú funkciu:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

V Bash použite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Explicitne nastavte prostredie azd: je oddelené od Pythonu v repozitári `.env`. Nahraďte nižšie uvedené zástupné symboly svojimi existujúcimi hodnotami. Ak sa už používa `onboarding-checklist` , zmeňte `name` služby v `azure.yaml` na nový názov pred nasadením.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Skontrolujte publikovanú verziu: jej definícia by mala obsahovať `kind: prompt`, `harness.type: microsoft_copilot_preview`a mať povolené iba čítanie súborov/a zápis súborov v sade nástrojov harness. Ukážka nepotrebuje shell, prístup na web, podagentov ani pripojenie k nástroju.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

V trasovaní odpovede hľadajte operácie so súbormi, nielen tvrdenie, že bol súbor zapísaný. Vo výstupe SDK sú to `function_call` položky, napríklad `create` a `view`, za každou nasleduje `function_call_output`. Druhý ťah musí používať **tú istú konverzáciu**. Nová konverzácia dostane samostatný pracovný priestor a nemôže vidieť súbor; nejde o trvalé úložisko dokumentov. V kóde SDK použite **koncový bod Responses** agenta a pri každej požiadavke explicitne zadajte konverzáciu. Koncový bod Responses na úrovni projektu tu nie je zameniteľný.

Prečítanie kontrolného zoznamu späť ako textu sa líši od vrátenia súboru na stiahnutie. Ak chcete vrátiť vygenerované súbory alebo použiť Toolbox, **identita agenta** tiež potrebuje rolu Foundry User v projekte; udeliť ju iba vývojárovi nestačí. Toto laboratórne cvičenie nepotrebuje ani jednu z týchto možností.

Po dokončení spustite `azd ai agent delete` v adresári tejto ukážky. Skontrolujte cieľový názov vo výzve na potvrdenie; **ne** odstraňujte zdieľaný projekt ani skupinu prostriedkov. V skripte `--no-prompt` potrebuje aj `--force` ako výslovný súhlas. Pozrite si [Používanie harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) aktuálne obmedzenia týkajúce sa nástrojov, súborov, identity a ukážkovej verzie.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->