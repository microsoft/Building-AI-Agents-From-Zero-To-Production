# AGENTS.md

Pokyny pre agentov AI na programovanie (a ľudských prispievateľov) pracujúcich v tomto repozitári. Ak ste
automatizovaný agent vykonávajúci tu zmeny, najprv si prečítajte tento súbor a riaďte sa ním.

## Čo je tento repozitár

**Building AI Agents from Zero to Production** je vzdelávací kurz spoločnosti Microsoft. Učí vývojárov
navrhovať, vytvárať, vyhodnocovať, nasadzovať a prevádzkovať agentov AI v službe **Microsoft Foundry** pomocou
**Microsoft Agent Framework (MAF)**. Obsah je usporiadaný do série lekcií, pričom každá obsahuje
`README.md` a spustiteľné ukážky v Pythone.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Dokumentácia v koreňovom priečinku: `README.md` (začnite tu), `MIGRATION-GUIDE.md` (podrobnosti o migrácii SDK), `CHANGELOG.md`.

## Základné pravidlá

1. **Nikdy neukladajte tajné údaje do commitu.** Sledujú sa iba `*.env.example` súbory; skutočné `.env` súbory sú
   vylúčené pomocou git. Do ukážok ani dokumentácie nevkladajte napevno koncové body, kľúče, tokeny ani pripájacie reťazce.
2. **Neupravujte `translations/` ani `translated_images/`.** Tieto súbory sa generujú automaticky pomocou
   prekladovej akcie GitHub Actions. Nikdy ich neupravujte ručne; zmeny zdroja vykonávajte iba v súboroch lekcií v najvyššej úrovni.
   súboroch.
3. **Žiadne zastarané modely.** Používajte **`gpt-5.1`** na chat/vyhodnocovanie a **`gpt-5-codex`** na programovanie.
   Ne **zavádzajte** model `gpt-4o`, `gpt-4.1`, ani žiadny iný vyradený model, a nepoužívajte *GitHub Models*
   (vyradené 30. júla 2026) — všetky modely sa poskytujú prostredníctvom Microsoft Foundry. Modely sa vyraďujú podľa
   [zverejneného harmonogramu Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   k 10. decembru 2026, `gpt-5-codex` sa vyraďuje 17. marca 2027 a `gpt-5.1` 13. júla 2027. Týždenné
   `check_model_lifecycle.py` spustenie upozorňuje 180 dní vopred a zlyhá 60 dní vopred. Keď k tomu dôjde, nasaďte
   náhradný model, zmeňte predvolené nastavenia, `.env.example` súbory `azure.yaml` aj dokumentáciu spoločne a pred zlúčením zopakujte
   živé kontroly lekcií.
4. **Používajte aktuálne rozhranie SDK.** Ukážky sú určené pre balíky komponentov Agent Framework pripnuté v `requirements.txt`
   s `FoundryChatClient` a rozhraním **Responses API**. Nezavádzajte späť staršie
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzory.
5. **Používajte aktuálnu terminológiu**: *Microsoft Foundry* (nie „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostovaný agent vo vlastnom klastri AKS (vlastný AKS, preview)*.

## Nastavenie

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Požiadavky: **Python 3.12+**, rozhranie **Azure CLI**, a prístup k projektu **Microsoft Foundry** projektu
s nasadeným modelom série GPT-5. Každý súbor README lekcie uvádza vlastné predpoklady a premenné prostredia
ktoré potrebuje (pozrite si `.env.example` na úrovni lekcie, ak je k dispozícii).

## Spúšťanie ukážok

Väčšina ukážok z lekcie 2 spúšťa lokálne **DevUI** na vyhradenom porte (napríklad 8090–8096); server A2A
v lekcii 7 počúva na porte 9000. Presný príkaz nájdete v docstringu ukážky/a presný port v súbore README
a porte. Keďže ukážky volajú živé koncové body Foundry, potrebujú platné `.env` a `az login`.

## Overovanie zmien

Použite [overovacie príkazy v súbore README](./README.md#validate-the-samples).
Spustite každú testovaciu súpravu kontraktov Pythonu v prostredí príslušnom pre jej vlastný `requirements.txt`.

- **Statická kontrola (musí prejsť pred commitom):** skompilujte bajtový kód každej ukážky.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V prostredí Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Odkazy v Markdown:** CI kontroluje všetky zdrojové súbory Markdown pomocou lychee. Lokálne kotvy skontrolujte offline
  a verejné odkazy pomocou `.github/lychee.toml`.
- **Offline testy kontraktov:** `tests/test_repository_contracts.py` zostavenie zlyhá, ak azd
  `azure.yaml` odkazuje na chýbajúci projekt, vstupný bod alebo Dockerfile, číta premennú, ktorú neuvádza žiadny súbor README ani
  `.env.example` nezdokumentuje, alebo ak v matici CI chýba testovacia súprava. Kontroluje tiež zdrojové súbory, či neobsahujú
  vyradené modely, zastaraných klientov, koncové body GitHub Models ani živé identifikátory či tajné údaje. Jeho
  hlásenia uvádzajú názov súboru a pravidlo, nikdy nie nájdenú hodnotu.
- **Definície azd a zdokumentované príkazy:** Úloha `manifests` CI nainštaluje rozšírenia azd uvedené
  v `.github/azd-extensions.txt`, spustí `azd ai agent doctor --local-only` pri každom `azure.yaml` nájdenom príkaze
  a spustí `python .github/scripts/check_azd_docs.py`, ktoré kontroluje príklady v Markdown a
  bloky GitHub Actions `run:` na príkazy, podpríkazy a príznaky, ktoré v nainštalovanom `azd` CLI chýbajú. Požiadavky na stiahnutie používajú pripnuté verzie azd a
  rozšírení; týždenný plán spúšťa aj najnovšie vydanie
  , takže zmena upstreamu sa tu prejaví skôr, než sa dostane k študentom. Umiestnite (`azd ext install
  microsoft.foundry`)na riadok pred blok kódu, aby ste vyňali zámerný príklad vyradeného príkazu.
  `docs-check: skip` Lokálne nainštalujte rovnaké rozšírenia a potom spustite skript z koreňového priečinka repozitára.
  Životný cyklus modelov
- **pri týždennom plánovanom spustení a manuálnych spusteniach:** nie pri požiadavkách na stiahnutie, pretože číta (Microsoft Learn
  vyhľadá všetky názvy modelov použité v zdrojových súboroch), `python .github/scripts/check_model_lifecycle.py` a porovná ich s harmonogramom vyraďovania v Learn. Upozorní 180 dní pred vyradením a zlyhá
  60 dní pred vyradením alebo po vyradení modelu. Modely, ktoré kurz zakazuje, sa ignorujú.
  Test dymu
- **môže vyvolať existované hostované nasadenie, predvolenú:** `.github/workflows/smoke-test-hosted-agent.yml` výzvu alebo nasadenie spravovaného testovacieho prostredia
  v (`workflow_dispatch` , OIDC `main`. Na kontroly požiadaviek na stiahnutie nie sú potrebné poverenia ani nasadenia Azure. Lekcia o hostovaní AKS).
  Lekcia 8
  (sa kontroluje iba offline: pomocou jednotkových testov a) CI automaticky vyhľadáva súbory `azd ai agent doctor --local-only`.

a definície `.py` , takže nové ukážky sa kontrolujú bez úprav `azure.yaml` pracovného postupu. Nová testovacia súprava
v priečinku vedľa (potrebuje jednu položku v `tests/` matrici; test kontraktov zlyhá, kým ju nepridáte. Neukladajte do commitu kód, ktorý neprejde `requirements.txt`) Konvencie commitov
`python-samples` Vytvárajte účelovo zamerané commity s jasnými príkazovými správami.
`py_compile`.

## Pri commitoch vytvorených s pomocou agenta uveďte riadok spoluautorstva:

- Do commitu nepridávajte generované vyrovnávacie pamäte, virtuálne prostredia ani
- súbory
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
všetky sú ignorované systémom git `.env` Kde vykonávať konkrétne zmeny (Zmena).

## Umiestnenie

| Príbeh kurzu | text lekcie |
|--------|----------|
| iba zdrojový súbor — nikdy nie / Spustiteľný kód | `lesson-*/README.md` (Závislosti `translations/`) |
| súbory | `lesson-*/**.py`, `setup_vector_store.py` |
| verzie nechajte pripnuté | `requirements.txt` . Dependabot otvára zoskupené týždenné aktualizácie; zlučujte ich iba vtedy, keď prejde overovací pracovný postup kurzu (Dokumentácia premenných prostredia), na úrovni lekcie |
| CI | `.env.example`statická kontrola `.env.example` |
| Zručnosti kurzu pre asistentov AI / Kde vykonávať konkrétne zmeny | `.github/workflows/` |
| Zručnosti kurzu pre asistentov AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->