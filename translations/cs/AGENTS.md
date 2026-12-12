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

1. **Nikdy neukládejte tajné údaje do commitu.** Sledují se pouze `*.env.example` soubory; skutečné `.env` soubory jsou
   ignorovány Gitem. Ve vzorcích ani dokumentaci natvrdo nezapisujte koncové body, klíče, tokeny ani připojovací řetězce.
2. **Nesahejte na `translations/` ani `translated_images/`.** Tyto soubory se automaticky generují pomocí
   překladové akce GitHub Action. Nikdy je neupravujte ručně; změny ve zdrojových souborech provádějte pouze v lekci na nejvyšší úrovni
   lekce.
3. **Žádné zastaralé modely.** Používejte **`gpt-5.1`** pro chat/eval a **`gpt-5-codex`** pro programování.
   Ne **zavádějte** ani `gpt-4o`, `gpt-4.1`, ani žádný vyřazený model, a nepoužívejte *GitHub Models*
   (vyřazené 30. července 2026) — všechny modely jsou dostupné prostřednictvím Microsoft Foundry. Modely se vyřazují podle
   [zveřejněného harmonogramu Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   k 10. prosinci 2026, `gpt-5-codex` bude vyřazen 17. března 2027 a `gpt-5.1` 13. července 2027. Týdenní
   `check_model_lifecycle.py` běh varuje 180 dní předem a selže 60 dní předem. Pokud k tomu dojde, nasaďte
   náhradu a společně změňte výchozí nastavení, `.env.example` soubory, `azure.yaml` a dokumentaci; před sloučením znovu proveďte
   živé kontroly lekcí.
4. **Používejte aktuální rozhraní SDK.** Ukázky využívají balíčky komponent Agent Framework připnuté v `requirements.txt`
   s `FoundryChatClient` a **Responses API**. Nezavádějte znovu starší
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzory.
5. **Udržujte terminologii aktuální**: *Microsoft Foundry* (nikoli „Azure AI Foundry“), *Microsoft Agent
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

Použijte [ověřovací příkazy v souboru README](./README.md#validate-the-samples).
Spusťte každou sadu kontraktních testů Pythonu v prostředí určeném pro vlastní `requirements.txt`.

- **Statická kontrola (musí projít před commitem):** provede byte-kompilaci každé ukázky.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Ve Windows PowerShellu:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Odkazy Markdownu:** CI kontroluje všechny zdrojové soubory Markdown pomocí lychee. Místní kotvy kontrolujte offline
  a veřejné odkazy pomocí `.github/lychee.toml`.
- **Offline testy kontraktů:** `tests/test_repository_contracts.py` selže sestavení, když azd
  `azure.yaml` odkazuje na chybějící projekt, vstupní bod nebo Dockerfile, čte proměnnou, kterou žádný soubor README ani
  `.env.example` nedokumentuje, nebo když v matici CI chybí testovací sada. Také prohledává zdrojové soubory kvůli
  vyřazeným modelům, zastaralým klientům, koncovým bodům GitHub Models a aktivním identifikátorům či tajným údajům. Jeho
  zprávy uvádějí název souboru a pravidlo, nikdy nalezenou hodnotu.
- **Definice azd a zdokumentované příkazy:** úloha `manifests` rozšíření azd uvedená
  v `.github/azd-extensions.txt`, spouští `azd ai agent doctor --local-only` při každém `azure.yaml` které
  najde a spouští `python .github/scripts/check_azd_docs.py`, který kontroluje příklady Markdownu a také
  bloky GitHub Actions `run:` a hledá v nich `azd` příkazy, dílčí příkazy a příznaky, které v nainstalovaném
  CLI chybí. Pull requesty používají připnuté verze azd a
  rozšíření; týdenní plán také spouští nejnovější vydání (`azd ext install
  microsoft.foundry`), takže se tam změna v upstreamu projeví dříve, než se dostane k účastníkům kurzu. Umístěte
  `docs-check: skip` na řádek před blokem kódu, chcete-li vyjmout z kontroly záměrný příklad vyřazeného příkazu.
  Místně nainstalujte stejná rozšíření a pak spusťte skript z kořenového adresáře úložiště.
- **Životní cyklus modelů:** podle týdenního plánu a při ručním spuštění (nikoli při pull requestech, protože čte
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` vyhledá všechny názvy modelů použité ve
  zdrojových souborech a porovnává je s plánem vyřazování na Learn. Varuje 180 dní před vyřazením a selže
  60 dní před vyřazením nebo jakmile je model vyřazen. Modely, které kurz zakazuje, se ignorují.
- **Test smoke:** `.github/workflows/smoke-test-hosted-agent.yml` může vyvolat existující hostované,
  výchozí zadání nebo nasazení spravovaného testovacího prostředí (`workflow_dispatch` v `main`, OIDC).
  Pro kontroly pull requestů nejsou potřeba žádné přihlašovací údaje ani nasazení v Azure. Lekce o hostování v AKS
  (Lekce 8) se pokrývá pouze offline: testy jednotek a `azd ai agent doctor --local-only`.

CI automaticky vyhledává `.py` soubory a `azure.yaml` definice, takže nové ukázky jsou zahrnuty, aniž by bylo nutné upravovat
pracovní postup. Nová testovací sada (jedna `tests/` složka vedle jedné `requirements.txt`) potřebuje jednu položku v
`python-samples` matici; kontraktní test selže, dokud nebude přidána. Necommitujte kód, který neprojde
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
| Vyprávění kurzu / text lekce | `lesson-*/README.md` (pouze jako zdroj — nikdy `translations/`) |
| Spustitelný kód | `lesson-*/**.py`, `setup_vector_store.py` |
| Závislosti | `requirements.txt` soubory (udržujte verze pevně připnuté). Dependabot otevírá seskupené týdenní aktualizace; slučujte je pouze tehdy, když projde validační workflow kurzu |
| Dokumentace proměnných prostředí | `.env.example`, na úrovni lekce `.env.example` |
| CI / statická kontrola | `.github/workflows/` |
| Dovednosti kurzu pro asistenty AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->