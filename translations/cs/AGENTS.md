# AGENTS.md

Pokyny pro AI programovací agenty (a lidské přispěvatele) pracující v tomto repozitáři. Pokud jste
automatizovaný agent provádějící změny zde, přečtěte si nejprve tento soubor a dodržujte jej.

## Co je tento repozitář

**Budování AI agentů od nuly do produkce** je vzdělávací kurz Microsoftu. Učí vývojáře
navrhovat, vytvářet, hodnotit, nasazovat a provozovat AI agenty na **Microsoft Foundry** pomocí
**Microsoft Agent Framework (MAF)**. Obsah je uspořádán jako posloupnost lekcí, každá s
`README.md` a spustitelnými Python příklady.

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

Kořenová dokumentace: `README.md` (začněte zde), `MIGRATION-GUIDE.md` (podrobnosti SDK migrace), `CHANGELOG.md`.

## Zlatá pravidla

1. **Nikdy necommitujte tajné údaje.** Pouze `*.env.example` soubory jsou sledovány; skutečné `.env` soubory jsou
   ignorovány Gitem. Nikdy natvrdo nezapisujte koncové body, klíče, tokeny ani připojovací řetězce do ukázek nebo dokumentace.
2. **Nesahejte na `translations/` ani `translated_images/`.** Tyto soubory se generují automaticky pomocí
   GitHub Action pro překlady. Nikdy je neupravujte ručně; změny zdrojových souborů provádějte pouze v lekcích nejvyšší úrovně, a to v
   souborech.
3. **Žádné zastaralé modely.** Používejte **`gpt-5.1`** pro chat/vyhodnocování a **`gpt-5-codex`** pro programování.
   Nesmíte **v žádném případě** zavádět `gpt-4o`, `gpt-4.1`, ani žádný vyřazený model, a nepoužívejte *GitHub Models*
   (vyřazeno 30. července 2026) — všechny modely jsou poskytovány prostřednictvím Microsoft Foundry. Modely jsou vyřazovány podle
   [zveřejněného harmonogramu Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   k 10. prosinci 2026, `gpt-5-codex` bude vyřazen 17. března 2027 a `gpt-5.1` bude vyřazen 13. července 2027. Týdenní
   `check_model_lifecycle.py` běh varuje 180 dní předem a selže 60 dní předem. V takovém případě nasaďte
   náhradu, změňte výchozí nastavení, `.env.example` soubory, `azure.yaml` a dokumentaci společně a zopakujte
   živé kontroly lekcí před sloučením.
4. **Používejte aktuální rozhraní SDK.** Ukázky cílí na balíčky komponent Agent Framework připnuté v `requirements.txt`
   s `FoundryChatClient` a **Responses API**. Nezavádějte znovu starší
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` postupy.
5. **Používejte aktuální terminologii**: *Microsoft Foundry* (nikoli „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostovaný agent ve vlastním clusteru AKS (BYO AKS, náhled)*.

## Nastavení

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # ukázky se autentizují pomocí vašeho vývojářského identity
cp .env.example .env         # pak vyplňte váš Foundry projektový endpoint + model
```

Požadavky: **Python 3.12+**, **Azure CLI** a přístup k **Microsoft Foundry** projektu
s nasazeným GPT-5 modelem. Každá lekce v README uvádí své předpoklady a potřebné env proměnné
(viz lekční `.env.example`, pokud je k dispozici).

## Spouštění příkladů

Většina příkladů v lekci 2 spustí místní **DevUI** na vyhrazeném portu (například 8090–8096); A2A
server v lekci 7 naslouchá na portu 9000. Podívejte se do docstringu/README každého příkladu pro přesný příkaz
a port. Protože příklady volají živé Foundry endpointy, vyžadují platný `.env` a `az login`.

## Validace změn

Použijte [validační příkazy v souboru README](./README.md#validate-the-samples).
Spusťte každou sadu kontraktních testů Pythonu v prostředí určeném pro její vlastní `requirements.txt`.

- **Statická kontrola (musí projít před commitem):** proveďte byte-kompilaci každého vzorku.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V prostředí Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Odkazy Markdown:** CI kontroluje všechny zdrojové soubory Markdown pomocí lychee. Místní kotvy kontrolujte offline
  a veřejné odkazy pomocí `.github/lychee.toml`.
- **Offline kontraktní testy:** `tests/test_repository_contracts.py` selžou při sestavení, když azd
  `azure.yaml` odkazuje na chybějící projekt, vstupní bod nebo Dockerfile, čte proměnnou, kterou žádný soubor README ani
  `.env.example` nedokumentuje, nebo když v matici CI chybí testovací sada. Také prohledávají zdrojové soubory a hledají
  vyřazené modely, zastaralé klienty, koncové body GitHub Models a aktivní identifikátory či tajné údaje. Jejich
  hlášení uvádějí soubor a pravidlo, nikdy nalezenou hodnotu.
- **Definice azd a zdokumentované příkazy:** příslušná `manifests` úloha CI nainstaluje rozšíření azd uvedená
  v `.github/azd-extensions.txt`, spustí `azd ai agent doctor --local-only` u každého `azure.yaml` který
  najde, a spustí `python .github/scripts/check_azd_docs.py`, který kontroluje příklady Markdown a
  GitHub Actions `run:` blokuje `azd` příkazy, podříkazy a příznaky, které chybí v nainstalovaném
  CLI. Pull requesty používají připnuté verze azd a
  rozšíření; týdenní plán také spouští nejnovější vydání (`azd ext install
  microsoft.foundry`), takže se tam změna upstreamu projeví dříve, než se dostane k účastníkům kurzu. Umístěte
  `docs-check: skip` na řádek před blokem kódu, abyste vynechali záměrný příklad vyřazeného příkazu.
  Lokálně nainstalujte stejná rozšíření a potom spusťte skript z kořene repozitáře.
- **Životní cyklus modelu:** podle týdenního plánu a při ručním spuštění (ne při pull requestech, protože čte
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` vyhledá každý název modelu použitý ve
  zdrojových souborech a porovná jej s plánem vyřazování na Learn. Upozorní 180 dní před vyřazením a selže
  60 dní předem nebo jakmile je model vyřazen. Modely, které kurz zakazuje, se ignorují.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` může vyvolat existující hostované
  výchozí výzvy nebo spravované nasazení harness (`workflow_dispatch` na `main`, OIDC).
  Pro kontroly pull requestů nejsou vyžadována žádná pověření Azure ani nasazení. Lekce o hostování AKS
  (Lekce 8) je pokryta pouze offline: jednotkové testy a `azd ai agent doctor --local-only`.

CI automaticky vyhledává `.py` soubory a `azure.yaml` definice, takže jsou nové ukázky pokryty bez úpravy
workflow. Nová testovací sada (jedna `tests/` složka vedle `requirements.txt`) vyžaduje jednu položku v
`python-samples` matici; test kontraktu selže, dokud nebude přidána. Necommitujte kód, který selže
`py_compile`.

## Zásady commitů

- Pište zaměřené commity s jasnými, příkazovými zprávami.
- Do commitů vytvořených pomocí agentů přidejte co-author trailer:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Necommitujte generované cache, virtuální prostředí ani `.env` soubory (vše git-ignorováno).

## Kde provádět konkrétní změny

| Změna | Umístění |
|--------|----------|
| Text kurzu / text lekce | `lesson-*/README.md` (pouze zdrojový kód – nikdy `translations/`) |
| Spustitelný kód | `lesson-*/**.py`, `setup_vector_store.py` |
| Závislosti | `requirements.txt` soubory (verze ponechávejte pevně připnuté). Dependabot otevírá seskupené týdenní aktualizace; slučujte je pouze tehdy, když validační workflow kurzu projde |
| Dokumentace proměnných prostředí | `.env.example`, na úrovni lekce `.env.example` |
| CI / statická kontrolní brána | `.github/workflows/` |
| Dovednosti kurzu pro asistenty AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->