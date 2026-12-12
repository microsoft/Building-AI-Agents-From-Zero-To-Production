# AGENTS.md

Pokyny pre agentov AI na kódovanie (a ľudských prispievateľov) pracujúcich v tomto repozitári. Ak ste
automatizovaný agent vykonávajúci tu zmeny, najprv si prečítajte tento súbor a riaďte sa ním.

## Čo je tento repozitár

**Tvorba agentov AI od nuly po produkciu** je vzdelávací kurz spoločnosti Microsoft. Učí vývojárov
navrhovať, vytvárať, vyhodnocovať, nasadzovať a prevádzkovať agentov AI v službe **Microsoft Foundry** pomocou
**Microsoft Agent Framework (MAF)**. Obsah je usporiadaný do série lekcií, pričom každá obsahuje
`README.md` a spustiteľné ukážky v jazyku Python.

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

Dokumentácia v koreňovom adresári: `README.md` (začnite tu), `MIGRATION-GUIDE.md` (podrobnosti o migrácii SDK), `CHANGELOG.md`.

## Základné pravidlá

1. **Nikdy neukladajte tajné údaje do systému správy verzií.** Sledujú sa iba `*.env.example` súbory; skutočné `.env` súbory sú
   vylúčené pomocou git-ignored. Do ukážok ani dokumentácie napevno nevkladajte koncové body, kľúče, tokeny ani pripájacie reťazce.
2. **Nemeňte `translations/` ani `translated_images/`.** Tieto súbory sa generujú automaticky pomocou
   akcie GitHub na preklad. Nikdy ich neupravujte ručne; zmeny zdrojových súborov vykonávajte iba v lekciách v najvyššej úrovni
   súborov.
3. **Žiadne zastarané modely.** Používajte **`gpt-5.1`** na chat/na vyhodnocovanie a **`gpt-5-codex`** na programovanie.
   Ne **zavádzajte** ani nepoužívajte `gpt-4o`, `gpt-4.1`, ani žiadny iný vyradený model. Nepoužívajte ani *GitHub Models*
   (vyradené 30. júla 2026) — všetky modely sú poskytované cez Microsoft Foundry. Modely sa vyraďujú podľa
   [zverejneného harmonogramu služby Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   k 10. decembru 2026, `gpt-5-codex` sa vyraďuje 17. marca 2027 a `gpt-5.1` 13. júla 2027. Týždenný beh
   `check_model_lifecycle.py` upozorní 180 dní vopred a zlyhá 60 dní vopred. Keď k tomu dôjde, nasaďte
   náhradu, zmeňte predvolené nastavenia, `.env.example` súbory `azure.yaml` aj dokumentáciu a pred zlúčením zopakujte
   živé kontroly lekcií.
4. **Používajte aktuálne rozhranie SDK.** Ukážky používajú balíky komponentov Agent Framework pripnuté v `requirements.txt`
   s `FoundryChatClient` a rozhranie **Responses API**. Nezavádzajte znova staršie
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` postupy.
5. **Používajte aktuálnu terminológiu**: *Microsoft Foundry* (nie „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostovaný agent vo vlastnom klastri AKS (vlastný klaster AKS, ukážková verzia)*.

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
s nasadeným modelom radu GPT-5. V súbore README každej lekcie sú uvedené jej vlastné predpoklady a premenné prostredia
ktoré potrebuje (pozrite si súbor `.env.example` na úrovni lekcie, ak je k dispozícii).

## Spúšťanie ukážok

Väčšina ukážok lekcie 2 spúšťa lokálne rozhranie **DevUI** na vyhradenom porte (napríklad 8090–8096); server A2A
v lekcii 7 počúva na porte 9000. Presný príkaz nájdete v docstringu každej ukážky/a v súbore README. Keďže ukážky volajú aktívne koncové body Foundry, potrebujú platné údaje
a `.env` . `az login`.

## Overovanie zmien

Použite [príkazy na overenie uvedené v súbore README.](./README.md#validate-the-samples).
Spustite každú sadu kontraktných testov Pythonu v jej vlastnom prostredí `requirements.txt`.

- **Statická kontrola (musí prejsť pred odovzdaním zmien):** zostaviť bajtkód každej ukážky.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V prostredí Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Odkazy v Markdown:** CI kontroluje všetky zdrojové súbory Markdown pomocou lychee. Lokálne kotvy kontrolujte offline
  a verejné odkazy pomocou `.github/lychee.toml`.
- **Offline kontraktné testy:** `tests/test_repository_contracts.py` zlyhajú pri zostavení, ak azd
  `azure.yaml` odkazuje na neexistujúci projekt, vstupný bod alebo súbor Dockerfile, číta premennú, ktorú neuvádza žiadny súbor README ani
  `.env.example` nedokumentuje, alebo ak v matici CI chýba testovacia súprava. Kontrolujú tiež zdrojové súbory, či neobsahujú
  vyradené modely, staršie klientské knižnice, koncové body GitHub Models ani aktívne identifikátory či tajné údaje. Ich
  hlásenia uvádzajú súbor a pravidlo, nikdy nie zodpovedajúcu hodnotu.
- **Definície azd a zdokumentované príkazy:** Úloha `manifests` CI nainštaluje rozšírenia azd uvedené
  v `.github/azd-extensions.txt`, spustí `azd ai agent doctor --local-only` pri každom `azure.yaml` nájdenom
  a spustí `python .github/scripts/check_azd_docs.py`, ktorá kontroluje ukážky v Markdown a
  GitHub Actions `run:` blokuje `azd` príkazy, podpríkazy a príznaky, ktoré chýbajú v nainštalovanom
  CLI. Žiadosti o začlenenie používajú pripnuté verzie azd a
  rozšírení; týždenné plánované spustenie používa aj najnovšie vydanie (`azd ext install
  microsoft.foundry`), takže zmena upstreamu sa prejaví skôr, než sa dostane k účastníkom kurzu. Ak ide o zámernú ukážku vyradeného príkazu, pridajte
  `docs-check: skip` na riadok pred blokom kódu.
  Lokálne nainštalujte rovnaké rozšírenia a potom spustite skript z koreňového adresára repozitára.
- **Životný cyklus modelov:** podľa týždenného plánu a pri manuálnych spusteniach (nie pri žiadostiach o začlenenie, pretože číta
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` vyhľadá každý názov modelu použitý v
  zdrojových súboroch a porovná ho s harmonogramom vyraďovania služby Learn. Upozorní 180 dní pred vyradením a zlyhá
  60 dní vopred alebo po vyradení modelu. Modely zakázané v kurze sa ignorujú.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` môže vyvolať existujúce hostované nasadenie,
  predvolenú výzvu alebo spravované nasadenie testovacieho prostredia (`workflow_dispatch` v `main`, s OIDC).
  Na kontroly pri žiadostiach o začlenenie nie sú potrebné poverenia ani nasadenia Azure. Lekcia o hostovaní v AKS
  (Lekcia 8) sa pokrýva iba offline: pomocou jednotkových testov a `azd ai agent doctor --local-only`.

CI automaticky zisťuje súbory `.py` a `azure.yaml` definície, takže nové ukážky sa zahrnú bez úpravy
pracovného postupu. Nová testovacia súprava (v `tests/` priečinku vedľa `requirements.txt`) potrebuje jednu položku v
`python-samples` matici; kontraktný test zlyhá, kým sa tam nepridá. Neodovzdávajte kód, ktorý neprejde
`py_compile`.

## Dohovory pri odovzdávaní zmien

- Vytvárajte zamerané odovzdania zmien s jasnými, rozkazovacími správami.
- Pri odovzdaniach zmien vytvorených s pomocou agenta uveďte riadok spoluautora:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
– Neodovzdávajte generované vyrovnávacie pamäte, virtuálne prostredia ani `.env` súbory (všetky sú vylúčené pomocou git-ignored).

## Kam umiestniť konkrétne zmeny

| Zmena | Umiestnenie |
|--------|----------|
| Text kurzu / text lekcie | `lesson-*/README.md` (iba zdrojové súbory — nikdy nie `translations/`) |
| Spustiteľný kód | `lesson-*/**.py`, `setup_vector_store.py` |
| Závislosti | `requirements.txt` súbory (verzie ponechajte pripnuté). Dependabot otvára týždenné skupinové aktualizácie; zlúčte ich iba vtedy, keď prejde pracovný postup overovania kurzu |
| Dokumentácia premenných prostredia | `.env.example`, na úrovni lekcie `.env.example` |
| CI / statická kontrola | `.github/workflows/` |
| Zručnosti kurzu pre asistentov AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->